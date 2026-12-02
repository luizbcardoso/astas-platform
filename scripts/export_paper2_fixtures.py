"""One-off export of the Paper 2 data for the stage 2 prototype (E2-13).

Reads `astas-interface/data/interface.duckdb` read-only (the only DuckDB use allowed, CLAUDE.md) and writes JSON
shaped like the `pub` tables to `data/fixtures/paper2/` (outside git). Run with `make paper2-export`.
"""
import hashlib
import json
import sys
from pathlib import Path

import duckdb

SOURCE = Path(sys.argv[1] if len(sys.argv) > 1 else "/source/data/interface.duckdb")
TARGET = Path(sys.argv[2] if len(sys.argv) > 2 else "data/fixtures/paper2")
DEGREE = {"dissertacao": "master", "tese": "doctorate"}
ACCESS = {"aberto": "open", "embargado": "embargoed"}
ROLE = {"autor": "author", "orientador": "advisor", "coorientador": "co_advisor"}


def rows(con, query: str) -> list[dict]:
    cursor = con.execute(query)
    names = [column[0] for column in cursor.description]
    return [dict(zip(names, row, strict=True)) for row in cursor.fetchall()]


def main() -> None:
    con = duckdb.connect(str(SOURCE), read_only=True)
    works = rows(con, "select * exclude (search_text) from works order by try_cast(work_id as integer)")
    people = rows(con, "select person_id, name from people order by person_id")
    links = rows(con, "select * from work_people order by work_id, role, position")
    topics = rows(con, "select * from topics order by topic_id")
    openalex = rows(con, "select * from work_openalex order by work_id")
    similar = rows(con, "select * from similar_works order by work_id, rank")

    person_id = {person["person_id"]: index for index, person in enumerate(people, start=1)}
    names = {person["person_id"]: person["name"] for person in people}
    committee: dict[str, list[str]] = {}
    for link in links:
        if link["role"] == "banca":
            committee.setdefault(link["work_id"], []).append(names[link["person_id"]])

    papers = [{
        "id": int(work["work_id"]),
        "program_id": 1,
        "handle": work["url_tede"].split("/handle/")[-1],
        "oai_identifier": work["oai_id"],
        "degree": DEGREE[work["doc_type"]],
        "year": int(work["year"]) if work["year"] is not None else None,
        "year_source": None,
        "title": work["title_pt"],
        "title_en": work["title_en"],
        "abstract_pt": work["abstract_pt"],
        "abstract_en": work["abstract_en"],
        "keywords_pt": list(work["keywords_pt"] or []),
        "keywords_en": list(work["keywords_en"] or []),
        "committee": committee.get(work["work_id"], []),
        "access_rights": ACCESS[work["access"]],
        "source_url": work["url_tede"],
        "provenance": {"title_en": work["title_en_source"], "keywords_en": work["keywords_en_source"],
                       "source": "astas-interface"},
    } for work in works]

    hierarchy: dict[str, dict] = {}
    paper_openalex = []
    for item in openalex:
        parent = None
        for level, name in (("domain", item["domain"]), ("field", item["field"]), ("subfield", item["subfield"])):
            key = f"{level}:{name}"
            hierarchy.setdefault(key, {"id": key, "level": level, "name": name, "parent_id": parent})
            parent = key
        hierarchy.setdefault(item["topic_code"], {"id": item["topic_code"], "level": "topic",
                                                  "name": item["topic_name"], "parent_id": parent})
        paper_openalex.append({"paper_id": int(item["work_id"]), "rank": 1, "openalex_topic_id": item["topic_code"],
                               "score": item["score"], "source": item["source"]})

    data = {
        "program": [{"id": 1, "collection": "280", "slug": "ppgnano", "acronym": "PPGNano",
                     "name": {"pt": "Programa de Pós-Graduação em Nanociências",
                              "en": "Graduate Program in Nanosciences"},
                     "logo": {"on_light": "brand/programs/ppgnano-horizontal-on-light.svg",
                              "on_dark": "brand/programs/ppgnano-horizontal-on-dark.svg",
                              "vertical_on_light": "brand/programs/ppgnano-vertical-on-light.svg",
                              "vertical_on_dark": "brand/programs/ppgnano-vertical-on-dark.svg"},
                     "is_validated": True}],
        "paper": papers,
        "researcher": [{"id": person_id[person["person_id"]], "name": person["name"]} for person in people],
        "authorship": [{"id": index, "paper_id": int(link["work_id"]), "researcher_id": person_id[link["person_id"]],
                        "role": ROLE[link["role"]], "position": link["position"]}
                       for index, link in enumerate((link for link in links if link["role"] in ROLE), start=1)],
        "topic": [{"id": topic["topic_id"], "run_id": 1, "code": f"T{topic['topic_id']:02d}",
                   "label": {"pt": topic["label_pt"], "en": topic["label_en"]}, "terms": list(topic["terms"])}
                  for topic in topics],
        "paper_topic": [{"paper_id": int(work["work_id"]), "topic_id": work["topic_id"], "weight": 1.0,
                         "is_primary": True} for work in works if work["topic_id"] is not None],
        "openalex_topic": sorted(hierarchy.values(), key=lambda row: ("domain", "field", "subfield", "topic")
                                 .index(row["level"])),
        "paper_openalex_topic": paper_openalex,
        "related_work": [{"run_id": 1, "paper_id": int(row["work_id"]), "rank": row["rank"],
                          "related_paper_id": int(row["similar_id"]), "similarity": row["similarity"]}
                         for row in similar],
    }

    TARGET.mkdir(parents=True, exist_ok=True)
    for table, values in data.items():
        (TARGET / f"{table}.json").write_text(json.dumps(values, ensure_ascii=False, indent=1), encoding="utf-8")
    manifest = {
        "source": "astas-interface/data/interface.duckdb",
        "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "duckdb": duckdb.__version__,
        "counts": {table: len(values) for table, values in data.items()},
        "model": "NMF K=10 (Paper 2), primary topic only",
    }
    (TARGET / "manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    print(json.dumps({"action": "paper2.export", "metric": manifest["counts"]}))


if __name__ == "__main__":
    main()
