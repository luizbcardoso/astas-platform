"""Admin screens of stage 3 (E3-10): Programas (FR-A02), Coleta (FR-A03), Limpeza e revisão (FR-A04, FR-A14), Jobs.

Every route needs a session; every change also needs the configured origin and is written to the audit (NFR12).
Actions start jobs (FR-A13); the worker runs them, the screens read their progress, log and result.
"""
import xml.etree.ElementTree as ET  # noqa: S405 - only for its ParseError
from datetime import datetime
from typing import Annotated, Any, Literal

import httpx
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from api.auth import audit
from api.deps import Admin, Db, current_user, same_origin
from core.config import get_settings
from core.data import oai
from core.data.programs import sync_programs
from core.db.models import Job, OaiRecord, Paper, PaperFile, Program, ReviewItem
from core.jobs import enqueue, request_cancel

routes = APIRouter(prefix="/api/admin", dependencies=[Depends(current_user)])
changes = [Depends(same_origin)]
JOB_LOCK = 7_301  # advisory lock: one start_job check-and-enqueue at a time
JOB_FIELDS = ("id", "kind", "status", "progress", "error", "created_at", "started_at", "finished_at", "params")


def job_summary(job: Job, with_log: bool = False) -> dict[str, Any]:
    body = {name: getattr(job, name) for name in JOB_FIELDS}
    body["result"] = job.result
    if with_log:
        body["log"] = job.log[-20000:]
    return body


def last_job(db: Session, kind: str, done: bool = False) -> Job | None:
    query = select(Job).where(Job.kind == kind)
    if done:
        query = query.where(Job.status == "done")
    return db.scalars(query.order_by(Job.id.desc()).limit(1)).first()


# ---------- programs ----------

class ProgramChange(BaseModel):
    process_enabled: bool | None = None
    publish_enabled: bool | None = None
    survey_url: Annotated[str | None, Field(max_length=500, pattern=r"^(https://\S+)?$")] = None


@routes.get("/programs")
def programs(db: Db) -> list[dict[str, Any]]:
    sync_programs(db)
    db.commit()
    papers = dict(db.execute(select(Paper.program_id, func.count()).group_by(Paper.program_id)).all())
    on_disk = dict(db.execute(select(Paper.program_id, func.count()).join(PaperFile, PaperFile.paper_id == Paper.id)
                              .where(PaperFile.access_status == "on_disk").group_by(Paper.program_id)).all())
    rows = db.scalars(select(Program).order_by(Program.collection))
    return [{"id": p.id, "collection": p.collection, "slug": p.slug, "acronym": p.acronym, "name": p.name,
             "process_enabled": p.process_enabled, "publish_enabled": p.publish_enabled,
             "survey_url": p.survey_url, "papers": papers.get(p.id, 0), "pdfs_on_disk": on_disk.get(p.id, 0)}
            for p in rows]


@routes.patch("/programs/{program_id}", dependencies=changes)
def change_program(program_id: int, body: ProgramChange, user: Admin, db: Db) -> dict[str, Any]:
    program = db.get(Program, program_id)
    if program is None:
        raise HTTPException(404, detail="program_not_found")
    changed = body.model_dump(exclude_unset=True)
    if "survey_url" in changed:
        changed["survey_url"] = changed["survey_url"] or None
    for name, value in changed.items():
        setattr(program, name, value)
    audit(db, "program_changed", user.id, program=program.slug, **changed)
    db.commit()
    return {"id": program.id, **changed}


@routes.post("/programs/test-oai", dependencies=changes)
def test_oai(user: Admin, db: Db) -> dict[str, Any]:
    """FR-A02: the OAI-PMH URL from `.env` answers `Identify`."""
    url = get_settings().tede_oai_url
    try:
        with httpx.Client(timeout=20) as client:
            answer = {"ok": True, **oai.identify(client, url)}
    except (httpx.HTTPError, ET.ParseError, RuntimeError, ValueError) as error:
        answer = {"ok": False, "error": type(error).__name__}
    audit(db, "oai_tested", user.id, ok=answer["ok"])
    db.commit()
    return {"url": url, **answer}


# ---------- jobs ----------

class JobRequest(BaseModel):
    kind: Literal["harvest", "web_check", "clean", "sync_files"]
    mode: Literal["incremental", "full"] | None = None


@routes.get("/jobs")
def jobs(db: Db, kind: str | None = None, limit: Annotated[int, Query(ge=1, le=100)] = 20) -> list[dict[str, Any]]:
    query = select(Job).order_by(Job.id.desc()).limit(limit)
    if kind:
        query = query.where(Job.kind == kind)
    return [job_summary(job) for job in db.scalars(query)]


@routes.get("/jobs/{job_id}")
def job(job_id: int, db: Db) -> dict[str, Any]:
    found = db.get(Job, job_id)
    if found is None:
        raise HTTPException(404, detail="job_not_found")
    return job_summary(found, with_log=True)


@routes.post("/jobs", dependencies=changes, status_code=201)
def start_job(body: JobRequest, user: Admin, db: Db) -> dict[str, Any]:
    db.execute(select(func.pg_advisory_xact_lock(JOB_LOCK)))
    active = db.scalar(select(Job.id).where(Job.kind == body.kind, Job.status.in_(("queued", "running"))).limit(1))
    if active:
        raise HTTPException(409, detail="job_already_queued")
    params = {"mode": body.mode} if body.mode else {}
    job_id = enqueue(db.get_bind(), body.kind, params)  # type: ignore[arg-type]
    audit(db, "job_started", user.id, job_id=job_id, kind=body.kind, **params)
    db.commit()
    return {"id": job_id}


@routes.post("/jobs/{job_id}/cancel", dependencies=changes)
def cancel_job(job_id: int, user: Admin, db: Db) -> dict[str, Any]:
    status = request_cancel(db.get_bind(), job_id)  # type: ignore[arg-type]
    if status is None:
        raise HTTPException(409, detail="job_not_active")
    audit(db, "job_cancelled", user.id, job_id=job_id)
    db.commit()
    return {"id": job_id, "status": status}


# ---------- harvest and cleaning ----------

@routes.get("/harvest")
def harvest_status(db: Db) -> dict[str, Any]:
    per_collection = dict(db.execute(select(OaiRecord.set_spec, func.count()).where(OaiRecord.deleted.is_(False))
                                     .group_by(OaiRecord.set_spec)).all())
    last, check = last_job(db, "harvest", done=True), last_job(db, "web_check", done=True)
    return {
        "records": sum(per_collection.values()),
        "deleted": db.scalar(select(func.count()).where(OaiRecord.deleted)) or 0,
        "per_collection": {str(k).removeprefix("col_UFN-BDTD_"): v for k, v in per_collection.items() if k},
        "last_harvest": job_summary(last) if last else None,
        "web_check": job_summary(check) if check else None,
        "running": [job_summary(j) for j in db.scalars(select(Job).where(
            Job.kind.in_(("harvest", "web_check")), Job.status.in_(("queued", "running"))))],
    }


@routes.get("/cleaning")
def cleaning_status(db: Db) -> dict[str, Any]:
    last = last_job(db, "clean", done=True)
    result = last.result if last else {}
    return {
        "last_clean": job_summary(last) if last else None,
        "summary": {
            "records": result.get("cleaning", {}).get("records"),
            "people": result.get("people", {}).get("people"),
            "duplicate_pairs": result.get("dedup", {}).get("duplicate_pairs"),
            "unique": result.get("dedup", {}).get("unique"),
            "by_collection": result.get("dedup", {}).get("by_collection"),
            "files": result.get("files"),
        },
        "running": [job_summary(j) for j in db.scalars(select(Job).where(
            Job.kind.in_(("clean", "sync_files")), Job.status.in_(("queued", "running"))))],
        "review_open": db.scalar(select(func.count()).where(ReviewItem.status == "open")) or 0,
    }


# ---------- review queue ----------

class ReviewDecision(BaseModel):
    status: Literal["resolved", "dismissed", "open"]
    note: Annotated[str, Field(max_length=1000)] = ""


@routes.get("/review")
def review(db: Db, status: Literal["open", "resolved", "dismissed"] = "open",
           kind: str | None = None) -> dict[str, Any]:
    query = select(ReviewItem, Paper.handle, Paper.title).outerjoin(Paper, Paper.id == ReviewItem.paper_id) \
        .where(ReviewItem.status == status).order_by(ReviewItem.kind, ReviewItem.id)
    if kind:
        query = query.where(ReviewItem.kind == kind)
    kinds = dict(db.execute(select(ReviewItem.kind, func.count()).where(ReviewItem.status == status)
                            .group_by(ReviewItem.kind)).all())
    items = [{"id": item.id, "kind": item.kind, "status": item.status, "detail": item.detail, "handle": handle,
              "title": title, "resolution": item.resolution, "created_at": item.created_at}
             for item, handle, title in db.execute(query)]
    return {"kinds": kinds, "items": items}


@routes.post("/review/{item_id}", dependencies=changes)
def decide(item_id: int, body: ReviewDecision, user: Admin, db: Db) -> dict[str, Any]:
    item = db.get(ReviewItem, item_id)
    if item is None:
        raise HTTPException(404, detail="review_item_not_found")
    item.status = body.status
    item.resolution = None if body.status == "open" else {"note": body.note, "by": user.id}
    item.resolved_at = None if body.status == "open" else datetime.now().astimezone()
    audit(db, "review_decided", user.id, item=item_id, kind=item.kind, status=body.status)
    db.commit()
    return {"id": item.id, "status": item.status}
