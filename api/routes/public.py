"""Public, read-only routes over `pub` (FR-D01). No session, no cookies; only the live snapshot of each program."""
from fastapi import APIRouter, HTTPException, Response
from sqlalchemy import Select, select

from api.deps import Db
from core.db.models import ActiveSnapshot, PubProgram, PubSnapshot

routes = APIRouter(prefix="/api/public")
CACHE = "public, max-age=60"


def live_programs() -> Select:
    return (
        select(PubProgram.slug, PubProgram.acronym, PubProgram.name, PubProgram.is_validated, PubProgram.logo,
               PubProgram.description, PubProgram.founded_on, PubSnapshot.version, PubSnapshot.published_at)
        .join(ActiveSnapshot, (ActiveSnapshot.snapshot_id == PubProgram.snapshot_id)
              & (ActiveSnapshot.program_id == PubProgram.id))
        .join(PubSnapshot, PubSnapshot.id == ActiveSnapshot.snapshot_id)
    )


@routes.get("/programs")
def programs(db: Db, response: Response) -> list[dict]:
    response.headers["Cache-Control"] = CACHE
    rows = db.execute(live_programs().order_by(PubProgram.acronym)).mappings()
    return [{"slug": r["slug"], "acronym": r["acronym"], "name": r["name"], "is_validated": r["is_validated"],
             "logo": r["logo"], "version": r["version"]} for r in rows]


@routes.get("/programs/{slug}")
def program(slug: str, db: Db, response: Response) -> dict:
    row = db.execute(live_programs().where(PubProgram.slug == slug)).mappings().one_or_none()
    if row is None:
        raise HTTPException(404, detail="program_not_found")
    response.headers["Cache-Control"] = CACHE
    return dict(row)
