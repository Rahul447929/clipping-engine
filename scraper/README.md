# scraper

Phase 2: the source scraper agent (`.claude/agents/scraper.md`, commands in `agent.py`). See `agents/README.md` for how the agents run.

Finds full-length videos for each niche in `agents/config.yaml` and records them in the `sources` table.

- A usable source has a direct video link, a captions file and a recorded licence. Nothing is downloaded: the clipper reads the link.
- Discovery: NASA's Image and Video Library first (`nasa.py`, no API key). YouTube Data API v3, and Playwright for campaign and Creative Commons listing pages, come later.
- Rights:
  - A NASA-made video is approved as public domain, with the item page as proof.
  - If its title, description or credits mention copyright, a courtesy credit or a news agency, it is held as `pending` for review instead.
- Checks before saving:
  - 8 minutes to 3 hours long, and in English.
  - The captions end with the video and hold at least 40 spoken words a minute.
  - The title isn't footage-only.
  - The local Llama model rates niche fit at least 6/10 and clip potential at least 5/10 (`prompts/filter.*.md`).
- Deduplicates on `platform` + `platform_video_id`, and queues a `clip` job for each approved source.
- `agent.py add` records a video by its links (for example a campaign video).
- Logs every run to `agent_runs`. Runs on the Mac, scheduled by launchd at 07:00.
