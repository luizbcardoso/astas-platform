import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from api.main import app
from core.db.models import AuditEvent, Job, Paper, PaperFile, PaperSection, Program, ReviewItem

ORIGIN = {"Origin": "http://localhost:8080"}


@pytest.fixture
def admin(db):
    client = TestClient(app, base_url="https://testserver", headers=ORIGIN)
    client.post("/api/admin/setup", json={"code": "test-setup-code", "email": "a@example.org",
                                          "password": "correct horse battery"})
    return client


def test_screens_need_a_session(db):
    anonymous = TestClient(app, base_url="https://testserver", headers=ORIGIN)
    for path in ("/api/admin/programs", "/api/admin/harvest", "/api/admin/cleaning", "/api/admin/review",
                 "/api/admin/texts"):
        assert anonymous.get(path).status_code == 401


def test_programs_listed_from_config_and_changed_with_audit(admin, db):
    programs = admin.get("/api/admin/programs").json()
    assert [p["acronym"] for p in programs] == ["PPGNano", "PPGECIMAT", "PPGCSV", "PPGSMI", "PPGEHL"]
    nano = programs[0]
    assert nano["process_enabled"] is True and nano["papers"] == 0
    answer = admin.patch(f"/api/admin/programs/{nano['id']}",
                         json={"survey_url": "https://forms.example/x", "publish_enabled": True})
    assert answer.status_code == 200
    assert db.get(Program, nano["id"]).survey_url == "https://forms.example/x"
    assert admin.patch(f"/api/admin/programs/{nano['id']}", json={"survey_url": "javascript:x"}).status_code == 422
    assert db.scalars(select(AuditEvent).where(AuditEvent.action == "program_changed")).one()


def test_changes_need_the_origin(admin):
    other = {"Origin": "https://evil.example"}
    assert admin.post("/api/admin/jobs", json={"kind": "harvest"}, headers=other).status_code == 403


def test_jobs_start_once_and_cancel(admin, db):
    created = admin.post("/api/admin/jobs", json={"kind": "harvest", "mode": "full"})
    assert created.status_code == 201
    assert admin.post("/api/admin/jobs", json={"kind": "harvest"}).json()["detail"] == "job_already_queued"
    job_id = created.json()["id"]
    assert db.get(Job, job_id).params == {"mode": "full"}
    assert admin.get(f"/api/admin/jobs/{job_id}").json()["log"] == ""
    assert admin.post(f"/api/admin/jobs/{job_id}/cancel").json()["status"] == "cancelled"
    assert admin.post(f"/api/admin/jobs/{job_id}/cancel").status_code == 409
    assert admin.post("/api/admin/jobs", json={"kind": "rm -rf"}).status_code == 422


def test_harvest_and_cleaning_status_read_the_last_jobs(admin, db):
    db.add(Job(kind="clean", status="done", result={"dedup": {"unique": 1085, "duplicate_pairs": 31},
                                                     "people": {"people": 1915}}))
    db.commit()
    summary = admin.get("/api/admin/cleaning").json()["summary"]
    assert summary["unique"] == 1085 and summary["people"] == 1915
    assert admin.get("/api/admin/harvest").json()["records"] == 0


def test_review_decisions_are_kept_and_audited(admin, db):
    admin.get("/api/admin/programs")
    program = db.scalars(select(Program)).first()
    paper = Paper(program_id=program.id, handle="UFN-BDTD/763", oai_identifier="oai:x:763", degree="master",
                  title="Um trabalho")
    db.add(paper)
    db.flush()
    db.add(ReviewItem(kind="program_mismatch", paper_id=paper.id, detail={"key": "UFN-BDTD/763"}))
    db.commit()
    listed = admin.get("/api/admin/review").json()
    assert listed["kinds"] == {"program_mismatch": 1} and listed["items"][0]["handle"] == "UFN-BDTD/763"
    item_id = listed["items"][0]["id"]
    assert admin.post(f"/api/admin/review/{item_id}", json={"status": "dismissed", "note": "coleção decide"}).is_success
    assert admin.get("/api/admin/review").json()["items"] == []
    assert admin.get("/api/admin/review", params={"status": "dismissed"}).json()["items"][0]["resolution"]["note"]


def test_texts_status_counts_sections_and_lists_works_to_look_at(admin, db):
    admin.get("/api/admin/programs")
    program = db.scalars(select(Program).where(Program.process_enabled)).one()
    for number, status in ((1, "full"), (2, "partial_only")):
        paper = Paper(program_id=program.id, handle=f"UFN-BDTD/{number}", oai_identifier=f"oai:x:{number}",
                      title=f"Trabalho {number}", text_status=status, provenance={"abstract_en": "metadata"})
        db.add(paper)
        db.flush()
        pdf = PaperFile(paper_id=paper.id, original_name=f"{number}.pdf", access_status="on_disk",
                        name_signal="neutral", is_chosen=True)
        db.add(pdf)
        db.flush()
        db.add(PaperSection(paper_id=paper.id, file_id=pdf.id, kind="introduction", status="found", text="x",
                            first_page=10, last_page=20, method="toc", char_count=6000))
        if number == 1:
            db.add(PaperSection(paper_id=paper.id, file_id=pdf.id, kind="conclusion", status="found", text="y"))
    db.add(Job(kind="extract", status="done", result={"papers": 2}))
    db.commit()
    status = admin.get("/api/admin/texts").json()
    assert status["works"] == 2 and status["text_status"] == {"full": 1, "partial_only": 1}
    assert status["sections"]["introduction"]["found"] == 2 and status["sections"]["conclusion"]["missing"] == 1
    assert status["abstract_en"] == {"metadata": 2} and status["last_extract"]["result"] == {"papers": 2}
    assert [(w["handle"], w["issues"]) for w in status["attention"]] == [
        ("UFN-BDTD/2", ["text_partial_only", "conclusion_missing"])]
    assert admin.post("/api/admin/jobs", json={"kind": "extract"}).status_code == 201
