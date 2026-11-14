# Clipping Engine: Project Decisions

Phase 0, Step 1. Decided Nov 12, 2026.

## Goal
An automated short-form clipping system for YouTube Shorts and Instagram Reels, built and run end to end with Claude Code. Five niches, each with one YouTube account and one Instagram account (10 accounts in total).

## Roadmap
- Phase 0: Foundation (decisions, accounts, API access, repo, database)
- Phase 1: Niche research and manual testing
- Phase 2: Source scraper agent
- Phase 3: Clipping agent (transcribe, pick moments, cut, caption, review screen)
- Phase 4: Posting automation (YouTube Data API, Instagram Graph API)
- Phase 5: Dashboard and analytics, with results fed back into niche and clip choices

## Sourcing
- Clipping programs: rights are granted by each campaign; follow every campaign's rules.
- Open/public content: Creative Commons and public domain only, with the licence recorded.
- Hard rule: never download or process a source unless rights_status = 'approved'.

## Money model (in this order)
1. Grow first: build followers on the open-content accounts.
2. Pay-per-view: clipping-program campaigns, which earn from the first day.
3. Affiliate: add once the accounts have traction.

## Budget
- ₹0 beyond the existing Claude plan. Free tools and free tiers only.

## Stack
All tools are free. Each is the most widely used option in its area.

### Core
- Backend language: Python 3.12, with uv for packages and environments, ruff for linting, and pytest for tests
- Frontend language: TypeScript
- Code hosting: GitHub (private repo)
- Secrets: a .env file locally and GitHub Secrets in the cloud, never committed

### Data
- Database: Supabase (Postgres) on the free tier
- File storage: Supabase Storage, used only for finished clips waiting to be posted; delete after posting
- Long source videos: kept on the Mac's local disk and deleted once clipped
- Job queue: a jobs table in Postgres that tracks the status of each stage (no extra services)
- Database connection: all code connects to Postgres through the Supabase session pooler (aws-1-ap-south-1.pooler.supabase.com, port 5432, user postgres.<project-ref>), because the direct database address doesn't work on my network
- Deleting data: database rows are deleted only when I explicitly ask for it in chat. Agents never delete database rows. The only automatic deletions allowed are local source video files once they've been clipped, and clip files in Supabase Storage once they've been posted. When I approve a delete, it runs through the session pooler as a single transaction, and the row counts are checked afterwards

### Agents (scraping and clipping run as automated agents)
- Engine: Claude Code in headless mode (`claude -p`), running on the existing Claude plan with no API cost
- Agent definitions: Claude Code subagents in `.claude/agents/`, one scraper agent and one clipper agent, each with its own instructions and allowed tools
- Agent tools: small Python scripts (yt-dlp, mlx-whisper, ffmpeg, MediaPipe, Supabase client) that each agent calls; the agent decides, the scripts do the work
- Triggering: launchd on the Mac (the built-in macOS scheduler) runs each agent on a schedule, for example scraping every morning and clipping right after
- Handoff: agents communicate only through the jobs table in Supabase (scraper marks sources ready, clipper picks them up)
- Logging: every agent run writes a summary row to Supabase so you can see what it did
- Guardrails: the scraper agent can only download sources with rights_status = 'approved'; the clipper agent can only produce clips with approval_status = 'pending', and never posts

### AI models (hybrid: local Llama for volume, Claude for quality)
- Local model: Llama via Ollama on the Mac, free with no usage limits. Model size follows the Mac's memory: 3B (`llama3.2:3b`) on 8 GB, 8B on 16 GB, larger on 32 GB or more. The current Mac (M2) has 8 GB, so the default is `llama3.2:3b`; an 8B model (~5 GB) would leave too little room for macOS and mlx-whisper.
- Claude: Claude Code in headless mode, on the existing plan.
- Model switching: all AI calls in the Python scripts go through LiteLLM, and a single config file (`models.yaml`) maps each task to a model. Swapping a model is a config change, not a code change.
- Not used: Grok (paid API, no clear gain for this task).

| Task | Model |
|---|---|
| Scraper: filter videos, tag niche, check titles | Llama (local) |
| Clipper first pass: scan full transcript, shortlist ~15 candidate moments | Llama (local) |
| Clipper final pick: best 5 clips, hooks, captions | Claude (headless) |
| Running agents, using tools, handling errors | Claude Code |

- Review: compare Llama's shortlists with Claude's final picks after the first two weeks, and adjust the split if Llama misses good moments.

### Phase 2: Source scraper
- Discovery: YouTube Data API v3 for channel and video metadata
- Downloading: yt-dlp, for approved sources only
- Web pages (clipping-program campaigns, Creative Commons listings): Playwright

### Phase 3: Clipping agent
- Transcription: mlx-whisper with word-level timestamps, which runs fast on Apple Silicon
- Highlight picking: Llama shortlists candidate moments, then Claude picks the final clips and writes hooks and captions (see AI models)
- Cutting and encoding: ffmpeg
- Reframing to 9:16: MediaPipe face detection with OpenCV, so the speaker stays centred
- Burned-in captions: word-by-word animated subtitles as ASS files, rendered with ffmpeg

### Phase 3 and 5: Review screen and dashboard
- Framework: Next.js with Tailwind CSS and shadcn/ui
- Charts: Recharts
- Login: Supabase Auth
- Hosting: Vercel free tier

### Accounts
- All 10 accounts (5 YouTube, 5 Instagram) are created by hand, never by automation. This is a one-time job of about 2 hours.
- Claude helps with names, handles, bios, profile images and the accounts tracker.
- Each Instagram account is a Creator or Business account, connected to the Meta app with Instagram Login (no Facebook Page needed).

### Posting plan
- Instagram: fully automated through the API from Phase 4.
- YouTube: until the API compliance audit is approved, the system prepares files, titles, descriptions and tags, and I upload them with YouTube Studio's scheduler (about 15 minutes a day). After approval, posting is fully automated through the API.
- Submit the YouTube audit as soon as the posting tool and a privacy policy exist.

### Phase 4: Posting
- YouTube Data API v3 (resumable uploads)
- Instagram Graph API (Reels publishing, using a signed URL from Supabase Storage)

## Where it runs
- Mac (M-series): the scraper and clipper agents, run on a schedule by launchd (the Mac must be on and awake at those times)
- GitHub Actions (free): scheduled posting, the daily stats pull, and a keep-alive ping so the Supabase free project doesn't pause
- Vercel (free): the review screen and dashboard, so you can approve clips from your phone

## Hard rules
- No passwords or tokens in the code or the database; they go in .env only.
- A human approves every clip before it is posted.
- Only official APIs are used for posting; no browser automation.

## Pace
- 20+ hours a week, aiming for the full system in about 5–6 weeks.
