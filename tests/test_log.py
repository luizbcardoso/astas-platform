import json

import pytest

from core.log import log_event, timed


def lines(capsys):
    return [json.loads(line) for line in capsys.readouterr().out.splitlines()]


def test_one_json_line_with_the_three_fields(capsys):
    log_event("harvest.page", {"records": 100}, 1.23456, program="ppgnano")
    [record] = lines(capsys)
    assert record["action"] == "harvest.page"
    assert record["metric"] == {"records": 100}
    assert record["seconds"] == 1.235
    assert record["program"] == "ppgnano"
    assert record["time"].endswith("+00:00")


def test_timed_measures_and_keeps_metrics(capsys):
    with timed("extract.work", handle="1000") as metric:
        metric["pages"] = 120
    [record] = lines(capsys)
    assert record["status"] == "ok"
    assert record["metric"] == {"pages": 120}
    assert record["seconds"] >= 0


def test_timed_logs_errors_and_reraises(capsys):
    with pytest.raises(ValueError), timed("extract.work"):
        raise ValueError("broken PDF")
    [record] = lines(capsys)
    assert record["status"] == "error"
    assert record["error"] == "ValueError: broken PDF"


def test_secrets_are_redacted(capsys):
    log_event("admin.setup", password="hunter2hunter2", setup_token="abc", email="a@b.c")
    [record] = lines(capsys)
    assert record["password"] == "***" and record["setup_token"] == "***"
    assert record["email"] == "a@b.c"


def test_portuguese_text_stays_readable_and_sink_gets_the_line(capsys):
    received = []
    line = log_event("label.saved", sink=received.append, label="Nanopartículas")
    assert "Nanopartículas" in line
    assert received == [line]
    assert lines(capsys)[0]["label"] == "Nanopartículas"
