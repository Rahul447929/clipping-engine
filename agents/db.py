"""Database access for the agents.

Two back ends with the same small interface:

- ``SupabaseRest``: the project's REST API with the server-side secret key
  (the "Supabase client" of DECISIONS.md, without an extra package). It talks
  HTTPS to the project's API, never to the direct database address.
- ``LocalDB``: a JSON file with the same tables and the same guardrails, for
  tests and for dry runs while Supabase is unreachable (``CLIPPING_DB=local``).

Agents never delete database rows (CLAUDE.md rule 7), so neither back end has
a delete method. The database itself also refuses clips from sources that are
not approved, and new clips that are not pending (migration 0002).

Filters are ``{column: value}`` for equality, ``None`` for IS NULL, or
``{column: (op, value)}`` with op in eq, neq, lt, lte, gt, gte, in.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any, Protocol

from agents import env

JOB_TYPES = ("scrape", "download", "transcribe", "clip", "post", "stats")


class DatabaseError(RuntimeError):
    pass


class Conflict(DatabaseError):
    """A unique rule refused the write (for example, the job is already queued)."""


class Database(Protocol):
    def select(
        self, table: str, filters: dict[str, Any] | None = None, *, columns: str = "*", order: str | None = None, limit: int | None = None
    ) -> list[dict[str, Any]]: ...

    def insert(self, table: str, rows: list[dict[str, Any]], *, on_conflict: str | None = None) -> list[dict[str, Any]]: ...

    def update(self, table: str, filters: dict[str, Any], values: dict[str, Any]) -> list[dict[str, Any]]: ...

    def rpc(self, name: str, args: dict[str, Any]) -> Any: ...


def now() -> str:
    return datetime.now(UTC).isoformat(timespec="microseconds")


# ---------------------------------------------------------------------------
# Supabase REST
# ---------------------------------------------------------------------------


def _quote(value: Any) -> str:
    text = str(value).lower() if isinstance(value, bool) else str(value)
    return f'"{text}"' if any(ch in text for ch in ',()"') else text


def _encode_filter(value: Any) -> str:
    if value is None:
        return "is.null"
    if isinstance(value, tuple):
        op, operand = value
        if op == "in":
            return "in.(" + ",".join(_quote(v) for v in operand) + ")"
        if operand is None:
            return "not.is.null" if op == "neq" else "is.null"
        return f"{op}.{_quote(operand)}"
    return f"eq.{_quote(value)}"


class SupabaseRest:
    def __init__(self, url: str, key: str, timeout: float = 30) -> None:
        self.base = url.rstrip("/") + "/rest/v1"
        self._key = key
        self.timeout = timeout

    @classmethod
    def from_env(cls) -> SupabaseRest:
        return cls(env.need("SUPABASE_URL"), env.need("SUPABASE_SECRET_KEY"))

    def _request(self, method: str, path: str, params: dict[str, str] | None = None, body: Any = None, prefer: str | None = None) -> Any:
        url = f"{self.base}/{path}"
        if params:
            url += "?" + urllib.parse.urlencode(params, safe=',().:*"')
        headers = {"apikey": self._key, "Content-Type": "application/json", "Accept": "application/json"}
        if prefer:
            headers["Prefer"] = prefer
        data = json.dumps(body).encode() if body is not None else None
        request = urllib.request.Request(url, data=data, method=method, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                raw = response.read()
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode(errors="replace")[:500]
            if exc.code == 409:
                raise Conflict(f"{method} {path}: {detail}") from exc
            raise DatabaseError(f"{method} {path} failed ({exc.code}): {detail}") from exc
        except urllib.error.URLError as exc:
            raise DatabaseError(
                f"Supabase is not reachable ({exc.reason}). If the project was paused for inactivity, restore it in the Supabase dashboard."
            ) from exc
        return json.loads(raw) if raw else None

    def select(self, table, filters=None, *, columns="*", order=None, limit=None):
        params = {"select": columns, **{col: _encode_filter(v) for col, v in (filters or {}).items()}}
        if order:
            params["order"] = order
        if limit:
            params["limit"] = str(limit)
        return self._request("GET", table, params) or []

    def insert(self, table, rows, *, on_conflict=None):
        params, prefer = {}, "return=representation"
        if on_conflict:
            params["on_conflict"] = on_conflict
            prefer += ",resolution=ignore-duplicates"
        return self._request("POST", table, params, rows, prefer) or []

    def update(self, table, filters, values):
        if not filters:
            raise DatabaseError("refusing an update with no filter")
        params = {col: _encode_filter(v) for col, v in filters.items()}
        return self._request("PATCH", table, params, values, "return=representation") or []

    def rpc(self, name, args):
        return self._request("POST", f"rpc/{name}", None, args)


# ---------------------------------------------------------------------------
# Local JSON database (tests and dry runs)
# ---------------------------------------------------------------------------

_DEFAULTS: dict[str, dict[str, Any]] = {
    "sources": {"rights_status": "pending", "status": "discovered"},
    "clips": {"approval_status": "pending", "route": [], "totals": {}, "judge": {}, "edit": {}, "post": {}},
    "jobs": {"status": "queued", "attempts": 0, "payload": {}, "error": None, "locked_at": None, "result": None},
    "agent_runs": {"status": "running", "counts": {}, "summary": None, "finished_at": None},
}
_UNIQUE: dict[str, list[tuple[str, ...]]] = {
    "sources": [("url",), ("platform", "platform_video_id")],
    "clips": [("source_id", "start_seconds", "end_seconds")],
    "accounts": [("platform", "handle")],
}


def _matches(row: dict[str, Any], filters: dict[str, Any]) -> bool:
    for col, want in filters.items():
        have = row.get(col)
        op, operand = want if isinstance(want, tuple) else ("eq", want)
        if operand is None:
            ok = (have is None) if op == "eq" else (have is not None)
        elif op == "eq":
            ok = have == operand
        elif op == "neq":
            ok = have != operand
        elif op == "in":
            ok = have in operand
        elif have is None:
            ok = False
        else:
            ok = {"lt": have < operand, "lte": have <= operand, "gt": have > operand, "gte": have >= operand}[op]
        if not ok:
            return False
    return True


class LocalDB:
    """The same tables and guardrails in a JSON file (or in memory when path is None)."""

    def __init__(self, path: Path | None = None) -> None:
        self.path = path
        self.tables: dict[str, list[dict[str, Any]]] = {}
        if path and path.exists():
            self.tables = json.loads(path.read_text(encoding="utf-8"))

    def _save(self) -> None:
        if self.path:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(json.dumps(self.tables, indent=1, ensure_ascii=False), encoding="utf-8")

    def _rows(self, table: str) -> list[dict[str, Any]]:
        return self.tables.setdefault(table, [])

    def select(self, table, filters=None, *, columns="*", order=None, limit=None):
        rows = [dict(r) for r in self._rows(table) if _matches(r, filters or {})]
        if order:
            for part in reversed(order.split(",")):
                col, _, direction = part.partition(".")
                rows.sort(key=lambda r: (r.get(col) is None, r.get(col)), reverse=direction == "desc")
        rows = rows[:limit] if limit else rows
        if columns != "*":
            keep = [c.strip() for c in columns.split(",")]
            rows = [{k: r.get(k) for k in keep} for r in rows]
        return rows

    def _check_rules(self, table: str, row: dict[str, Any], inserting: bool) -> None:
        if table == "clips":
            source = next((s for s in self._rows("sources") if s["id"] == row["source_id"]), None)
            rights = source["rights_status"] if source else "missing"
            if rights != "approved":
                raise DatabaseError(f"Rights rule: source {row['source_id']} has rights_status = {rights}, clips need an approved source")
            if inserting and row.get("approval_status") != "pending":
                raise DatabaseError(f"Approval rule: new clips must have approval_status = pending (got {row.get('approval_status')})")
        has_basis = str(row.get("rights_proof") or "").strip() and (row.get("campaign_id") or row.get("license_type"))
        if table == "sources" and row.get("rights_status") == "approved" and not has_basis:
            raise DatabaseError("sources_approved_needs_proof: an approved source needs rights_proof and a campaign or licence")
        if table == "jobs" and row.get("status") in ("queued", "running"):
            for other in self._rows("jobs"):
                same = other["type"] == row["type"] and other.get("ref_id") == row.get("ref_id") and other["id"] != row["id"]
                if same and other["status"] in ("queued", "running") and row.get("ref_id"):
                    raise Conflict("jobs_one_open_per_ref: a job of this type is already open for this row")

    def _duplicate(self, table: str, row: dict[str, Any]) -> bool:
        for cols in _UNIQUE.get(table, []):
            key = tuple(row.get(c) for c in cols)
            if None in key:
                continue
            if any(tuple(other.get(c) for c in cols) == key for other in self._rows(table) if other["id"] != row["id"]):
                return True
        return False

    def insert(self, table, rows, *, on_conflict=None):
        made = []
        for given in rows:
            stamp = now()
            row = {
                **_DEFAULTS.get(table, {}),
                **given,
                "id": given.get("id") or str(uuid.uuid4()),
                "created_at": stamp,
                "updated_at": stamp,
            }
            if table == "agent_runs":
                row.setdefault("started_at", stamp)
            if self._duplicate(table, row):
                if on_conflict:
                    continue
                raise Conflict(f"duplicate {table} row")
            self._check_rules(table, row, inserting=True)
            self._rows(table).append(row)
            made.append(dict(row))
        self._save()
        return made

    def update(self, table, filters, values):
        if not filters:
            raise DatabaseError("refusing an update with no filter")
        changed = []
        for row in self._rows(table):
            if _matches(row, filters):
                new = {**row, **values, "updated_at": now()}
                self._check_rules(table, new, inserting=False)
                row.update(new)
                changed.append(dict(row))
        self._save()
        return changed

    def rpc(self, name, args):
        if name != "claim_next_job":
            raise DatabaseError(f"unknown function {name}")
        job_type = args["job_type"]
        if job_type not in JOB_TYPES:
            raise DatabaseError(f"claim_next_job: unknown job type {job_type}")
        queued = sorted(
            (j for j in self._rows("jobs") if j["status"] == "queued" and j["type"] == job_type), key=lambda j: (j["created_at"], j["id"])
        )
        if not queued:
            return []
        job = queued[0]
        job.update(status="running", attempts=job["attempts"] + 1, locked_at=now(), updated_at=now())
        self._save()
        return [dict(job)]


def connect() -> Database:
    """The database the agents use: Supabase, or the local file when CLIPPING_DB=local."""
    if (env.get("CLIPPING_DB") or "supabase") == "local":
        return LocalDB(env.REPO / "data" / "local_db.json")
    return SupabaseRest.from_env()


# ---------------------------------------------------------------------------
# Jobs and runs
# ---------------------------------------------------------------------------


def get_row(db: Database, table: str, row_id: str) -> dict[str, Any] | None:
    rows = db.select(table, {"id": row_id}, limit=1)
    return rows[0] if rows else None


def claim_job(db: Database, job_type: str) -> dict[str, Any] | None:
    rows = db.rpc("claim_next_job", {"job_type": job_type}) or []
    return rows[0] if rows else None


def queue_job(db: Database, job_type: str, ref_id: str, payload: dict[str, Any] | None = None) -> dict[str, Any] | None:
    """Queue a job, or return None when one of this type is already open for the row."""
    if db.select("jobs", {"type": job_type, "ref_id": ref_id, "status": ("in", ["queued", "running"])}, limit=1):
        return None
    try:
        return db.insert("jobs", [{"type": job_type, "ref_id": ref_id, "payload": payload or {}}])[0]
    except Conflict:
        return None


def finish_job(db: Database, job_id: str, status: str, *, error: str | None = None, result: dict[str, Any] | None = None) -> None:
    if status not in ("done", "failed"):
        raise ValueError(f"a job finishes as done or failed, not {status}")
    db.update("jobs", {"id": job_id}, {"status": status, "error": error, "result": result, "locked_at": None})


def requeue_job(db: Database, job: dict[str, Any], max_attempts: int) -> bool:
    """Put a failed job back in the queue if it has attempts left."""
    if job["status"] != "failed" or job["attempts"] >= max_attempts:
        return False
    db.update("jobs", {"id": job["id"], "status": "failed"}, {"status": "queued", "locked_at": None})
    return True


def requeue_stale(db: Database, job_type: str, older_than_minutes: int) -> list[str]:
    """Jobs left 'running' by a crashed run go back in the queue."""
    cutoff = (datetime.now(UTC) - timedelta(minutes=older_than_minutes)).isoformat(timespec="seconds")
    rows = db.update("jobs", {"type": job_type, "status": "running", "locked_at": ("lt", cutoff)}, {"status": "queued", "locked_at": None})
    return [r["id"] for r in rows]


def start_run(db: Database, agent: str) -> str:
    return db.insert("agent_runs", [{"agent": agent, "started_at": now(), "status": "running"}])[0]["id"]


def finish_run(db: Database, run_id: str, status: str, summary: str, counts: dict[str, Any]) -> None:
    db.update("agent_runs", {"id": run_id}, {"status": status, "summary": summary[:4000], "counts": counts, "finished_at": now()})
