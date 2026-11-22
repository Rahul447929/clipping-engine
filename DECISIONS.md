# Clipping Engine: Project Decisions

Phase 0, Step 1. Decided Nov 12, 2026. Updated Nov 21, 2026: the scraper and clipper agents, clipping straight from links, and YouTube Creative Commons videos instead of NASA's library as the source. Updated Nov 23, 2026: the five niches.

## Goal
An automated short-form clipping system for YouTube Shorts and Instagram Reels, built and run end to end with Claude Code. Five niches, each with one YouTube account and one Instagram account (10 accounts in total).

## The five niches
Chosen Nov 23, 2026, from the rights-first ranking in `reports/Viral Shorts and Reels by niche.md`: niches ranked first by how much footage we may legally clip, then by audience, money and policy risk.

| Niche | Profile | Why |
|---|---|---|
| Science and space | `science_space` | The most rights-cleared footage (Creative Commons lectures and talks); huge audiences on both platforms |
| History and mysteries | `history_mysteries` | Creative Commons history lectures and podcasts; true crime only within the judge's victim-dignity gate |
| Tech and AI | `ai_tech` | Creative Commons conference talks; well-paid clipping campaigns; the one niche with surveyed audience worries (Pew) |
| Podcast and interview stories | `podcast_stories` | The core of paid clipping campaigns; open footage is thin, so campaigns carry it |
| Business and money | `business_podcasts` | Founder talks and campaigns; every clip passes the financial-advice gate (UK FCA, Australian ASIC, ESMA) |

- Markets: US, UK, Australia and Europe first; India a smaller share. Clips are in English.
- Not chosen for now: celebrity and talk shows, sports, comedy, gaming and food have bigger audiences but almost no footage we may clip without a campaign. Nature and travel wait until the clipper can see the first frame (its payoff is visual, not in the transcript).
- Each niche gets one YouTube and one Instagram account, created by hand. The scraper fills all five now; clips wait as pending until the accounts exist.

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
- Long source videos: never saved. A source is a set of links: a direct video link and its captions, or for a YouTube video only its page link, which yt-dlp turns into stream and captions links right before clipping (those links expire after a few hours and only work from the Mac that asked for them). ffmpeg reads only the seconds it needs, and only the finished clip packages are written to the Mac
- Job queue: a jobs table in Postgres that tracks the status of each stage (no extra services)
- Database connection: the agents use Supabase's REST API with the secret key (the Supabase client, `agents/db.py`), which needs no extra package. Any direct Postgres connection (migrations, approved deletes) goes through the Supabase session pooler (aws-1-ap-south-1.pooler.supabase.com, port 5432, user postgres.<project-ref>), because the direct database address doesn't work on my network
- Schema changes: numbered migrations in `db/migrations/`. 0003 adds each source's video and captions links, and each clip's judge card, edit and post text
- Keep-alive: a daily GitHub Actions ping (`.github/workflows/supabase-keepalive.yml`) so the free project doesn't pause; it needs the SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY repository secrets
- Deleting data: database rows are deleted only when I explicitly ask for it in chat. Agents never delete database rows. The only automatic deletions allowed are local source video files once they've been clipped, and clip files in Supabase Storage once they've been posted. When I approve a delete, it runs through the session pooler as a single transaction, and the row counts are checked afterwards

### Agents (scraping and clipping run as automated agents)
- Engine: Claude Code in headless mode (`claude -p --agent ...`), running on the existing Claude plan with no API cost
- Agent definitions: Claude Code subagents in `.claude/agents/`, one scraper agent and one clipper agent, each with its own instructions and allowed tools. They run on Haiku, because their commands do the heavy work
- Agent tools: the commands in `scraper/agent.py` and `clipper/agent.py`. Each prints one JSON object; the agent decides what to do next (carry on, skip, stop), the commands do the work. Each agent may run only its own commands: `agents/run.sh` starts Claude Code with permission mode dontAsk, so anything else is refused without asking
- Triggering: launchd on the Mac (the built-in macOS scheduler) runs `agents/run.sh`: the scraper at 07:00, the clipper at 07:30 and again at 14:00 for retries. `agents/install_schedule.sh` installs the schedule
- Handoff: agents communicate only through the jobs table in Supabase (the scraper queues a clip job for each approved source, the clipper claims it)
- Logging: every agent run writes a row to agent_runs with its status, a plain summary and counts
- Limits: run limits and the scraper's niches live in `agents/config.yaml`. The clipper does at most 2 sources per run, because each one costs three Claude calls. A Claude usage limit, Ollama being down or the database failing stops the run
- Retries: a failure a retry can help goes back in the queue at the start of the next run, up to 3 attempts. A failure it can't help is not retried. The edit is saved before rendering, so a render retry costs no model calls
- Guardrails: the scraper approves a source only from a recorded licence with proof; the clipper clips only sources with rights_status = 'approved' and can only produce clips with approval_status = 'pending'; no agent posts; the agents' database code has no delete function

### AI models (hybrid: local Llama for volume, Claude for quality)
- Local model: Llama via Ollama on the Mac, free with no usage limits. Model size follows the Mac's memory: 3B (`llama3.2:3b`) on 8 GB, 8B on 16 GB, larger on 32 GB or more. The current Mac (M2) has 8 GB, so the default is `llama3.2:3b`; an 8B model (~5 GB) would leave too little room for macOS and mlx-whisper.
- Claude: Claude Code in headless mode, on the existing plan.
- Model switching: all AI calls in the Python scripts go through LiteLLM, and a single config file (`models.yaml`) maps each task to a model. Swapping a model is a config change, not a code change.
- Not used: Grok (paid API, no clear gain for this task).

| Task | Model |
|---|---|
| Scraper: filter videos, tag niche, check titles | Llama (local) |
| Clipper first pass: scan the full transcript with the prompt library, propose a first set of 10 or more candidate clips | Llama (local) |
| Clipper screen (when there are more than 20 candidates) and judge: score every candidate on the Shorts and Reels rubric, keep the best (up to 5, only above the bar) | Claude (headless; the judge runs at effort high) |
| Clipper edit: hooks, story layer, motion, captions and titles for the kept clips | Claude (headless) |
| Running agents, using tools, handling errors | Claude Code (Haiku) |

- Review: compare Llama's shortlists with Claude's final picks after the first two weeks, and adjust the split if Llama misses good moments.

### Phase 2: Source scraper
- A usable source has a recorded licence and links the clipper can read: a YouTube page, or a direct video link with a captions file
- Discovery: YouTube videos marked Creative Commons (CC BY), found with the YouTube Data API v3 (`search.list` with `videoLicense=creativeCommon`, then `videos.list` for the licence, length, language and channel). It needs an API key (YOUTUBE_API_KEY in .env), and search is limited to 100 calls a day. NASA's Image and Video Library is no longer used
- Rights: YouTube does not check that an uploader owns what they mark Creative Commons. So a Creative Commons video is approved only when its channel is on my trusted list (`agents/trusted_channels.yaml`) and its title and description show no sign of a re-upload. Every other one is held as 'pending' for my review with `python -m scraper.review`, which the agents cannot run. Clips credit the title, the channel, the link and the licence
- Checks before saving: 8 minutes to 3 hours long, English, a public finished upload (not live), not music or a trailer, and Llama rates niche fit at least 6/10 and clip potential at least 5/10. At most one approved source and three held ones per niche per run; niches and their search queries live in `agents/config.yaml`
- Captions are checked when the clipper reads them: the uploader's English captions first, then YouTube's automatic English captions; a track that doesn't match the video or holds almost no speech is skipped
- yt-dlp, with Node as its JavaScript runtime, resolves the stream and captions links of approved sources only, once per source, right before clipping, and never saves the video. YouTube's terms forbid automated access except where YouTube allows it, and a Creative Commons licence does not change that: this is an accepted risk. yt-dlp runs only on the Mac's home connection, never in GitHub Actions, where YouTube blocks it
- Instagram: Instagram has no Creative Commons licence, so an Instagram video is clipped only with a clipping-program campaign or written permission, added by hand. Instagram trend data (Hashtag Search, Business Discovery) works only through the Instagram API with Facebook Login and a Facebook Page, so it is not used for now
- Adding a video by hand: `uv run python -m scraper.agent add` with its links (a YouTube page link is enough), licence and rights proof (for example a campaign video)
- Later: Playwright for clipping-program campaign and Creative Commons listing pages

### Phase 3: Clipping agent
- Transcription: the source's own captions (SRT or WebVTT; for YouTube, the uploader's English captions or else YouTube's automatic ones), read into memory. mlx-whisper with word-level timestamps comes in for sources without usable captions once its model download is approved
- Highlight picking: Llama proposes a first set of candidates, Claude screens and judges them against the platform rubric and keeps the best, then Claude writes the edit for the kept clips (see AI models). The prompt library, rubric and edit styles live in `clipper/prompts/`
- Editing: every kept clip gets a hook, a story layer (context beats and a takeaway) and motion, so it is transformed rather than re-uploaded. Both platforms cut reach for unoriginal re-uploads
- Cutting and encoding: ffmpeg, reading only the needed seconds from the source link (for YouTube, from the separate video and audio streams)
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
- Mac (M-series): the scraper and clipper agents, run on a schedule by launchd (the Mac must be on; a job missed while it slept runs when it wakes)
- GitHub Actions (free): scheduled posting, the daily stats pull, and a keep-alive ping so the Supabase free project doesn't pause
- Vercel (free): the review screen and dashboard, so you can approve clips from your phone

## Hard rules
- No passwords or tokens in the code or the database; they go in .env only.
- A human approves every clip before it is posted.
- Only official APIs are used for posting; no browser automation.

## Pace
- 20+ hours a week, aiming for the full system in about 5–6 weeks.
