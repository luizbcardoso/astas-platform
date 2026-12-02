"""The cleaning run (FR-A04): harvested records → clean records → people → duplicates → dates → load.

Each step is a function over plain dicts, so it can be tested without the network or the database; the job
(`worker.handlers.clean`) wires them together and stores the counts in the job result.
"""
from collections import Counter
from datetime import date
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from core.data import clean, oai
from core.db.models import OaiRecord

CASE_STUDY = "280"


def build_records(session: Session, audit: clean.Audit, harvest_year: int | None = None) -> list[dict[str, Any]]:
    year = harvest_year or date.today().year
    rows = session.scalars(select(OaiRecord).where(OaiRecord.deleted.is_(False)).order_by(OaiRecord.identifier))
    return [clean.build_record(row.identifier, row.set_spec, oai.metadata(row.xml), oai.files(row.xml), year, audit)
            for row in rows]


def cleaning_report(records: list[dict[str, Any]], audit: clean.Audit) -> dict[str, Any]:
    case = [record for record in records if record["collection"] == CASE_STUDY]
    short_keywords = Counter(k for r in records for k in r["keywords_pt"] + r["keywords_en"] if len(k) <= 2)
    return {
        "records": len(records),
        "case_study": len(case),
        "coverage_all": clean.coverage(records),
        "coverage_280": clean.coverage(case),
        "abstract_language": audit.counts["abstract_language"],
        "funding_dropped": audit.counts["funding_dropped"],
        "funders": dict(Counter(funder for record in records for funder in record["funding"])),
        "access": dict(Counter(str(record["access_rights"]) for record in records)),
        "keywords_pt": sum(len(record["keywords_pt"]) for record in records),
        "short_keywords": dict(short_keywords),
        "missing_date_280": sorted(r["handle"].rsplit("/", 1)[-1] for r in case if r["issue_date"] is None),
    }
