import time

import httpx
from sqlalchemy.orm import Session

from core.config import get_settings
from core.corpus import abstracts, dspace, embeddings, tokens
from core.corpus import run as corpus
from core.data import clean, files, load, oai, pipeline, webcheck
from core.data.programs import by_collection, load_config, sync_programs
from core.data.tede import Tede
from core.jobs import Handler, JobContext

USER_AGENT = "ASTAS research harvester (UFN)"


def sample(context: JobContext) -> None:
    """Demonstration job: `items` steps of `seconds` each, with progress, log and cancellation between items."""
    items = int(context.params.get("items", 5))
    seconds = float(context.params.get("seconds", 0.2))
    for item in range(1, items + 1):
        context.check_cancel()
        time.sleep(seconds)
        context.progress(item / items)
        context.log("sample.item", item=item, of=items)
    context.metric["items"] = items


def http_client() -> httpx.Client:
    return httpx.Client(timeout=90, headers={"User-Agent": USER_AGENT}, follow_redirects=True)


def harvest(context: JobContext) -> None:
    """FR-A03: `mode` is `incremental` (default, `from=` the last datestamp) or `full`."""
    settings = get_settings()
    mode = context.params.get("mode", "incremental")

    def on_page(result: oai.HarvestResult) -> None:
        context.check_cancel()
        if result.complete_list_size:
            context.progress(result.received / result.complete_list_size)
        context.log("harvest.page", page=result.pages, received=result.received)

    with Session(context.engine) as session, http_client() as client:
        sync_programs(session)
        context.metric["identify"] = oai.identify(client, settings.tede_oai_url)
        result = oai.harvest(session, client, settings.tede_oai_url, settings.tede_metadata_prefix, mode, on_page)
        session.commit()
    context.metric.update(result.as_dict())
    if result.mode == "full" and result.received != result.complete_list_size:
        raise RuntimeError(f"incomplete harvest: {result.received} of {result.complete_list_size}")


def web_check(context: JobContext) -> None:
    """E3-04: each collection's OAI-PMH count against the TEDE web listing."""
    collections = [entry["collection"] for entry in load_config()]
    with Session(context.engine) as session, http_client() as client:
        report = webcheck.compare(session, client, get_settings().tede_oai_url, collections)
    context.metric["collections"] = report
    context.metric["mismatches"] = sum(entry["oai"] != entry["web"] for entry in report.values())
    context.log("web_check.done", mismatches=context.metric["mismatches"])


def clean_records(context: JobContext) -> None:
    """FR-A04, "Limpar de novo": rebuilds the clean data from the harvested records."""
    audit = clean.Audit()
    settings = get_settings()
    with Session(context.engine) as session, http_client() as client:
        records = pipeline.build_records(session, audit)
        context.metric["cleaning"] = pipeline.cleaning_report(records, audit)
        context.progress(0.1)
        tede = Tede(session, client, webcheck.web_base(settings.tede_oai_url).removesuffix("/handle/UFN-BDTD"))
        found = pipeline.unify_people(records, tede, audit)
        session.commit()
        context.metric["people"] = pipeline.people_report(found)
        context.metric["typo_merges"] = [(r["given"], r["other"]) for r in found.typo_review
                                         if r["decision"] == "merge"]
        context.progress(0.5)
        unique, duplicates = pipeline.deduplicate(records, found, tede, audit)
        session.commit()
        context.metric["dedup"] = pipeline.dedup_report(records, unique, duplicates)
        context.metric["merge"] = {rule: audit.counts[rule] for rule in (
            "merge_backfill", "merge_conflict", "merge_author_from_twin", "merge_author_from_pdf")}
        context.progress(0.7)
        names = {entry["collection"]: entry.get("former_names", []) + [entry["name_pt"]] for entry in load_config()}
        dates = pipeline.dates_and_programs(records, unique, tede, names, audit)
        context.metric["dates"] = dates
        context.metric["tede_fetched"] = tede.fetched
        context.progress(0.8)
        sync_programs(session)
        papers, ids = load.load_papers(session, unique, by_collection(session))
        context.metric["load"] = {
            **papers, **load.load_people(session, unique, found, ids),
            "files": load.load_files(session, unique, ids),
            "review": load.load_review(session, load.review_items(found, duplicates, dates, audit), ids),
            "audit_events": load.load_audit(session, audit, context.id),
        }
        session.commit()
        context.log("clean.loaded", papers=papers["loaded"])
        context.metric["files"] = sync_media(context, session, client)
    context.metric["abstract_language_handles"] = [
        (event["handle"], event["field"], event["detected"]) for event in audit.events
        if event["rule"] == "abstract_language"]
    context.metric["funding_dropped_values"] = [event["value"] for event in audit.events
                                                if event["rule"] == "funding_dropped"]
    context.log("clean.done", records=len(records))


def sync_media(context: JobContext, session: Session, client: httpx.Client, start: float = 0.9) -> dict[str, int]:
    """FR-A05: runs after every cleaning and on its own (`sync_files`)."""

    def on_file(done: int, total: int) -> None:
        context.progress(start + (1 - start) * done / total)
        if done % 25 == 0:
            session.commit()
            context.log("files.progress", done=done, of=total)

    counts = files.sync(session, client, context.check_cancel, on_file)
    session.commit()
    return counts


def sync_files(context: JobContext) -> None:
    with Session(context.engine) as session, http_client() as client:
        context.metric["files"] = sync_media(context, session, client, start=0.0)


def extract_texts(context: JobContext) -> None:
    """E4-01, E4-02, E4-06: version choice, sections and English abstract source of the works to process."""

    with Session(context.engine) as session, http_client() as client:
        def on_paper(done: int, total: int) -> None:
            context.progress(done / total)
            if done % 25 == 0:
                session.commit()
                context.log("extract.progress", done=done, of=total)

        tede = Tede(session, client, webcheck.web_base(get_settings().tede_oai_url).removesuffix("/handle/UFN-BDTD"))
        context.metric.update(corpus.run(session, context.check_cancel, on_paper, dspace.from_tede(session, tede)))
        context.metric["abstract_en"] = abstracts.run(session)
        session.commit()
    context.log("extract.done", papers=context.metric["papers"])


def count_tokens(context: JobContext) -> None:
    """E4-04: Qwen3 tokens of every section and the S1 fit."""
    with Session(context.engine) as session, http_client() as client:
        context.metric.update(tokens.run(session, tokens.tokenizer(client)))
        session.commit()
    context.log("tokens.done", works=context.metric["context"]["n"] if context.metric["context"] else 0)


# PPGNano 919 (dissertation) and 1319 (thesis) are by the same author on the same subject: they should be neighbours.
PROBE = "UFN-BDTD/919"


def embed(context: JobContext) -> None:
    """E4-07: BGE-M3 vectors for inputs A and B, then the nearest-neighbour check on a known pair (GPU worker)."""
    encoder = embeddings.BgeM3()

    def on_paper(done: int, total: int) -> None:
        context.check_cancel()
        context.progress(done / total)

    with Session(context.engine) as session:
        context.metric.update(embeddings.run(session, encoder, on_paper))
        session.commit()
        probe = context.params.get("probe", PROBE)
        context.metric["neighbours"] = {"probe": probe, **{name: embeddings.neighbours(session, probe, name)
                                                           for name in ("A", "B")}}
    context.log("embed.done", **context.metric["embedded"])


HANDLERS: dict[str, Handler] = {"sync_files": sync_files, "sample": sample, "harvest": harvest, "web_check": web_check,
                                "clean": clean_records, "extract": extract_texts, "tokens": count_tokens,
                                "embed": embed}
