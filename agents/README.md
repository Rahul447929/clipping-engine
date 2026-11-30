# agents

The scraper agent and the clipping agent, **Eyes**: Claude Code running headless (`claude -p --agent ...`), scheduled by launchd on the Mac, handing work to each other only through the Supabase `jobs` table.

Recorded in DECISIONS.md (Agents, Phase 2 and Phase 3). Sources are links that are never saved, and transcripts come from the source's own captions.

## How a video becomes clips waiting for you

```
07:00  scraper agent   finds new full videos for each niche (YouTube Creative Commons, official API)
                       → rules: CC BY, 8 min to 3 h, English, public upload, not music or a trailer
                       → local Llama: niche fit and clip potential
                       → sources row: approved (trusted channel, no re-upload signs) or pending (held for your rights review)
                       → a clip job for each approved source
07:30  Eyes            claims clip jobs (2 per run)
                       → yt-dlp resolves the stream and captions links (YouTube), nothing downloaded
                       → Llama's first set of 10+ candidates → Claude screens → Claude judges, keeps the best 5
                       → Claude writes each winner's edit (hook, story layer, motion, captions, titles) → ffmpeg renders
                       → clips rows with approval_status = 'pending', the judge's card, the edit and the post text
14:00  Eyes            again, for retries
you                    approve each clip and pick its channel (the review screen, next to build)
```

Each agent is a thin decision loop around small commands that do the work. They print JSON, the agent reads it and decides what to do next: carry on, retry, or stop. Every run ends with a row in `agent_runs`, with a plain summary and counts.

| File | What it is |
|---|---|
| `.claude/agents/scraper.md`, `.claude/agents/eyes.md` | The agents' instructions (model: Haiku, because the commands do the heavy work) |
| `scraper/agent.py`, `clipper/agent.py` | The commands each agent may run |
| `scraper/youtube.py`, `scraper/prompts/` | YouTube Creative Commons discovery (official API), and the local model's source check |
| `scraper/review.py`, `agents/trusted_channels.yaml` | Your rights review of held videos, and the channels you trust (the agents can't run or change these) |
| `clipper/streams.py` | Resolves a YouTube page into stream and captions links with yt-dlp, right before clipping |
| `agents/db.py` | Database access: Supabase's REST API, or a local JSON file for tests and dry runs |
| `agents/config.yaml` | Run limits, and the niches the scraper fills (with each niche's search queries) |
| `agents/run.sh` | Starts one agent headless; logs to `data/logs/` |
| `agents/launchd/`, `agents/install_schedule.sh` | The schedule (scraper 07:00, Eyes 07:30 and 14:00) |
| `db/migrations/0003_agents_clip_from_link.sql` | Columns the agents need (links, judge card, edit, post text) |
| `.github/workflows/supabase-keepalive.yml` | A daily ping so the free Supabase project does not pause |

## Guardrails

- **Rights first.** The scraper approves a source only from a recorded licence, with proof. A YouTube Creative Commons video is approved only when its channel is on your trusted list and it shows no sign of a re-upload; anything else is held for your review (`python -m scraper.review`), which no agent can run. The clipper refuses any source that is not approved, and so does the database.
- **You approve every clip.** Clips are created `pending`, and the database refuses anything else. No agent can approve, assign or post.
- **No deletes.** The database code has no delete function at all.
- **Only their own commands.** `agents/run.sh` starts Claude with `--permission-mode dontAsk`, so each agent may only run `uv run python -m <its tool> ...`. Anything else is refused without asking. The clipper may also read files under `data/`.
- **Nothing is downloaded.** Sources are links, and ffmpeg reads only the seconds it needs. For YouTube, yt-dlp is asked for the links once per approved source, right before clipping, from the Mac only.
- **Plan limits.** Each clipped source costs three Claude calls: screen, judge and edit, each on Opus 5.5 at medium effort (`models.yaml`). The clipper does at most `max_jobs_per_run` sources per run. If Claude's usage limit is hit, the run stops.
- **Retries.** Failures a retry can help (a network error, a render error, Claude's limit, Ollama down) go back in the queue at the start of the next run, up to `max_attempts`. Failures it can't help are not retried: the source is not approved, the video has no usable English captions, it was removed, or the captions belong to a different cut of the video. If YouTube asks yt-dlp to confirm it is not a bot, the run stops and retries next time. The edit is saved before rendering, so a render retry costs no model calls.

## Running by hand

```bash
agents/run.sh scraper
```

```bash
agents/run.sh eyes
```

The agents' commands on their own (each prints JSON):

```bash
uv run python -m scraper.agent discover science_space
```

```bash
uv run python -m clipper.agent check
```

Add a video by its links, for example a clipping-program video or a Creative Commons talk. If `--rights approved` is given with proof, it is queued for the clipper:

```bash
uv run python -m scraper.agent add --page-url URL --media-url VIDEO_LINK --captions-url CAPTIONS_LINK --title "..." --creator "..." --niche science_space --licence cc-by --rights approved --rights-proof "CC BY 4.0 shown on the page"
```

Dry run without Supabase: prefix any of these with `CLIPPING_DB=local`. The data then goes to `data/local_db.json` instead.

## Turning the schedule on

```bash
agents/install_schedule.sh
```

To take it off again, run `agents/install_schedule.sh remove`. launchd runs a missed job when the Mac wakes, but not while it is shut down. To wake the Mac before the morning run, use `sudo pmset repeat wakeorpoweron MTWRFSU 06:55:00`.

## Adding a niche or a provider

Add the niche under `scraper.niches` in `agents/config.yaml`, with a provider and its queries. The niche must have a profile in `clipper/prompts/niches/`.

YouTube Creative Commons is the only provider so far. It needs a YouTube Data API v3 key (YOUTUBE_API_KEY in .env, created by hand in Google Cloud) and the channels you trust in `agents/trusted_channels.yaml`. Other providers need a way to get captions and a readable stream:

- Clipping-program campaign videos are added by hand with `scraper.agent add` (a YouTube page link is enough).
- Videos without captions need Whisper, whose model is a download.
