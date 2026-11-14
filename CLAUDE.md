# CLAUDE.md — Clipping Engine

## ⚠️ HARD RULES — ALWAYS FOLLOW, NO EXCEPTIONS

1. **Rights first.** Never download or process a source unless `rights_status = 'approved'`. Clipping-program sources follow each campaign's rules; open content is Creative Commons or public domain only, with the licence recorded.
2. **No secrets in code or the database.** Passwords, tokens and API keys go in `.env` locally (never committed) and GitHub Secrets in the cloud.
3. **A human approves every clip before it is posted.** The clipper agent only produces clips with `approval_status = 'pending'` and never posts.
4. **Official APIs only for posting.** YouTube Data API v3 and Instagram Graph API. No browser automation for posting.
5. **₹0 budget.** Free tools and free tiers only, beyond the existing Claude plan. Do not add paid services or paid APIs.
6. **All accounts are created by hand, never by automation.**
7. **Database deletes only on my explicit request in chat.** Agents never delete database rows. The only automated deletions allowed are local source video files after they're clipped and clip files in Supabase Storage after they're posted. When I approve a delete, run it through the session pooler as a single transaction, then verify the row counts.

## Source of truth

**[DECISIONS.md](DECISIONS.md) is the source of truth for this project.** Everything below is a summary of it. If the two ever disagree, DECISIONS.md wins.

Any change to a decision (stack, models, rules, roadmap, plan) must be made in DECISIONS.md **first**, then reflected here and in the code. Never change a decision only in code or only in this file.

## Goal

An automated short-form clipping system for YouTube Shorts and Instagram Reels, built and run end to end with Claude Code. Five niches, each with one YouTube and one Instagram account (10 accounts).

Money model, in order: grow followers on open-content accounts → pay-per-view clipping-program campaigns → affiliate once accounts have traction.

## Roadmap

- **Phase 0:** Foundation (decisions, accounts, API access, repo, database) — *current*
- **Phase 1:** Niche research and manual testing
- **Phase 2:** Source scraper agent
- **Phase 3:** Clipping agent (transcribe, pick moments, cut, caption, review screen)
- **Phase 4:** Posting automation (YouTube Data API, Instagram Graph API)
- **Phase 5:** Dashboard and analytics, feeding results back into niche and clip choices

Pace: 20+ hours/week, full system in about 5–6 weeks.

## Stack

- **Backend:** Python 3.12, uv, ruff, pytest
- **Frontend:** TypeScript, Next.js, Tailwind CSS, shadcn/ui, Recharts
- **Data:** Supabase Postgres (free tier); a `jobs` table is the job queue (no extra services)
- **Database connection:** always through the Supabase session pooler (`aws-1-ap-south-1.pooler.supabase.com`, port 5432, user `postgres.<project-ref>`), never the direct address, which doesn't work on this network
- **Storage:** Supabase Storage only for finished clips awaiting posting (delete after posting); long source videos stay on the Mac's local disk and are deleted once clipped
- **Auth:** Supabase Auth
- **Hosting:** GitHub (private repo), Vercel free tier
- **Scraping:** YouTube Data API v3 (discovery), yt-dlp (approved sources only), Playwright (campaign and CC listing pages)
- **Clipping:** mlx-whisper (word-level timestamps), ffmpeg (cut/encode), MediaPipe + OpenCV (9:16 reframing), ASS word-by-word captions burned in with ffmpeg
- **Posting:** YouTube Data API v3 (resumable uploads), Instagram Graph API (Reels via Supabase Storage signed URL)

### Where it runs

- **Mac (M-series):** scraper and clipper agents, scheduled by launchd (Mac must be on and awake)
- **GitHub Actions:** scheduled posting, daily stats pull, Supabase keep-alive ping
- **Vercel:** review screen and dashboard (approve clips from phone)

## AI models

Hybrid: local Llama for volume, Claude for quality. All AI calls in Python go through **LiteLLM**, and `models.yaml` maps each task to a model — swapping a model is a config change, not a code change.

| Task | Model |
|---|---|
| Scraper: filter videos, tag niche, check titles | Llama (local, Ollama) |
| Clipper first pass: shortlist ~15 candidate moments from transcript | Llama (local, Ollama) |
| Clipper final pick: best 5 clips, hooks, captions | Claude (headless) |
| Running agents, using tools, handling errors | Claude Code |

- Llama size follows the Mac's memory: 3B on 8 GB, 8B on 16 GB, larger on 32 GB+. Current Mac (M2, 8 GB) uses `llama3.2:3b`.
- Grok is not used.
- After the first two weeks, compare Llama shortlists with Claude's final picks and adjust the split if Llama misses good moments.

## Agents

- **Engine:** Claude Code headless (`claude -p`) on the existing plan, no API cost.
- **Definitions:** subagents in `.claude/agents/` — one **scraper** and one **clipper**, each with its own instructions and allowed tools.
- **Tools:** small Python scripts (yt-dlp, mlx-whisper, ffmpeg, MediaPipe, Supabase client). The agent decides; the scripts do the work.
- **Triggering:** launchd schedules, e.g. scrape each morning, clip right after.
- **Handoff:** only via the Supabase `jobs` table (scraper marks sources ready, clipper picks them up).
- **Logging:** every agent run writes a summary row to Supabase.
- **Guardrails:** scraper downloads only `rights_status = 'approved'`; clipper produces only `approval_status = 'pending'` clips and never posts; no agent deletes database rows.

## Accounts

- All 10 accounts (5 YouTube, 5 Instagram) are created by hand, never by automation. This is a one-time job of about 2 hours.
- Claude helps with names, handles, bios, profile images and the accounts tracker.
- Each Instagram account is a Creator or Business account, connected to the Meta app with Instagram Login (no Facebook Page needed).

## Posting plan

- Instagram: fully automated through the API from Phase 4.
- YouTube: until the API compliance audit is approved, the system prepares files, titles, descriptions and tags, and I upload them with YouTube Studio's scheduler (about 15 minutes a day). After approval, posting is fully automated through the API.
- Submit the YouTube audit as soon as the posting tool and a privacy policy exist.
