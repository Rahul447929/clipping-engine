# scraper

Phase 2: the source scraper agent (`.claude/agents/scraper.md`, commands in `agent.py`). See `agents/README.md` for how the agents run.

Finds full-length videos for each niche in `agents/config.yaml` and records them in the `sources` table.

- A usable source has a recorded licence and links Eyes (the clipping agent) can read: a YouTube page, or a direct video link with a captions file. Nothing is downloaded.
- Discovery: YouTube videos marked Creative Commons (CC BY), through the official YouTube Data API v3 (`youtube.py`; needs YOUTUBE_API_KEY in .env). It uses one `search.list` and one `videos.list` call per query; yt-dlp is not used until the clipper clips an approved source. Playwright for campaign and Creative Commons listing pages comes later.
- Rights:
  - YouTube does not check that an uploader owns what they mark Creative Commons. A Creative Commons video is approved only when its channel is in `agents/trusted_channels.yaml` and its title and description show no sign of a re-upload ("credit to", "I do not own", "fair use" and so on).
  - Every other one is held as `pending`. You review them with `review.py` (below); the agents cannot run it.
  - Instagram has no Creative Commons licence: Instagram videos are added by hand, only with a campaign or written permission.
- Checks before saving:
  - 8 minutes to 3 hours long, English, a public finished upload, not music or a trailer.
  - The local Llama model rates niche fit at least 6/10 and clip potential at least 5/10 (`prompts/filter.*.md`).
  - Captions are checked when Eyes reads them, not here, so YouTube is asked for links only once per source.
- Deduplicates on `platform` + `platform_video_id`, and queues a `clip` job for each approved source.
- `agent.py add` records a video by its links (for example a campaign video); a YouTube page link is enough.
- Your review: `uv run python -m scraper.review pending` lists what is held; `trust CHANNEL_ID --note "..."` adds a channel to the trusted list and approves its held videos (not possible re-uploads); `approve SOURCE_ID --proof "..."` and `reject SOURCE_ID --reason "..."` decide one video. Nothing is deleted.
- Logs every run to `agent_runs`. Runs on the Mac, scheduled by launchd at 07:00.
