# clipper

Phase 3: **Eyes**, the clipping agent (`.claude/agents/eyes.md`, commands in `agent.py`). See `agents/README.md` for how the agents run.

Turns approved sources into short vertical clips waiting for review. The pipeline is `pipeline.py`, and the prompt library, judge rubric and edit styles are in `prompts/`.

- **Input:** a source's direct video link and its captions (SRT or WebVTT), read into memory. The source video is never saved; ffmpeg reads only the seconds it needs.
- **Captions check:** captions that end long after the video (another cut of it), or that hold almost no speech, are refused before any model call. mlx-whisper comes later, for sources without usable captions.
- **First set:** the local Llama model reads the whole transcript twice, from two angles (the genre playbook, then the niche lens's hooks, sends and saves, with the audience's pain points and the seven content lines), and proposes 10 or more candidate clips; moments both passes find rank higher.
- **Judge:** Claude screens the candidates (when there are more than 20), then judges every one against the Shorts and Reels rubric (Opus 5.5 at medium effort, set in `models.yaml`). It keeps the best: up to 5, and only those above the bar.
- **Edit:** Claude writes each kept clip's hook, story layer (context beats and a takeaway), motion, captions and titles, plus two alternate hook cards and two alternate closing questions for re-posts and tests (saved in `post.json`).
- **Render:** ffmpeg cuts and encodes, MediaPipe + OpenCV reframe to 9:16, and ASS word-by-word captions are burned in. The edit is saved before rendering, so a failed render can be retried without model calls.
- **Output:** `clips` rows with `approval_status = 'pending'` only, carrying the judge's card, the edit and the post text. The database rejects clips from sources that aren't approved.
- **Never posts.**
- Claims work with `claim_next_job('clip')` and logs every run to `agent_runs`. Runs on the Mac, scheduled by launchd at 07:30 and 14:00.

## Clip one link by hand

```bash
uv run python -m clipper.clip "https://www.youtube.com/watch?v=VIDEO_ID" --niche comedy_entertainment
```

Or use the Eyes control page: `uv run python -m clipper.app`, then http://localhost:8765. Pasting a link (here or on the page) is your confirmation that the video may be clipped; the run records it as the rights proof.

- `--niche` takes a niche id from `prompts/niches/`, or a plain description ("vintage car restoration for US fans"): Claude then drafts a profile for it first and saves it.
- `--campaign` and `--campaign-rules` (a file or the text) put a campaign's brief into the editor's instructions. Optional: `--licence cc-by` for a Creative Commons video (so the credit line names the licence) and `--proof` to record something more specific than your confirmation.
- A direct video link also needs `--captions` and `--title`.
- The finished clips land in `data/clips/<title>-<id>/`, pending your approval; the command prints each clip's rank, totals, hook card, title and the alternates.
