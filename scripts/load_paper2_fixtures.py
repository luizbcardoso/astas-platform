"""One-off load of the Paper 2 fixtures into `pub` as a live snapshot of PPGNano (E2-13).

Replaces any earlier prototype snapshot (id 1), so it can be run again. Run with `make paper2-load`.
"""
import json
import time
from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import delete

from core.db import models
from core.db.session import get_sessionmaker
from core.log import log_event

SOURCE = Path("data/fixtures/paper2")
SNAPSHOT = 1
TABLES = {
    "program": models.PubProgram,
    "paper": models.PubPaper,
    "researcher": models.PubResearcher,
    "authorship": models.PubAuthorship,
    "topic": models.PubTopic,
    "paper_topic": models.PubPaperTopic,
    "openalex_topic": models.PubOpenAlexTopic,
    "paper_openalex_topic": models.PubPaperOpenAlexTopic,
    "related_work": models.PubRelatedWork,
}


def main() -> None:
    start = time.perf_counter()
    manifest = json.loads((SOURCE / "manifest.json").read_text(encoding="utf-8"))
    with get_sessionmaker().begin() as session:
        session.execute(delete(models.ActiveSnapshot).where(models.ActiveSnapshot.snapshot_id == SNAPSHOT))
        for model in TABLES.values():
            session.execute(delete(model).where(model.snapshot_id == SNAPSHOT))
        session.execute(delete(models.PubSnapshot).where(models.PubSnapshot.id == SNAPSHOT))
        session.add(models.PubSnapshot(id=SNAPSHOT, program_id=1, version=1, published_at=datetime.now(UTC),
                                       manifest=manifest))
        session.flush()
        counts = {}
        for table, model in TABLES.items():
            rows = json.loads((SOURCE / f"{table}.json").read_text(encoding="utf-8"))
            session.execute(model.__table__.insert(), [{**row, "snapshot_id": SNAPSHOT} for row in rows])
            counts[table] = len(rows)
        session.add(models.ActiveSnapshot(program_id=1, snapshot_id=SNAPSHOT))
    log_event("paper2.load", counts, time.perf_counter() - start)


if __name__ == "__main__":
    main()
