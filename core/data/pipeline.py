"""The cleaning run (FR-A04): harvested records → clean records → people → duplicates → dates → load.

Each step is a function over plain dicts, so it can be tested without the network or the database; the job
(`worker.handlers.clean`) wires them together and stores the counts in the job result.
"""
from collections import Counter
from datetime import date
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from core.data import clean, oai, people
from core.data.tede import Tede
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


def text_url(record: dict[str, Any]) -> tuple[str | None, str | None]:
    for item in record["files"]:
        if item["bundle"] == "TEXT":
            return item["url"], item["md5"]
    return None, None


def unify_people(records: list[dict[str, Any]], tede: Tede, audit: clean.Audit) -> people.People:
    """E3-06 over all records; the PDF text and the item page are read only for the near misses."""
    tokens_cache: dict[str, list[str] | None] = {}

    def tokens(record: dict[str, Any]) -> list[str] | None:
        if record["handle"] not in tokens_cache:
            url, md5 = text_url(record)
            answer = tede.text(url, md5) if url else {"text": None}
            text = answer.get("text")
            tokens_cache[record["handle"]] = clean.fold(text).split() if text else None
        return tokens_cache[record["handle"]]

    def evidence(record: dict[str, Any], given: str, other: str) -> str:
        return people.pdf_evidence(tokens(record), given, other)

    def tede_shows(record: dict[str, Any], given: str, other: str) -> bool:
        page = clean.fold(tede.item_page(record["handle"]).get("text") or "")
        distinct = set(people.name_words(given)) - set(people.name_words(other))
        return bool(page) and all(f" {word} " in f" {page} " for word in distinct)

    result = people.People()
    people.unify(records, result)
    people.review_typos(records, result, evidence, tede_shows, audit)
    return result


def people_report(result: people.People) -> dict[str, Any]:
    review = result.typo_review
    return {
        "spellings": result.spellings,
        "after_unification": result.unified_people,
        "groups_by_level": result.groups_by_level,
        "ambiguous_short_forms": len(result.ambiguous),
        "pairs_reviewed": len(review),
        "merged": sum(row["decision"] == "merge" for row in review),
        "records_checked": sum(row["records"] for row in review),
        "tede_shows_given": sum(row["tede_shows_given"] for row in review),
        "pdf_evidence": {kind: sum(row[f"pdf_{kind}"] for row in review)
                         for kind in ("typo", "as_given", "both", "not_found", "no_text")},
        "people": result.people,
    }
