"""The agents' database layer: guardrails, the job queue and the REST client."""

from __future__ import annotations

import json
import urllib.error

import pytest

from agents import db


@pytest.fixture()
def local():
    return db.LocalDB()


def approved_source(database, **extra):
    row = {
        "url": "https://example.org/v/1",
        "platform": "other",
        "platform_video_id": "v1",
        "title": "A talk",
        "license_type": "cc-by",
        "rights_status": "approved",
        "rights_proof": "CC BY 4.0 on the page",
        "media_url": "https://example.org/v1.mp4",
        "captions_url": "https://example.org/v1.srt",
        **extra,
    }
    return database.insert("sources", [row])[0]


def test_neither_back_end_can_delete():
    for cls in (db.LocalDB, db.SupabaseRest):
        assert not any(name.startswith("delete") for name in dir(cls))


def test_rights_and_pending_rules(local):
    pending = local.insert("sources", [{"url": "u", "platform": "other", "platform_video_id": "p"}])[0]
    with pytest.raises(db.DatabaseError, match="Rights rule"):
        local.insert("clips", [{"source_id": pending["id"], "start_seconds": 1, "end_seconds": 9}])
    with pytest.raises(db.DatabaseError, match="needs rights_proof"):
        local.update("sources", {"id": pending["id"]}, {"rights_status": "approved", "license_type": "cc-by"})
    source = approved_source(local)
    with pytest.raises(db.DatabaseError, match="Approval rule"):
        local.insert("clips", [{"source_id": source["id"], "start_seconds": 1, "end_seconds": 9, "approval_status": "approved"}])
    clip = local.insert("clips", [{"source_id": source["id"], "start_seconds": 1, "end_seconds": 9}])[0]
    assert clip["approval_status"] == "pending"
    again = local.insert(
        "clips", [{"source_id": source["id"], "start_seconds": 1, "end_seconds": 9}], on_conflict="source_id,start_seconds,end_seconds"
    )
    assert again == []


def test_queue_claims_oldest_first_and_never_twice(local):
    a, b = approved_source(local), approved_source(local, url="https://example.org/v/2", platform_video_id="v2")
    first = db.queue_job(local, "clip", a["id"])
    assert db.queue_job(local, "clip", a["id"]) is None  # already open
    db.queue_job(local, "clip", b["id"])
    claimed = db.claim_job(local, "clip")
    assert claimed["id"] == first["id"] and claimed["status"] == "running" and claimed["attempts"] == 1
    assert db.claim_job(local, "clip")["ref_id"] == b["id"]
    assert db.claim_job(local, "clip") is None
    with pytest.raises(db.DatabaseError):
        db.claim_job(local, "nonsense")


def test_failed_jobs_requeue_until_attempts_run_out(local):
    source = approved_source(local)
    db.queue_job(local, "clip", source["id"])
    for attempt in (1, 2, 3):
        job = db.claim_job(local, "clip")
        assert job["attempts"] == attempt
        db.finish_job(local, job["id"], "failed", error="network: timeout")
        job = db.get_row(local, "jobs", job["id"])
        assert db.requeue_job(local, job, max_attempts=3) is (attempt < 3)
    assert db.get_row(local, "jobs", job["id"])["status"] == "failed"
    with pytest.raises(ValueError):
        db.finish_job(local, job["id"], "deleted")


def test_stale_running_jobs_go_back_in_the_queue(local):
    source = approved_source(local)
    db.queue_job(local, "clip", source["id"])
    job = db.claim_job(local, "clip")
    assert db.requeue_stale(local, "clip", 60) == []
    local.update("jobs", {"id": job["id"]}, {"locked_at": "2020-01-01T00:00:00+00:00"})
    assert db.requeue_stale(local, "clip", 60) == [job["id"]]
    assert db.get_row(local, "jobs", job["id"])["status"] == "queued"


def test_runs_are_logged(local):
    run = db.start_run(local, "clipper")
    db.finish_run(local, run, "done", "Clipped 1 source.", {"clips": 5})
    row = db.get_row(local, "agent_runs", run)
    assert row["status"] == "done" and row["counts"] == {"clips": 5} and row["finished_at"]


def test_local_db_persists_to_a_file(tmp_path):
    path = tmp_path / "local.json"
    approved_source(db.LocalDB(path))
    assert db.LocalDB(path).select("sources")[0]["title"] == "A talk"


class FakeResponse:
    def __init__(self, body):
        self.body = json.dumps(body).encode()

    def read(self):
        return self.body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def test_rest_requests_are_well_formed(monkeypatch):
    seen = []

    def fake_urlopen(request, timeout):
        seen.append(request)
        return FakeResponse([{"id": "x"}])

    monkeypatch.setattr(db.urllib.request, "urlopen", fake_urlopen)
    rest = db.SupabaseRest("https://ref.supabase.co/", "sb_secret_test")
    rest.select("jobs", {"type": "clip", "status": ("in", ["queued", "running"]), "locked_at": None}, columns="id", limit=1)
    rest.insert("clips", [{"a": 1}], on_conflict="source_id,start_seconds,end_seconds")
    rest.update("jobs", {"id": "j1"}, {"status": "done"})
    rest.rpc("claim_next_job", {"job_type": "clip"})
    get, post, patch, rpc = seen
    assert get.get_method() == "GET" and "status=in.(queued,running)" in get.full_url and "locked_at=is.null" in get.full_url
    assert get.get_header("Apikey") == "sb_secret_test"
    assert "on_conflict=source_id,start_seconds,end_seconds" in post.full_url and "ignore-duplicates" in post.get_header("Prefer")
    assert patch.get_method() == "PATCH" and "id=eq.j1" in patch.full_url
    assert rpc.full_url.endswith("/rest/v1/rpc/claim_next_job") and json.loads(rpc.data) == {"job_type": "clip"}
    with pytest.raises(db.DatabaseError):
        rest.update("jobs", {}, {"status": "done"})


def test_unreachable_project_says_it_may_be_paused(monkeypatch):
    def fail(request, timeout):
        raise urllib.error.URLError("nodename nor servname provided")

    monkeypatch.setattr(db.urllib.request, "urlopen", fail)
    with pytest.raises(db.DatabaseError, match="paused"):
        db.SupabaseRest("https://ref.supabase.co", "k").select("jobs")
