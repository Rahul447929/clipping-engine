"""Your rights review of the sources the scraper held back. For you, not for the agents.

    uv run python -m scraper.review pending [--niche NICHE]
    uv run python -m scraper.review trust CHANNEL_ID --note "Makes its own podcast; CC BY on every upload"
    uv run python -m scraper.review approve SOURCE_ID --proof "What you checked"
    uv run python -m scraper.review reject SOURCE_ID --reason "A re-upload of a TV show"

The scraper approves a YouTube Creative Commons video on its own only when its
channel is on your trusted list (``agents/trusted_channels.yaml``). Everything
else waits here. Trusting a channel adds it to that list and approves its held
Creative Commons videos, except any that look like re-uploads; those still need
``approve`` one by one.

The agents are not allowed to run this command (``agents/run.sh`` lets each
agent run only its own tool), so only a person can approve rights. Nothing is
ever deleted: a rejected source stays in the table, marked rejected.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
from pathlib import Path
from typing import Any

import yaml

from agents import db
from scraper import youtube

HEADER_END = "channels:"


def _emit(obj: dict[str, Any]) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False, default=str))


def held(database: db.Database, niche: str | None = None, limit: int = 50) -> list[dict[str, Any]]:
    filters: dict[str, Any] = {"rights_status": "pending"}
    if niche:
        filters["niche"] = niche
    rows = database.select("sources", filters, order="created_at.desc", limit=limit)
    keys = ("id", "niche", "title", "creator", "channel_id", "url", "duration_seconds", "notes")
    return [{k: row.get(k) for k in keys} for row in rows]


def write_trusted(path: Path, channels: dict[str, dict[str, Any]]) -> None:
    """Rewrite the channel list, keeping the file's explanatory header."""
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    header = text.split(HEADER_END)[0] if HEADER_END in text else "# YouTube channels whose Creative Commons uploads you have checked.\n\n"
    body = yaml.safe_dump({"channels": channels}, sort_keys=False, allow_unicode=True, default_flow_style=False)
    path.write_text(header + body, encoding="utf-8")


def _approve(database: db.Database, row: dict[str, Any], proof: str) -> bool:
    """Approve one source and queue it for clipping. Returns whether a clip job was queued."""
    database.update(
        "sources",
        {"id": row["id"]},
        {"rights_status": "approved", "rights_proof": proof, "status": "queued", "notes": None},
    )
    return db.queue_job(database, "clip", row["id"], {"niche": row.get("niche")}) is not None


def trust(database: db.Database, channel_id: str, note: str, path: Path = youtube.TRUSTED_FILE) -> dict[str, Any]:
    rows = database.select("sources", {"channel_id": channel_id})
    name = next((r.get("creator") for r in rows if r.get("creator")), "")
    channels = youtube.trusted_channels(path)
    today = dt.date.today().isoformat()
    channels[channel_id] = {"name": name, "note": note, "trusted_on": today}
    write_trusted(path, channels)
    approved, still_held = [], []
    for row in rows:
        if row.get("rights_status") != "pending" or row.get("license_type") != "cc-by":
            continue
        if "re-upload" in (row.get("notes") or ""):
            still_held.append(row["title"])
            continue
        proof = (row.get("rights_proof") or "") + f" The owner trusted this channel on {today}: {note}"
        _approve(database, row, proof)
        approved.append(row["title"])
    return {"ok": True, "channel": channel_id, "name": name, "approved": approved, "still_held_as_possible_reuploads": still_held}


def approve(database: db.Database, source_id: str, proof: str) -> dict[str, Any]:
    row = db.get_row(database, "sources", source_id)
    if row is None:
        return {"ok": False, "error": f"no source {source_id}"}
    if not proof.strip():
        return {"ok": False, "error": "say what you checked with --proof"}
    if not (row.get("license_type") or row.get("campaign_id")):
        return {"ok": False, "error": "the source has no licence or campaign recorded, so it cannot be approved"}
    full = (row.get("rights_proof") or "") + f" Reviewed and approved by the owner on {dt.date.today().isoformat()}: {proof}"
    queued = _approve(database, row, full.strip())
    return {"ok": True, "id": source_id, "title": row.get("title"), "queued_for_clipping": queued}


def reject(database: db.Database, source_id: str, reason: str) -> dict[str, Any]:
    row = db.get_row(database, "sources", source_id)
    if row is None:
        return {"ok": False, "error": f"no source {source_id}"}
    database.update("sources", {"id": source_id}, {"rights_status": "rejected", "status": "skipped", "notes": f"rejected: {reason}"})
    return {"ok": True, "id": source_id, "title": row.get("title")}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m scraper.review", description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    pending = sub.add_parser("pending", help="sources waiting for your rights review")
    pending.add_argument("--niche")
    pending.add_argument("--limit", type=int, default=50)
    t = sub.add_parser("trust", help="trust a YouTube channel and approve its held Creative Commons videos")
    t.add_argument("channel_id")
    t.add_argument("--note", required=True, help="what you checked about the channel")
    a = sub.add_parser("approve", help="approve one source")
    a.add_argument("source_id")
    a.add_argument("--proof", required=True, help="what you checked")
    r = sub.add_parser("reject", help="reject one source (it is kept, marked rejected)")
    r.add_argument("source_id")
    r.add_argument("--reason", required=True)
    args = parser.parse_args(argv)
    database = db.connect()
    if args.command == "pending":
        out = {"held": held(database, args.niche, args.limit)}
    elif args.command == "trust":
        out = trust(database, args.channel_id, args.note)
    elif args.command == "approve":
        out = approve(database, args.source_id, args.proof)
    else:
        out = reject(database, args.source_id, args.reason)
    _emit(out)
    return 0 if out.get("ok", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())
