# CLAUDE.md — Clipping Engine

## ⚠️ HARD RULES — ALWAYS FOLLOW, NO EXCEPTIONS

1. **Rights first.** Never download or process a source unless `rights_status = 'approved'`. Clipping-program sources follow each campaign's rules; open content is Creative Commons or public domain only, with the licence recorded.
2. **No secrets in code or the database.** Passwords, tokens and API keys go in `.env` locally (never committed) and GitHub Secrets in the cloud.
3. **A human approves every clip before it is posted.** Eyes, the clipping agent, only produces clips with `approval_status = 'pending'` and never posts.
4. **Official APIs only for posting.** YouTube Data API v3 and Instagram Graph API. No browser automation for posting.
5. **₹0 budget.** Free tools and free tiers only, beyond the existing Claude plan. Do not add paid services or paid APIs.
6. **All accounts are created by hand, never by automation.**
7. **Database deletes only on my explicit request in chat.** Agents never delete database rows. The only automated deletions allowed are local source video files after they're clipped and clip files in Supabase Storage after they're posted. When I approve a delete, run it through the session pooler as a single transaction, then verify the row counts.

## Source of truth

**[DECISIONS.md](DECISIONS.md) is the source of truth for this project.** Everything below is a summary of it. If the two ever disagree, DECISIONS.md wins.

Any change to a decision (stack, models, rules, roadmap, plan) must be made in DECISIONS.md **first**, then reflected here and in the code. Never change a decision only in code or only in this file.

## Goal

An automated short-form clipping system for YouTube Shorts and Instagram Reels, built and run end to end with Claude Code. Five niches, each with one YouTube and one Instagram account (10 accounts), chosen Nov 24, 2026 by popularity and run as campaign accounts (footage only from paid clipping campaigns the owner joins by hand): comedy and creator entertainment (`comedy_entertainment`), film, TV and pop culture (`film_tv_pop_culture`), US sports talk (`us_sports`), music and live performance (`music_live`), gaming and streamers (`streamer_clips`). Science (`science_space`, YouTube Creative Commons) is the swap-in. Markets US, UK, Australia and Europe first.

Money model, in order: pay-per-view clipping-program campaigns from day one (the niches are campaign accounts) → followers → affiliate and brand deals once accounts have traction. YouTube Shorts ad revenue needs 20M Shorts views in 90 days to join from Feb 1, 2027; Instagram pays nothing per view.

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
- **Database connection:** the agents use Supabase's REST API with the secret key (`agents/db.py`, no extra package). Any direct Postgres connection (migrations, approved deletes) goes through the Supabase session pooler (`aws-1-ap-south-1.pooler.supabase.com`, port 5432, user `postgres.<project-ref>`), never the direct address, which doesn't work on this network
- **Storage:** Supabase Storage only for finished clips awaiting posting (delete after posting). Source videos are never saved: a source is its video link plus captions link (for YouTube, only its page link, resolved by yt-dlp right before clipping), and ffmpeg reads only the seconds it needs
- **Schema:** numbered migrations in `db/migrations/`; a daily GitHub Actions ping keeps the free project from pausing
- **Auth:** Supabase Auth
- **Hosting:** GitHub (private repo), Vercel free tier
- **Scraping:** YouTube Creative Commons (CC BY) videos found with the YouTube Data API v3 (YOUTUBE_API_KEY). A video is approved only if its channel is in `agents/trusted_channels.yaml` and shows no re-upload signs; others wait for my review (`python -m scraper.review`, not runnable by agents). yt-dlp (Node as JS runtime) resolves stream and captions links for approved sources only, once per source, at clip time, on the Mac only; never saving the video (YouTube's terms forbid automated access: an accepted risk). A proof-of-origin token helper (bgutil-ytdlp-pot-provider plugin + its Node server in ~/.local/share/clipping-engine/pot-provider, started on demand on 127.0.0.1:4416) keeps YouTube from refusing sharp streams. Instagram videos only with a campaign or written permission; Instagram trend data needs Facebook Login and a Page, so not used. NASA is no longer a source. Later: Playwright (campaign and CC listing pages)
- **Clipping:** the source's own captions (for YouTube, the uploader's English captions or YouTube's automatic ones; mlx-whisper later, for sources without usable captions), ffmpeg (cut/encode from the link), MediaPipe + OpenCV (9:16 reframing), ASS word-by-word captions burned in with ffmpeg, plus a story layer and motion on every clip
- **Posting:** YouTube Data API v3 (resumable uploads), Instagram Graph API (Reels via Supabase Storage signed URL)

### Where it runs

- **Mac (M-series):** the scraper agent and Eyes (the clipping agent), scheduled by launchd (Mac must be on and awake)
- **GitHub Actions:** scheduled posting, daily stats pull, Supabase keep-alive ping
- **Vercel:** review screen and dashboard (approve clips from phone)

## AI models

Hybrid: local Llama for volume, Claude for quality. `models.yaml` maps each AI task to a model and effort level — swapping a model is a config change, not a code change. The scripts call Ollama and `claude -p --model ... --effort ...` directly (no LiteLLM: Claude runs through Claude Code on the plan, not the API).

| Task | Model |
|---|---|
| Scraper: filter videos, tag niche, check titles | Llama (local, Ollama) |
| Clipper first pass: a first set of 10+ candidate clips from the transcript, with the prompt library | Llama (local, Ollama) |
| Clipper screen and judge: score every candidate on the Shorts/Reels rubric, keep the best (up to 5, above the bar) | Claude Opus 5.5 (headless, effort medium) |
| Clipper edit: hooks, story layer, motion, captions, titles for the kept clips | Claude Opus 5.5 (headless, effort medium) |
| Drafting a niche profile from a description | Claude Opus 5.5 (headless, effort medium) |
| Running agents, using tools, handling errors | Claude Code (Haiku) |

- Llama size follows the Mac's memory: 3B on 8 GB, 8B on 16 GB, larger on 32 GB+. Current Mac (M2, 8 GB) uses `llama3.2:3b`.
- Eyes' sight: the judge sees one contact sheet per candidate (4 frames, ~700 image tokens) and the editor 3 frames per kept clip, from the approved source only (`models.yaml` → `eyes`).
- The owner's saved Instagram Reels, sorted by niche, are the taste bar: summarised per niche as `owner_reference` in `clipper/prompts/niches/`, shown to the screen, the judge and the editor. Their most-liked ones were studied (`clipper/prompts/research/owner_saved_reels_2026_11.yaml`) and set the house style in `shared/platform_rules.md`: one plain white text at a time, a premise not clickbait, wide shots letterboxed.
- Eyes picks the niche and mode itself from the video's title, channel, description and tags (`pick_niche`, Opus 5.5 medium); choosing one by hand overrides it. Music drops letterbox wide crowd shots instead of cropping them. The 9:16 frame is locked per camera shot on whoever is speaking (never follows a moving head), and every clip has one hook line on top for its whole length with subtitles underneath; nothing else is stacked on screen.
- Grok is not used.
- After the first two weeks, compare Llama shortlists with Claude's final picks and adjust the split if Llama misses good moments.

## Agents

- **Engine:** Claude Code headless (`claude -p --agent ...`) on the existing plan, no API cost. See `agents/README.md`.
- **Definitions:** subagents in `.claude/agents/` — one **scraper** and one clipping agent, **Eyes**, each with its own instructions and allowed tools, on Haiku.
- **Tools:** the commands in `scraper/agent.py` and `clipper/agent.py`, each printing JSON. The agent decides; the commands do the work. `agents/run.sh` uses permission mode dontAsk, so an agent can run only its own commands.
- **Triggering:** launchd (`agents/install_schedule.sh`): scraper 07:00, Eyes 07:30 and 14:00.
- **Handoff:** only via the Supabase `jobs` table (scraper queues a clip job per approved source, Eyes claims it).
- **Logging:** every agent run writes a row to `agent_runs` (status, summary, counts).
- **Limits and retries:** `agents/config.yaml`; Eyes does at most 2 sources per run; retryable failures go back in the queue at the start of the next run (up to 3 attempts); the edit is saved before rendering.
- **Guardrails:** the scraper approves a source only from a recorded licence with proof; Eyes clips only `rights_status = 'approved'` sources and produces only `approval_status = 'pending'` clips; no agent posts; the agents' database code has no delete function.
- **Dry runs:** `CLIPPING_DB=local` runs either agent against `data/local_db.json` instead of Supabase.

## Sharing

- The repo is public so friends can install Eyes on their own Mac (`install.sh`, see README.md). Their copy uses their own Claude account; the Eyes page refuses runs until this Mac's Claude is signed in. Never commit secrets: the repo is public.

## Accounts

- All 10 accounts (5 YouTube, 5 Instagram) are created by hand, never by automation. This is a one-time job of about 2 hours.
- Claude helps with names, handles, bios, profile images and the accounts tracker.
- Each Instagram account is a Creator or Business account, connected to the Meta app with Instagram Login (no Facebook Page needed).

## Posting plan

- Instagram: fully automated through the API from Phase 4.
- YouTube: until the API compliance audit is approved, the system prepares files, titles, descriptions and tags, and I upload them with YouTube Studio's scheduler (about 15 minutes a day). After approval, posting is fully automated through the API.
- Submit the YouTube audit as soon as the posting tool and a privacy policy exist.
