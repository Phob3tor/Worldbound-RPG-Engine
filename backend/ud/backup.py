"""Offline DB, media and mounted content backup. Stop game before restore."""
import argparse,sqlite3,tempfile,shutil,hashlib,json,zipfile,os
from pathlib import Path
from .config import DATA,MEDIA,WORKFLOWS,CONTENT,MODULES
def stream_hash(source,destination=None):
    digest=hashlib.sha256()
    while chunk:=source.read(1024*1024):
        digest.update(chunk)
        if destination:destination.write(chunk)
    return digest.hexdigest()
def sha(p):
    with p.open('rb') as f:return stream_hash(f)
def create(path):
    if path.exists():raise ValueError("Backup file already exists")
    with tempfile.TemporaryDirectory() as t:
        tmp=Path(t);db=tmp/"underworld.sqlite3"
        source=sqlite3.connect(DATA/"underworld.sqlite3");dest=sqlite3.connect(db)
        try:
            source.backup(dest)
            dest.execute("DELETE FROM logins");dest.execute("UPDATE jobs SET status='cancelled',step='backup restoration: retry explicitly' WHERE status IN ('queued','running','paused')")
            # A restored enemy cache keeps completed portraits but does not
            # resume GPU submissions on an unknown Comfy host. Explicit
            # Settings generation uses the restored profile's current settings.
            dest.execute("""UPDATE entries SET data=json_set(
                json_remove(data,'$.generation.settings','$.generation.prompt_id','$.generation.submitting'),
                '$.generation.status','cancelled','$.generation.step','backup restoration: retry explicitly')
                WHERE kind IN ('enemy_portrait','mission_background') AND json_extract(data,'$.generation.status') IN ('queued','running','paused')""")
            # A restored bulk restyle must not silently submit to the old host.
            dest.execute("""UPDATE entries SET data=json_set(
                json_remove(data,'$.settings'),
                '$.status','cancelled','$.remaining',json('[]'),'$.error','backup restoration: restart explicitly')
                WHERE kind='art_generation_plan' AND json_extract(data,'$.status') IN ('dispatching','running','paused')""")
            # Preserve finished review galleries/media but never dispatch
            # unfinished previews automatically after restoring to another host.
            dest.execute("""UPDATE entries SET data=json_set(data,
                '$.status','cancelled','$.remaining',json('[]'),'$.error','backup restoration: restart explicitly')
                WHERE kind='asset_preview_plan' AND json_extract(data,'$.status') IN ('dispatching','running','paused')""")
            dest.execute("""UPDATE entries SET data=json_set(data,'$.status','cancelled')
                WHERE kind='asset_preview_item' AND json_extract(data,'$.status') IN ('waiting','queued','running','paused')""")
            # Refund unused auto-farm marks in the snapshot; source runs continue unchanged.
            dest.execute("""UPDATE entries SET data=json_set(data,'$.balance',min(1000000000,
                json_extract(data,'$.balance')+coalesce((SELECT sum(json_extract(f.data,'$.marks_reserved')) FROM entries f
                WHERE f.owner=entries.owner AND f.kind='campaign_farm' AND json_extract(f.data,'$.status') IN ('queued','running')),0)))
                WHERE kind='farm_marks'""")
            dest.execute("""UPDATE entries SET data=json_set(data,'$.status','cancelled','$.stop_reason','restored','$.updated',CAST(strftime('%s','now') AS REAL),
                '$.marks_refunded',coalesce(json_extract(data,'$.marks_refunded'),0)+coalesce(json_extract(data,'$.marks_reserved'),0),'$.marks_reserved',0)
                WHERE kind='campaign_farm' AND json_extract(data,'$.status') IN ('queued','running')""")
            dest.execute("""UPDATE entries SET data=json_set(
                json_remove(data,'$.generation.settings','$.generation.prompt_id','$.generation.submitting'),
                '$.generation.status',CASE WHEN length(coalesce(json_extract(data,'$.generated_story'),''))>0 THEN 'complete' ELSE 'idle' END)
                WHERE kind='relationship' AND json_extract(data,'$.generation.status') IN ('queued','running')""")
            dest.commit();dest.execute("PRAGMA journal_mode=DELETE")
        finally:dest.close();source.close()
        files={"underworld.sqlite3":db}
        for prefix,root in (("media",MEDIA),("workflows",WORKFLOWS),("content",CONTENT),("modules",MODULES)):
            for p in root.rglob("*"):
                if p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(root) and not p.name.endswith(".tmp"):files[prefix+"/"+str(p.relative_to(root))]=p
        manifest={"format":"worldbound-backup","version":1,"files":{}}
        try:
            with zipfile.ZipFile(path,"x",zipfile.ZIP_DEFLATED) as z:
                for k,p in files.items():
                    # Hash exactly the bytes written, even if an atomic cache index
                    # changes during a live backup. No entire large file in RAM.
                    with p.open('rb') as source,z.open(k,'w',force_zip64=True) as target:
                        manifest['files'][k]=stream_hash(source,target)
                z.writestr("manifest.json",json.dumps(manifest))
        except FileExistsError:raise
        except BaseException:
            path.unlink(missing_ok=True);raise
def verify(path,destination=None):
    with zipfile.ZipFile(path) as z:
        infos=z.infolist()
        if len(infos)>100000 or sum(x.file_size for x in infos)>50*1024**3:raise ValueError("Backup ZIP exceeds limits")
        if any(x.is_dir() or (x.external_attr>>16)&0o170000==0o120000 for x in infos):raise ValueError("Unsafe ZIP entries")
        m=json.loads(z.read("manifest.json"))
        if m["format"] not in ("underworld-backup","worldbound-backup") or m["version"]!=1:raise ValueError("Unknown backup format")
        if set(z.namelist())!=set(m["files"])|{"manifest.json"} or len(z.namelist())!=len(set(z.namelist())):raise ValueError("Invalid members")
        for k,h in m["files"].items():
            if k.startswith("/") or ".." in k.split("/") or "\\" in k or not (k=="underworld.sqlite3" or k.startswith(("media/","content/","workflows/","modules/"))):raise ValueError("Unsafe member")
            with z.open(k) as source:
                if destination:
                    f=destination/k;f.parent.mkdir(parents=True,exist_ok=True)
                    with f.open('wb') as target:actual=stream_hash(source,target)
                else:actual=stream_hash(source)
            if actual!=h:raise ValueError("Bad checksum "+k)
    if destination:
        c=sqlite3.connect(destination/"underworld.sqlite3")
        try:
            if c.execute("PRAGMA integrity_check").fetchone()[0]!="ok":raise ValueError("Invalid SQLite file")
        finally:c.close()
def restore(path,confirmed):
    if not confirmed:raise ValueError("Stop game and use --confirm-offline; restore replaces installation data")
    with tempfile.TemporaryDirectory() as t:
        tmp=Path(t);verify(path,tmp)
        pre=DATA/("before-restore-"+str(int(__import__("time").time()))+".zip")
        if (DATA/"underworld.sqlite3").exists():create(pre)
        for x in ("underworld.sqlite3-wal","underworld.sqlite3-shm"):
            (DATA/x).unlink(missing_ok=True)
        shutil.copy2(tmp/"underworld.sqlite3",DATA/"underworld.sqlite3.new");os.replace(DATA/"underworld.sqlite3.new",DATA/"underworld.sqlite3")
        if MEDIA.exists():shutil.rmtree(MEDIA)
        if (tmp/"media").exists():shutil.copytree(tmp/"media",MEDIA)
        else:MEDIA.mkdir()
        # Workflows/content may be mounted read-only. Export as separate directory to restore manually.
        for k in ("content","workflows","modules"):
            if (tmp/k).exists():shutil.copytree(tmp/k,DATA/"restored-config"/k,dirs_exist_ok=True)
        print("Restored database/media; config copies in data/restored-config. Previous database backed up:",pre)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("command",choices=["create","verify","restore"]);p.add_argument("file",type=Path);p.add_argument("--confirm-offline",action="store_true");a=p.parse_args()
    if a.command=="create":create(a.file)
    elif a.command=="verify":verify(a.file)
    else:restore(a.file,a.confirm_offline)
    print("OK",a.file)
