"""Canonical world art lives in its module, never in another owner's media store.

Only canonical server-catalog keys can reach store_shared through the queue.
Manual uploads and dynamically authored/custom world content remain account-local.
The index changes atomically; immutable image IDs preserve older battle snapshots.
"""
import io,json,os,re,tempfile,time
from pathlib import Path
from threading import RLock
from PIL import Image
from sqlalchemy import select
from .content import active_module_id,module_path,current_pack,_disk_read,read
from .db import Account,Entry,uid
from .module_registry import valid_module

SHARED_ID=re.compile(r"wb-[a-f0-9]{32}")
LOCK=RLock()
MAX_INDEX_BYTES=64*1024*1024
_INDEX_CACHE={}

def is_shared_id(value):
    return isinstance(value,str) and SHARED_ID.fullmatch(value) is not None

def _folder(module_id=None,create=False):
    module_id=module_id or active_module_id()
    if not valid_module(module_id):return None
    root=module_path(module_id).resolve()
    assets=root/"assets";folder=assets/"generated"
    if assets.is_symlink() or folder.is_symlink():return None
    if create:
        assets.mkdir(exist_ok=True)
        folder.mkdir(exist_ok=True)
    if not folder.is_dir() or not folder.resolve().is_relative_to(root):return None
    return folder

def _image_file(folder,mid,thumb=False):
    for suffix in (".jpg",".png",".webp"):
        path=folder/(mid+(".thumb" if thumb else "")+suffix)
        if path.is_file() and not path.is_symlink() and path.resolve().is_relative_to(folder.resolve()):return path
    if thumb:return _image_file(folder,mid,False)
    return None

def shared_path(module_id,mid,thumb=False):
    if not is_shared_id(mid):return None
    folder=_folder(module_id)
    return _image_file(folder,mid,thumb) if folder is not None else None


def _read_index(module_id,folder,strict=False):
    path=folder/"index.json"
    try:
        if path.is_symlink():raise ValueError("Shared index symlinks are not supported")
        if not path.exists():return {}
        stat=path.stat()
        if stat.st_size>MAX_INDEX_BYTES:raise ValueError("Shared asset index is too large")
        stamp=(stat.st_mtime_ns,stat.st_size)
        cached=_INDEX_CACHE.get(module_id)
        if not strict and cached and cached[0]==str(path) and cached[1]==stamp:return cached[2]
        data=json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data,dict):raise ValueError("Invalid shared asset index")
        clean={}
        for k,v in data.items():
            if not isinstance(k,str) or len(k)>400 or not isinstance(v,dict) or not is_shared_id(v.get("id")):
                if strict:raise ValueError("Invalid shared asset index record")
                continue
            entry={"id":v["id"]}
            for field in ("width","height","bytes","seed"):
                value=v.get(field)
                if type(value) is int and value>=0:entry[field]=value
            for field in ("prompt","mode","profile","hash","signature","style_id","family","workflow_sha256","prompt_version"):
                if isinstance(v.get(field),str):entry[field]=v[field][:16000] if field=="prompt" else v[field][:3000]
            if isinstance(v.get("settings"),dict):entry["settings"]=_safe_metadata(v["settings"])
            if isinstance(v.get("created"),(int,float)):entry["created"]=v["created"]
            if isinstance(v.get("seconds"),(int,float)):entry["seconds"]=v["seconds"]
            clean[k]=entry
        _INDEX_CACHE[module_id]=(str(path),stamp,clean)
        return clean
    except (OSError,ValueError,TypeError):
        if strict:raise ValueError("Shared asset index cannot be read; original was retained")
        return {}


def _safe_metadata(settings):
    # Only actual model/render parameters can enter a shared index. Keep host,
    # credentials and account-specific templates out, including nested fields.
    allowed={"model","clip_l","t5","vae","width","height","steps","guidance","cfg","flux_guidance","sampler","scheduler","denoise","lora","lora_strength","model_precision","text_encoder_precision","output_format","jpeg_quality","image_compression","seed","seed_mode","batch_size","negative_prompt","_artstyle","_category","prompt_version"}
    result={k:v for k,v in settings.items() if k in allowed and isinstance(v,(str,int,float,bool,type(None)))}
    if isinstance(settings.get("_loras"),list):
        result["_loras"]=[{k:v for k,v in row.items() if k in ("name","model","model_name","model_strength","clip_strength","strength_model","strength_clip","trigger_words","order","enabled") and isinstance(v,(str,int,float,bool,type(None),list))} for row in settings["_loras"][:32] if isinstance(row,dict)]
    return result

def _variant_key(base,mid):
    return base+"|@"+mid

def shared_variants(namespace,key,module_id=None):
    """Metadata for every immutable image associated with one canonical asset."""
    module_id=module_id or active_module_id();folder=_folder(module_id)
    if folder is None:return []
    with LOCK:
        data=_read_index(module_id,folder);base=namespace+"|"+key
        unique={}
        for k,v in data.items():
            if k!=base and not k.startswith(base+"|@"):continue
            if _image_file(folder,v["id"]) is not None:unique[v["id"]]=dict(v)
        return sorted(unique.values(),key=lambda v:v.get("created",0),reverse=True)

def find_variant(namespace,key,signature,module_id=None,*,allow_legacy=False,variants=None):
    records=shared_variants(namespace,key,module_id) if variants is None else variants
    exact=next((v for v in records if v.get("signature")==signature),None)
    if exact:return exact
    if allow_legacy:return next((v for v in records if not v.get("signature") or v.get("family") in ("legacy","installation")),None)
    return None

def shared_records(namespace,module_id=None):
    """Return canonical-key metadata for a single module."""
    module_id=module_id or active_module_id();folder=_folder(module_id)
    if folder is None:return {}
    with LOCK:
        data=_read_index(module_id,folder)
        prefix=namespace+"|"
        return {k[len(prefix):]:dict(v) for k,v in data.items() if k.startswith(prefix) and "|@" not in k
                and _image_file(folder,v["id"]) is not None}

def shared_prompt_versions(namespace,module_id=None):
    """Single index traversal for bulk prompt-version filtering; no file scan per asset."""
    module_id=module_id or active_module_id();folder=_folder(module_id)
    if folder is None:return {}
    with LOCK:
        return {v["id"]:{"prompt_version":v.get("prompt_version") or v.get("settings",{}).get("prompt_version")} for k,v in _read_index(module_id,folder).items() if k.startswith(namespace+"|")}

def _lore_file(folder,strict=False):
    """Language-keyed text metadata in a separate atomic index; no account lore."""
    path=folder/"lore.json"
    try:
        if path.is_symlink():raise ValueError("Unsafe shared lore path")
        if not path.exists():return {}
        if path.stat().st_size>MAX_INDEX_BYTES:raise ValueError("Shared lore index exceeds size limit")
        raw=json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(raw,dict):raise ValueError("Invalid shared lore index")
        result={}
        for key,row in raw.items():
            if not isinstance(key,str) or len(key)>340 or not isinstance(row,dict) or not isinstance(row.get("description"),str) or not 1<=len(row["description"])<=1200:
                if strict:raise ValueError("Invalid shared lore record")
                continue
            result[key]={"description":row["description"],"mode":str(row.get("mode",""))[:20],"created":row.get("created",0) if isinstance(row.get("created",0),(int,float)) else 0}
        return result
    except (OSError,ValueError,TypeError):
        if strict:raise ValueError("Shared lore index cannot be read; original retained")
        return {}

def shared_lore(module_id=None,language="en"):
    module_id=module_id or active_module_id();folder=_folder(module_id)
    if folder is None or current_pack():return {}
    with LOCK:
        raw=_lore_file(folder)
        prefix=str(language)+"|"
        return {key[len(prefix):]:dict(row) for key,row in raw.items() if key.startswith(prefix)}

def store_shared_lore(module_id,key,language,description,mode):
    if not isinstance(key,str) or not key or len(key)>300 or not re.fullmatch(r"[a-z]{2}(?:-[A-Z]{2})?",str(language)) or not isinstance(description,str) or not 1<=len(description)<=1200:
        raise ValueError("Invalid shared lore record")
    with LOCK:
        folder=_folder(module_id,create=True)
        if folder is None:raise ValueError("Module shared assets directory unavailable")
        path=folder/"lore.json";data=_lore_file(folder,strict=True)
        data[language+"|"+key]={"description":description,"mode":str(mode)[:20],"created":time.time()}
        encoded=json.dumps(data,ensure_ascii=False,allow_nan=False,separators=(",",":")).encode()
        if len(encoded)>MAX_INDEX_BYTES:raise ValueError("Shared lore index is full")
        fd,temp=tempfile.mkstemp(prefix=".lore-",suffix=".tmp",dir=folder)
        try:
            with os.fdopen(fd,"wb") as file:file.write(encoded);file.flush();os.fsync(file.fileno())
            os.chmod(temp,0o664);os.replace(temp,path)
        finally:Path(temp).unlink(missing_ok=True)

def shared_bytes(module_id=None):
    folder=_folder(module_id or active_module_id())
    if not folder:return 0
    size=0
    for p in folder.iterdir():
        if p.is_file() and not p.is_symlink() and (p.name in ("index.json","lore.json") or is_shared_id(p.name.split(".")[0])):
            try:size+=p.stat().st_size
            except OSError:pass
    return size

def store_shared(module_id,namespace,key,raw,metadata,*,preencoded=False):
    """Store a server-generated canonical asset; caller has validated its key."""
    if namespace not in ("background","enemy") or not isinstance(key,str) or not key or len(key)>300:
        raise ValueError("Invalid shared asset key")
    if len(raw)>24*1024*1024:raise ValueError("Image too large")
    from .media import _rgb,_atomic_jpeg,IMAGE_QUALITY,THUMB_QUALITY
    from PIL import ImageOps
    fmt=str(metadata.get("format","jpeg")).lower()
    if fmt not in ("jpeg","png","webp"):raise ValueError("Unsupported module asset image format")
    with Image.open(io.BytesIO(raw)) as img:
        if img.format not in ("PNG","JPEG","WEBP") or img.width*img.height>32_000_000:raise ValueError("JPEG, PNG or WebP up to 32 MP required")
        if preencoded:
            if img.format.lower()!=fmt or max(img.size)>2200:raise ValueError("Approved preview encoding does not match the generation configuration")
            checked=Image.open(io.BytesIO(raw));checked.verify();checked.close()
        image=_rgb(img) if fmt=="jpeg" else ImageOps.exif_transpose(img).convert("RGBA" if "A" in img.getbands() or "transparency" in img.info else "RGB")
        image.thumbnail((2200,2200),Image.Resampling.LANCZOS)
    with LOCK:
        folder=_folder(module_id,create=True)
        if folder is None:raise ValueError("Module shared assets directory is not available")
        mid="wb-"+uid();suffix=".jpg" if fmt=="jpeg" else "."+fmt;large=folder/(mid+suffix);small=folder/(mid+".thumb"+suffix)
        fd,temp=tempfile.mkstemp(prefix=".index-",suffix=".tmp",dir=folder)
        os.close(fd)
        try:
            thumb=image.copy();thumb.thumbnail((320,320),Image.Resampling.LANCZOS)
            if fmt=="jpeg":
                quality=max(40,min(100,int(metadata.get("settings",{}).get("jpeg_quality",IMAGE_QUALITY) or IMAGE_QUALITY)))
                compression=metadata.get("settings",{}).get("image_compression",True)
                if preencoded:
                    fd,tmp=tempfile.mkstemp(prefix=".approved-",suffix=".tmp",dir=folder)
                    try:
                        with os.fdopen(fd,"wb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
                        os.replace(tmp,large)
                    finally:Path(tmp).unlink(missing_ok=True)
                else:_atomic_jpeg(image,large,quality,compression=compression)
                _atomic_jpeg(thumb,small,min(quality,THUMB_QUALITY))
            else:
                for im,path in ((image,large),(thumb,small)):
                    fd,tmp=tempfile.mkstemp(prefix=".image-",suffix=".tmp",dir=folder);os.close(fd)
                    try:
                        options=metadata.get("settings",{});compression=options.get("image_compression",True)
                        if preencoded and path==large:Path(tmp).write_bytes(raw)
                        else:im.save(tmp,fmt.upper(),**({"quality":int(options.get("jpeg_quality",82) or 82),"method":5 if compression else 0} if fmt=="webp" else {"compress_level":6 if compression else 0}))
                        with Image.open(tmp) as verify:verify.verify()
                        os.replace(tmp,path)
                    finally:Path(tmp).unlink(missing_ok=True)
            # Shared files must be readable by the host owner of the module bind mount.
            large.chmod(0o664);small.chmod(0o664)
            index=dict(_read_index(module_id,folder,strict=True))
            clean_settings=_safe_metadata(metadata.get("settings",{}))
            base_key=namespace+"|"+key
            previous=index.get(base_key)
            record={"id":mid,"width":image.width,"height":image.height,
                    "bytes":large.stat().st_size+small.stat().st_size,"seed":metadata.get("seed"),
                    "prompt":str(metadata.get("prompt",""))[:16000],"mode":metadata.get("mode"),
                    "profile":metadata.get("profile"),"hash":metadata.get("hash"),"settings":clean_settings,"created":time.time(),
                    "prompt_version":metadata.get("prompt_version") or clean_settings.get("prompt_version"),"signature":metadata.get("signature"),"style_id":metadata.get("style_id"),"family":metadata.get("family"),"seconds":metadata.get("seconds"),"workflow_sha256":metadata.get("workflow_sha256")}
            # Keep each old image available. The first legacy/default image is
            # never silently replaced when another profile selects a different style.
            if not previous or not metadata.get("signature") or metadata.get("family") in ("legacy","installation"):
                if previous:index[_variant_key(base_key,previous["id"])]=previous
                index[base_key]=record
            else:index[_variant_key(base_key,mid)]=record
            encoded=json.dumps(index,ensure_ascii=False,allow_nan=False,separators=(",",":")).encode()
            if len(encoded)>MAX_INDEX_BYTES:raise ValueError("Shared asset index is full")
            with open(temp,"wb") as file:file.write(encoded);file.flush();os.fsync(file.fileno())
            os.chmod(temp,0o664);os.replace(temp,folder/"index.json");_INDEX_CACHE.pop(module_id,None)
            return mid
        except BaseException:
            large.unlink(missing_ok=True);small.unlink(missing_ok=True);raise
        finally:
            Path(temp).unlink(missing_ok=True)

def canonical_background(item):
    if current_pack():return False # account-defined content is never published
    category=item.get("category");spec=item.get("spec",{})
    if category=="campaign":return any(m["id"]==spec.get("mission_id") for c in _disk_read("campaign") for m in c.get("missions",[]))
    if category=="mission-icon":return bool(_disk_read("generation",{}).get("mission_icons") and any(m["id"]==spec.get("id") for c in _disk_read("campaign") for m in c.get("missions",[])))
    if category=="chapter":return any(c["id"]==spec.get("id") for c in _disk_read("campaign"))
    if category=="faction":return spec.get("id") in _disk_read("factions").get("factions",{})
    if category=="building":
        config=_disk_read("settlement",{})
        return bool(config.get("enabled") and any(b["id"]==spec.get("id") for b in config.get("buildings",[])))
    if category=="contact":
        config=_disk_read("agent_network",{})
        return bool(config.get("enabled") and any(x["id"]==spec.get("id") for x in config.get("contacts",[])))
    if category in ("form","jurisdiction"):
        processes=_disk_read("combat_rules",{}).get("processes",{})
        return bool(processes.get("enabled",True) and any(x["id"]==spec.get("id") for x in processes.get("applications" if category=="form" else "jurisdictions",[])))
    if category in ("seal","implant"):
        return spec.get("id") in _disk_read("prompts",{}).get("catalog",{}).get(category+"_art",{})
    if category in ("argument","fallacy","topic"):
        field={"argument":"argument_types","fallacy":"fallacies","topic":"topics"}[category]
        return any(x["id"]==spec.get("id") for x in _disk_read("combat_rules",{}).get("debate",{}).get(field,[]))
    if category=="treatise":return spec.get("id") in _disk_read("prompts",{}).get("catalog",{}).get("treatise_art",{})
    if category=="vehicle-type":
        config=_disk_read("world_rules",{}).get("expedition_vehicles",{})
        return bool(_disk_read("generation",{}).get("catalog_vehicle_types") and config.get("enabled") and any(x["id"]==spec.get("id") for x in config.get("types",[])))
    return True # all remaining categories originate in module definitions

def canonical_enemy(spec):
    if current_pack() or spec.get("kind")=="custom":return False
    if spec.get("kind")=="campaign":
        return any(m["id"]==spec.get("mission_id") for c in _disk_read("campaign") for m in c.get("missions",[]))
    return spec.get("kind") in ("boss","pool")

def shared_pending(db,kind,module_id,signatures=None):
    """Deduplicate shared generation across users of one module."""
    rows=db.scalars(select(Entry).join(Account,Account.id==Entry.owner)
                    .where(Account.module_id==module_id,Entry.kind==kind,
                           Entry.data["shared"].as_boolean().is_(True),
                           Entry.data["generation"]["status"].as_string().in_(("queued","running"))))
    result={}
    for e in rows:
        key=e.data.get("key")
        if not isinstance(key,str):continue
        if signatures is not None and signatures.get(key)!=e.data.get("generation",{}).get("signature"):
            if signatures.get(key) or e.data.get("generation",{}).get("signature"):continue
        result[key]=e
    return result

def visible_shared(db,a,kind,namespace,allow_pack=False,keys=None):
    if current_pack() and not allow_pack:return {}
    from .art_direction import image_settings,settings_signature,background_category,enemy_category,has_variant_preferences
    # Efficiently resolve variants once per category (not once per asset).
    folder=_folder(a.module_id)
    if folder is None:return {}
    with LOCK:
        data=_read_index(a.module_id,folder)
        grouped={}
        prefix=namespace+"|"
        for k,v in data.items():
            if not k.startswith(prefix):continue
            key=k[len(prefix):].split("|@",1)[0]
            if keys is not None and key not in keys:continue
            grouped.setdefault(key,{})[v["id"]]=v
        selected={}
        signatures={}
        for key,records in grouped.items():
            typ=key.split(":",1)[0]
            category=enemy_category(typ) if namespace=="enemy" else background_category(key)
            if category not in signatures:
                try:
                    settings=dict(a.settings)
                    if namespace=="background":
                        sizes=settings.get("asset_queue_sizes",{})
                        width=sizes.get("width",768);icon=sizes.get("icon_size",256)
                        landscape=category.endswith("_background") or category=="module_cover"
                        size=width if landscape else icon
                        settings.update(width=size,height=size*9//16 if landscape else size)
                    snap=image_settings(settings,category)
                    if namespace=="background" and "output_format" not in snap.get("_explicit_flux_params",[]):
                        format_kind="portrait" if category=="reusable_opponent" else "background" if landscape else "icon"
                        snap["output_format"]=read("generation",{}).get("image_formats",{}).get(format_kind,"jpeg")
                    signatures[category]=(settings_signature(snap),not has_variant_preferences(snap),snap.get("_artstyle"))
                except Exception:signatures[category]=(None,True,None)
            signature,legacy,default_style=signatures[category]
            values=sorted(records.values(),key=lambda r:r.get("created",0),reverse=True)
            if namespace=="background" and typ=="building":
                # Unconfigured profiles share the module's default building art
                # even if they chose another image resolution. Explicit style
                # or FLUX variants still demand the exact configured signature.
                values=[v for v in values if not v.get("mode") or v["mode"]==a.settings.get("comfy_mode","mock")]
            current=data.get(prefix+key)
            found=current if legacy and current and current.get("family")=="installation" and current in values else find_variant(namespace,key,signature,a.module_id,allow_legacy=legacy,variants=values)
            if not found and (a.settings.get("art_direction") or {}).get("rule_mode") and current and current in values:
                found=current
            if not found and namespace=="background" and typ=="building" and legacy:
                found=next((v for v in values if v.get("style_id")==default_style),None)
            if found and _image_file(folder,found["id"]) is not None:selected[key]=dict(found)
        # Existing profile-specific choices retain their old variant when
        # switching style; explicitly selected IDs are validated against the
        # key and module rather than trusted from account settings.
        choices=(a.settings.get("asset_variants") or {}).get(namespace,{})
        if isinstance(choices,dict):
            for key,mid in choices.items():
                found=grouped.get(key,{}).get(mid)
                if found and _image_file(folder,mid) is not None:selected[key]=dict(found)
        # Current owner selection takes precedence over older pinned preferences.
        # This avoids scanning all historical variants for every status row.
        for row in db.scalars(select(Entry).where(Entry.owner==a.id,Entry.kind==kind)):
            key=row.data.get("key");mid=row.data.get("image")
            if not isinstance(key,str) or not is_shared_id(mid):continue
            found=grouped.get(key,{}).get(mid)
            if found and _image_file(folder,mid) is not None:selected[key]=dict(found)
        return selected
