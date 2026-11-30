# Extracting an "edit recipe" from a reference short and applying it to new footage (free tools, Mac M2 8 GB)

Research date: 23 November 2026. Scope: measure a reference Short/Reel's edit, turn it into the clipper's JSON edit specification, and check that the result matches. Sources dated 2024-2026 unless marked **[older]**.

Local facts checked on this Mac during the research (no downloads made):
- Installed and usable now: ffmpeg 9.0.2 (with `scdet`, `select`, `ebur128`, `silencedetect`, `astats`, `blackdetect`, `freezedetect`, `cropdetect`, `mestimate`, `vmafmotion`, `siti`, `signature`, `ssim`, `psnr`, `libvmaf`), Tesseract 5.5.4 (Homebrew), OpenCV contrib 5.1, MediaPipe, NumPy and Pillow in the project venv, Ollama with `llama3.2:3b` (2.0 GB). The Mac has 8 GB (`hw.memsize` 8589934592).
- **Not** installed: PySceneDetect, librosa, aubio, PyObjC Vision / ocrmac, PyTorch, TransNetV2, any vision-language model. ffmpeg's `drawtext` filter is missing from this build (no freetype).
- The renderer's spec already exposes the knobs a recipe has to fill: caption styles (`words_per_chunk` range, `uppercase`, `max_chars_per_line`, `max_lines`, `font`, `highlight_color`, `emphasis_color`, box and speaker colours) in `clipper/captions.py`; `motion.camera` (`static`, `push_in` = +6 % over the clip, `zoom_cuts` = every other jump-cut piece +8 %), `punch_in.scale` (default 1.15) and `punch_in_lines`, `motion.impact` (`zoom` = +15 %, `shake` = 0.35 s, 12 px), `motion.text` (`fade`, `slam`) and named grades (`none`, `clean`, `warm`, `cool`, `cinematic`, `punchy`) in `clipper/render.py`; segment timing (cold open, silence trimming, minimum 0.3 s piece) in `clipper/timeline.py`.

## 1. Measuring structure: cuts, cuts per second, hook timing, length, payoff

### Takeaway
Cut detection is the most mature measurement: ffmpeg's built-in `scdet` (already installed, no model) or PySceneDetect's `AdaptiveDetector` (pip, no model) are good enough for a first version, with TransNetV2 as an optional upgrade that needs PyTorch. Short-form video is the hard case for every detector (AdaptiveDetector F1 drops from 92 on BBC documentary footage to 74 on the AutoShot short-video set), so cut counts from a reference should be treated as ±15-25 % estimates, not exact. Hook timing and payoff position come from combining cut times, first on-screen text, and an LLM pass over the transcript, expressed as fractions of the duration.

### Cited Findings
- PySceneDetect's own benchmark (v0.7 defaults, frame-exact tolerance) on hard cuts: **AdaptiveDetector** F1 91.59 on BBC Planet Earth (recall 87.12, precision 96.55), **73.86 on AutoShot** (recall 70.59, precision 77.46; 3.52 s per video), and 55.75 on ClipShots (recall 85.97, precision only 41.25). ContentDetector scores 86.69 / 69.26 / 55.84 on the same sets; HashDetector and HistogramDetector are faster but less accurate. For **fades**, HistogramDetector is best (F1 75.33 on ClipShots) while Adaptive/Content miss most fades (recall 13.65 / 26.03). — [PySceneDetect benchmark](https://github.com/Breakthrough/PySceneDetect/tree/main/benchmark)
- The page's timings are "mean wall-clock seconds per video"; it does not name the hardware. — [PySceneDetect benchmark](https://github.com/Breakthrough/PySceneDetect/tree/main/benchmark)
- TransNetV2 (a learned shot-transition network, 2020 **[older]**) re-evaluated on public sets: F1 77.9 on ClipShots, 96.2 on BBC Planet Earth, 93.9 on RAI. Its paper counts detections within two frames of the ground truth and uses a 0.9 threshold. — [TransNetV2 repo re-evaluation](https://github.com/jebin2/TransNetV2); [TransNet V2 paper](https://arxiv.org/pdf/2008.04838)
- AutoShot (CVPR 2023 workshop **[older]**) built a short-video shot-boundary dataset (SHOT) and reports F1 4.2 points above TransNetV2 on it, and about 1 point better on ClipShots, BBC and RAI. It describes PySceneDetect as a pre-deep-learning tool based on frame-to-frame HSV changes. — [AutoShot paper](https://arxiv.org/abs/2304.06116v1); [AutoShot repo](https://github.com/wentaozhu/AutoShot)
- `transnetv2-pytorch` is pip-installable; CPU works everywhere, device auto-selection prefers CUDA, then CPU, then MPS; the package notes MPS is about 3x faster than CPU but less accurate, and MPS and CPU can return different scene counts on the same video. No CPU frames-per-second figure was published. — [transnetv2-pytorch on PyPI](https://pypi.org/project/transnetv2-pytorch/)
- **Measured on this M2 (8 GB)**: on a synthetic 30 s, 1080x1920, 30 fps H.264 file with a hard cut every 1.5 s, `ffmpeg -vf scdet=threshold=10` found all 19 cuts at the exact times, in **1.28 s wall clock (7.5 s CPU across cores) with 115 MB peak memory**. Scaling to 180 px wide before `scdet` gave the same 19 cuts in the same 1.27 s, so the run is decode-bound. Synthetic pattern cuts are far easier than real jump cuts; this measures cost, not accuracy. — local test (scratchpad), ffmpeg 9.0.2
- A 2025 agentic editing study found that its LLM index "emphasizes plot, character, and affect, not stylistic elements such as cinematography or rhythm", and users complained the pacing could be wrong (P6, P7, P14). That is, transcript-only LLM pipelines do not capture pacing; it has to be measured from the video. — [Prompt-Driven Agentic Video Editing, arXiv 2509.16811](https://arxiv.org/html/2509.16811v2)
- A commercial "copy style" tool (Sparki) describes the same structural measurements: how long shots stay on screen, where jump cuts fall, and how quickly the opening reaches its first payoff. — [Sparki Copy Style](https://sparki.io/features/copy-style)

### Inferences
- **Recommended cut detector order:** (1) ffmpeg `scdet` on a 360 px-wide downscale, already installed, ~1-2 s per 30-60 s Short when local (network-bound when streamed); (2) PySceneDetect `AdaptiveDetector` + `HistogramDetector` (for fades), pip install without model weights; (3) TransNetV2 only if the first two disagree badly on hand-labelled references, because it needs PyTorch (a large install, size not verified here) plus weights.
- **Calibrate on 10 hand-labelled references per niche.** Scrub each reference once, note the true cut times, and pick the `scdet` threshold per niche. Talking-head Shorts are full of jump cuts within the same framing and digital punch-ins that a content detector either misses or counts as cuts; a calibration set is the only way to know which.
- **Separate "cut" from "punch-in".** A frame difference spike with the same face identity and a face-box size jump of 10-30 % is a punch-in (zoom cut), not a new shot (see section 3). This matters because the renderer models them separately (`zoom_cuts`, `punch_in.scale`).
- **Structure metrics to compute from cut times:** duration; shot count; cuts per second overall; median and 10th/90th percentile shot length; cuts per second in the first 3 s versus the rest (hook pace versus body pace); time of the first cut; and a pacing curve (cuts per second in 10 equal slices of the clip, so it transfers across lengths).
- **Hook timing:** the earliest of first cut, first on-screen text, first spoken word, and first big motion event; plus a flag for a cold open (the first line also appears later in the transcript, which the timeline module already supports as `cold_open`).
- **Payoff position:** transcribe (the reference's captions if accessible, else on-screen caption OCR from section 2, else mlx-whisper later) and ask Claude, not Llama 3B, to label hook / setup / turn / payoff / call-to-action lines with timestamps; store the payoff as a fraction of duration (for example 0.78). Llama 3.2 3B can do a first pass, but the project's own model split already reserves judgement for Claude.

### Gaps
- No published F1 for ffmpeg `scdet` on a short-video benchmark was found; its accuracy here is an assumption until checked against hand labels.
- No CPU throughput figure for TransNetV2 on Apple Silicon was found, and the PyTorch download size was not checked.
- No source gives typical cut rates or payoff positions for top-performing Shorts by niche; those have to come from the project's own measurements of references.

## 2. On-screen text and captions: detect, read, position, words per caption, case, colour, timing

### Takeaway
Apple's Vision framework (through `ocrmac`, which uses the OS's built-in models, so no model download) is the best fit on a Mac: about 0.13-0.21 s per image on an M3 Max, with confidences and normalised bounding boxes. Tesseract is installed but read nothing from a stylised caption (yellow fill, black stroke, busy background) until the caption fill was colour-masked. Sample the caption band at 4-10 fps, OCR only frames whose band pixels changed, and turn the stream of readings into caption events (text, start, end, box, colours).

### Cited Findings
- `ocrmac` (`pip install ocrmac`) wraps Apple Vision; returns `(text, confidence, bounding box)` per item with box values normalised 0-1; recognition levels `fast` and `accurate`; an optional `framework="livetext"` (macOS Sonoma+) that the README calls stronger than VisionKit OCR, but with no confidence scores (always 1); `unit='line'` returns lines instead of tokens. Timings on an M3 Max MacBook Pro: **accurate 207 ms, fast 131 ms, livetext 174 ms per image**. Runs only on macOS 10.15+. — [ocrmac README](https://github.com/straussmaximilian/ocrmac)
- The ocrmac maintainer says Tesseract never gave great results for them and EasyOCR was good but slow on CPU; an OCRmyPDF plugin author describes Apple's OCR as more accurate and faster than other on-device engines such as Tesseract. Both are practitioner opinions, not benchmarks. — [ocrmac README](https://github.com/straussmaximilian/ocrmac); [OCRmyPDF-AppleOCR](https://github.com/mkyt/OCRmyPDF-AppleOCR)
- An informal comparison found Tesseract, EasyOCR and PaddleOCR equally accurate on clean printed text, with Tesseract fastest and lightest, while PaddleOCR did best on rotated, noisy or low-resolution images without preprocessing; the author says it is not a benchmark. — [Nutrient: EasyOCR vs Tesseract](https://www.nutrient.io/blog/easyocr-vs-tesseract-python/)
- **Measured on this M2**: Tesseract 5.5.4 on a 1080x1920 frame with a burned-in caption (Arial Black 88 px, yellow fill, 8 px black stroke, over a busy test pattern) returned **no text** on the full frame (0.32 s) and garbage on a cropped 1080x400 caption band (0.08 s). After masking the band to bright yellow/white pixels with OpenCV HSV thresholds and inverting, Tesseract read the visible words correctly in 0.10 s (the test caption ran past the frame edges, so only the visible part could be read). — local test (scratchpad)
- Claude's vision documentation warns that images under 200 px and low-quality images cause mistakes, and that its coordinates are approximate. — [Claude vision docs](https://platform.claude.com/docs/en/build-with-claude/vision)

### Inferences
- **Engine choice:** Apple Vision via `ocrmac` first (small pip install of `ocrmac` plus PyObjC, no model weights; needs the owner's OK as a download). Tesseract as the already-installed fallback, but only after colour masking. Skip PaddleOCR (needs the PaddlePaddle framework, heavy) and EasyOCR (needs PyTorch plus detection and recognition weights) unless Vision fails on a niche's fonts.
- **Sampling plan (cheap):** downscale to 540x960, sample at 4 fps, and OCR a frame only when the mean absolute difference in the caption band since the last OCR exceeds a threshold. A 45 s reference is about 180 sampled frames; at roughly 0.1-0.2 s per OCR call (Vision on M2 is likely somewhat slower than the M3 Max figure), with change-gating cutting calls by half or more, OCR costs roughly 10-40 s per reference.
- **From readings to caption events:** merge consecutive readings with the same normalised text into one event (start = first frame seen, end = last frame seen + one sample interval; precision is ±1 sample, so 0.25 s at 4 fps; re-sample at 15 fps around changes if word-level timing matters).
- **What to measure per event:**
  - words per caption (token count) → `words_per_chunk` range (10th-90th percentile);
  - lines per caption and characters per line → `max_lines`, `max_chars_per_line`;
  - case: share of letters upper-case → `uppercase` true when above about 0.9;
  - position: box centre y as a fraction of frame height (captions usually sit in one band; story text and hook cards sit elsewhere) and box height as a fraction of frame height (font size);
  - colours: k-means (k = 3) on pixels inside the box gives fill, stroke/outline and background; a word whose fill differs from the others in the same event is the active-word highlight → `highlight_color`; a box-like solid background → caption box style;
  - word-by-word versus phrase captions: whether the text grows word by word inside one event (karaoke) or swaps whole chunks;
  - text classes: caption (bottom-centre band, changes every 0.3-2 s), hook/title card (top band, first 1-3 s), persistent labels or watermarks (same text for most of the clip; exclude these).
- **Separating story text from speech captions:** compare OCR text with the transcript (if available); text not in the speech is story/overlay text → maps to the hook card and timed story text in the spec.
- **Font identification** is not reliable with OCR; classify only weight (heavy/regular), serif or not, and outline or not, from the crops (Claude can judge this from a crop image; see section 5), then map to the nearest font already in `clipper/fonts`.

### Gaps
- No head-to-head accuracy benchmark of Apple Vision versus Tesseract versus PaddleOCR on stylised social-video captions was found; the local test is one synthetic frame.
- Apple Vision speed on an M2 8 GB was not measured (ocrmac not installed, to avoid an unapproved download).
- Whether LiveText mode returns per-word boxes usable for highlight-colour detection was not confirmed.

## 3. Motion: punch-ins, zooms, speed ramps, b-roll versus talking head, split screen and layout

### Takeaway
Use classic signal processing, not vision-language models, for motion: the CVPR 2025 VEU-Bench shows even GPT-4o recognises camera motion only 35 % of the time and shot speed 33 %, and 7B open models are lower. For talking-head Shorts the cheapest reliable punch-in signal is the MediaPipe face box (already installed): a sudden jump in face height with no shot change is a punch-in, a slow steady growth is a push-in. Optical-flow similarity transforms (OpenCV) cover zooms on non-face footage; luminance spikes catch flashes; jitter in the estimated translation catches shakes.

### Cited Findings
- VEU-Bench (CVPR 2025) recognition accuracy: **Shot Motion** (camera movement) GPT-4o 35.2 %, Gemini-1.5-Pro 36.3 %, Qwen2-VL-7B 27.0 %, LLaVA-OV-7B 20.6 %; **Shot Speed** 32-36 % for all models. The authors attribute weak motion and speed results to uniform frame sampling, which limits perceiving speed, and note some models do worse than random guessing. — [VEU-Bench](https://arxiv.org/html/2504.17828v1)
- On the same benchmark, static per-frame attributes are much easier: **Shot Subject** 71-80 %, **Shot Type** 62-83 %, **Shot Location** 85-90 %, **Shot Size** 22-63 % (GPT-4o 63.3 %). — [VEU-Bench](https://arxiv.org/html/2504.17828v1)
- Frey et al. transfer an edited video's style to new raw footage by considering "framing, content type, playback speed, and lighting of each input video segment", tested on real videos totalling 3,872 shots with a user survey (CVPR 2021 AI for Content Creation workshop **[older]**). — [Automatic Non-Linear Video Editing Transfer, arXiv 2105.06988](https://arxiv.org/abs/2105.06988)
- Sparki's reference-copy feature treats whip pans, dissolves, punch-ins and speed changes as editing rules and notes where b-roll covers the main shot. — [Sparki Copy Style](https://sparki.io/features/copy-style)
- ffmpeg on this Mac includes `mestimate` (motion vectors), `vmafmotion` (a motion score), `siti` (spatial and temporal information per frame), `freezedetect`, `blackdetect` and `cropdetect` (letterbox bars). — local check, `ffmpeg -filters`

### Inferences
- **Face-box track (talking head).** Run MediaPipe face detection at 5-10 fps on a 360-540 px downscale. Per shot: face present share; median face-box height ÷ frame height (framing tightness, roughly maps to shot size); centre x/y (where the subject sits). Inside one shot, a step change in face height of more than ~8 % between two samples = punch-in or zoom cut (scale ratio = the punch scale → `punch_in.scale`); a monotonic rise over the shot = push-in (`motion.camera = push_in`); alternating sizes on successive jump cuts = `zoom_cuts`. This reuses the installed detector and costs a few seconds per reference.
- **Optical-flow zoom estimate (any footage).** Track corners (Shi-Tomasi + Lucas-Kanade in OpenCV) between consecutive sampled frames and fit a 4-degree-of-freedom similarity transform (rotation, uniform scale, translation) with RANSAC (`cv2.estimateAffinePartial2D`). Scale above 1 per frame = zooming in; a one-frame scale jump of 1.1-1.3 = digital punch-in; high-frequency translation jitter of a few pixels for 0.2-0.5 s = shake; consistent translation = pan. (Standard OpenCV technique; the OpenCV docs page could not be fetched during this research, so treat the function details as unverified here.)
- **Flash and impact frames:** per-frame mean luma from ffmpeg `signalstats` (YAVG) or OpenCV; a jump of more than ~40 % for 1-4 frames then back = white flash. Check whether flashes coincide with cuts, beats or emphasis words (alignment is the recipe, not the count alone).
- **Speed ramps:** hard to detect reliably. Signals: optical-flow magnitude accelerating sharply inside one shot while audio continues normally, or duplicated/blended frames (ffmpeg `mpdecimate` counts near-duplicates; slow motion from frame interpolation shows soft, blended frames). Treat as low-confidence and rare in talk-driven niches.
- **B-roll versus talking head:** per shot, talking head = face present in more than 60 % of samples and face height above about 12 % of frame height; otherwise b-roll. B-roll share of duration and the median b-roll insert length are recipe fields. The VLM can label b-roll type (screen recording, stock footage, archival photo, text slide) on one frame per b-roll shot, since subject/type/location recognition is 60-90 % accurate on VEU-Bench.
- **Layout detection (per shot, from 2-3 frames):**
  - blurred-background fill: centre region sharp, top/bottom bands with very low Laplacian variance and similar colours → `blurred background` (the renderer already has this mode);
  - letterbox: `cropdetect` finds black bars;
  - split screen: a strong horizontal (or vertical) edge spanning the full width near the middle that persists across frames, often with one face per half;
  - full-frame 9:16: none of the above.
  Confirm ambiguous cases with a VLM look at one frame.
- **Grade:** mean saturation, contrast (luma standard deviation), warmth (mean of R minus B in the midtones) and vignetting (corner versus centre luma) per reference, mapped to the nearest named grade in `render.GRADES` (`clean`, `warm`, `cool`, `cinematic`, `punchy`). This is a nearest-neighbour choice, not a colour transfer.

### Gaps
- No published accuracy figures were found for face-box or optical-flow punch-in detection on social video; thresholds above are starting points to tune on labelled references.
- No free tool was found that detects speed ramps reliably.

## 4. Sound: music, beats, loudness, sound effects, voice versus music, cuts on beats

### Takeaway
Loudness is free and exact with ffmpeg `ebur128` (installed). Music presence needs a speech/music segmenter (inaSpeechSegmenter, YAMNet or PANNs; all need TensorFlow or PyTorch, so a download). Beat tracking is available from librosa (no model, already used by a 2025 agentic editor for beat detection) or Beat This! (ISMIR 2024, MIT licence, small model 8.1 MB, needs PyTorch). Whether cuts sit on beats is a simple statistic once both cut and beat times exist, but it only matters if the project adds music, which needs a free, licence-clear music source.

### Cited Findings
- **Measured on this M2:** `ffmpeg -af ebur128` reports integrated loudness (I, LUFS), threshold and loudness range in one pass (on the synthetic tone: -21.8 LUFS). — local test
- Beat This! (Foscarin, Schlüter, Widmer, ISMIR 2024): `pip install beat-this` after PyTorch 2.0+; outputs beats and downbeats; main checkpoints about 78 MB each, **small checkpoints about 8.1 MB**; runs on CPU (`--gpu=-1`) or CUDA; MPS not mentioned; MIT licence for code and weights; no speed figures given; optional madmom DBN post-processing. — [beat_this repo](https://github.com/CPJKU/beat_this); [Beat This! paper page](https://huggingface.co/papers/2407.21658.md)
- A 2026 crowdsourced benchmark (GlobalTap) found paired excerpt-level tests favoured madmom over Beat This! on all five metrics against its tapping consensus (preprint). — [GlobalTap, arXiv 2611.11137](https://arxiv.org/pdf/2611.11137)
- An older study (Istvanek, 2021 **[older]**, string quartets) found librosa best at global tempo, while madmom's RNN gave a better representation of rhythmic structure and detected more individual beats. — reported in a search-result summary alongside the [Rochester project report](https://hajim.rochester.edu/ece/sites/zduan/teaching/ece477/projects/2024/JiajunWu_SebastianXu_ProjectReport.pdf); the original study was not fetched and the attribution is uncertain, so treat as weak evidence
- The 2025 Prompt-Driven Agentic Video Editing system used Librosa for beat detection alongside FFmpeg and MoviePy for rendering. — [arXiv 2509.16811](https://arxiv.org/html/2509.16811v2)
- AutoTransition (ECCV 2022 **[older]**) recommends transitions between shots from audio rhythm and video content, with a dataset built from publicly available editing templates. — [AutoTransition, arXiv 2207.13479](https://arxiv.org/pdf/2207.13479)
- inaSpeechSegmenter splits audio into speech, music and noise (singing counts as music); its README says it ranked first against six open-source VAD systems on a French TV/radio benchmark; it is TensorFlow-based and supports Python 3.7-3.12. YAMNet and PANNs are AudioSet taggers that need score thresholds to act as speech/music detectors; a 2025 paper ran all three on CPU only, without speed figures. — [inaSpeechSegmenter](https://github.com/ina-foss/inaSpeechSegmenter); [arXiv 2510.08078](https://arxiv.org/pdf/2510.08078)
- A 2026 creator study found creators adapting style and rhythm from references; one participant wanted beats aligned to the music as in the reference. — [Rewriting Video, arXiv 2601.08565](https://arxiv.org/pdf/2601.08565)

### Inferences
- **Per-reference audio fields:** integrated loudness and loudness range (`ebur128`); share of duration with music under speech; music-to-voice level difference (loudness of music-only stretches versus speech stretches, or of separated stems if a separator is ever added); silence share (`silencedetect`, which also measures how aggressively pauses were trimmed); beats per minute; share of cuts within ±60 ms of a beat; sound-effect rate.
- **Cuts on beats, with a chance baseline:** at 120 BPM (0.5 s beat period) a randomly placed cut lands within ±60 ms of a beat about 24 % of the time (0.12 / 0.5). A reference is "beat-cut" only if its on-beat share is well above that (for example above 60 %). Without the baseline the statistic misleads.
- **Speech over music hurts beat tracking.** Run beat tracking only on stretches the segmenter marks as music-dominant, or skip it for talk-heavy niches where music is a quiet bed.
- **Sound effects (whooshes, hits, risers):** onset detection (librosa or aubio) finds sharp transients; a transient within ±80 ms of a cut, flash or text pop that is not on the beat grid is likely an effect. AudioSet taggers (YAMNet/PANNs) have effect-like classes and could label them, but that adds TensorFlow or PyTorch.
- **Cheapest path:** `ebur128` + `silencedetect` + `astats` now (installed); add librosa (pip, no model weights) for beats and onsets; add a segmenter only if music turns out to matter for the niches. Beat This! small (8.1 MB) is the upgrade if librosa's beats are poor, but it pulls in PyTorch.
- **Project fit:** the renderer has no music track today. Copying a reference's music use needs a free licence-clear music library (a ₹0 constraint and a rights question), so record music fields in the recipe but treat them as advisory until DECISIONS.md covers music.

### Gaps
- No direct benchmark of librosa versus Beat This! was found; no CPU or M2 speed figures for either.
- Download sizes of librosa's dependency chain, PyTorch (for Beat This! or TransNetV2) and TensorFlow (for inaSpeechSegmenter/YAMNet) were not verified.
- No source gives typical music-to-voice levels or loudness targets for top Shorts/Reels.

## 5. Vision-language analysis of sampled frames on 8 GB

### Takeaway
Claude reading frame images inside Claude Code headless is the strongest option and costs no money on the existing plan (it uses plan quota): a 540x960 frame is about 700 visual tokens, and a 3x4 contact sheet of 12 frames fits in one image. Local options that fit beside the 2 GB Llama on 8 GB are Qwen3-VL 2B (1.9 GB) or 4B (3.3 GB), Qwen2.5-VL 3B (about 3-4.4 GB with context) and Moondream 2 (about 2 GB), but only one model can be loaded at a time. Use any VLM only for static per-frame judgements (layout, text style, b-roll type, framing); benchmark evidence shows all VLMs, including GPT-4o, are poor at cuts, transitions, camera motion and speed.

### Cited Findings
- Claude image cost: each 28x28 patch is one visual token, so an image costs ⌈width/28⌉ × ⌈height/28⌉ tokens. Standard tier (older models): long edge up to 1,568 px and 1,568 tokens; high-resolution tier (Claude 4.7 and later): long edge 2,576 px and 4,784 tokens. Larger images are downscaled. Over 20 images in one request, each must be at most 3,000 px per side (or keep to 20 or fewer). Up to 600 images per API request. — [Claude vision docs](https://platform.claude.com/docs/en/build-with-claude/vision)
- Claude vision limitations: approximate coordinates, approximate counts, mistakes on low-quality, rotated or sub-200 px images. — [Claude vision docs](https://platform.claude.com/docs/en/build-with-claude/vision)
- VEU-Bench recognition accuracy for editing elements (CVPR 2025): Cut Type GPT-4o 42.4 %, Gemini-1.5-Pro 32.1 %, Qwen2-VL-7B 16.2 %; Transition 25-51 %; Shot Motion 20-36 %; Shot Speed 32-36 %; but Shot Location 85-90 %, Shot Subject 71-80 %, Shot Type 62-83 %, Shot Angle 36-60 %. Overall open-ended scores are below 2 out of 5 on average. The authors' fine-tuned model (Oscars) beats open-source models by over 28.3 % accuracy. — [VEU-Bench](https://arxiv.org/html/2504.17828v1); [CVPR 2025 version](https://openaccess.thecvf.com/content/CVPR2025/html/Li_VEU-Bench_Towards_Comprehensive_Understanding_of_Video_Editing_CVPR_2025_paper.html)
- A 2026 follow-up (VEBench) notes VEU-Bench clips average only 6.22 s. — [VEBench, arXiv 2605.03276](https://arxiv.org/pdf/2605.03276)
- Ollama `qwen3-vl` downloads: **2b 1.9 GB** (q4_K_M; q8_0 2.7 GB), **4b 3.3 GB** (q4_K_M; q8_0 5.1 GB), 8b 6.2 GB; all list a 256K context window and text+image input; the default 2b/4b tags appear to point at the "thinking" builds. — [Ollama qwen3-vl tags](https://ollama.com/library/qwen3-vl/tags)
- Qwen2.5-VL 3B on an 8 GB M1: about 3.05 GB of Q4_K_M weights and about 4.4 GB total at 4k context (a calculator estimate, labelled as such). — [localmodel-run estimate](https://localmodel-run.pages.dev/can-i-run/qwen2.5-vl-3b/apple-m1-8gb)
- Moondream 2 is put at about 2-3 GB unified memory and "very fast" on an 8 GB M1 (blog guide, unverified). — [contracollective guide](https://contracollective.com/blog/local-vision-llm-apple-silicon-mlx-qwen-vl-moondream-2026); [insiderllm guide](https://insiderllm.com/guides/vision-models-locally/)
- In a small chess-piece identification test, SmolVLM got 2 of 7 pieces right versus 5 of 7 for Qwen2.5-VL 3B (single anecdotal test). — [Trelis: top vision models 2025](https://trelis.substack.com/p/top-vision-models-2025)
- A June 2026 benchmark found MLX faster than other runtimes for Qwen-family vision models, but it tested M4 Pro and M5 Pro machines, not 8 GB ones. — [on-device LLM benchmark 2026](https://yegor-dev.netlify.app/blog/on-device-llm-benchmark-2026/)
- A September 2026 Bertelsmann study used **Claude Code as the agent** for trailer editing (with Gemini as the VLM), working from structured text metadata and a frame-exact timeline; the trailer workflow ran 24 steps and about 50 API calls. — [Unified Agentic Video Editing, arXiv 2609.12769](https://arxiv.org/html/2609.12769v1)

### Inferences
- **Token arithmetic for Claude (from the formula):** a single 540x960 frame = 20 × 35 = 700 tokens; a 3x4 contact sheet of 12 frames at 270x480 each (1080x1920 total) = 39 × 69 = 2,691 tokens on the high-resolution tier, or downscaled to fit 1,568 tokens on the standard tier (small text may become illegible). Ten references × (one contact sheet + 4 caption crops at 540x200 ≈ 140 tokens each) ≈ 30-35k tokens: comfortable on the plan. Which tier applies depends on the model the headless agent uses (the agents run on Haiku; check the version).
- **What Claude should judge from frames (where VLMs are strong):** layout (full-frame, blurred background, split screen, letterbox, picture-in-picture); caption look from crops (weight, outline, box, highlight style, emoji use); hook-card style; b-roll type (screen recording, stock, archival, text slide); framing class (close-up, medium, wide); subject; overall look (bright/saturated, dark/cinematic). Give Claude the measured numbers alongside the images and ask it to confirm or correct labels, not to estimate timings.
- **What no VLM should measure:** cut counts, cut types, transitions, camera motion, speed ramps, beat alignment. These come from sections 1, 3 and 4.
- **Local VLM role:** optional, for volume (e.g., labelling every shot of every reference without spending Claude quota). Qwen3-VL 2B (1.9 GB) is the safest fit next to the 2 GB Llama; set Ollama to keep one model loaded at a time, since the two together plus OpenCV/ffmpeg leave little headroom on 8 GB. Each is a download needing the owner's approval. The Llama 3.2 vision model is 11B, too large for 8 GB (from prior knowledge, not re-checked here).
- **Frame selection:** one frame from the middle of each shot (from the cut list), plus the first frame, plus one frame per caption event for crops. This keeps image counts at 10-40 per reference.

### Gaps
- No measured memory or speed figures for Qwen3-VL 2B/4B or Moondream on an M2 8 GB were found; the figures above are download sizes or blog estimates.
- No benchmark compares Claude's frame judgements with small local VLMs on editing-style attributes specifically.

## 6. Research on automatic editing, style transfer, highlight detection and edit formats

### Takeaway
No published system does exactly "measure a reference Short's edit and re-apply it to new footage" with open tools; the closest are Frey et al. (2021, style transfer of framing/speed/lighting from an edited video) and a commercial tool (Sparki Copy Style) that re-places cuts around the new footage's sentences and actions instead of copying timestamps. LLM editing agents from 2024-2026 (LAVE, ExpressEdit, EditDuet, HIVE, Prompt-Driven Agentic Editing, the 2026 Bertelsmann study) all work by turning video into timestamped text, letting the LLM plan, and emitting a JSON or EDL-like timeline that a deterministic renderer executes; their stated weakness is pacing and rhythm, which is exactly what measurement must supply.

### Cited Findings
- **Frey et al., 2021 [older]**: extracts editing style from a professionally edited video and applies it to matched raw footage, considering framing, content type, playback speed and lighting per segment; evaluated on 3,872 shots plus a survey. — [arXiv 2105.06988](https://arxiv.org/abs/2105.06988)
- **AutoTransition, ECCV 2022 [older]**: learns which transition to use between shots from audio rhythm and visual content, trained on public editing templates. — [arXiv 2207.13479](https://arxiv.org/html/2207.13479v1)
- **LAVE (IUI 2024)**: an LLM plan-and-execute agent that interprets free-form language and performs editing actions over language descriptions of clips; its authors note the agent's feedback can push it to start a new brainstorm instead of refining, and propose a multi-agent design. — [LAVE project page](https://dgp.toronto.edu/~bryanw/lave); [arXiv 2402.10294](https://arxiv.org/abs/2402.10294v1)
- **ExpressEdit (IUI 2024)**: editing by natural language plus sketches on the frame, using computer vision and LLM components; an observational study with 10 novice editors found it helped them express edit ideas. — [arXiv 2403.17693](https://arxiv.org/html/2403.17693v1)
- **EditDuet (2025)**: two LLM agents, an Editor and a Critic, build an edit from a set of clips; requests can be phrased around editing style. — [arXiv 2509.10761](https://arxiv.org/pdf/2509.10761)
- **HIVE (2025)**: a "human-inspired" long-video-to-short-clip framework splitting editing into three LLM-friendly sub-tasks, with a released DramaAD dataset of reference advertisement edits for short dramas. — [arXiv 2507.02790](https://arxiv.org/html/2507.02790v1)
- **Prompt-Driven Agentic Video Editing (Sep 2025)**: serialises picked clips as a **JSON editing plan** with time ranges, visual justifications, narrative function and voiceover segments, plus a per-clip rendering mode; Gemini 2.0 Flash for comprehension, FFmpeg/MoviePy for rendering, Librosa for beats. In a 15-person study, task completion on the short-form highlight task differed across tools (Friedman χ²(2) = 9.8, p < .01), significantly better than OpusClip (p = .024) but not Descript (p = .169). Limitations: index ignores rhythm and cinematography, pacing complaints, no preview, scripted orchestration. — [arXiv 2509.16811](https://arxiv.org/html/2509.16811v2)
- **VEU-Bench (CVPR 2025)**: 10 editing dimensions (shot size, angle, location, subject, type, colour, motion, speed, cut, transition), 19 tasks, about 30,000 videos; VLMs are weak on inter-shot and temporal elements. — [arXiv 2504.17828](https://arxiv.org/html/2504.17828v1)
- **Rewriting Video (Jan 2026)**: a probe study with 12 creators found practices including b-roll variation and "reference-guided adaptation of style and rhythm". — [arXiv 2601.08565](https://arxiv.org/pdf/2601.08565)
- **Unified Agentic Video Editing (Sep 2026, Bertelsmann)**: agents reason over structured text metadata (timestamped scene/shot descriptions and transcripts), not raw video; previews (15/30/45 s) chosen with a full prompt were significantly more clickable than random picks (p < 0.001); outputs include start/end timestamps, a layered timeline of clips, music, voiceover and text, and a frame-exact timeline that normalises an EDL. Limitations: one TV show; long agentic chains risk cost, cascading errors and randomness; trailer pipeline still a fixed chain of scripts. — [arXiv 2609.12769](https://arxiv.org/html/2609.12769v1)
- **Sparki Copy Style (commercial)**: extracts shot length, jump-cut placement, time to first payoff, transitions and camera moves, caption timing and grouping, emphasis timing and b-roll timing; places new cuts around the new footage's actions and sentences rather than the reference's timestamps; applies a transition only where the new footage serves the same function; requires human review. No music, sound effects or filters mentioned. — [Sparki Copy Style](https://sparki.io/features/copy-style)
- **OpenTimelineIO**: an API and interchange format for editorial cut information, described as a modern EDL; references media externally; supports clips, timing, tracks, transitions, markers and metadata, with adapter plugins for other editorial formats. — [OpenTimelineIO docs](https://opentimelineio.readthedocs.io/en/latest/)
- Other 2026 preprints found by title only and **not checked**: VideoAgent (arXiv 2606.23327), CutClaw (2603.29664), DIRECT video mashups (2604.04875), WeVisCut (2610.38352), LumiVideo agentic colour grading (2604.02409). — [search results](https://arxiv.org/pdf/2606.23327)

### Inferences
- **What works:** (a) converting video to timestamped text and measured numbers, then letting the LLM plan; (b) a strict JSON plan that a deterministic renderer executes (the project already does this); (c) an editor-critic loop (EditDuet) maps onto the project's judge step; (d) anchoring cuts to the new footage's sentence and pause boundaries (Sparki, and the project's `timeline.py`) rather than copying reference timestamps.
- **What does not work:** asking a VLM to "watch" a reference and describe its pacing or transitions (VEU-Bench); transcript-only planning for pacing (the 2025 agentic paper's own limitation); long, fully autonomous agent chains without checks (the 2026 study's warning).
- **Highlight detection** (choosing which moments) is already covered by the project's Llama → Claude judge pipeline and its separate ranking research; the recipe should only steer length, hook type and payoff position, not replace the judge.
- **Edit format:** keep the project's JSON spec as the single source of truth for rendering. OTIO is useful only as an optional export for opening a render plan in an editor (e.g., to inspect a timeline by eye); EDL (CMX 3600) cannot carry captions, motion or effects, so it is not a fit as the main format.

### Gaps
- The full method and results of Frey et al. (which features, how matching works) were not retrieved; only the abstract.
- No open-source implementation of reference-to-new-footage edit transfer was found.
- The unverified 2026 preprints may contain closer prior art.

## 7. Representing the recipe so it transfers, and checking the result matches

### Takeaway
Store a recipe as a small JSON of **relative and distributional** measurements (fractions of duration, rates per 10 s, percentile ranges, alignment shares), aggregated over several top references per niche, never single-reference timestamps. The clipper's Claude edit step reads the recipe as constraints and fills the existing spec fields; then the same extractor re-measures our render and a per-feature tolerance check (plus a Claude side-by-side contact-sheet look) decides if it matches. No published similarity metric for "editing style" was found, so the check has to be the project's own.

### Cited Findings
- Sparki's tool places cuts around the new footage's actions and sentences, not the reference's timestamps, and applies a transition only where the new footage serves the same function. — [Sparki Copy Style](https://sparki.io/features/copy-style)
- The 2025 agentic editor's JSON plan carries each clip's narrative function and a rendering mode, not only time ranges. — [arXiv 2509.16811](https://arxiv.org/html/2509.16811v2)
- Users of that system reported pacing that could be wrong, showing that a plan without measured pacing constraints drifts. — [arXiv 2509.16811](https://arxiv.org/html/2509.16811v2)
- ffmpeg on this Mac includes the MPEG-7 `signature` filter (video fingerprints for near-duplicate detection) and `ssim`/`psnr`/`libvmaf`. — local check, `ffmpeg -filters`

### Inferences

#### Recipe schema (proposal, maps onto existing spec fields)
```json
{
  "niche": "...", "references": 8, "measured_with": "recipe-extractor v1",
  "length": {"p25_s": 24, "median_s": 31, "p75_s": 42},
  "pacing": {
    "shot_len_s": {"p10": 0.7, "median": 1.6, "p90": 3.4},
    "cuts_per_s_hook": 1.2, "cuts_per_s_body": 0.6,
    "curve_10_slices": [1.2, 0.9, 0.6, 0.6, 0.5, 0.6, 0.7, 0.8, 0.6, 0.4],
    "first_cut_s": 0.9, "cold_open_share": 0.5, "silence_trim": "tight"
  },
  "story": {"payoff_at_frac": 0.78, "hook_text_share": 0.9, "story_text_per_10s": 1.1},
  "captions": {
    "words_per_chunk": [1, 3], "max_lines": 2, "uppercase": true,
    "y_centre_frac": 0.62, "height_frac": 0.045, "karaoke": true,
    "fill": "#FFFFFF", "stroke": "#000000", "highlight": "#FFE600", "weight": "heavy"
  },
  "motion": {
    "camera": "zoom_cuts", "punch_ins_per_10s": 1.4, "punch_scale_median": 1.15,
    "shakes_per_10s": 0.3, "flashes_per_10s": 0.2, "impacts_on": "emphasis_word",
    "broll_share": 0.25, "layout": "blurred_background", "grade": "punchy"
  },
  "audio": {"lufs_i": -14, "music_bed": true, "music_minus_voice_db": -18,
            "on_beat_cut_share": 0.3, "sfx_per_cut": 0.4}
}
```
(Example values are placeholders, not measurements.) Fields map to the renderer as: `captions.*` → a caption style entry (`words_per_chunk`, `max_lines`, `uppercase`, colours, font); `motion.camera` → `motion.camera` (`static`/`push_in`/`zoom_cuts`); `punch_scale_median` → `punch_in.scale`; `punch_ins_per_10s` × clip length → how many `punch_in_lines` Claude picks; `shakes`/`flashes` → `motion.impact` and `impact_lines`; `grade` → a `GRADES` key; `pacing` → how hard `timeline.py` trims silence, minimum piece length and whether to use a cold open; `story.*` → hook card and timed story text count and placement. Fields the renderer cannot express today (music bed, sound effects, speed ramps, split screen) stay advisory and are worth logging as renderer gaps.

#### How it transfers to different content and length
- **Relative time only:** every timing is a fraction of duration or a rate per 10 s, so a 45 s recipe applies to a 28 s clip.
- **Snap to content:** Claude chooses cut, punch-in and impact moments from the new transcript (sentence ends, word gaps, emphasis words) to hit the target rates within ±20 %; it never copies reference timestamps.
- **Distributions across references, not one reference:** aggregate 5-10 top references per niche into percentiles, so one outlier does not define the style; keep the per-reference measurements for audit.
- **Beat alignment only when there is music:** use `on_beat_cut_share` only if a licensed music bed is added.
- **Text density, not text:** captions and story text follow the recipe's chunk size, case and frequency, but the words are always ours.

#### How to check the render matches
1. **Closed loop:** run the same extractor on our rendered clip (it is local, so this costs a few seconds plus OCR time) and compute a recipe for it.
2. **Per-feature tolerance:** pass if each key field falls inside the reference p25-p75 band (or within ±20 % for rates); report a match score = share of fields in band. For the pacing curve, compare our 10-slice curve with the reference median curve (mean absolute difference, or dynamic time warping if shapes are shifted). For shot lengths, compare distributions (e.g., Wasserstein/earth mover's distance). For colours, compare in CIELAB (ΔE under about 10 = visibly the same family). For caption position, compare `y_centre_frac` within ±0.05.
3. **Claude visual check:** one contact sheet of our clip next to one of the reference; ask Claude to list differences in layout, caption look and framing only (its strengths), not pacing.
4. **Not-a-copy check:** run ffmpeg `signature` between our render and the reference to confirm they are not near-duplicates (we copy the grammar, never the content).
5. **Outcome check later:** the only true test is performance; log the recipe id with each posted clip so Phase 5 analytics can compare views and retention by recipe.

#### End-to-end cost on the 8 GB M2 (estimates per 30-60 s reference)
| Step | Tool | Install / download | Time | Memory |
|---|---|---|---|---|
| Read video seconds from link | ffmpeg (installed) | none | network-bound | low |
| Cuts | ffmpeg `scdet` (installed); PySceneDetect optional | none / small pip | ~1-3 s (measured 1.3 s for 30 s 1080x1920 local) | ~115 MB measured |
| Faces, punch-ins, layout | MediaPipe + OpenCV (installed) | none | a few seconds at 5-10 fps sampling (not measured) | low hundreds of MB (not measured) |
| Captions and text | Apple Vision via ocrmac (pip, uses OS models) or Tesseract (installed, needs masking) | ocrmac small pip | ~10-40 s at 4 fps with change-gating (estimate from 0.1-0.2 s per call) | low |
| Loudness, silence | ffmpeg `ebur128`, `silencedetect` (installed) | none | ~1 s | low |
| Beats, onsets | librosa (pip, no weights); Beat This! small 8.1 MB + PyTorch | pip; PyTorch size not verified | seconds (not measured) | low to moderate |
| Music/speech | inaSpeechSegmenter / YAMNet / PANNs | TensorFlow or PyTorch plus weights (sizes not verified) | not measured | moderate |
| Labels from frames | Claude in Claude Code (plan quota) or Qwen3-VL 2B (1.9 GB) / 4B (3.3 GB) | none / Ollama download | Claude: one call; local: not measured | Claude: none locally; local VLM: about 2-4.5 GB, one model at a time |
| Payoff, hook lines | Claude (headless) from transcript or OCR text | none | one call | none locally |

### Gaps
- No published, validated metric for "editing style similarity" between two videos was found; the tolerance-band method above is a design proposal.
- **Access and rights for reference videos are unresolved and need a DECISIONS.md entry before building:** HARD RULE 1 says never download or process a source unless approved, and yt-dlp is reserved for approved sources. Reference videos are third-party and are not clipping sources, so the owner must decide whether streaming them for measurement only (nothing saved except derived numbers and a few temporary downscaled frames that are deleted after Claude reads them) is allowed, and how that fits YouTube's and Instagram's terms. Whether Instagram's official API gives any access to other accounts' Reels media for analysis was not researched.
- Whether the derived recipe should be per niche, per format (talking head versus b-roll montage), or per reference was not settled by any source; aggregating per niche and format is an inference.
- Memory and time for MediaPipe, librosa, Apple Vision and local VLMs were not measured on this Mac (no downloads were made); only ffmpeg `scdet`, `ebur128` and Tesseract were measured.
