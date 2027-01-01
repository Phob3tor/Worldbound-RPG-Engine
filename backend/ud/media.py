"""Owner-local JPEG media. File IDs never change when old WebP files migrate."""
import io
import hashlib
from functools import lru_cache
import logging
import os
import re
import tempfile
from threading import RLock
from PIL import Image,ImageOps
from fastapi import APIRouter,Depends,HTTPException,UploadFile,File,Request
from fastapi.responses import FileResponse,Response
from .db import Media,Account,get_db,uid
from .auth import account
from .config import MEDIA

router=APIRouter(prefix="/api/media")
Image.MAX_IMAGE_PIXELS=32_000_000
IMAGE_QUALITY=80
THUMB_QUALITY=74
media_lock=RLock()
logger=logging.getLogger(__name__)


def _rgb(image):
    image=ImageOps.exif_transpose(image)
    if "A" in image.getbands() or "transparency" in image.info:
        rgba=image.convert("RGBA")
        out=Image.new("RGB",rgba.size,(128,128,128))
        out.paste(rgba,mask=rgba.getchannel("A"))
        return out
    return image.convert("RGB")


def _atomic_jpeg(image,path,quality,max_bytes=None,compression=True):
    """Write/verify before replacing; never destroy the source on failure."""
    fd,name=tempfile.mkstemp(prefix=".media-",suffix=".tmp",dir=path.parent)
    os.close(fd)
    try:
        qualities=[quality]
        if max_bytes is not None:
            # WebP can be more efficient than JPEG. Try modestly lower
            # quality without reducing dimensions or sacrificing severe detail.
            qualities+=list(range(quality-6,67,-6))
            if qualities[-1]>68:qualities.append(68)
        for q in qualities:
            image.save(name,"JPEG",quality=q,optimize=compression,progressive=compression)
            if max_bytes is None or os.path.getsize(name)<=max_bytes:break
        with Image.open(name) as check:
            if check.format!="JPEG" or check.size!=image.size:raise ValueError("Invalid JPEG conversion")
            check.verify()
        os.replace(name,path)
    finally:
        if os.path.exists(name):os.unlink(name)


def _paths(owner,mid,thumb=False):
    stem=mid+(".thumb" if thumb else "")
    folder=MEDIA/owner
    return folder/(stem+".jpg"),folder/(stem+".webp")


def _valid_jpeg(path):
    try:
        with Image.open(path) as check:
            if check.format!="JPEG":return False
            check.verify()
        return True
    except Exception:return False


def _convert_pair(owner,mid):
    """Idempotent conversion of one media ID. Caller holds media_lock.

    Each legacy file is removed only after a verified JPEG exists. If
    conversion fails, keep WebP available for reads and future attempts.
    """
    jpg,webp=_paths(owner,mid)
    tjpg,twebp=_paths(owner,mid,True)
    if not webp.exists() and not twebp.exists():return False
    if webp.exists() and not _valid_jpeg(jpg):
        with Image.open(webp) as old:
            image=_rgb(old)
            _atomic_jpeg(image,jpg,IMAGE_QUALITY,webp.stat().st_size)
    if not _valid_jpeg(tjpg):
        source=twebp if twebp.exists() else jpg
        if source.exists():
            with Image.open(source) as old:
                thumb=_rgb(old);thumb.thumbnail((320,320),Image.Resampling.LANCZOS)
                _atomic_jpeg(thumb,tjpg,THUMB_QUALITY,twebp.stat().st_size if twebp.exists() else None)
    # Verify both replacements (also covers restart midway through a pair)
    # before removing originals. Invalid/potentially partial files stay safe.
    for new,old in ((jpg,webp),(tjpg,twebp)):
        if old.exists() and new.exists():
            with Image.open(new) as check:
                if check.format!="JPEG":raise ValueError("Invalid migrated media")
                check.verify()
            old.unlink()
    return True


def convert_legacy_media(stop=None):
    """Run off the event loop on upgrade; safe to rerun after interruption."""
    converted=failed=before=after=0
    if not MEDIA.exists():return {"converted":0,"failed":0,"before_bytes":0,"after_bytes":0}
    for owner in MEDIA.iterdir():
        if not owner.is_dir() or owner.is_symlink():continue
        # Snapshot names (legacy thumbs/full may disappear on concurrent read).
        ids={p.name.removesuffix(".webp").removesuffix(".thumb") for p in owner.glob("*.webp") if p.is_file() and not p.is_symlink()}
        # Generated Media IDs are UUID hex strings. Do not convert or remove
        # unrelated files that someone manually placed in the volume.
        ids={mid for mid in ids if re.fullmatch(r"[a-f0-9]{32}",mid)}
        for mid in sorted(ids):
            if stop is not None and stop.is_set():
                return {"converted":converted,"failed":failed,"before_bytes":before,"after_bytes":after}
            try:
                with media_lock:
                    j,w=_paths(owner.name,mid);tj,tw=_paths(owner.name,mid,True)
                    if any(p.is_symlink() for p in (j,w,tj,tw)):continue
                    old_size=sum(p.stat().st_size for p in (w,tw) if p.exists())
                    if _convert_pair(owner.name,mid):
                        converted+=1;before+=old_size
                        after+=sum(p.stat().st_size for p in (j,tj) if p.exists())
            except Exception as e:
                failed+=1;logger.warning("Legacy media conversion retained source for %s: %s",mid,e)
    if converted or failed:logger.info("Legacy media JPEG conversion: %s converted, %s retained, %s → %s bytes",converted,failed,before,after)
    return {"converted":converted,"failed":failed,"before_bytes":before,"after_bytes":after}


def media_path(owner,mid,thumb=False):
    """Resolve current JPEG, lazily convert legacy WebP if necessary."""
    with media_lock:
        jpg,old=_paths(owner,mid,thumb)
        if not thumb:
            for ending in (".png",".native.webp"):
                native=MEDIA/owner/(mid+ending)
                if native.is_file():return native
        if jpg.exists() and not old.exists():return jpg
        if old.exists():
            try:_convert_pair(owner,mid)
            except Exception as e:logger.warning("Legacy media retained for %s: %s",mid,e)
            if _valid_jpeg(jpg):return jpg
            if old.exists():return old
        # A missing thumbnail can be generated from the full-size asset.
        if thumb:
            full,legacy=_paths(owner,mid)
            source=next((x for x in (full,legacy,MEDIA/owner/(mid+".png"),MEDIA/owner/(mid+".native.webp")) if x.exists()),None)
            if source:
                try:
                    with Image.open(source) as image:
                        thumb_img=_rgb(image);thumb_img.thumbnail((320,320),Image.Resampling.LANCZOS)
                        _atomic_jpeg(thumb_img,jpg,THUMB_QUALITY)
                    return jpg
                except (OSError,ValueError):return source
        return None


def read_media_bytes(owner,mid):
    with media_lock:
        path=media_path(owner,mid)
        if path is None:return None
        return path.suffix,path.read_bytes()


def store_image(db,owner,raw,filename="portrait.jpg",*,quality=IMAGE_QUALITY,format="jpeg",compression=True):
    if len(raw)>24*1024*1024:raise ValueError("Image too large")
    with Image.open(io.BytesIO(raw)) as img:
        if img.format not in ("PNG","JPEG","WEBP") or img.width*img.height>32_000_000:raise ValueError("JPEG, PNG or WebP up to 32 MP required")
        if format not in ("jpeg","png","webp"):raise ValueError("Unsupported output format")
        quality=max(40,min(100,int(quality)))
        image=_rgb(img) if format=="jpeg" else ImageOps.exif_transpose(img).convert("RGBA" if "A" in img.getbands() or "transparency" in img.info else "RGB")
        image.thumbnail((2200,2200),Image.Resampling.LANCZOS)
        mid=uid();folder=MEDIA/owner;folder.mkdir(exist_ok=True)
        path=folder/(mid+{"jpeg":".jpg","png":".png","webp":".native.webp"}[format]);thumb_path=folder/(mid+".thumb.jpg")
        try:
            with media_lock:
                if format=="jpeg":_atomic_jpeg(image,path,quality,compression=compression)
                else:
                    fd,tmp=tempfile.mkstemp(prefix=".media-",suffix=".tmp",dir=folder);os.close(fd)
                    try:
                        opts={"compress_level":6 if compression else 0} if format=="png" else {"quality":quality,"method":4 if compression else 0}
                        image.save(tmp,format.upper(),**opts)
                        with Image.open(tmp) as check:check.verify()
                        os.replace(tmp,path)
                    finally:
                        if os.path.exists(tmp):os.unlink(tmp)
                thumb=_rgb(image);thumb.thumbnail((320,320),Image.Resampling.LANCZOS)
                _atomic_jpeg(thumb,thumb_path,THUMB_QUALITY)
            m=Media(id=mid,owner=owner,filename=str(filename)[:150],width=image.width,height=image.height);db.add(m);db.flush();return mid
        except Exception:
            path.unlink(missing_ok=True);thumb_path.unlink(missing_ok=True);raise


@router.post("")
async def upload(file:UploadFile=File(...),db=Depends(get_db),a:Account=Depends(account)):
    try:mid=store_image(db,a.id,await file.read(24*1024*1024+1),file.filename or "upload");db.commit();return {"id":mid}
    except Exception as e:raise HTTPException(422,f"Invalid image: {e}")


@lru_cache(maxsize=2048)
def _verified(path,size,mtime):
    # Cache filesystem verification results, never account data.
    try:
        with Image.open(path) as im:im.verify()
        return True
    except (OSError,ValueError,SyntaxError,Image.DecompressionBombError):return False

def _serve_owned(path,a,request=None,read_bytes=False):
    try:
        st=path.stat()
        if path.is_symlink() or not _verified(str(path),st.st_size,st.st_mtime_ns):raise HTTPException(404,"Image file damaged")
    except OSError:raise HTTPException(404,"Image file missing")
    # Authorization always runs BEFORE a conditional cache response. Distinguish
    # profiles, worlds, image variants and newly replaced files in the validator.
    etag='"'+hashlib.sha256(f"{a.id}:{a.module_id}:{path.name}:{st.st_size}:{st.st_mtime_ns}".encode()).hexdigest()+'"'
    headers={"Cache-Control":"private, no-cache, must-revalidate","Vary":"Cookie, X-UD-Profile","ETag":etag,"X-Content-Type-Options":"nosniff"}
    if request is not None and any(x.strip() in (etag,"W/"+etag,"*") for x in request.headers.get("if-none-match","").split(",")):
        return Response(status_code=304,headers=headers)
    mime={".jpg":"image/jpeg",".png":"image/png",".webp":"image/webp"}.get(path.suffix,"image/jpeg")
    if read_bytes:return Response(path.read_bytes(),media_type=mime,headers=headers)
    return FileResponse(path,media_type=mime,headers=headers,stat_result=st)

def _shared_thumbnail(path):
    if ".thumb." in path.name:return path
    small=path.with_name(path.stem+".thumb"+path.suffix)
    # Only generated wb- IDs reach this helper. Never replace an existing
    # sidecar (including a manual one) or modify the original. Native PNG/WebP
    # transparency is preserved in the display derivative.
    with media_lock:
        if small.is_file():return small
        if small.is_symlink():return path
        try:
            with Image.open(path) as im:
                thumb=_rgb(im) if path.suffix==".jpg" else ImageOps.exif_transpose(im).convert("RGBA" if "A" in im.getbands() or "transparency" in im.info else "RGB")
                thumb.thumbnail((320,320),Image.Resampling.LANCZOS)
                if path.suffix==".jpg":_atomic_jpeg(thumb,small,THUMB_QUALITY)
                else:
                    fd,tmp=tempfile.mkstemp(prefix=".thumb-",suffix=".tmp",dir=path.parent);os.close(fd)
                    try:
                        fmt="PNG" if path.suffix==".png" else "WEBP"
                        thumb.save(tmp,fmt,**({"compress_level":6} if fmt=="PNG" else {"quality":THUMB_QUALITY,"method":4}))
                        with Image.open(tmp) as check:check.verify()
                        os.replace(tmp,small)
                    finally:
                        if os.path.exists(tmp):os.unlink(tmp)
                small.chmod(0o664)
            return small
        except (OSError,ValueError,SyntaxError,Image.DecompressionBombError):
            return path

@router.get("/{mid}")
def get_image(mid:str,thumb:bool=False,db=Depends(get_db),a:Account=Depends(account),request:Request=None):
    from .shared_assets import is_shared_id,shared_path
    if is_shared_id(mid):
        file=shared_path(a.module_id,mid,thumb)
        if not file:raise HTTPException(404,"Image not found in this module")
        if thumb:file=_shared_thumbnail(file)
        return _serve_owned(file,a,request)
    m=db.get(Media,mid)
    if not m or m.owner!=a.id:raise HTTPException(404,"Image not found")
    with media_lock:
        f=media_path(a.id,m.id,thumb)
        if f is None:raise HTTPException(404,"Image file missing")
        # Keep legacy bytes alive across concurrent successful migration.
        return _serve_owned(f,a,request,read_bytes=f.suffix==".webp")
