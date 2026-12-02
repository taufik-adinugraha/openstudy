"""Three CAMS requests wait at the Atmosphere Data Store at once and are collected in plan order (made-up responses,
no network).

On 1 December 2026 one month took 3 minutes at night and 4.6 hours in the afternoon, waiting in the ADS queue one
request at a time. The owner chose on 2 December to keep the next two requests in the queue meanwhile. The data are
the same: each request is sent once, each file is downloaded as soon as it is ready and reduced in its turn.
"""
from datetime import date

import pytest
import requests

import hh_common as c
import hh_vm_sources as src


class _Resp:
    def __init__(self, code=200, payload=None, text=""):
        self.status_code, self._p, self.text = code, payload or {}, text

    def json(self):
        return self._p


class FakeAds:
    """The ADS as the client sees it. A request is named by its 'date' field; each name has a list of statuses
    returned in turn (the last one repeats); names in `refuse_once` are refused at their first submission."""

    def __init__(self, scripts=None, refuse_once=()):
        self.scripts = {k: list(v) for k, v in (scripts or {}).items()}
        self.refuse_once = set(refuse_once)
        self.posts, self.polls, self.deleted, self.jobs = [], [], [], {}

    def __call__(self, method, url, timeout=None, json=None, headers=None):
        path = url.split("/api", 1)[1]
        if method == "POST":
            name = json["inputs"]["date"]
            self.posts.append(name)
            if name in self.refuse_once:
                self.refuse_once.discard(name)
                return _Resp(429, text="too many requests")
            jid = f"job-{name}-{len(self.posts)}"
            self.jobs[jid] = name
            return _Resp(200, {"jobID": jid})
        jid = path.split("/jobs/")[1].split("/")[0]
        name = self.jobs.get(jid)
        if method == "DELETE":
            self.deleted.append(name)
            return _Resp(200)
        if path.endswith("/results"):
            return _Resp(200, {"asset": {"value": {"href": f"https://example.invalid/{name}.nc"}}})
        if name is None:
            return _Resp(404)
        self.polls.append(name)
        seq = self.scripts.setdefault(name, ["successful"])
        return _Resp(200, {"status": seq.pop(0) if len(seq) > 1 else seq[0]})


@pytest.fixture
def ads(tmp_path, monkeypatch):
    """A client on a made-up key and ledger; downloads write a small file; waits take no time."""
    a = object.__new__(src.Ads)
    a.key, a.ledger = "made-up", tmp_path / "jobs.json"
    got = []
    monkeypatch.setattr(src.time, "sleep", lambda s: None)
    monkeypatch.setattr(c, "download", lambda href, dest, **kw: (got.append(href), dest.write_bytes(b"nc"))[1])
    a.downloads = got
    return a


def _job(tmp_path, name):
    return f"camsf:{name}", "cams-made-up", {"date": name}, tmp_path / f"{name}.nc"


def _fake(monkeypatch, **kw):
    f = FakeAds(**kw)
    monkeypatch.setattr(requests, "request", f)
    return f


def test_three_wait_at_once_each_is_sent_once_and_an_early_one_is_kept_for_its_turn(tmp_path, monkeypatch, ads):
    f = _fake(monkeypatch, scripts={"m1": ["accepted", "running", "successful"], "m2": ["successful"],
                                    "m3": ["accepted"]})
    m1, m2, m3, m4 = (_job(tmp_path, n) for n in ("m1", "m2", "m3", "m4"))
    assert ads.get(*m1, ahead=[m2, m3]) == m1[3]
    assert f.posts == ["m1", "m2", "m3"]                  # the next two wait at the ADS while m1 is collected
    assert m2[3].exists() and "m2" in f.deleted           # m2 was ready first: downloaded at once, its slot freed
    assert not m3[3].exists()
    calls = len(f.polls)
    assert ads.get(*m2, ahead=[m3, m4]) == m2[3]          # its turn: the file is there, nothing asked for it again
    assert f.posts == ["m1", "m2", "m3", "m4"] and len(f.polls) == calls
    f.scripts["m3"] = ["successful"]
    assert ads.get(*m3, ahead=[m4]) == m3[3]
    assert f.posts.count("m3") == 1 and f.posts.count("m4") == 1
    assert ads.jobs()["camsf:m3"]["status"] == "downloaded"


def test_a_job_recorded_by_an_earlier_run_is_collected_not_sent_again(tmp_path, monkeypatch, ads):
    f = _fake(monkeypatch)
    f.jobs["job-old"] = "m1"                              # the run before the restart submitted m1
    m1, m2 = _job(tmp_path, "m1"), _job(tmp_path, "m2")
    ads.put(m1[0], job_id="job-old", dataset=m1[1], request=m1[2])
    f.scripts["m2"] = ["accepted"]
    assert ads.get(*m1, ahead=[m2]) == m1[3]
    assert f.posts == ["m2"] and "m1" in f.polls


def test_a_refusal_of_a_request_asked_ahead_leaves_it_for_its_turn(tmp_path, monkeypatch, ads):
    f = _fake(monkeypatch, scripts={"m1": ["accepted", "successful"]}, refuse_once=["m2"])
    m1, m2 = _job(tmp_path, "m1"), _job(tmp_path, "m2")
    assert ads.get(*m1, ahead=[m2]) == m1[3]              # no error while m1 is collected
    assert not ads.jobs().get(m2[0], {}).get("job_id")
    assert ads.get(*m2) == m2[3]                          # on its turn it is asked for as before
    assert f.posts == ["m1", "m2", "m2"]


def test_a_failed_request_asked_ahead_is_recorded_and_asked_for_on_its_turn(tmp_path, monkeypatch, ads):
    f = _fake(monkeypatch, scripts={"m1": ["accepted", "accepted", "successful"], "m2": ["failed", "successful"]})
    m1, m2 = _job(tmp_path, "m1"), _job(tmp_path, "m2")
    assert ads.get(*m1, ahead=[m2]) == m1[3]
    rec = ads.jobs()[m2[0]]
    assert rec["job_id"] is None and rec["status"] == "failed"
    assert ads.get(*m2) == m2[3]
    assert f.posts == ["m1", "m2", "m2"]


def test_the_request_waited_for_still_stops_the_run_when_it_fails(tmp_path, monkeypatch, ads):
    _fake(monkeypatch, scripts={"m1": ["failed"]})
    with pytest.raises(RuntimeError, match="ended failed"):
        ads.get(*_job(tmp_path, "m1"))


def test_a_lost_file_is_asked_for_again_once(tmp_path, monkeypatch, ads):
    f = _fake(monkeypatch, scripts={"m1": ["successful"], "m2": ["accepted"], "m3": ["successful"]})
    m1, m2, m3 = (_job(tmp_path, n) for n in ("m1", "m2", "m3"))
    ads.put(m2[0], job_id="job-deleted", status="downloaded")   # downloaded, then its file was lost
    ads.get(*m1, ahead=[m2])
    ads.get(*m3, ahead=[m2])
    assert f.posts.count("m2") == 1                        # asked for again once, then its new job is reused


def test_a_problem_polling_a_request_asked_ahead_never_stops_the_wait(tmp_path, monkeypatch, ads):
    f = _fake(monkeypatch, scripts={"m1": ["accepted", "successful"], "m2": ["accepted"]})
    m1, m2 = _job(tmp_path, "m1"), _job(tmp_path, "m2")
    real = ads.status

    def flaky(jid):
        if f.jobs.get(jid) == "m2":
            raise requests.ConnectionError("Connection aborted.")
        return real(jid)
    monkeypatch.setattr(ads, "status", flaky)
    assert ads.get(*m1, ahead=[m2]) == m1[3]


def test_the_queue_follows_the_plan_and_skips_kept_months(tmp_path, monkeypatch):
    import hh_vm as vm
    monkeypatch.setattr(vm, "DER", tmp_path)
    (tmp_path / "CAMS-F").mkdir()
    for m in ("06", "07", "08", "09"):
        (tmp_path / "CAMS-F" / f"manifest_2015-{m}.json").write_text("{}")
    jobs = vm.ads_jobs(src, "CAMS-F", {"CAMS-F": [2015, 2016]}, {})
    keys = [j[0] for j in jobs]
    assert keys == ["camsf:2015-10"] + [f"camsf:2016-{m:02d}" for m in range(6, 11)]
    assert [j[0] for j in vm.ahead_of(jobs, "camsf:2015-10")] == ["camsf:2016-06", "camsf:2016-07"]
    assert vm.ahead_of(jobs, "camsf:2016-10") == []
    # the same request as before the change: from the UTC day before the month's first local day
    assert jobs[0][2]["date"] == "2015-09-30/2015-10-31"
    oct15 = [date(2015, 10, d) for d in range(1, 32)]
    a, _ = vm.utc_span(oct15)
    assert jobs[0][2] == src.camsf_request([a.date()] + oct15)
    r = vm.ads_jobs(src, "CAMS-R", {"CAMS-R": [2010, 2015]}, {})
    assert [j[0] for j in r] == ["camsr:2010", "camsr:2015"]
    assert [j[0] for j in vm.ahead_of(r, "camsr:2010")] == ["camsr:2015"]
