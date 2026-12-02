"""Dashboard routes over a small hand-written snapshot (D80): two topics, four works, not real data."""
from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient

from api.main import app
from core.db import models as m

S = 7
NAME = {"pt": "Programa de Pós-Graduação em Nanociências", "en": "Graduate Program in Nanosciences"}


def paper(pid: int, title: str, year: int | None, degree: str = "master", **extra) -> m.PubPaper:
    return m.PubPaper(snapshot_id=S, id=pid, program_id=1, handle=f"h/{pid}", oai_identifier=f"oai:{pid}",
                      degree=degree, year=year, title=title, **extra)


@pytest.fixture
def client(db):
    db.add(m.PubSnapshot(id=S, program_id=1, version=3, published_at=datetime(2026, 12, 1, tzinfo=UTC)))
    db.flush()
    db.add_all([
        m.PubProgram(snapshot_id=S, id=1, collection="280", slug="ppgnano", acronym="PPGNano", name=NAME),
        paper(1, "Nanocápsulas na pele", 2010, abstract_pt="Hidrogel com nanocápsulas.", keywords_pt=["pele"],
              title_en="Nanocapsules on skin", provenance={"title_en": "ia"}, access_rights="open",
              source_url="https://tede.example/1"),
        paper(2, "Grafeno e moléculas", 2016, "doctorate"),
        paper(3, "Grafeno funcionalizado", 2022),
        paper(4, "Trabalho sem ano", None),
        m.PubResearcher(snapshot_id=S, id=1, name="Autora Um"),
        m.PubResearcher(snapshot_id=S, id=2, name="Orientadora A"),
        m.PubAuthorship(snapshot_id=S, id=1, paper_id=1, researcher_id=1, role="author"),
        m.PubAuthorship(snapshot_id=S, id=2, paper_id=1, researcher_id=2, role="advisor"),
        m.PubAuthorship(snapshot_id=S, id=3, paper_id=2, researcher_id=2, role="advisor"),
        m.PubTopic(snapshot_id=S, id=1, run_id=1, code="T01", label={"pt": "Pele", "en": "Skin"}, terms=["skin"]),
        m.PubTopic(snapshot_id=S, id=2, run_id=1, code="T02", label={"pt": "Grafeno", "en": "Graphene"},
                   terms=["graphene"]),
        *(m.PubPaperTopic(snapshot_id=S, paper_id=pid, topic_id=tid, weight=1.0, is_primary=True)
          for pid, tid in ((1, 1), (2, 2), (3, 2), (4, 1))),
        m.PubOpenAlexTopic(snapshot_id=S, id="domain:Physical Sciences", level="domain", name="Physical Sciences"),
        m.PubOpenAlexTopic(snapshot_id=S, id="field:Materials Science", level="field", name="Materials Science",
                           parent_id="domain:Physical Sciences"),
        m.PubOpenAlexTopic(snapshot_id=S, id="subfield:Materials Chemistry", level="subfield",
                           name="Materials Chemistry", parent_id="field:Materials Science"),
        m.PubOpenAlexTopic(snapshot_id=S, id="T10074", level="topic", name="Carbon Nanotubes",
                           parent_id="subfield:Materials Chemistry"),
        *(m.PubPaperOpenAlexTopic(snapshot_id=S, paper_id=pid, rank=1, openalex_topic_id="T10074", score=0.9,
                                  source="api") for pid in (2, 3)),
        m.PubRelatedWork(snapshot_id=S, run_id=1, paper_id=1, rank=1, related_paper_id=2, similarity=0.712),
    ])
    db.flush()
    db.add(m.ActiveSnapshot(program_id=1, snapshot_id=S))
    db.commit()
    return TestClient(app, base_url="https://testserver")


def get(client, path: str):
    response = client.get(f"/api/public/programs/ppgnano/{path}")
    assert response.status_code == 200, response.text
    assert "set-cookie" not in response.headers
    return response.json()


def test_overview_counts_and_shares(client):
    body = get(client, "overview")
    assert body["stats"] == {"works": 4, "master": 3, "doctorate": 1, "first_year": 2010, "last_year": 2022,
                             "advisors": 1, "without_year": 1}
    assert body["per_year"][0] == {"year": 2010, "master": 1, "doctorate": 0}
    assert len(body["per_year"]) == 13
    graphene = next(t for t in body["topics"] if t["code"] == "T02")
    assert graphene["area"] == "physical_sciences"
    assert [p["share"] for p in graphene["periods"]] == [0.0, 1.0, 1.0]
    assert body["grew"][0]["code"] == "T02" and body["shrank"][0]["code"] == "T01"


def test_topic_detail_and_unknown_topic(client):
    body = get(client, "topics/t02")
    assert body["total"] == 2 and [w["id"] for w in body["items"]] == [3, 2]
    assert body["openalex"] == [{"path": ["Physical Sciences", "Materials Science", "Materials Chemistry",
                                          "Carbon Nanotubes"], "works": 2}]
    assert client.get("/api/public/programs/ppgnano/topics/T99").status_code == 404


def test_search_ignores_accents_and_case_and_reports_topics(client):
    body = get(client, "works?q=NANOCAPSULA")
    assert [w["id"] for w in body["items"]] == [1]
    assert body["items"][0]["author"] == "Autora Um"
    assert body["topics"] == [{"code": "T01", "label": {"pt": "Pele", "en": "Skin"}, "works": 1}]
    assert get(client, "works?topic=T02&degree=doctorate")["total"] == 1
    assert get(client, "works?year_from=2015&year_to=2020")["total"] == 1


def test_work_detail_with_people_topics_and_similar(client):
    body = get(client, "works/1")
    assert body["authors"] == ["Autora Um"] and body["advisors"] == ["Orientadora A"]
    assert body["ai"] == {"title_en": True}
    assert body["topics"] == [{"code": "T01", "label": {"pt": "Pele", "en": "Skin"}, "primary": True}]
    assert body["similar"][0]["id"] == 2 and body["similar"][0]["similarity"] == 0.71
    assert client.get("/api/public/programs/ppgnano/works/999").status_code == 404


def test_world_and_etag(client):
    body = get(client, "world")
    assert body["classified"] == 2
    assert body["domains"] == [{"name": "Physical Sciences", "area": "physical_sciences", "works": 2}]
    assert body["topics"] == [{"code": "T02", "works": 2, "subfields": [{"name": "Materials Chemistry", "works": 2}]}]
    first = client.get("/api/public/programs/ppgnano/world")
    again = client.get("/api/public/programs/ppgnano/world", headers={"If-None-Match": first.headers["etag"]})
    assert again.status_code == 304


def test_unpublished_program_is_404(client):
    assert client.get("/api/public/programs/ppgxyz/overview").status_code == 404
