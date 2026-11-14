# scraper

Phase 2: the source scraper agent.

Finds long videos for each niche and records them in the `sources` table.

- Discovery: YouTube Data API v3. Campaign and Creative Commons listing pages: Playwright.
- Filtering, niche tagging and title checks: local Llama via LiteLLM (see `models.yaml`).
- Downloads with yt-dlp **only** when `rights_status = 'approved'`. Files go to the Mac's local disk.
- Deduplicates on `platform` + `platform_video_id`.
- Hands work to the clipper through the `jobs` table and logs every run to `agent_runs`.
- Runs on the Mac, scheduled by launchd.
