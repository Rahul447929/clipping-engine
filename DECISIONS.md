# Clipping Engine: Project Decisions

Phase 0, Step 1. Decided Nov 12, 2026. Updated Nov 21, 2026: the scraper and clipper agents, clipping straight from links, and YouTube Creative Commons videos instead of NASA's library as the source. Updated Nov 24, 2026: the five niches, chosen by popularity, as campaign accounts; the agent's Claude calls run on Opus 5.5 at medium effort; the clipping agent is named Eyes and Claude sees frames from the source. Updated Nov 25, 2026: no rights question on the Eyes page; pasting a link is the owner's confirmation; runs can be kept or moved to the Trash from the page; a music drops mode cuts drop-and-crowd clips with no text.

## Goal
An automated short-form clipping system for YouTube Shorts and Instagram Reels, built and run end to end with Claude Code. Five niches, each with one YouTube account and one Instagram account (10 accounts in total).

## The five niches
Chosen Nov 24, 2026, by popularity on Shorts and Reels (`reports/Top 15 Shorts and Reels niches.md`). The earlier choice of Nov 23 (science, history, tech and AI, podcast stories, business), ranked by how much free footage exists, is replaced: on popularity those niches rank 9th, 18th, 20th, 14th and 23rd.

The five most popular niches all lock up their footage, so they run as **campaign accounts**: every source comes from a paid clipping campaign or creator programme the owner has joined, with the brief recorded as the rights proof.

| Run | Niche (popularity rank) | Profile | Footage |
|---|---|---|---|
| 1 | Comedy and creator entertainment (#1) | `comedy_entertainment` | Entertainment clipping campaigns, comedian and creator programmes, comedy-podcast campaigns |
| 2 | Film, TV and pop culture (#2) | `film_tv_pop_culture` | Studio and streamer campaigns; each brief checked for Content ID clearance; clips under 60 s |
| 3 | Sports, scoped to US sports talk and collectibles (#3) | `us_sports` | Sports, trading-card and sports-talk campaigns; never betting or prediction-market briefs; football highlights have no legal route |
| 4 | Music and live performance, Instagram-led (#4) | `music_live` | Music clipping campaigns (most accept Instagram, few YouTube); every clip stays inside its brief |
| 5 | Gaming and streamers (#5) | `streamer_clips` | Streamer programmes and gaming campaigns; no gambling sponsors |
| Swap-in | Education and science (#9) | `science_space` | YouTube Creative Commons, no campaign needed; switched on if sports or film/TV can't supply enough sources |

- The rest of the top 15 have profiles ready, to switch in later: food (`cooking_food`), beauty and fashion (`beauty_fashion`), pets (`pets_animals`), parenting for adults (`parenting_family`), news (`news_explainers`), lifestyle (`lifestyle_vlogs`), travel and nature (`nature_wildlife`), podcasts (`podcast_stories`) and fitness (`fitness_health`). Most lack legal footage today.
- Campaign intake: the owner creates every marketplace and payout account by hand (Content Rewards, Clyper, Vyro and the like) and joins each campaign. Each campaign video is added as a source by hand with `scraper.agent add --licence campaign`, recording the brief, rate, cap, platforms, required tags and disclosure. Each campaign belongs to exactly one account. Paid clips carry the campaign's disclosure in the video and the caption.
- The judge's gates cover what these niches risk: minors (`child_safety`, `made_for_kids`), music outside a brief (`music_rights`), dangerous pranks and stunts (`dangerous_act`), gambling promotion (`gambling_promo`) and footage the licence does not cover (`embedded_third_party_media`).
- Markets: US, UK, Australia and Europe first, with US audiences preferred (some campaigns pay only for mostly-US pages, and US Shorts earn about twice UK ones); India a smaller share. Clips are in English.
- Each niche gets one YouTube and one Instagram account, created by hand.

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
1. Pay-per-view: clipping-program campaigns from the first day, because the five niches are campaign accounts. Clippers net about $0.50-0.70 per 1,000 views after fees, with no view threshold.
2. Grow followers at the same time; YouTube Shorts ad revenue comes later, if at all: from Feb 1, 2027 joining the Partner Program needs 20M qualified Shorts views in 90 days and keeping Shorts revenue 10M every 90 days. Instagram pays nothing per view.
3. Affiliate and brand deals once the accounts have traction.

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
- Deleting data: database rows are deleted only when I explicitly ask for it in chat. A run's local clip files can be moved to the Trash by the owner from the Eyes page (see Eyes control page). Agents never delete database rows. The only automatic deletions allowed are local source video files once they've been clipped, and clip files in Supabase Storage once they've been posted. When I approve a delete, it runs through the session pooler as a single transaction, and the row counts are checked afterwards

### Agents (scraping and clipping run as automated agents)
- Engine: Claude Code in headless mode (`claude -p --agent ...`), running on the existing Claude plan with no API cost
- Agent definitions: Claude Code subagents in `.claude/agents/`, one scraper agent and one clipping agent named **Eyes** (called the clipper before Nov 24, 2026; its tool commands stay in the `clipper` package), each with its own instructions and allowed tools. They run on Haiku, because their commands do the heavy work
- Agent tools: the commands in `scraper/agent.py` and `clipper/agent.py`. Each prints one JSON object; the agent decides what to do next (carry on, skip, stop), the commands do the work. Each agent may run only its own commands: `agents/run.sh` starts Claude Code with permission mode dontAsk, so anything else is refused without asking
- Triggering: launchd on the Mac (the built-in macOS scheduler) runs `agents/run.sh`: the scraper at 07:00, Eyes at 07:30 and again at 14:00 for retries. `agents/install_schedule.sh` installs the schedule
- Handoff: agents communicate only through the jobs table in Supabase (the scraper queues a clip job for each approved source, Eyes claims it)
- Logging: every agent run writes a row to agent_runs with its status, a plain summary and counts
- Limits: run limits and the scraper's niches live in `agents/config.yaml`. Eyes does at most 2 sources per run, because each one costs three Claude calls. A Claude usage limit, Ollama being down or the database failing stops the run
- Retries: a failure a retry can help goes back in the queue at the start of the next run, up to 3 attempts. A failure it can't help is not retried. The edit is saved before rendering, so a render retry costs no model calls
- Guardrails: the scraper approves a source only from a recorded licence with proof; Eyes clips only sources with rights_status = 'approved' and can only produce clips with approval_status = 'pending'; no agent posts; the agents' database code has no delete function

### AI models (hybrid: local Llama for volume, Claude for quality)
- Local model: Llama via Ollama on the Mac, free with no usage limits. Model size follows the Mac's memory: 3B (`llama3.2:3b`) on 8 GB, 8B on 16 GB, larger on 32 GB or more. The current Mac (M2) has 8 GB, so the default is `llama3.2:3b`; an 8B model (~5 GB) would leave too little room for macOS and mlx-whisper.
- Claude: Claude Code in headless mode, on the existing plan.
- Model switching: a single config file (`models.yaml`) maps each AI task to a model and an effort level, so swapping a model is a config change, not a code change. The scripts call Ollama and Claude Code headless (`claude -p --model ... --effort ...`) directly; LiteLLM is not used, because Claude runs through Claude Code on the existing plan, not through the API.
- Not used: Grok (paid API, no clear gain for this task).

| Task | Model |
|---|---|
| Scraper: filter videos, tag niche, check titles | Llama (local) |
| Clipper first pass: scan the full transcript with the prompt library, propose a first set of 10 or more candidate clips | Llama (local) |
| Clipper screen (when there are more than 20 candidates) and judge: score every candidate on the Shorts and Reels rubric, keep the best (up to 5, only above the bar) | Claude Opus 5.5 (headless, effort medium) |
| Clipper edit: hooks, story layer, motion, captions and titles for the kept clips | Claude Opus 5.5 (headless, effort medium) |
| Drafting a niche profile from a description | Claude Opus 5.5 (headless, effort medium) |
| Running agents, using tools, handling errors | Claude Code (Haiku) |

- Eyes' sight (decided Nov 24, 2026): Claude sees the video, not only the transcript. Before judging, each of Ollama's candidates gets one contact sheet (4 frames from its start to its end, tiled into one image of about 700 image tokens); before editing, each kept clip gets 3 full frames. Frames come only from the approved source, read from its link, and only these small images are written to the run folder. Settings in `models.yaml` under `eyes`.
- Effort: medium for every Claude call in the agent (decided Nov 24, 2026) to use fewer tokens per video; raise one task in `models.yaml` only if its results suffer. Building the system itself in Claude Code is a separate matter and may use any model and effort.
- Review: compare Llama's shortlists with Claude's final picks after the first two weeks, and adjust the split if Llama misses good moments.

### Phase 2: Source scraper
- A usable source has a recorded licence and links Eyes can read: a YouTube page, or a direct video link with a captions file
- Discovery: YouTube videos marked Creative Commons (CC BY), found with the YouTube Data API v3 (`search.list` with `videoLicense=creativeCommon`, then `videos.list` for the licence, length, language and channel). It needs an API key (YOUTUBE_API_KEY in .env), and search is limited to 100 calls a day. NASA's Image and Video Library is no longer used
- Rights: YouTube does not check that an uploader owns what they mark Creative Commons. So a Creative Commons video is approved only when its channel is on my trusted list (`agents/trusted_channels.yaml`) and its title and description show no sign of a re-upload. Every other one is held as 'pending' for my review with `python -m scraper.review`, which the agents cannot run. Clips credit the title, the channel, the link and the licence
- Checks before saving: 8 minutes to 3 hours long, English, a public finished upload (not live), not music or a trailer, and Llama rates niche fit at least 6/10 and clip potential at least 5/10. At most one approved source and three held ones per niche per run; niches and their search queries live in `agents/config.yaml`
- Captions are checked when Eyes reads them: the uploader's English captions first, then YouTube's automatic English captions; a track that doesn't match the video or holds almost no speech is skipped (under 40 spoken words a minute; music-led niches such as music and live performance need only 5, because concerts are mostly [Music] and singing)
- yt-dlp, with Node as its JavaScript runtime, resolves the stream and captions links of approved sources only, once per source, right before clipping, and never saves the video. YouTube's terms forbid automated access except where YouTube allows it, and a Creative Commons licence does not change that: this is an accepted risk. yt-dlp runs only on the Mac's home connection, never in GitHub Actions, where YouTube blocks it. With it runs a proof-of-origin token helper (decided Nov 25, 2026), so YouTube serves sharp streams instead of refusing them: the yt-dlp plugin bgutil-ytdlp-pot-provider 2.0.2 (PyPI, 13 KB) and its Node server (GitHub release 2.0.2, 160 MB with its packages, installed at ~/.local/share/clipping-engine/pot-provider, outside the project, packages installed without their install scripts). Eyes starts it on demand on 127.0.0.1:4416, reachable only from the Mac, and also asks YouTube as the mobile web player, which uses the tokens
- Instagram: Instagram has no Creative Commons licence, so an Instagram video is clipped only with a clipping-program campaign or written permission, added by hand. Instagram trend data (Hashtag Search, Business Discovery) works only through the Instagram API with Facebook Login and a Facebook Page, so it is not used for now
- Adding a video by hand: `uv run python -m scraper.agent add` with its links (a YouTube page link is enough), licence and rights proof (for example a campaign video)
- Later: Playwright for clipping-program campaign and Creative Commons listing pages

### Phase 3: Clipping agent
- Transcription: the source's own captions (SRT or WebVTT; for YouTube, the uploader's English captions or else YouTube's automatic ones), read into memory. mlx-whisper with word-level timestamps comes in for sources without usable captions once its model download is approved
- Highlight picking: Llama proposes a first set of candidates (two passes over the whole transcript), Claude screens and judges them against the platform rubric and keeps the best, seeing a contact sheet of each, then Claude writes the edit for the kept clips, seeing their frames (see AI models). The prompt library, rubric and edit styles live in `clipper/prompts/`
- Editing: every kept clip gets a hook, a story layer (context beats and a takeaway) and motion, so it is transformed rather than re-uploaded. Both platforms cut reach for unoriginal re-uploads
- Music drops mode (decided Nov 25, 2026): for music, concerts and DJ sets, Eyes finds the moments by listening and looking instead of reading. It reads the whole soundtrack from the link (nothing saved), finds every drop (the bass slamming back after a build or breakdown) and crowd-noise spike, measures crowd motion in a few frames around each, keeps the best 10 to 15 that do not overlap, and cuts each to 15-20 s (about 5 s of build, then the drop and the crowd), cropped to the action, with a light colour lift and levelled loudness. No hook, no story text and no AI calls: the drop is the hook. Any text or tags a campaign brief requires are added from the brief. Untouched music clips can count as reposts on both platforms, so these are for campaign accounts whose campaigns want such clips.
- The owner's saved Reels are the taste bar (decided Nov 25, 2026): the owner keeps reference Reels in Instagram saved collections sorted by niche. Their formats, read from captions and covers only (nothing downloaded), are written into each niche profile as `owner_reference`. The judge, the screen and the editor see them first, as the bar a clip must meet: a clip that would not sit next to those saves is scored down, however well it does on the rubric. Seen across the collections: the moment itself is the hook (no hook card over a punchline, a drop or a play); at most one short text line, big and bold at the top, never two texts at once; clips that are one complete bit, scene, speech or play; list and "the N rules" formats where a speaker counts through them; crowd and fan reactions. Some saved formats (multi-film or multi-game lists, workout routines, recipe steps) are compilations or tutorials that cannot come from one long video, so they are not chased.
- What the owner's top saved Reels do (studied Nov 30, 2026; `clipper/prompts/research/owner_saved_reels_2026_11.yaml`): likes and captions read for every saved Reel in the comedy, movies and music, sports, gaming, self-growth and business collections, and ten of the most-liked (99K to 2M likes, so roughly 200K+ views) watched in the browser, nothing downloaded. Instagram's web page shows no view counts, so likes stand in for reach. What they share, and what Eyes now follows:
  - One text element on screen at a time, plain white (no boxes, rarely a colour), sitting mid-frame or in the black bars, never two texts competing. The renderer enforces it: captions step aside while the hook card, a label or a note shows, and notes wait for the hook card (a title kept for the whole clip counts as a label, and captions still show under it). Speech is either full sentence-case subtitles (sitcom scenes), one bold word at a time (crowd interviews) or one small serif word at a time (cinematic speeches).
  - The opening text is a premise, not a clickbait card: "It's called Shadow Hunt", "NBA Players Meeting Their Biggest Fans", "What do you mean / this is only 1 of 13 stages?". A theme label can stay on screen for the whole clip.
  - Wide shots stay wide: festival stages, crowds and award shows are shown full width with black bars above and below (letterbox), not cropped to a sliver. Single people are cropped to fill the frame.
  - Lengths 10 to 60 s, most 27 to 47 s; a ranked list can run to 100 s.
  - Motivation is black and white, dark and slow; comedy is native-looking and raw; music is the crowd and the stage at full width.
  - Theme compilations (many short moments under one label) are common. From one long video, Eyes can do this only with moments from that same video.
- Eyes picks the niche (decided Nov 30, 2026): the owner only pastes a link. Claude reads the video's title, channel, description and tags and picks the niche and the mode (best moments or music drops), with a one-line reason saved with the run. Choosing a niche or mode by hand still overrides it.
- Music drops keep wide shots wide (decided Nov 30, 2026): when the crowd's movement spreads across the frame, a drop clip is letterboxed (full width, black bars) instead of cropped, so the size of the crowd and the stage shows.
- Cutting and encoding: ffmpeg, reading only the needed seconds from the source link (for YouTube, from the separate video and audio streams)
- Reframing to 9:16: MediaPipe face detection with OpenCV, so the speaker stays centred
- Locked camera (decided Nov 30, 2026): the 9:16 frame does not follow a moving head. Each camera shot in the source gets one fixed frame on whoever is speaking (with two people in a shot, the one whose mouth moves); the frame changes only where the source cuts to another shot or at our own edit points. A shot too wide to crop (several people spread across it, or no face to hold on) is shown full width with black bars above and below instead, the way the owner's saved Reels show wide shots.
- A hook line on top (decided Nov 30, 2026): every clip carries one short hook line at the top for its whole length, big plain white, saying what the clip is about; subtitles run underneath. No other text is added on top of those two
- Burned-in captions: word-by-word animated subtitles as ASS files, rendered with ffmpeg

### Eyes control page (decided Nov 24, 2026)
- The owner works Eyes from one local page instead of a terminal: `uv run python -m clipper.app`, then http://localhost:8765. Paste a link (Eyes picks the niche and mode itself; picking or describing a niche overrides it), optionally paste a campaign brief, start; watch the progress; watch each finished clip with its scores, reasons, hook, title, caption and alternates; approve or reject it.
- No rights question on the page (decided Nov 25, 2026): pasting a link there is the owner's confirmation that the video may be clipped. Each run records "Added by the owner on <date>, who confirms the right to clip this video" as its rights proof, with the licence set to campaign, so hard rule 1 (approved sources only) still holds. The same applies to `python -m clipper.clip`, which no agent may run.
- It runs on the Mac because Eyes does (Ollama, ffmpeg, Claude Code). It uses only Python's built-in web server and plain HTML: no new packages, no downloads. It listens on this Mac only (127.0.0.1), with no login, so it is never exposed to the network.
- Keep or delete a run (decided Nov 25, 2026): each run on the page can be kept or deleted. Delete moves that run's local clip folder and log to the macOS Trash, only when the owner clicks it and confirms, so it can be restored until the Trash is emptied. A kept run cannot be deleted until it is un-kept, and a running or queued run must be stopped first. It never touches database rows.
- Sharing Eyes with friends (decided Nov 30, 2026): the repository is public so friends can install Eyes on their own Macs with one command (`install.sh`, linked from README.md). Each copy runs on that person's Mac and calls the Claude Code signed in there, so it uses their own Claude account and plan, never the owner's; the installer ends with Claude's own sign-in for their account. The page shows whether this Mac's Claude is connected and refuses to start a run until it is. Nothing of the owner's is shared: secrets stay in the untracked `.env`, and Eyes' page runs need no database.
- Approvals made there are recorded in each clip's folder until the database is restored; the Next.js review screen below replaces it for phone access later. Nothing is posted from it.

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
- Mac (M-series): the scraper agent and Eyes, run on a schedule by launchd (the Mac must be on; a job missed while it slept runs when it wakes)
- GitHub Actions (free): scheduled posting, the daily stats pull, and a keep-alive ping so the Supabase free project doesn't pause
- Vercel (free): the review screen and dashboard, so you can approve clips from your phone

## Hard rules
- No passwords or tokens in the code or the database; they go in .env only.
- A human approves every clip before it is posted.
- Only official APIs are used for posting; no browser automation.

## Pace
- 20+ hours a week, aiming for the full system in about 5–6 weeks.
