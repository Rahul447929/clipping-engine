# clipper

Phase 3: the clipping agent (`.claude/agents/clipper.md`, commands in `agent.py`). See `agents/README.md` for how the agents run.

Turns approved sources into short vertical clips waiting for review. The pipeline is `pipeline.py`, and the prompt library, judge rubric and edit styles are in `prompts/`.

- **Input:** a source's direct video link and its captions (SRT or WebVTT), read into memory. The source video is never saved; ffmpeg reads only the seconds it needs.
- **Captions check:** captions that end long after the video (another cut of it), or that hold almost no speech, are refused before any model call. mlx-whisper comes later, for sources without usable captions.
- **First set:** the local Llama model proposes 10 or more candidate clips with the prompt library.
- **Judge:** Claude screens the candidates (when there are more than 20), then judges every one against the Shorts and Reels rubric, at effort high. It keeps the best: up to 5, and only those above the bar.
- **Edit:** Claude writes each kept clip's hook, story layer (context beats and a takeaway), motion, captions and titles.
- **Render:** ffmpeg cuts and encodes, MediaPipe + OpenCV reframe to 9:16, and ASS word-by-word captions are burned in. The edit is saved before rendering, so a failed render can be retried without model calls.
- **Output:** `clips` rows with `approval_status = 'pending'` only, carrying the judge's card, the edit and the post text. The database rejects clips from sources that aren't approved.
- **Never posts.**
- Claims work with `claim_next_job('clip')` and logs every run to `agent_runs`. Runs on the Mac, scheduled by launchd at 07:30 and 14:00.
