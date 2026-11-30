"""The Eyes control page: work Eyes from a browser instead of a terminal.

    uv run python -m clipper.app          # then open http://localhost:8765

Paste a link, pick a niche (or describe a new one), optionally paste a
campaign brief, and start. Pasting a link is the owner's confirmation that the
video may be clipped (DECISIONS.md): the run records it as the rights proof.
Runs go one at a time (Ollama and ffmpeg share the Mac); each is
`python -m clipper.clip` in the background, logged to
data/logs/. The page shows each run's progress and, when it ends, every clip
with its scores, the judge's reasons, hook card, title, caption and the
alternates, ready to approve or reject. Approvals are written into the clip's
folder (review.json) until the database is back. Nothing is posted.

It listens on this Mac only (127.0.0.1) and refuses requests from other
sites: actions need a header no other web page can send.
"""

from __future__ import annotations

import argparse
import errno
import json
import mimetypes
import queue
import re
import shutil
import subprocess
import sys
import threading
import time
import uuid
from datetime import UTC, datetime
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, ClassVar
from urllib.parse import unquote, urlparse

from agents.env import REPO
from clipper import prompt_library as pl
from clipper import render
from clipper.clip import owner_confirmation

PORT = 8765
STATE = REPO / "data" / "app"
JOBS_FILE = STATE / "jobs.json"
KEPT_FILE = STATE / "kept.json"  # the run folders the owner chose to keep
TRASH = Path.home() / ".Trash"  # deleted runs go to the macOS Trash, so they can be restored
LOGS = REPO / "data" / "logs"
ACTION_HEADER = "X-Eyes"


# ---------------------------------------------------------------------------
# Jobs: one run of Eyes each, kept in data/app/jobs.json
# ---------------------------------------------------------------------------


class Jobs:
    def __init__(self, path: Path = JOBS_FILE) -> None:
        self.path = path
        self.lock = threading.Lock()
        self.queue: queue.Queue[str] = queue.Queue()
        self.running: dict[str, subprocess.Popen] = {}
        self.items: dict[str, dict[str, Any]] = {}
        if path.exists():
            self.items = {j["id"]: j for j in json.loads(path.read_text(encoding="utf-8"))}
        for job in self.items.values():  # runs cut short by a restart of the page
            if job["status"] in ("queued", "running"):
                job["status"] = "stopped"
                job["note"] = "the control page was restarted while this run was waiting or running"
        self.save()

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        items = sorted(self.items.values(), key=lambda j: j["created_at"], reverse=True)
        self.path.write_text(json.dumps(items, indent=1, ensure_ascii=False), encoding="utf-8")

    def add(self, form: dict[str, Any]) -> dict[str, Any]:
        problem = form_problem(form)
        if problem:
            raise ValueError(problem)
        job_id = datetime.now().strftime("%Y%m%d-%H%M%S-") + uuid.uuid4().hex[:4]
        job = {
            "id": job_id,
            "link": form["link"].strip(),
            "niche": form["niche"].strip(),
            "proof": owner_confirmation(),
            "licence": "campaign",
            "mode": form.get("mode") if form.get("mode") in ("auto", "moments", "drops") else "auto",
            "campaign": (form.get("campaign") or "").strip(),
            "campaign_rules": (form.get("campaign_rules") or "").strip(),
            "status": "queued",
            "created_at": datetime.now(UTC).isoformat(timespec="seconds"),
            "log": str((LOGS / f"eyes-page-{job_id}.log").relative_to(REPO)),
            "out_dir": str((render.OUT_ROOT / f"page-{job_id}").relative_to(REPO)),
        }
        with self.lock:
            self.items[job_id] = job
            self.save()
        self.queue.put(job_id)
        return job

    def command(self, job: dict[str, Any]) -> list[str]:
        cmd = [sys.executable, "-m", "clipper.clip", job["link"], "--niche", job["niche"], "--proof", job["proof"]]
        cmd += ["--licence", job["licence"], "--out", str(REPO / job["out_dir"]), "--mode", job.get("mode", "auto")]
        if job["campaign_rules"]:
            cmd += ["--campaign", job["campaign"] or "campaign", "--campaign-rules", job["campaign_rules"]]
        return cmd

    def work(self) -> None:
        """Run queued jobs one at a time, for as long as the page is up."""
        while True:
            job_id = self.queue.get()
            job = self.items.get(job_id)
            if not job or job["status"] != "queued":
                continue
            log_path = REPO / job["log"]
            log_path.parent.mkdir(parents=True, exist_ok=True)
            with open(log_path, "w", encoding="utf-8") as log:
                process = subprocess.Popen(self.command(job), cwd=REPO, stdout=log, stderr=subprocess.STDOUT)
                with self.lock:
                    job.update(status="running", started_at=datetime.now(UTC).isoformat(timespec="seconds"), pid=process.pid)
                    self.running[job_id] = process
                    self.save()
                code = process.wait()
            with self.lock:
                self.running.pop(job_id, None)
                if job["status"] != "stopped":
                    job["status"] = "done" if code == 0 else "failed"
                job.update(exit_code=code, finished_at=datetime.now(UTC).isoformat(timespec="seconds"))
                self.save()

    def stop(self, job_id: str) -> bool:
        with self.lock:
            job = self.items.get(job_id)
            if not job:
                return False
            if job["status"] == "queued":
                job["status"] = "stopped"
            process = self.running.get(job_id)
            if process:
                job["status"] = "stopped"
                process.terminate()
            self.save()
            return True


def kept_runs(path: Path | None = None) -> set[str]:
    path = path or KEPT_FILE
    try:
        return set(json.loads(path.read_text(encoding="utf-8"))) if path.exists() else set()
    except ValueError:
        return set()


def set_kept(out_dir: str, keep: bool, path: Path | None = None) -> bool:
    path = path or KEPT_FILE
    kept = kept_runs(path)
    (kept.add if keep else kept.discard)(out_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(sorted(kept), indent=1), encoding="utf-8")
    return keep


def move_to_trash(path: Path, trash: Path | None = None) -> Path:
    """Move a file or folder into the Trash under a name that does not clash."""
    trash = trash or TRASH
    trash.mkdir(parents=True, exist_ok=True)
    target = trash / path.name
    if target.exists():
        target = trash / f"{path.name} {datetime.now().strftime('%H.%M.%S')}"
    shutil.move(str(path), str(target))
    return target


def delete_run(job: dict[str, Any], jobs: Jobs, trash: Path | None = None) -> dict[str, Any]:
    """Move a run's clip folder and log to the Trash (the owner's click on the page). Never touches the database."""
    if job.get("status") in ("running", "queued"):
        raise ValueError("stop this run before deleting it")
    if job["out_dir"] in kept_runs():
        raise ValueError("this run is kept: un-keep it first")
    out_dir = (REPO / job["out_dir"]).resolve()
    if out_dir.parent != render.OUT_ROOT.resolve():
        raise ValueError("refused: that folder is not a run folder")
    moved = []
    if out_dir.exists():
        moved.append(move_to_trash(out_dir, trash).name)
    log = (REPO / job["log"]).resolve() if job.get("log") else None
    if log and log.exists() and log.parent == LOGS.resolve():
        moved.append(move_to_trash(log, trash).name)
    with jobs.lock:
        if jobs.items.pop(job["id"], None) is not None:
            jobs.save()
    return {"deleted": job["id"], "moved_to_trash": moved}


def form_problem(form: dict[str, Any]) -> str | None:
    link = str(form.get("link") or "").strip()
    if not link.startswith(("https://", "http://")):
        return "paste a full link that starts with https://"
    if not str(form.get("niche") or "").strip():
        form["niche"] = "auto"  # Eyes picks it
    return None


_CLAUDE: dict[str, Any] = {"checked": 0.0, "connected": None}
NOT_CONNECTED = "Connect your Claude first: in Terminal run `claude auth login` and approve it in the browser with your own account."


def claude_connected(max_age_s: float = 60.0) -> bool:
    """Whether Claude Code is signed in on this Mac. Eyes uses that account (never anyone else's) for every Claude call."""
    if _CLAUDE["connected"] is None or time.time() - _CLAUDE["checked"] > max_age_s:
        try:
            out = subprocess.run(["claude", "auth", "status", "--json"], capture_output=True, text=True, timeout=20, check=False)
            _CLAUDE["connected"] = bool(json.loads(out.stdout or "{}").get("loggedIn"))
        except (OSError, ValueError, subprocess.TimeoutExpired):
            _CLAUDE["connected"] = False
        _CLAUDE["checked"] = time.time()
    return bool(_CLAUDE["connected"])


_PICKED = re.compile(r"\] niche: ([a-z0-9_]+) \(picked by Claude")


def shown_niche(job: dict[str, Any]) -> str:
    """The niche to show for a run: the one Claude picked, once it has, for runs left to Eyes."""
    if job.get("niche") != "auto":
        return job.get("niche") or "-"
    if not job.get("log") or not (REPO / job["log"]).exists():
        return "Eyes is picking the niche"
    match = _PICKED.search((REPO / job["log"]).read_text(encoding="utf-8", errors="replace")[:20000])
    return f"{match.group(1)} (picked by Eyes)" if match else "Eyes is picking the niche"


def tail(path: Path, lines: int = 12) -> list[str]:
    if not path.exists():
        return []
    text = path.read_text(encoding="utf-8", errors="replace").splitlines()
    return [line for line in text if "Unknown codec" not in line][-lines:]


# ---------------------------------------------------------------------------
# Results: the clips of a finished run, read from its folder
# ---------------------------------------------------------------------------


def _read(path: Path) -> dict[str, Any]:
    try:
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    except ValueError:
        return {}


def results(out_dir: Path) -> dict[str, Any]:
    run = _read(out_dir / "run.json")
    if not run:
        return {"ready": False}
    judge = run.get("judge") or {}
    clips = []
    for item in run.get("clips", []):
        folder = out_dir / item["folder"]
        edit, post, card, review = (_read(folder / n) for n in ("edit.json", "post.json", "judge.json", "review.json"))
        clip = edit.get("clip") or {}
        clips.append(
            {
                "folder": item["folder"],
                "rank": item.get("rank"),
                "route": item.get("route") or [],
                "totals": item.get("totals") or {},
                "seconds": (item.get("output") or {}).get("duration_s"),
                "hook_card": clip.get("hook_card"),
                "title": (post.get("youtube") or {}).get("title"),
                "caption": (post.get("instagram") or {}).get("caption"),
                "alternates": post.get("alternates") or {},
                "reason": card.get("reason"),
                "recipient": card.get("recipient"),
                "pain_point": card.get("pain_point"),
                "comment_question": card.get("comment_question"),
                "scores": card.get("scores") or {},
                "excerpt": item.get("excerpt"),
                "notes": item.get("notes") or [],
                "problems": item.get("problems") or [],
                "video": f"{item['folder']}/clip.mp4" if (folder / "clip.mp4").exists() else None,
                "cover": f"{item['folder']}/cover.jpg" if (folder / "cover.jpg").exists() else None,
                "review": review.get("decision") or "pending",
            }
        )
    calls = run.get("model_calls") or []
    return {
        "ready": True,
        "stage": run.get("stage"),
        "title": (run.get("source") or {}).get("title"),
        "classification": run.get("classification"),
        "first_set": len(run.get("first_set") or []),
        "judged": len(judge.get("cards") or {}),
        "kept": judge.get("kept") or [],
        "comparison": judge.get("comparison"),
        "notes": run.get("shortlist_notes") or [],
        "claude_output_tokens": sum(c.get("output_tokens") or 0 for c in calls if c.get("model", "").startswith("claude")),
        "seconds": run.get("seconds"),
        "clips": clips,
    }


def review(out_dir: Path, folder: str, decision: str, note: str = "") -> dict[str, Any]:
    if decision not in ("approved", "rejected", "pending"):
        raise ValueError("decision must be approved, rejected or pending")
    clip_dir = (out_dir / folder).resolve()
    if not clip_dir.is_relative_to(out_dir.resolve()) or not (clip_dir / "edit.json").exists():
        raise ValueError("no such clip")
    record = {"decision": decision, "note": note[:500], "reviewed_at": datetime.now(UTC).isoformat(timespec="seconds"), "by": "owner"}
    (clip_dir / "review.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    return record


def earlier_runs(known: set[str]) -> list[dict[str, Any]]:
    """Runs started outside the page (the terminal, the scheduled agent), so every clip shows in one place."""
    runs = []
    for run_file in sorted(render.OUT_ROOT.glob("*/run.json"), key=lambda p: p.stat().st_mtime, reverse=True)[:30]:
        folder = run_file.parent
        if str(folder.relative_to(REPO)) in known:
            continue
        run = _read(run_file)
        runs.append(
            {
                "id": f"folder:{folder.name}",
                "link": (run.get("source") or {}).get("url") or folder.name,
                "niche": run.get("niche") or "-",
                "status": "done" if run.get("stage", "done") == "done" else run["stage"],  # runs saved before stages existed had finished
                "created_at": datetime.fromtimestamp(run_file.stat().st_mtime, UTC).isoformat(timespec="seconds"),
                "out_dir": str(folder.relative_to(REPO)),
                "log": "",
                "earlier": True,
            }
        )
    return runs


def safe_file(base: Path, relative: str) -> Path | None:
    """A file inside `base`, or None (no escaping the run folder)."""
    path = (base / unquote(relative)).resolve()
    return path if path.is_file() and path.is_relative_to(base.resolve()) else None


# ---------------------------------------------------------------------------
# HTTP
# ---------------------------------------------------------------------------


class Handler(BaseHTTPRequestHandler):
    jobs: Jobs
    niches: ClassVar[list[dict[str, str]]] = []

    def log_message(self, *args: Any) -> None:  # quiet
        return

    def _host_ok(self) -> bool:
        host = (self.headers.get("Host") or "").split(":")[0]
        return host in ("localhost", "127.0.0.1")

    def _send(self, status: int, body: bytes, content_type: str, extra: dict[str, str] | None = None) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for key, value in (extra or {}).items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(body)

    def _json(self, obj: Any, status: int = 200) -> None:
        self._send(status, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def _job(self, job_id: str) -> dict[str, Any] | None:
        if job_id.startswith("folder:"):
            folder = render.OUT_ROOT / job_id.removeprefix("folder:")
            if folder.resolve().parent != render.OUT_ROOT.resolve() or not (folder / "run.json").exists():
                return None
            return next((r for r in earlier_runs(set()) if r["id"] == job_id), None)
        return self.jobs.items.get(job_id)

    def _job_dir(self, job_id: str) -> Path | None:
        job = self._job(job_id)
        return REPO / job["out_dir"] if job else None

    def do_GET(self) -> None:
        if not self._host_ok():
            return self._send(403, b"forbidden", "text/plain")
        path = urlparse(self.path).path
        if path == "/":
            return self._send(200, PAGE.encode("utf-8"), "text/html; charset=utf-8")
        if path == "/api/state":
            jobs = []
            for job in sorted(self.jobs.items.values(), key=lambda j: j["created_at"], reverse=True)[:30]:
                jobs.append(
                    {
                        **job,
                        "niche": shown_niche(job),
                        "progress": tail(REPO / job["log"]) if job["status"] in ("running", "failed", "stopped") else [],
                    }
                )
            jobs += earlier_runs({j["out_dir"] for j in self.jobs.items.values()})
            kept = kept_runs()
            jobs = [{**job, "kept": job["out_dir"] in kept} for job in jobs]
            return self._json({"niches": self.niches, "jobs": jobs, "claude": claude_connected()})
        if path.startswith("/api/jobs/"):
            job_id = unquote(path.removeprefix("/api/jobs/"))
            job = self._job(job_id)
            if job is None:
                return self._json({"error": "no such run"}, 404)
            log = tail(REPO / job["log"], 40) if job.get("log") else []
            job = {**job, "niche": shown_niche(job), "kept": job["out_dir"] in kept_runs()}
            return self._json({"job": job, "results": results(REPO / job["out_dir"]), "progress": log})
        if path.startswith("/media/"):
            job_id, _, rel = unquote(path.removeprefix("/media/")).partition("/")
            out = self._job_dir(job_id)
            file = safe_file(out, rel) if out else None
            if not file:
                return self._send(404, b"not found", "text/plain")
            return self._file(file)
        return self._send(404, b"not found", "text/plain")

    def _file(self, file: Path) -> None:
        size = file.stat().st_size
        ctype = mimetypes.guess_type(file.name)[0] or "application/octet-stream"
        wanted = self.headers.get("Range")
        if wanted and wanted.startswith("bytes="):  # browsers seek videos with byte ranges
            first, _, last = wanted.removeprefix("bytes=").partition("-")
            start = int(first or 0)
            end = min(int(last) if last else size - 1, size - 1)
            with open(file, "rb") as handle:
                handle.seek(start)
                body = handle.read(end - start + 1)
            return self._send(206, body, ctype, {"Accept-Ranges": "bytes", "Content-Range": f"bytes {start}-{end}/{size}"})
        return self._send(200, file.read_bytes(), ctype, {"Accept-Ranges": "bytes"})

    def do_POST(self) -> None:
        if not self._host_ok() or self.headers.get(ACTION_HEADER) != "1":
            return self._json({"error": "refused: actions come only from the Eyes page"}, 403)
        try:
            length = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(min(length, 200_000)) or b"{}")
        except ValueError:
            return self._json({"error": "bad request"}, 400)
        path = urlparse(self.path).path
        try:
            if path == "/api/jobs":
                if not claude_connected(max_age_s=0):
                    return self._json({"error": NOT_CONNECTED}, 400)
                return self._json({"job": self.jobs.add(body)})
            if path == "/api/stop":
                return self._json({"stopped": self.jobs.stop(str(body.get("id")))})
            if path in ("/api/keep", "/api/delete"):
                job = self._job(str(body.get("id")))
                if job is None:
                    return self._json({"error": "no such run"}, 404)
                if path == "/api/keep":
                    return self._json({"kept": set_kept(job["out_dir"], bool(body.get("keep")))})
                return self._json(delete_run(job, self.jobs))
            if path == "/api/review":
                out = self._job_dir(str(body.get("id")))
                if out is None:
                    return self._json({"error": "no such run"}, 404)
                return self._json(review(out, str(body.get("folder")), str(body.get("decision")), str(body.get("note") or "")))
        except ValueError as exc:
            return self._json({"error": str(exc)}, 400)
        return self._json({"error": "not found"}, HTTPStatus.NOT_FOUND)


def serve(port: int = PORT) -> int:
    try:  # claim the port first: a second copy must not touch the first one's runs
        server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    except OSError as exc:
        if exc.errno == errno.EADDRINUSE:
            print(f"The Eyes page is already running: open http://localhost:{port} (or stop the other copy first).", flush=True)
            return 1
        raise
    jobs = Jobs()
    Handler.jobs = jobs
    Handler.niches = sorted(({"id": k, "name": v.get("name", k)} for k, v in pl.load_library().niches.items()), key=lambda n: n["name"])
    threading.Thread(target=jobs.work, daemon=True).start()
    print(f"Eyes control page: http://localhost:{port}  (this Mac only; Ctrl+C stops it, and any run in progress)", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        for process in list(jobs.running.values()):
            process.terminate()
        time.sleep(0.5)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m clipper.app", description=__doc__.split("\n\n")[0])
    parser.add_argument("--port", type=int, default=PORT)
    args = parser.parse_args(argv)
    return serve(args.port)


PAGE = (Path(__file__).parent / "app.html").read_text(encoding="utf-8") if (Path(__file__).parent / "app.html").exists() else ""

if __name__ == "__main__":
    raise SystemExit(main())
