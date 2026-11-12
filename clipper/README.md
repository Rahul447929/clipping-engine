# clipper

Phase 3: the clipping agent.

Turns approved sources into short vertical clips waiting for review.

- Transcription: mlx-whisper with word-level timestamps.
- Moment picking: Llama shortlists about 15 moments, then Claude picks the best 5 and writes hooks and captions.
- Cutting and encoding: ffmpeg. Reframing to 9:16: MediaPipe + OpenCV. Captions: ASS word-by-word, burned in with ffmpeg.
- Creates `clips` rows with `approval_status = 'pending'` only. The database rejects clips from non-approved sources.
- **Never posts.** Deletes the long source video from local disk once it has been clipped.
- Claims work with `claim_next_job('clip')` and logs every run to `agent_runs`.
- Runs on the Mac, scheduled by launchd.
