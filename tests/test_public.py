from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import update

from api.main import app
from core.db.models import ActiveSnapshot, PubProgram, PubSnapshot

PUBLISHED = datetime(2026, 12, 1, tzinfo=UTC)
NANO = {"id": 1, "collection": "280", "slug": "ppgnano", "acronym": "PPGNano",
        "name": {"pt": "Programa de Pós-Graduação em Nanociências", "en": "Graduate Program in Nanosciences"},
        "is_validated": True}
EHL = {"id": 5, "collection": "451", "slug": "ppgehl", "acronym": "PPGEHL",
       "name": {"pt": "Mestrado Acadêmico em Ensino de Humanidades e Linguagens"}}


@pytest.fixture
def client(db):
    db.add_all([
        PubSnapshot(id=10, program_id=1, version=1, published_at=PUBLISHED),
        PubSnapshot(id=11, program_id=1, version=2, published_at=PUBLISHED),
        PubSnapshot(id=20, program_id=5, version=1, published_at=PUBLISHED),
    ])
    db.flush()
    db.add_all([
        PubProgram(snapshot_id=10, **NANO),
        PubProgram(snapshot_id=11, **NANO),
        PubProgram(snapshot_id=20, **EHL),
        ActiveSnapshot(program_id=1, snapshot_id=11),
    ])
    db.commit()
    return TestClient(app, base_url="https://testserver")


def test_list_shows_only_live_programs(client):
    response = client.get("/api/public/programs")
    assert response.status_code == 200
    assert response.json() == [{"slug": "ppgnano", "acronym": "PPGNano", "name": NANO["name"],
                                "is_validated": True, "logo": None, "version": 2}]
    assert "set-cookie" not in response.headers
    assert response.headers["cache-control"] == "public, max-age=60"


def test_program_by_slug(client):
    body = client.get("/api/public/programs/ppgnano").json()
    assert body["acronym"] == "PPGNano" and body["version"] == 2
    assert body["name"]["pt"] == "Programa de Pós-Graduação em Nanociências"


def test_unknown_or_unpublished_slug_is_404(client):
    for slug in ("ppgxyz", "ppgehl"):
        response = client.get(f"/api/public/programs/{slug}")
        assert response.status_code == 404
        assert response.json() == {"detail": "program_not_found"}


def test_rollback_only_moves_the_active_snapshot(client, db):
    db.execute(update(ActiveSnapshot).where(ActiveSnapshot.program_id == 1).values(snapshot_id=10))
    db.commit()
    assert client.get("/api/public/programs/ppgnano").json()["version"] == 1


def test_public_routes_ignore_admin_sessions(client):
    client.cookies.set("__Host-astas_session", "anything")
    assert client.get("/api/public/programs").status_code == 200
