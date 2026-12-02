"""Public dashboard data per program, read from the live snapshot in `pub` (FR-D01..D08).

Same rules as `public.py`: no session, no cookies, `no-cache` with an ETag tied to the snapshot, anonymous logs.
Every number shown on the dashboard is computed here from `pub`; nothing runs a model at visit time.
"""
import hashlib
import time
from collections import Counter, defaultdict
from typing import Annotated, Any

from fastapi import APIRouter, HTTPException, Query, Request, Response
from sqlalchemy import Select, and_, func, or_, select

from api.deps import Db
from api.routes.public import live_programs, not_modified, one_per_slug
from core.db.models import (
    PubAuthorship,
    PubOpenAlexTopic,
    PubPaper,
    PubPaperOpenAlexTopic,
    PubPaperTopic,
    PubProgram,
    PubRelatedWork,
    PubResearcher,
    PubTopic,
)
from core.log import log_event

routes = APIRouter(prefix="/api/public/programs/{slug}")
PAGE_SIZE = 10
# Paper 2 periods (D92); stage 6 decides how periods are cut for every program.
PERIODS = (("2008–2014", 2008, 2014), ("2015–2020", 2015, 2020), ("2021–2026", 2021, 2026))
AREAS = {"Physical Sciences": "physical_sciences", "Life Sciences": "life_sciences",
         "Health Sciences": "health_sciences", "Social Sciences": "social_sciences"}


class Live:
    """The live snapshot of one program; every query below is filtered by it."""

    def __init__(self, db, slug: str):
        rows = one_per_slug(list(db.execute(live_programs().where(PubProgram.slug == slug)).mappings()))
        if not rows:
            raise HTTPException(404, detail="program_not_found")
        self.db = db
        self.program_id = rows[0]["id"]
        self.snapshot = rows[0]["snapshot_id"]

    def all(self, query: Select) -> list[dict[str, Any]]:
        return [dict(row) for row in self.db.execute(query).mappings()]


def period_of(year: int | None) -> str | None:
    if year is None:
        return None
    return next((name for name, first, last in PERIODS if first <= year <= last), None)


def respond(live: Live, request: Request, response: Response, action: str, build, **metric) -> Any:
    start = time.perf_counter()
    tag = f"{action}-{live.snapshot}-{request.url.path}?{request.url.query}"
    if not_modified(request, response, hashlib.sha256(tag.encode()).hexdigest()[:32]):
        log_event(f"public.{action}", {**metric, "not_modified": 1}, time.perf_counter() - start)
        return Response(status_code=304, headers=dict(response.headers))
    body = build()
    log_event(f"public.{action}", metric, time.perf_counter() - start)
    return body


# ---------- shared pieces ----------

def topics_with_counts(live: Live) -> list[dict[str, Any]]:
    """Topics with size, doctorate count, area (most frequent OpenAlex domain, FR-D03) and series by period."""
    s = live.snapshot
    topics = live.all(select(PubTopic.id, PubTopic.code, PubTopic.label, PubTopic.terms)
                      .where(PubTopic.snapshot_id == s).order_by(PubTopic.code))
    papers = live.all(
        select(PubPaperTopic.topic_id, PubPaper.year, PubPaper.degree, PubOpenAlexTopic.parent_id.label("subfield"))
        .join(PubPaper, and_(PubPaper.id == PubPaperTopic.paper_id, PubPaper.snapshot_id == s))
        .outerjoin(PubPaperOpenAlexTopic, and_(PubPaperOpenAlexTopic.paper_id == PubPaper.id,
                                               PubPaperOpenAlexTopic.snapshot_id == s,
                                               PubPaperOpenAlexTopic.rank == 1))
        .outerjoin(PubOpenAlexTopic, and_(PubOpenAlexTopic.id == PubPaperOpenAlexTopic.openalex_topic_id,
                                          PubOpenAlexTopic.snapshot_id == s))
        .where(PubPaperTopic.snapshot_id == s, PubPaperTopic.is_primary)
    )
    domains = domain_of_subfields(live)
    per_period = Counter(period_of(row["year"]) for row in papers)
    grouped: dict[int, list[dict]] = defaultdict(list)
    for row in papers:
        grouped[row["topic_id"]].append(row)
    result = []
    for topic in topics:
        rows = grouped[topic["id"]]
        counts = Counter(period_of(row["year"]) for row in rows)
        area = Counter(domains.get(row["subfield"]) for row in rows if row["subfield"]).most_common(1)
        result.append({
            "code": topic["code"],
            "label": topic["label"],
            "terms": topic["terms"][:10],
            "works": len(rows),
            "doctorate": sum(row["degree"] == "doctorate" for row in rows),
            "area": AREAS.get(area[0][0] or "") if area else None,
            "periods": [{"period": name, "works": counts[name],
                         "share": round(counts[name] / per_period[name], 4) if per_period[name] else 0.0}
                        for name, *_ in PERIODS],
        })
    return sorted(result, key=lambda topic: (-topic["works"], topic["code"]))


def domain_of_subfields(live: Live) -> dict[str, str]:
    """subfield id -> domain name, walking the stored OpenAlex hierarchy."""
    nodes = {row["id"]: row for row in live.all(
        select(PubOpenAlexTopic.id, PubOpenAlexTopic.level, PubOpenAlexTopic.name, PubOpenAlexTopic.parent_id)
        .where(PubOpenAlexTopic.snapshot_id == live.snapshot))}
    result = {}
    for node in nodes.values():
        if node["level"] != "subfield":
            continue
        current = node
        while current["parent_id"]:
            current = nodes[current["parent_id"]]
        result[node["id"]] = current["name"]
    return result


def openalex_paths(live: Live, paper_ids: list[int] | None = None) -> dict[int, list[str]]:
    """paper id -> [domain, field, subfield, topic] names of its first OpenAlex topic."""
    s = live.snapshot
    nodes = {row["id"]: row for row in live.all(
        select(PubOpenAlexTopic.id, PubOpenAlexTopic.name, PubOpenAlexTopic.parent_id)
        .where(PubOpenAlexTopic.snapshot_id == s))}
    query = select(PubPaperOpenAlexTopic.paper_id, PubPaperOpenAlexTopic.openalex_topic_id).where(
        PubPaperOpenAlexTopic.snapshot_id == s, PubPaperOpenAlexTopic.rank == 1)
    if paper_ids is not None:
        query = query.where(PubPaperOpenAlexTopic.paper_id.in_(paper_ids))
    paths = {}
    for row in live.all(query):
        path: list[str] = []
        current = nodes.get(row["openalex_topic_id"])
        while current:
            path.insert(0, current["name"])
            current = nodes.get(current["parent_id"]) if current["parent_id"] else None
        paths[row["paper_id"]] = path
    return paths


def people(live: Live, paper_ids: list[int], roles: tuple[str, ...] = ("author",)) -> dict[int, dict[str, list]]:
    s = live.snapshot
    rows = live.all(
        select(PubAuthorship.paper_id, PubAuthorship.role, PubResearcher.name)
        .join(PubResearcher, and_(PubResearcher.id == PubAuthorship.researcher_id, PubResearcher.snapshot_id == s))
        .where(PubAuthorship.snapshot_id == s, PubAuthorship.paper_id.in_(paper_ids), PubAuthorship.role.in_(roles))
        .order_by(PubAuthorship.paper_id, PubAuthorship.role, PubAuthorship.position)
    )
    result: dict[int, dict[str, list]] = defaultdict(lambda: defaultdict(list))
    for row in rows:
        result[row["paper_id"]][row["role"]].append(row["name"])
    return result


def card_query(live: Live) -> Select:
    s = live.snapshot
    return (
        select(PubPaper.id, PubPaper.title, PubPaper.title_en, PubPaper.year, PubPaper.degree,
               PubTopic.code.label("topic_code"), PubTopic.label.label("topic_label"))
        .outerjoin(PubPaperTopic, and_(PubPaperTopic.paper_id == PubPaper.id, PubPaperTopic.snapshot_id == s,
                                       PubPaperTopic.is_primary))
        .outerjoin(PubTopic, and_(PubTopic.id == PubPaperTopic.topic_id, PubTopic.snapshot_id == s))
        .where(PubPaper.snapshot_id == s)
    )


def cards(live: Live, rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    authors = people(live, [row["id"] for row in rows])
    return [{
        "id": row["id"], "title": row["title"], "title_en": row["title_en"], "year": row["year"],
        "degree": row["degree"], "author": ", ".join(authors[row["id"]]["author"]),
        "topic": {"code": row["topic_code"], "label": row["topic_label"]} if row["topic_code"] else None,
    } for row in rows]


def text_match(term: str):
    """Accent- and case-insensitive match on titles, abstracts and keywords (FR-D06)."""
    pattern = func.unaccent(f"%{term.strip()}%")
    keywords = func.array_to_string(PubPaper.keywords_pt, " ") + " " + func.array_to_string(PubPaper.keywords_en, " ")
    return or_(*(func.unaccent(column).ilike(pattern) for column in (
        PubPaper.title, PubPaper.title_en, PubPaper.abstract_pt, PubPaper.abstract_en, keywords)))


# ---------- routes ----------

@routes.get("/overview", response_model=None)
def overview(slug: str, db: Db, request: Request, response: Response) -> Any:
    live = Live(db, slug)

    def build() -> dict[str, Any]:
        s = live.snapshot
        papers = live.all(select(PubPaper.id, PubPaper.year, PubPaper.degree).where(PubPaper.snapshot_id == s))
        years = sorted(row["year"] for row in papers if row["year"] is not None)
        advisors = db.scalar(select(func.count(func.distinct(PubAuthorship.researcher_id)))
                             .where(PubAuthorship.snapshot_id == s, PubAuthorship.role == "advisor"))
        per_year: dict[int, Counter] = defaultdict(Counter)
        for row in papers:
            if row["year"] is not None:
                per_year[row["year"]][row["degree"]] += 1
        topics = topics_with_counts(live)
        changes = sorted(({"code": t["code"], "label": t["label"], "area": t["area"],
                           "first": t["periods"][0]["share"], "last": t["periods"][-1]["share"]} for t in topics),
                         key=lambda t: t["last"] - t["first"])
        return {
            "stats": {"works": len(papers), "master": sum(r["degree"] == "master" for r in papers),
                      "doctorate": sum(r["degree"] == "doctorate" for r in papers),
                      "first_year": years[0] if years else None, "last_year": years[-1] if years else None,
                      "advisors": advisors, "without_year": len(papers) - len(years)},
            "per_year": [{"year": year, "master": per_year[year]["master"],
                          "doctorate": per_year[year]["doctorate"]}
                         for year in range(years[0], years[-1] + 1)] if years else [],
            "periods": [name for name, *_ in PERIODS],
            "topics": topics,
            "grew": list(reversed(changes[-2:])),
            "shrank": changes[:2],
        }

    return respond(live, request, response, "overview", build)


@routes.get("/topics", response_model=None)
def topics(slug: str, db: Db, request: Request, response: Response) -> Any:
    live = Live(db, slug)
    return respond(live, request, response, "topics",
                   lambda: {"periods": [name for name, *_ in PERIODS], "topics": topics_with_counts(live)})


@routes.get("/topics/{code}", response_model=None)
def topic(slug: str, code: str, db: Db, request: Request, response: Response,
          page: Annotated[int, Query(ge=1)] = 1) -> Any:
    live = Live(db, slug)
    found = next((t for t in topics_with_counts(live) if t["code"] == code.upper()), None)
    if not found:
        raise HTTPException(404, detail="topic_not_found")

    def build() -> dict[str, Any]:
        s = live.snapshot
        query = (card_query(live).where(PubTopic.code == found["code"])
                 .order_by(PubPaper.year.desc().nulls_last(), PubPaper.title))
        rows = live.all(query)
        paths = openalex_paths(live, [row["id"] for row in rows])
        openalex = Counter(" › ".join(paths[row["id"]]) for row in rows if row["id"] in paths).most_common(3)
        terms = db.scalar(select(PubTopic.terms).where(PubTopic.snapshot_id == s, PubTopic.code == found["code"]))
        return {
            **found,
            "terms": terms,
            "openalex": [{"path": path.split(" › "), "works": works} for path, works in openalex],
            "total": len(rows),
            "page": page,
            "page_size": PAGE_SIZE,
            "items": cards(live, rows[(page - 1) * PAGE_SIZE: page * PAGE_SIZE]),
        }

    return respond(live, request, response, "topic", build)


@routes.get("/works", response_model=None)
def works(slug: str, db: Db, request: Request, response: Response,
          q: Annotated[str, Query(max_length=100)] = "", topic: str = "", degree: str = "",
          year_from: int | None = None, year_to: int | None = None,
          page: Annotated[int, Query(ge=1)] = 1) -> Any:
    live = Live(db, slug)

    def build() -> dict[str, Any]:
        query = card_query(live)
        if q.strip():
            query = query.where(text_match(q))
        if topic:
            query = query.where(PubTopic.code == topic.upper())
        if degree in ("master", "doctorate"):
            query = query.where(PubPaper.degree == degree)
        if year_from is not None:
            query = query.where(PubPaper.year >= year_from)
        if year_to is not None:
            query = query.where(PubPaper.year <= year_to)
        rows = live.all(query.order_by(PubPaper.year.desc().nulls_last(), PubPaper.title))
        in_topics = Counter((row["topic_code"], row["topic_label"]["pt"], row["topic_label"]["en"])
                            for row in rows if row["topic_code"])
        return {
            "total": len(rows), "page": page, "page_size": PAGE_SIZE,
            "items": cards(live, rows[(page - 1) * PAGE_SIZE: page * PAGE_SIZE]),
            "topics": [{"code": code, "label": {"pt": pt, "en": en}, "works": count}
                       for (code, pt, en), count in sorted(in_topics.items(), key=lambda item: (-item[1], item[0]))],
        }

    return respond(live, request, response, "works", build, searched=int(bool(q.strip())))


@routes.get("/works/{paper_id}", response_model=None)
def work(slug: str, paper_id: int, db: Db, request: Request, response: Response) -> Any:
    live = Live(db, slug)
    s = live.snapshot
    paper = db.execute(select(PubPaper).where(PubPaper.snapshot_id == s, PubPaper.id == paper_id)).scalar_one_or_none()
    if paper is None:
        raise HTTPException(404, detail="work_not_found")

    def build() -> dict[str, Any]:
        names = people(live, [paper_id], ("author", "advisor", "co_advisor"))[paper_id]
        topics = live.all(
            select(PubTopic.code, PubTopic.label, PubPaperTopic.is_primary)
            .join(PubTopic, and_(PubTopic.id == PubPaperTopic.topic_id, PubTopic.snapshot_id == s))
            .where(PubPaperTopic.snapshot_id == s, PubPaperTopic.paper_id == paper_id)
            .order_by(PubPaperTopic.is_primary.desc(), PubTopic.code))
        related = live.all(select(PubRelatedWork.related_paper_id, PubRelatedWork.similarity)
                           .where(PubRelatedWork.snapshot_id == s, PubRelatedWork.paper_id == paper_id)
                           .order_by(PubRelatedWork.rank).limit(5))
        similar = {row["id"]: row for row in cards(live, live.all(
            card_query(live).where(PubPaper.id.in_([row["related_paper_id"] for row in related]))))}
        return {
            "id": paper.id, "title": paper.title, "title_en": paper.title_en, "degree": paper.degree,
            "year": paper.year, "defended_on": paper.defended_on, "abstract_pt": paper.abstract_pt,
            "abstract_en": paper.abstract_en, "keywords_pt": paper.keywords_pt, "keywords_en": paper.keywords_en,
            "access": paper.access_rights, "source_url": paper.source_url,
            "ai": {key: value == "ia" for key, value in paper.provenance.items() if key in ("title_en", "keywords_en")},
            "authors": names["author"], "advisors": names["advisor"], "co_advisors": names["co_advisor"],
            "committee": paper.committee,
            "topics": [{"code": t["code"], "label": t["label"], "primary": t["is_primary"]} for t in topics],
            "openalex": openalex_paths(live, [paper_id]).get(paper_id, []),
            "similar": [{**similar[row["related_paper_id"]], "similarity": round(row["similarity"], 2)}
                        for row in related if row["related_paper_id"] in similar],
        }

    return respond(live, request, response, "work", build)


@routes.get("/world", response_model=None)
def world(slug: str, db: Db, request: Request, response: Response) -> Any:
    live = Live(db, slug)

    def build() -> dict[str, Any]:
        paths = openalex_paths(live)
        topic_of = {row["paper_id"]: row["code"] for row in live.all(
            select(PubPaperTopic.paper_id, PubTopic.code)
            .join(PubTopic, and_(PubTopic.id == PubPaperTopic.topic_id, PubTopic.snapshot_id == live.snapshot))
            .where(PubPaperTopic.snapshot_id == live.snapshot, PubPaperTopic.is_primary))}
        domains = Counter(path[0] for path in paths.values())
        fields = Counter((path[0], path[1]) for path in paths.values())
        subfields = Counter(path[2] for path in paths.values())
        by_topic: dict[str, Counter] = defaultdict(Counter)
        for paper_id, path in paths.items():
            if paper_id in topic_of:
                by_topic[topic_of[paper_id]][path[2]] += 1
        return {
            "classified": len(paths),
            "domains": [{"name": name, "area": AREAS.get(name), "works": count}
                        for name, count in domains.most_common()],
            "fields": [{"name": field, "area": AREAS.get(domain), "works": count}
                       for (domain, field), count in fields.most_common()],
            "subfields": [{"name": name, "works": count} for name, count in subfields.most_common(10)],
            "topics": [{"code": code, "subfields": [{"name": name, "works": count} for name, count in
                                                    counter.most_common(3)], "works": sum(counter.values())}
                       for code, counter in sorted(by_topic.items())],
        }

    return respond(live, request, response, "world", build)
