"""The Eyes control page: forms, results, approvals and its security rules (no model calls)."""

from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

import pytest

from clipper import app
from tests.test_clipper_agent import SRT, make_run


def test_the_form_needs_only_a_link():
    good = {"link": "https://www.youtube.com/watch?v=a", "niche": "comedy_entertainment"}
    assert app.form_problem(good) is None  # no rights question: pasting the link is the owner's confirmation
    assert "full link" in app.form_problem({**good, "link": "javascript:alert(1)"})
    blank = {**good, "niche": " "}
    assert app.form_problem(blank) is None and blank["niche"] == "auto"  # Eyes picks the niche


def test_a_run_left_to_eyes_shows_the_niche_it_picked(tmp_path, monkeypatch):
    monkeypatch.setattr(app, "REPO", tmp_path)
    log = tmp_path / "run.log"
    job = {"niche": "auto", "log": "run.log"}
    assert app.shown_niche(job) == "Eyes is picking the niche"
    log.write_text("[20:01:02] niche: music_live (picked by Claude: a festival DJ set)\n")
    assert app.shown_niche(job) == "music_live (picked by Eyes)"
    assert app.shown_niche({"niche": "us_sports", "log": "run.log"}) == "us_sports"


def test_jobs_are_queued_with_the_clip_command(tmp_path):
    jobs = app.Jobs(tmp_path / "jobs.json")
    job = jobs.add({"link": "https://youtu.be/x", "niche": "music_live", "campaign_rules": "Under 45 s"})
    cmd = jobs.command(job)
    assert job["proof"].startswith("Added by the owner on ") and job["licence"] == "campaign"
    assert cmd[1:4] == ["-m", "clipper.clip", "https://youtu.be/x"] and "--campaign-rules" in cmd and job["status"] == "queued"
    assert app.Jobs(tmp_path / "jobs.json").items[job["id"]]["status"] == "stopped"  # a restart never leaves a ghost run


def test_results_and_reviews_come_from_the_run_folder(tmp_path):
    captions = tmp_path / "talk.srt"
    captions.write_text(SRT)
    run_dir = make_run(tmp_path / "run", captions)
    out = app.results(run_dir)
    assert out["ready"] and out["clips"][0]["title"] == "Why Europa broke the rule" and out["clips"][0]["review"] == "pending"
    app.review(run_dir, "clip_01", "approved", "great hook")
    assert app.results(run_dir)["clips"][0]["review"] == "approved"
    with pytest.raises(ValueError):
        app.review(run_dir, "../../etc", "approved")
    assert app.safe_file(run_dir, "../talk.srt") is None and app.safe_file(run_dir, "clip_01/edit.json")


def test_the_server_refuses_other_sites(tmp_path, monkeypatch):
    monkeypatch.setattr(app, "PAGE", "<title>Eyes</title>")
    app.Handler.jobs = app.Jobs(tmp_path / "jobs.json")
    server = ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    try:
        assert b"Eyes" in urllib.request.urlopen(base + "/").read()
        body = json.dumps({"link": "https://youtu.be/x", "niche": "music_live"}).encode()
        with pytest.raises(urllib.error.HTTPError) as refused:  # no action header: another site cannot start runs
            urllib.request.urlopen(urllib.request.Request(base + "/api/jobs", data=body, headers={"Content-Type": "application/json"}))
        assert refused.value.code == 403
        bad_host = urllib.request.Request(base + "/api/state", headers={"Host": "evil.example"})
        with pytest.raises(urllib.error.HTTPError):
            urllib.request.urlopen(bad_host)
        ok = urllib.request.Request(base + "/api/jobs", data=body, headers={"Content-Type": "application/json", "X-Eyes": "1"})
        assert json.loads(urllib.request.urlopen(ok).read())["job"]["status"] == "queued"
    finally:
        server.shutdown()


def test_a_second_copy_says_the_page_is_running_and_leaves_runs_alone(monkeypatch, capsys):
    import socket

    taken = socket.socket()
    taken.bind(("127.0.0.1", 0))
    taken.listen()
    monkeypatch.setattr(app, "Jobs", lambda *a, **k: pytest.fail("a second copy must not load (and stop) the first copy's runs"))
    try:
        assert app.serve(taken.getsockname()[1]) == 1
    finally:
        taken.close()
    assert "already running" in capsys.readouterr().out


@pytest.fixture()
def sandbox(tmp_path, monkeypatch):
    """Run folders, logs, the kept list and the Trash, all inside a temporary folder."""
    clips, logs, trash = tmp_path / "clips", tmp_path / "logs", tmp_path / "Trash"
    clips.mkdir()
    logs.mkdir()
    monkeypatch.setattr(app.render, "OUT_ROOT", clips)
    monkeypatch.setattr(app, "LOGS", logs)
    monkeypatch.setattr(app, "KEPT_FILE", tmp_path / "kept.json")
    monkeypatch.setattr(app, "TRASH", trash)
    jobs = app.Jobs(tmp_path / "jobs.json")
    run = clips / "page-run-1"
    (run / "clip_01").mkdir(parents=True)
    (run / "clip_01" / "clip.mp4").write_bytes(b"video")
    log = logs / "eyes-page-run-1.log"
    log.write_text("done")
    job = {"id": "run-1", "status": "done", "created_at": "2026-11-25T10:00:00+00:00", "out_dir": str(run), "log": str(log)}
    jobs.items[job["id"]] = job
    jobs.save()
    return jobs, job, run, log, trash


def test_deleting_a_run_moves_it_to_the_trash(sandbox):
    jobs, job, run, log, trash = sandbox
    out = app.delete_run(job, jobs)
    assert out["moved_to_trash"] == ["page-run-1", "eyes-page-run-1.log"]
    assert not run.exists() and not log.exists() and (trash / "page-run-1" / "clip_01" / "clip.mp4").read_bytes() == b"video"
    assert "run-1" not in jobs.items and all(j["id"] != "run-1" for j in json.loads(jobs.path.read_text()))


def test_a_kept_run_and_a_running_run_cannot_be_deleted(sandbox):
    jobs, job, run, _, _ = sandbox
    assert app.set_kept(job["out_dir"], True) and job["out_dir"] in app.kept_runs()
    with pytest.raises(ValueError, match="un-keep it first"):
        app.delete_run(job, jobs)
    app.set_kept(job["out_dir"], False)
    with pytest.raises(ValueError, match="stop this run"):
        app.delete_run({**job, "status": "running"}, jobs)
    assert run.exists()


def test_only_run_folders_can_be_deleted(sandbox, tmp_path):
    jobs, job, _, _, _ = sandbox
    elsewhere = tmp_path / "precious"
    elsewhere.mkdir()
    with pytest.raises(ValueError, match="not a run folder"):
        app.delete_run({**job, "out_dir": str(elsewhere)}, jobs)
    assert elsewhere.exists()


def test_keep_and_delete_need_the_page_header(sandbox, monkeypatch):
    jobs, _job, run, _, trash = sandbox
    monkeypatch.setattr(app, "PAGE", "<title>Eyes</title>")
    app.Handler.jobs = jobs
    server = ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}"

    def call(path, body, header=True):
        headers = {"Content-Type": "application/json", **({"X-Eyes": "1"} if header else {})}
        return json.loads(
            urllib.request.urlopen(urllib.request.Request(base + path, data=json.dumps(body).encode(), headers=headers)).read()
        )

    try:
        with pytest.raises(urllib.error.HTTPError):
            call("/api/delete", {"id": "run-1"}, header=False)
        assert run.exists()
        assert call("/api/keep", {"id": "run-1", "keep": True}) == {"kept": True}
        with pytest.raises(urllib.error.HTTPError):  # kept: refused
            call("/api/delete", {"id": "run-1"})
        call("/api/keep", {"id": "run-1", "keep": False})
        assert call("/api/delete", {"id": "run-1"})["deleted"] == "run-1" and (trash / "page-run-1").exists()
    finally:
        server.shutdown()


def test_the_page_uses_no_browser_pop_ups():
    # The app's built-in browser silently cancels confirm() and alert(), which made Delete do nothing.
    page = (app.Path(app.__file__).parent / "app.html").read_text()
    assert "confirm(" not in page and "alert(" not in page and "Yes, move to Trash" in page


def test_runs_start_only_when_this_macs_claude_is_signed_in(monkeypatch):
    class Out:
        def __init__(self, text):
            self.stdout = text

    monkeypatch.setattr(app.subprocess, "run", lambda *a, **k: Out('{"loggedIn": false}'))
    assert app.claude_connected(max_age_s=0) is False
    monkeypatch.setattr(app.subprocess, "run", lambda *a, **k: Out('{"loggedIn": true, "authMethod": "claude.ai"}'))
    assert app.claude_connected(max_age_s=0) is True
