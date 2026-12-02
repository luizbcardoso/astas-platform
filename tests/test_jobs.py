import threading
from collections import Counter

from sqlalchemy import text

from core.jobs import claim, enqueue, execute, request_cancel, requeue_stalled, run_once
from worker.__main__ import main as cli
from worker.handlers import HANDLERS

FAST = {"items": 3, "seconds": 0}


def job(engine, job_id):
    with engine.connect() as connection:
        return connection.execute(text("SELECT * FROM work.job WHERE id = :id"), {"id": job_id}).mappings().one()


def test_sample_job_goes_from_queued_to_done(db):
    engine = db.get_bind()
    job_id = enqueue(engine, "sample", FAST)
    assert job(engine, job_id)["status"] == "queued"
    assert run_once(engine, "w1", HANDLERS) == "done"
    row = job(engine, job_id)
    assert row["status"] == "done" and row["progress"] == 1 and row["attempts"] == 1
    assert row["log"].count('"action": "sample.item"') == 3
    assert '"action": "job.finished"' in row["log"]
    assert row["started_at"] <= row["finished_at"]


def test_a_locked_job_is_skipped_not_shared(db):
    engine = db.get_bind()
    first, second = enqueue(engine, "sample", FAST), enqueue(engine, "sample", FAST)
    with engine.connect() as holder, holder.begin():
        holder.execute(text("SELECT id FROM work.job WHERE id = :id FOR UPDATE"), {"id": first})
        assert claim(engine, "w2") == second


def test_two_workers_never_take_the_same_job(db):
    engine = db.get_bind()
    jobs = [enqueue(engine, "sample", {"items": 1, "seconds": 0.01}) for _ in range(12)]
    executed: Counter = Counter()
    lock = threading.Lock()

    def counting(context):
        with lock:
            executed[context.id] += 1
        HANDLERS["sample"](context)

    def work(name):
        idle = 0
        while idle < 20:
            if run_once(engine, name, {"sample": counting}) is None:
                idle += 1
                threading.Event().wait(0.02)

    workers = [threading.Thread(target=work, args=(f"w{n}",)) for n in range(4)]
    for thread in workers:
        thread.start()
    for thread in workers:
        thread.join()
    assert set(executed) == set(jobs)
    assert all(count == 1 for count in executed.values())
    with engine.connect() as connection:
        assert connection.execute(text("SELECT count(*) FROM work.job WHERE status = 'done'")).scalar_one() == 12


def test_only_one_job_runs_at_a_time(db):
    engine = db.get_bind()
    enqueue(engine, "sample", FAST)
    enqueue(engine, "sample", FAST)
    assert claim(engine, "w1") is not None
    assert claim(engine, "w2") is None


def test_stalled_job_returns_to_the_queue_then_fails(db):
    engine = db.get_bind()
    job_id = enqueue(engine, "sample", FAST)
    for attempt in range(1, 4):
        assert claim(engine, "w1") == job_id
        with engine.begin() as connection:
            connection.execute(text("UPDATE work.job SET heartbeat_at = now() - interval '10 minutes'"))
        assert requeue_stalled(engine, stall_seconds=60) == [job_id]
        expected = "queued" if attempt < 3 else "failed"
        assert job(engine, job_id)["status"] == expected
    assert job(engine, job_id)["error"] == "stalled too many times"


def test_heartbeat_keeps_a_long_job_alive(db):
    engine = db.get_bind()
    job_id = enqueue(engine, "sample", {"items": 1, "seconds": 0.6})
    claim(engine, "w1")
    with engine.begin() as connection:
        connection.execute(text("UPDATE work.job SET heartbeat_at = now() - interval '1 hour'"))
    execute(engine, job_id, HANDLERS, heartbeat_seconds=0.1)
    row = job(engine, job_id)
    assert row["status"] == "done" and row["heartbeat_at"] > row["started_at"]


def test_cancellation_is_checked_between_items(db):
    engine = db.get_bind()
    job_id = enqueue(engine, "sample", {"items": 50, "seconds": 0.02})
    claim(engine, "w1")
    runner = threading.Thread(target=execute, args=(engine, job_id, HANDLERS))
    runner.start()
    threading.Event().wait(0.2)
    assert request_cancel(engine, job_id) == "running"
    runner.join()
    row = job(engine, job_id)
    assert row["status"] == "cancelled" and 0 < row["progress"] < 1


def test_a_queued_job_is_cancelled_at_once(db):
    engine = db.get_bind()
    job_id = enqueue(engine, "sample", FAST)
    assert request_cancel(engine, job_id) == "cancelled"
    assert claim(engine, "w1") is None


def test_failure_and_unknown_kind_are_recorded(db):
    engine = db.get_bind()

    def broken(context):
        raise RuntimeError("disk full")

    failing = enqueue(engine, "broken")
    assert run_once(engine, "w1", {"broken": broken}) == "failed"
    assert job(engine, failing)["error"] == "RuntimeError: disk full"
    unknown = enqueue(engine, "mystery")
    assert run_once(engine, "w1", HANDLERS) == "failed"
    assert "unknown job kind 'mystery'" in job(engine, unknown)["error"]


def test_cli_enqueues_into_the_same_queue(db, capsys):
    assert cli(["enqueue", "sample", "--params", '{"items": 2, "seconds": 0}']) == 0
    job_id = int(capsys.readouterr().out.strip().splitlines()[-1])
    assert job(db.get_bind(), job_id)["params"] == {"items": 2, "seconds": 0}
