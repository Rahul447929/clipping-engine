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


def test_the_form_needs_a_link_a_niche_and_rights_proof():
    good = {"link": "https://www.youtube.com/watch?v=a", "niche": "comedy_entertainment"}
    assert app.form_problem(good) is None  # no rights question: pasting the link is the owner's confirmation
    assert "full link" in app.form_problem({**good, "link": "javascript:alert(1)"})
    assert "niche" in app.form_problem({**good, "niche": " "})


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
