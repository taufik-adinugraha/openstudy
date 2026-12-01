"""The Atmosphere Data Store client keeps polling through a dropped connection (made-up responses, no network).

On 1 December 2026 a single status check that lost its connection ended the December run, while the job it was
waiting for was still being made on the server.
"""
import pytest
import requests

import hh_vm_sources as src


class _Resp:
    def __init__(self, payload):
        self.status_code, self._p = 200, payload

    def json(self):
        return self._p


def _ads(tmp_path):
    a = object.__new__(src.Ads)                     # no key is read: the calls below never leave the test
    a.key, a.ledger = "made-up", tmp_path / "jobs.json"
    return a


@pytest.fixture
def calls(monkeypatch):
    seen, waits = [], []
    monkeypatch.setattr(src.time, "sleep", waits.append)
    return seen, waits


def test_a_status_check_that_loses_its_connection_is_tried_again(tmp_path, monkeypatch, calls):
    seen, waits = calls

    def fake(method, url, **kw):
        seen.append(method)
        if len(seen) < 3:
            raise requests.ConnectionError("Connection aborted.")
        return _Resp({"status": "running"})
    monkeypatch.setattr(requests, "request", fake)
    r = _ads(tmp_path)._req("GET", "/retrieve/v1/jobs/abc")
    assert r.json()["status"] == "running"
    assert seen == ["GET"] * 3 and waits == [30, 60]


def test_a_status_check_gives_up_after_four_tries(tmp_path, monkeypatch, calls):
    seen, waits = calls

    def fake(method, url, **kw):
        seen.append(method)
        raise requests.Timeout("read timed out")
    monkeypatch.setattr(requests, "request", fake)
    with pytest.raises(requests.Timeout):
        _ads(tmp_path)._req("GET", "/retrieve/v1/jobs/abc")
    assert seen == ["GET"] * 4 and waits == [30, 60, 90]


def test_a_submission_is_sent_once_even_when_its_connection_drops(tmp_path, monkeypatch, calls):
    seen, waits = calls

    def fake(method, url, **kw):
        seen.append(method)
        raise requests.ConnectionError("Connection aborted.")
    monkeypatch.setattr(requests, "request", fake)
    with pytest.raises(requests.ConnectionError):
        _ads(tmp_path)._req("POST", "/retrieve/v1/processes/x/execution", {"inputs": {}})
    assert seen == ["POST"] and waits == []


def test_an_answer_with_an_error_code_is_returned_not_retried(tmp_path, monkeypatch, calls):
    seen, waits = calls

    class _Gone(_Resp):
        status_code = 404

        def __init__(self):
            self._p = {}

    def fake(method, url, **kw):
        seen.append(method)
        return _Gone()
    monkeypatch.setattr(requests, "request", fake)
    assert _ads(tmp_path)._req("GET", "/retrieve/v1/jobs/abc").status_code == 404
    assert seen == ["GET"] and waits == []


def test_a_rerun_keeps_the_quiet_years_as_first_written(tmp_path, monkeypatch):
    """The run resumes by running every step again; the fire step must not rewrite its record after PM2.5 is read."""
    import hh_common as c
    import hh_vm as vm
    first = {"written_utc": "2026-12-01T05:56:41Z", "products": {"CAMS-F": {"years": [2016]}},
             "note": "written before any product's PM2.5 is read and before the pulls"}
    for name, value in (("QUIET", first), ("PLAN", {"CAMS-F": [2015, 2016]})):
        monkeypatch.setattr(vm, name, tmp_path / f"{name}.json")
        c.write_json(getattr(vm, name), value)
    monkeypatch.setattr(vm, "TIMING", tmp_path / "absent.json")   # were the step to go on, it would stop here
    monkeypatch.setattr(c, "setup_log", lambda *a, **k: None)
    assert vm.fires() == c.OK
    assert c.read_json(vm.QUIET) == first
