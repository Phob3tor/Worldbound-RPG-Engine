"""A cosmetic, owner-local avatar queued on the shared ComfyUI worker."""
import asyncio
import copy
import secrets

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select, func

from .auth import account
from .db import Account, Job, Session, get_db, now, uid
from .generation_settings import normalize_generation_settings,image_prompt_text
from .gear_rules import gear_lock
from .jobs import client, queue_lock, update
from .comfy import profile_graph, validate_graph, extract_output, WorkflowError
from .media import store_image
from .prompts import render
from .art_direction import image_settings,compose_prompt
from .flux import image_graph,image_client,graph_metadata,download_image,release_after_image,queue_limit,wait_image
from .content import active_module_id

router = APIRouter(prefix="/api/profile/avatar")
def avatar_prompt(subject):
    return render("profile_portrait",subject=subject.strip() or render("avatar_default"))


def avatar_graph(settings, payload):
    size=min(int(settings.get("width") or 256),int(settings.get("height") or 256))
    effective=image_settings({**settings,"width":size,"height":size},"profile_picture")
    actual=compose_prompt(effective,"profile_picture",avatar_prompt(payload["subject"]))
    effective["negative_prompt"]=actual["negative_prompt"] or effective.get("negative_prompt","")
    name,profile,graph,digest=image_graph(effective,actual["prompt"],payload["base"]["seed"],composed=True)
    return profile,graph,digest


def latest(db, owner):
    return db.scalar(select(Job).where(
        Job.owner == owner, Job.payload["profile_avatar"].as_boolean().is_(True)
    ).order_by(Job.created.desc(), Job.id.desc()).limit(1))


def state(a, job):
    return {"avatar": a.settings.get("avatar"), "job": None if job is None else {
        "id": job.id, "status": job.status, "step": job.step, "error": job.error,
        "subject": job.payload.get("subject", ""), "applied": job.result.get("applied"),
    }}


@router.get("")
def get_avatar(db=Depends(get_db), a: Account=Depends(account)):
    return state(a, latest(db, a.id))


@router.get("/default")
def avatar_default(a:Account=Depends(account)):
    return {"subject":render("avatar_default")}


class AvatarRequest(BaseModel):
    prompt: str = Field(default="", max_length=1000)


@router.post("")
def queue_avatar(c: AvatarRequest=AvatarRequest(), db=Depends(get_db), a: Account=Depends(account)):
    with queue_lock, gear_lock:
        db.refresh(a)
        job = latest(db, a.id)
        if job and job.status in ("queued", "running"):
            raise HTTPException(409, "A profile picture is already being generated")
        pending = db.scalar(select(func.count(Job.id)).where(Job.owner == a.id, Job.status.in_(("queued", "running"))))
        if pending >= queue_limit(a.settings):
            raise HTTPException(409, "Queue limit reached; wait for pending jobs")
        job = Job(id=uid(), owner=a.id, payload={
            "module_id": active_module_id(), "profile_avatar": True, "test": True, "queue_hidden": True, "generation": "portrait",
            "source_avatar": a.settings.get("avatar"), "subject": c.prompt.strip(),
            "base": {"seed": secrets.randbelow(2147483648)},
            "settings": copy.deepcopy(normalize_generation_settings(a.settings)),
        }, result={})
        db.add(job)
        db.commit()
        return state(a, job)


@router.post("/cancel")
def cancel_avatar(db=Depends(get_db), a: Account=Depends(account)):
    with queue_lock:
        job = latest(db, a.id)
        if not job or job.status != "queued":
            raise HTTPException(409, "Only queued jobs can be cancelled")
        job.status = job.step = "cancelled"
        job.updated = now()
        db.commit()
        return state(a, job)


async def execute_avatar(id, owner, payload, result):
    """Resume a known prompt after a restart; never clear old art on failure."""
    try:
        settings = normalize_generation_settings(payload["settings"])
        size=min(int(settings.get("width") or 256),int(settings.get("height") or 256))
        effective=image_settings({**settings,"width":size,"height":size},"profile_picture")
        cl=client(effective);cl.timeout=effective.get("request_timeout",600)
        profile, graph, digest = avatar_graph(settings, payload)
        result["metadata"]=graph_metadata(profile,graph,effective)
        if not result.get("portrait"):
            result["graph_hash"]=digest
            output=await wait_image(cl,graph,effective,result,
                persist=lambda patch,step:update(id,step="avatar: "+step,result=result),
                progress=lambda step:update(id,step="avatar: "+step))
            raw = await download_image(cl,extract_output(output, profile),effective)
            with queue_lock, Session() as db:
                job = db.get(Job, id)
                if job is None or job.status == "cancelled":
                    return
                result["portrait"] = store_image(db, owner, raw, "profile-avatar.jpg",quality=effective.get("jpeg_quality",80),format=effective.get("output_format","jpeg"),compression=effective.get("image_compression",True))
                job.result = copy.deepcopy(result)
                db.commit()
            await release_after_image(cl,effective)

        with queue_lock, gear_lock, Session() as db:
            job, a = db.get(Job, id), db.get(Account, owner)
            if job is None or a is None or job.status == "cancelled":
                return
            # A manual upload made while this job was running takes precedence.
            result["applied"] = a.settings.get("avatar") == payload.get("source_avatar")
            if result["applied"]:
                a.settings = {**a.settings, "avatar": result["portrait"],"private_art_manual":False,"private_art_current":{"id":result["portrait"],"subject":payload["subject"],"metadata":result.get("metadata",{}),"created":now()}}
            job.result = copy.deepcopy(result)
            job.status = job.step = "complete"
            job.error = None
            job.updated = now()
            db.commit()
    except asyncio.CancelledError:
        raise
    except Exception as exc:
        update(id, status="failed", step="failed", result=result, error=str(exc)[:2000])
