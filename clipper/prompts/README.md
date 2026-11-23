# Clipper prompt library

**Status: draft for review.** Nothing here is recorded in `DECISIONS.md`, `CLAUDE.md` or `clipper/README.md` yet, and nothing is committed. Refine it first; the open decisions are listed at the end.

## What it does

The library works out what kind of video a source is, then hands the clipping agent a prompt written for that kind of video, so a comedy set is cut like comedy and a business podcast like a business podcast.

Every source is described on two independent axes:

- **Format**: how it is filmed (a seated podcast, a stage talk, gameplay with a facecam...). Format decides layout, reframing and how cuts are made.
- **Genre**: what the audience comes for (comedy, business, spirituality...). Genre decides which moments are good, how a clip opens and ends, length, captions, titles and pacing.

12 formats × 18 genres gives 216 combinations from 30 small files. A third layer, the **niche profile**, gives each account its own voice, language, colours and hashtags and limits which genres it posts. 20 niche profiles are ready-made, and any other niche can be drafted from one line.

## The pipeline

| Step | Who does it | What happens |
|---|---|---|
| 1. Format | Scoring rules; the local Llama only if unclear | Clues in the title, description, speech and picture are scored per format. A clear winner needs no model. |
| 2. Genre | Local Llama | One small question: which genre, and a second choice if unsure. |
| 3. Shortlist (the first set) | Local Llama, once per 2-minute window of transcript | "Find up to 3 good moments in this part", using the genre's own signs of a great moment. Moments it rates 5-6 wait in reserve. |
| 4. Merge | Code | The same moment found in two windows gets two votes; touching candidates are joined; invented quotes are thrown out; reserves fill the set up to **10 candidate clips** when the video holds them; context is added around each. |
| 5. Screen | Claude, only when there are more than 20 candidates | Picks the 15 that deserve a full look. |
| 6. Judge | Claude, deeper reasoning (`--effort`, set in `judge/rubric.yaml`) | Scores **every** candidate against the platform rubric, applies the hard gates, compares them and keeps the best (up to 5). Code turns the scores into a YouTube and an Instagram total and routes each winner to both platforms or one. |
| 7. Final pick | Claude | For the winners only: the exact cut, the captions, the **story layer** (our narrative, context and analysis on screen) and the **motion layer**. |
| 8. Check | Code | Verifies every field, turns line numbers and quoted words into exact seconds, and sends precise errors back for one repair round. |
| 9. Post text | Code | Appends the credit line (from the licence on the source record) and the hashtags. |

Two design choices matter most:

- **Models never write timestamps.** The transcript is shown as numbered lines. Models answer with line numbers and the exact first and last words; code turns those into seconds using Whisper's word timings. This removes the commonest failure of language models on video.
- **Nothing a model says is trusted without a check.** A small model's quote must really be in the transcript. Claude's answer must pass about 30 checks (length, overlap, hashtag count, hook card not copying the first line, and so on) before a clip row may be created.

## What is in this folder

```
taxonomy.yaml            Order of formats and genres, every limit and setting, credit lines, special pairs
shared/
  platform_rules.md      Rules for every clip: originality, first 3 seconds, length, endings, titles, safety
  caption_styles.yaml    Six caption looks and the hook-card look (fonts are all free)
  layouts.yaml           Nine reframing layouts, edit effects and the encoding target
  transformations.yaml   The story layer (frames, beats, takeaways) and the motion layer (text motion,
                         camera, impacts, grades), with an energy ceiling per edit style
judge/
  rubric.yaml            The judge's 11 scored criteria (each tied to one of the seven content lines),
                         anchors, YouTube and Instagram weights, length fit, 18 hard gates, failure
                         codes, the evidence fields the editor builds on, and how to re-fit the weights
  lenses.yaml            Per genre: where a strong clip starts and ends, hooks, the audience's pain
                         points, proof it trusts, what it saves, genuine comment questions, the length
                         band that scores 10, what to reject, and weight emphasis
  platforms.md           What both feeds reward, and where they differ
formats/                 12 playbooks: how each kind of filming is framed and cut
genres/                  18 playbooks: what makes a moment good in each genre
niches/                  20 ready-made niche profiles, plus _template.yaml
templates/               The prompt text for each step
examples/                One fully composed final-pick prompt, as the model receives it
```

The code is in `clipper/prompt_library.py`. It makes no AI calls and touches no database: it only builds text and checks answers.

### Formats

`multi_speaker_seated` · `single_speaker_to_camera` · `stage_talk` · `stream_reaction` · `gameplay_facecam` · `vlog_irl` · `screen_or_slides` · `hands_on_demo` · `documentary_broll` · `scripted_scene` · `sports_broadcast` · `generic` (fallback)

### Genres

`business_money` · `tech_ai` · `motivation_mindset` · `spirituality_wisdom` · `relationships_psychology` · `health_fitness` · `education_science` · `storytelling` · `news_opinion` · `comedy` · `celebrity_pop_culture` · `film_tv` · `gaming` · `streamer_irl` · `sports` · `cooking_howto` · `visual_wonder` · `general` (fallback)

## The judge: 10 candidates in, the best 5 out

The local model's job is recall: find every moment that might work. The judge's job is to choose. It reads every candidate with its surrounding transcript and, for each one:

1. finds the best version inside the lines shown (start and end line);
2. quotes the first spoken words and the payoff words, names **who would be sent this and why**, the audience's **pain point** the clip speaks to, the **proof** in the clip, what a viewer would **save** it for, one genuine **question** viewers could answer, and what our story layer would add. Every score can be checked by the person approving it, and the editor builds the hook card, a proof beat and the caption's closing question from these;
3. applies the hard gates and scores eleven criteria from 0 to 10;
4. decides keep or reject (with a failure code, used later to improve the local model);
5. ranks the keepers, compares neighbours ("if only one could be posted, which?") and explains the ranking.

Code then computes `length_fit`, the YouTube and Instagram totals, the gates per platform, and the route: **both** when neither platform is gated and the totals are within 10 points, otherwise the higher one. Clips under 60 on their best platform, blocked on both, or sharing more than half their lines with a better clip are dropped. Each rendered clip folder gets a `judge.json` with the rank, totals, route, recipient and reasons, and an empty `assigned_channel` for the review screen.

The criteria follow seven content lines the owner chose (an Instagram creator's "Claude prompts for growth"), each checked against the evidence in `reports/Viral Shorts and Reels by niche.md`: (1) share potential, (2) the audience's pain point as the hook, (3) hook, short story, payoff, (4) proof and curiosity, (5) saves, (6) making it ours, (7) a genuine question to comment on. Where the evidence limits a line it is scored in its safe form: hooks must stay true (both platforms demote clickbait), only proof in the clip counts (never popularity or income nobody can check), and the call to comment is a specific question, never "comment YES", "save this" or "send this to".

| Criterion | Line | YouTube | Instagram | What it measures |
|---|---|---|---|---|
| hook | 2 | 23 | 21 | The opening hits a real pain point or opens a specific gap; survives the first 3 seconds |
| payoff | 3 | 19 | 16 | A tiny story with a turn; the gap closes inside the clip and it ends on it |
| emotion | 1 | 10 | 10 | High-arousal feeling: awe, amusement, excitement, tension |
| shareability | 1 | 8 | 14 | A named recipient; sends count more for non-followers on Instagram |
| practical_value | 5 | 6 | 8 | A practical, little-known tip worth saving |
| proof | 4 | 3 | 3 | A credential, number, result or demonstration in the clip itself |
| standalone | 3 | 8 | 7 | Clear to a first-time viewer, muted |
| added_value | 6 | 10 | 11 | How much true context, narrative and analysis our story layer can add (capped at 8 without a voiceover) |
| topic | 1 | 5 | 5 | Niche obvious, subject searchable, a reason to follow |
| discussion | 7 | 3 | 3 | A specific question viewers can answer from their own life; zero at outrage |
| length_fit | | 3 | 1 | Computed from the genre lens's length band (or the rubric's curve) |
| loop | 3 | 2 | 1 | Ending flows into the opening |

Each genre lens shifts these with `emphasis` (for example practical_value and proof x2 for business, emotion x2 and practical_value x0.25 for comedy), then the weights are rescaled to 100.

Hard gates: `needs_context`, `no_payoff`, `claim_over_60` (YouTube), `too_long_for_reels` (Instagram), `too_short`, `financial_advice`, `not_recommendable_instagram`, `harmful`, `medical_misinformation`, `unsafe_technique`, `animal_welfare`, `victim_dignity`, `synthetic_media`, `embedded_third_party_media`, `publisher_terms`, `unverifiable_claim`, `sponsor_or_promo`, `third_party_marks` (Instagram). The evidence is in `reports/Viral Shorts and Reels by niche.md` and `reports/Shorts and Reels clip ranking.md`; every weight, band and emphasis is a starting value, and `rubric.yaml` lists which posted-clip result checks which criterion so they can be re-fitted after about 30 posts per account.

Measured on the recorded podcast candidates: at `--effort max` the judge took 7.6 minutes and about 50,000 output tokens for 4 candidates; at `high`, real runs used 15-20k output tokens per video. Every Claude call now runs on Opus 5.5 at `medium` effort, set per task in `models.yaml` at the repository root, to use fewer tokens per video.

## The story and motion layers: why every clip is ours

Both platforms now cut reach for accounts that re-upload other people's videos without significant changes, and both say captions, the crop, a credit line, a logo or template text do not count. Commentary, context, narrative and analysis do. So every clip gets two layers from `shared/transformations.yaml`, chosen by Claude for that clip:

- **Story layer (originality).** A story `frame` (stakes_reveal, question_answer, myth_bust, lesson, hot_take, punchline, progression, wonder), up to 3 on-screen **beats** shown while their line plays (setup, stakes, turn, context, analysis, question, reveal, counter; at most 9 words each, in our words), and a closing **takeaway** (lesson, verdict, fact or a real question). The check rejects a beat that repeats what is being said, a beat on a dropped line, and any engagement bait ("wait for it", "follow for more"). Beats sit in a story band under the app's top bar; reveals and the takeaway get the accent box.
- **Motion layer (attention).** How text enters (`fade`, `rise`, `type`, `pop`, `stamp`, `slam`), the camera (`static`, `push_in`, `zoom_cuts` that alternate 100 % and 108 % at every jump cut), impacts on the payoff lines (`zoom`, `flash`, `shake`), a colour `grade` (`clean`, `warm`, `cool`, `cinematic`, `punchy`) and an optional progress bar. Each edit style has an energy ceiling (calm, medium, high), so a documentary never gets a slam and comedy motion never lands before the punchline.
- **The first second.** Frame one already shows the hook text and a face; something moves within 0.3 s; the hook promises something specific the clip keeps.

The renderer draws all of it: text motion and beats in the subtitle layer (libass), camera moves, impacts and grades in the ffmpeg filter graph.

## Edit styles (learned from viral Shorts)

The format and genre decide *what* to clip. The **edit style** decides *how it looks*: captions, colour, hook card, framing and labels. The eight styles in `edit_styles/` were learned by studying 21 viral Shorts frame by frame on 19 November 2026, most with 250K–3M likes, weighted to the US, UK and Australia (`research/viral_shorts_2026_11.yaml`).

| Style | Learned from | Look |
|---|---|---|
| `podcast_punch` | Shawn Ryan Show, Iced Coffee Hour, Joe Rogan clips, Modern Wisdom | Tight face crop; bold condensed upper-case captions of 1–3 words mid-frame; one accent word; a two-line "KICKER \| HEADLINE" title at chest height |
| `interview_clean` | The Diary of a CEO, Jay Shetty, BarberShop, Finance with Sharan | A hook card in a solid box; a name tag beside the guest; the key figure as a big callout; small sentence-case captions |
| `standup_crowdwork` | Matt Rife, Kill Tony | A red hook box for 2 s; short captions coloured by speaker (comedian white, audience green); the laugh held |
| `talkshow_moments` | Hot Ones, Graham Norton | A lower-case title in the platform's own text style for the whole clip; running step labels; tight face |
| `explainer_editorial` | Veritasium, Varun Mayya | Small serif captions; a kicker title; name cards and term definitions; the picture changing every few seconds |
| `speech_cinematic` | Motivational speeches | A dark hook box; big stacked words with one accent |
| `raw_moment` | Ozzy Man Reviews, IShowSpeed edits | Raw footage; small captions with the spoken word boxed; a stakes label at the top |
| `documentary_story` | MrBallen, archive stories | Restrained serif captions; dates, places and names as labels |

What the study changed:

- **Colour is rare.** The best clips colour one word per caption at most (the name, number or payoff), colour by speaker in comedy, or use no colour. None colour every spoken word in turn. The old word-by-word highlight caused colour to land on filler words, so it is no longer used by any style. The checker also strips linking and filler words ("the", "of", "so", "um") from the accent list.
- **Fillers are cut.** "um", "uh" and "erm" are removed from the audio where word timings are real, and never shown in captions.
- **Captions sit mid-frame, close to the face.** While a two-line hook title is on screen they move above it, as in the Shawn Ryan clips.
- **Framing is tighter:** each style sets how much of the frame the face fills.
- **Length follows the moment:** 15–20 s for one joke or answer, 30–60 s for an insight, up to about 3 minutes for a story or crowd work that keeps building.

Each source gets a style by the rules in `taxonomy.yaml` → `style_routing` (first match on genre and format), or the niche's own `edit_style`. The style's instructions, with the Shorts it was learned from, go into Claude's brief, and the caption preset is locked to the style.

## Niches

A niche profile is what makes the library work for any account. It decides:

- which genres the account posts (the genre classifier only chooses among these);
- which formats its sources usually are (a tie-breaker when the format rules are unsure);
- the language and voice of every hook card, title and caption;
- the account's caption and hook-card colours, fixed hashtags and hashtag pool;
- its YouTube category, YouTube tags and any fixed line under each caption;
- extra signs of a great moment, and what the account must never post.

Every niche has `markets`: the USA, UK, Australia and Europe come first; Hindi and Hinglish niches are marked for India. Two niches come straight from the research: `podcast_stories` (US/UK long-form podcast stories) and `talk_show_moments` (UK/US talk shows).

Ready-made profiles: `ai_tech`, `bollywood_celebrity`, `business_podcasts`, `career_productivity`, `classic_cinema`, `cooking_food`, `cricket_sports`, `diy_restoration`, `fitness_health`, `gaming_highlights`, `history_mysteries`, `motivation_discipline`, `nature_wildlife`, `news_explainers`, `personal_finance_india`, `podcast_stories`, `relationships_psychology`, `science_space`, `spiritual_wisdom_hindi`, `standup_comedy`, `streamer_clips`, `talk_show_moments`.

Each profile also records where approved material for the niche is likely to come from (`supply`): how much openly licensed material exists and how likely paid campaigns are. These are estimates to help choose niches, not rights decisions; every source still needs its own approval.

**A niche that is not in the catalogue.** Describe it in a sentence, have Claude draft the profile, then check and save it:

```bash
uv run python -m clipper.prompt_library compose niche_draft --description "Chess: famous games, blunders and grandmaster stories"
```

```bash
uv run python -m clipper.prompt_library add-niche --answer answer.json
```

`add-niche` refuses a draft with an unknown genre or format, unreadable hook-card colours, banned hashtags or an id that already exists. In testing, Claude's first draft for a chess niche passed every check.

**Clip brief.** To see which prompts a video would get and why, before anything is downloaded:

```bash
uv run python -m clipper.brief --niche standup_comedy --title "Voice Notes | Stand-up | Live at the Habitat" --rights approved --licence cc-by
```

The brief shows the format and genre with the clues that decided them, how the clips will be cut and packaged, and every prompt the pipeline will run. It makes no AI calls: format comes from the rules, and genre is a keyword preview (the pipeline asks the local model). `--transcript file.txt` improves the routing; `--format` and `--genre` force a choice; `--show-prompt` prints the full final-pick prompt.

## What gets posted

For each approved clip, `assemble_post()` builds the package for both pages:

- **YouTube:** title, description (our caption, the niche footer, the licence credit, hashtags), tags within YouTube's 500-character limit, and the category id.
- **Instagram:** caption (same text), at most 5 hashtags, cover frame just after the hook card appears, shared to feed.

The model writes only the title, caption and topic hashtags. Code adds the credit, fixed hashtags, footer, tags and category, so they are always right.

## From edit plan to master clip (renderer)

`clipper/render.py` turns Claude's checked edit plan into a finished package, one folder per clip:

| File | What it is |
|---|---|
| `clip.mp4` | 1080×1920, H.264, AAC 48 kHz, loudness levelled to -14 LUFS, fast-start |
| `cover.jpg` | Cover frame, just after the hook card appears |
| `post.json` | YouTube title, description, tags and category; Instagram caption, hashtags and cover offset |
| `edit.json` | What was done and why: the cuts, layout used, fallbacks, fonts, face tracking, checks. `approval_status: pending` |
| `captions.ass` | The burned-in captions, hook card and annotations, for inspection |

```bash
uv run python -m clipper.render --source video.mp4 --input input.json --answer answer.json
```

It refuses any source whose `rights_status` is not `approved`, and it never posts.

How a clip is made:

1. **Timeline** (`timeline.py`): the cut points from the edit plan, plus dropped lines, pause trimming at the genre's level, the cold-open teaser first, and the tail (a short pause, or the laugh held for comedy). Words are moved onto the clip's own clock.
2. **Captions** (`captions.py`): word-by-word ASS captions in the genre's style and the niche's colours, emphasis words, the hook card and annotations, all inside the safe zones.
3. **Reframing** (`reframe.py`): centre crop, blurred background, face tracking (smoothed, with a dead zone, and cuts rather than pans), or as-is for vertical sources.
4. **Render**: one ffmpeg pass joins the pieces with tiny audio fades, reframes, applies punch-in zooms, burns in the captions, levels the loudness and encodes.

Built so far, and what stands in for the rest:

- Layouts built: `center_crop`, `blur_pad`, `face_track`, `native_vertical`. The others use their fallback from `shared/layouts.yaml` (for example `speaker_follow` → `face_track`) and `edit.json` records it.
- Face detection: OpenCV's built-in detector, with a check that a face appears in two neighbouring samples (it sometimes mistakes round shapes for faces). When nobody is on screen, the frame drifts back to the centre. MediaPipe is used automatically once its face model (`blaze_face_short_range.tflite`, a download) is placed in `clipper/models/`. If a face is found in under 10% of the clip, the renderer uses a plain centre crop.
- Annotations sit as a lower third just above the captions, so they never cover a speaker's face. The hook card alone uses the top band, for the first 3 seconds.
- Fonts: macOS stand-ins (Arial Black, Impact, Helvetica Neue, Georgia, Kohinoor Devanagari) until the real free fonts are put in `clipper/fonts/`.
- ffmpeg: needs libass, so it uses Homebrew's `ffmpeg-full` (`/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg`, or set `CLIPPER_FFMPEG`).

Tested on synthetic videos (a test pattern with speech from macOS `say`) and on a real NASA video read from its link (see below). Captions have not yet been timed against Whisper word timings.

## Clipping straight from a link

The source video is never saved. `clipper/pipeline.py` takes a video link and a captions link and runs everything:

```bash
uv run python -m clipper.pipeline --url VIDEO_LINK --captions CAPTIONS_LINK --title "..." --creator "..." --licence public-domain --rights approved --rights-proof "..." --niche science_space
```

1. Reads the video's details from the link, and the captions into memory.
2. Looks at 10 frames through the link to measure the picture (faces, their size and position).
3. Classifies the format (rules, then the local model if unclear) and the genre (local model).
4. Finds moments with the local model, screens them with Claude when there are many, and has Claude pick and specify the clips. The answer is checked and repaired once if needed.
5. Renders each clip by reading only its seconds from the link (about twice: once to find faces, once to render).

Only the finished packages are written, plus `run.json` with every decision. `--rerender` style re-runs use the saved answer with no model calls (`pipeline.rerender()`).

Tested on NASA's "What is a Black Hole" (93 s, 1920×1080), read from images-assets.nasa.gov: classified as a documentary explainer about science; Llama proposed 2 moments; Claude picked one 42-second clip with no repair needed; face tracking centred the expert while she spoke and returned to the middle for the animations. About 1 min 45 s end to end on the M2, with three model calls (two local, one Claude).

What it needs from a link today:

- **A direct video link** (an `.mp4` or similar address). NASA, the Internet Archive and campaign footage folders give these. YouTube pages need their stream address worked out first, which is yt-dlp's job; that step is not built yet.
- **A captions file** (SRT or WebVTT), for the transcript and caption timing. Caption cues give sentence-level timing, so captions are in sync per sentence, not per word. Word-level timing needs Whisper, which needs a one-time model download, not done yet.

## Which rule wins

1. Project hard rules (approved rights only, clips are created `pending`, never post, never delete rows)
2. Campaign rules for the source
3. `shared/platform_rules.md`
4. Niche profile
5. Genre playbook
6. Format playbook

One exception is built in: a format where the picture is the content (gameplay, sport, demos, film scenes) keeps its own caption style and can switch off silence trimming and punch-in zooms, whatever the genre says.

The library refuses to compose a final-pick prompt for a source whose `rights_status` is not `approved`.

## Using it

```bash
uv run python -m clipper.prompt_library validate
```

```bash
uv run python -m clipper.prompt_library list
```

```bash
uv run python -m clipper.prompt_library defaults --format stage_talk --genre comedy
```

```bash
uv run python -m clipper.prompt_library compose final_pick --format stage_talk --genre comedy --system-only
```

```bash
uv run pytest
```

```bash
uv run python -m clipper.playbook_view
```

`compose` accepts `classify_format`, `classify_genre`, `shortlist`, `screen` and `final_pick`, and `--input file.json` with real data (source, probe, segments, candidates, campaign).

## How to refine it

| To change | Edit |
|---|---|
| What counts as a great moment in a genre | `genres/<genre>.yaml` → `shortlist.look_for` (simple words: the small model reads these) and `moment_types` |
| How clips in a genre open, end, are titled and captioned | `genres/<genre>.yaml` → `hook_formulas`, `ending`, `title`, `caption`, `hook_card` |
| Clip length for a genre | `genres/<genre>.yaml` → `length_s` |
| How fast a genre is cut | `genres/<genre>.yaml` → `pacing` |
| Framing for a kind of filming | `formats/<format>.yaml` → `default_layout`, `allowed_layouts`, `layout_rules` |
| How a format is recognised | `formats/<format>.yaml` → `classify_cues` (title words, speech keywords, picture rules) |
| A rule for every clip | `shared/platform_rules.md` |
| Caption look | `shared/caption_styles.yaml` |
| Any number (clips per source, minimum score, window size, hashtag count) | `taxonomy.yaml` |
| Advice for one particular format + genre pair | `taxonomy.yaml` → `combos` |
| One account's voice, language and colours | `niches/<niche>.yaml` |
| The wording of a prompt | `templates/` |

After any edit, run `validate` and `pytest`. The validator catches broken references, weights that do not add up to 1, examples longer than their own limits, and wording too long for the small model.

To add a genre or format: copy the closest file, change the `id` to match the new file name, and add the id to `genre_order` or `format_order` in `taxonomy.yaml`.

## What was measured

Run on this Mac on 2026-11-17 with `llama3.2:3b` (temperature 0, context 4096) and Claude headless, on four fictional test transcripts in `tests/fixtures/` (a business podcast, a stand-up set, a science lecture, and pure small talk). The test set is small, so read these as direction, not proof.

| Test | Result |
|---|---|
| Shortlist recall, 5-minute windows | 6 of 12 known-good moments found |
| Shortlist recall, 2-minute windows with 1-minute overlap (the setting now used) | 11 of 12 found; all 12 inside the context Claude sees |
| Shortlist speed | 4 to 7 seconds per window; about 8 to 14 minutes for a 2-hour video |
| Genre, Llama, 12 varied videos including one in Hindi script | 12 of 12 |
| Format, Llama alone, same 12 videos | 6 of 12 (it follows the picture description and ignores the title) |
| Format, scoring rules, same 12 videos | 12 of 12 (the rules were tuned on these, so this is the easy case) |
| Format, 14 unseen videos, title only | 11 right, 3 fell back to `generic`, 0 wrong |
| Final pick, Claude, podcast | 4 clips, valid on the first answer, 48 to 50 s each (run before the clips-per-source cap; a 7-minute source now yields at most 3) |
| Final pick, Claude, stand-up | First answer had one clip a second too short; one repair message fixed it and left the other clips untouched |
| Final pick, Claude, small talk only | 0 clips, with a note to check the download |
| Screening, Claude | Worked; about 9 seconds |

What the tests taught, and what was changed because of it:

- **Window size is the biggest lever for the small model.** Smaller windows nearly doubled recall.
- **The small model cannot judge.** It scores almost everything 8 or 9 and proposes something even from pure filler. So its scores are not used to rank: votes across overlapping windows are, ties are taken evenly from across the video, and Claude makes every quality decision.
- **The small model marks spans too short.** So Claude is shown generous context around each candidate, and it recovered a joke the small model missed.
- **Claude added correct outside facts to a caption.** Good for originality, risky if wrong. Any fact not in the transcript must now be listed for the reviewer as `verify: ...`.

## Known limits

- **Silent or nearly silent video** (nature, launches, gameplay without talk): the shortlist reads the transcript, so it finds little. Those sources need candidates from audio peaks and scene changes. `marker_moments()` handles audience and loudness peaks; scene-based candidates are Phase 3 work.
- **The format rules use picture measurements that do not exist yet.** The probe script (face count, face size, motion, cuts per minute) is Phase 3 work, and its thresholds in `taxonomy.yaml` are first guesses. Title and speech clues work today.
- **Whisper does not write `[laughter]` or `[applause]`.** Comedy and live-audience genres rely on those markers, so an audio pass must add them (loud non-speech sound in the gaps between words).
- **Hindi and Hinglish**: genre classification worked on Hindi script; captions in Devanagari need a font with that script and an ffmpeg built with text shaping. Not tested end to end.
- **Layouts are a contract, not code.** `layouts.yaml` names nine; each has a `fallback`, so Phase 3 can ship with three (`center_crop`, `blur_pad`, `face_track`) and still accept every edit specification.
- **Research quality varies.** Platform policies below come from Meta's and YouTube's own pages. Advice on hooks, caption styling and ideal lengths comes mostly from tool vendors and disagrees with itself; those numbers are starting points for Phase 5 analytics to correct.

## Decisions for you

1. **Who ranks the candidates.** Decided and recorded in `DECISIONS.md` (21 Nov 2026): Llama proposes a first set of 10 or more, Claude judges every one and keeps up to 5, then Claude edits the winners. The judge's criteria (the seven lines) are still a draft here, not recorded.
2. **Originality.** YouTube (from 1 October 2026) and Instagram (from 30 April 2026) cut reach for accounts that mostly re-upload without significant changes. The story layer is our answer (the judge scores it as `added_value`, at most 8 of 10). A voiceover in a consistent channel voice would reach 10, but an AI voice that sounds realistic needs Meta's AI label. Decide whether to add one, and whose voice.
3. **Clips over 60 seconds.** On YouTube, any Short over 1 minute with a Content ID claim is blocked worldwide. The default is 60 s or less, with longer clips needing a stated reason. Keep, tighten or loosen.
4. **Source videos: stream, don't store.** Decided and recorded in `DECISIONS.md` (21 Nov 2026), with YouTube Creative Commons as the source.
5. **Where results are stored.** Migration `db/migrations/0003_agents_clip_from_link.sql` adds the links, the judge's card, the edit and the post text; it is not applied yet (the Supabase project is paused).
6. **The five niches.** Not chosen yet. The 20 ready-made profiles (see the supply column in the playbook page) are a shortlist to choose from; a niche outside them can be drafted in a minute.
7. **Classification model.** Format is rule-based and genre is Llama. If either proves weak on real sources, both can move to one small Claude call.

## What the Phase 3 build must supply

- Transcript as Whisper segments with word timestamps → `lines_from_segments()`.
- Audio markers inserted as words: `[laughter]`, `[applause]`, `[loud]`, `[music]`, `[pause]`.
- The visual probe (keys are listed in `taxonomy.yaml` under `probe`).
- Model calls through LiteLLM with tasks `clipper.classify_format`, `clipper.classify_genre`, `clipper.shortlist`, `clipper.screen`, `clipper.final_pick` in `models.yaml`. Each `Prompt` carries a JSON schema: pass it to Ollama's `format` and to `claude --json-schema`.
- **Set Ollama's `num_ctx` explicitly (4096).** Ollama silently cuts the start of a prompt that does not fit, which removes the instructions. The shortlist builder refuses to build a prompt over its token budget for the same reason.
- Run the screen and final-pick steps inside one agent session where possible: each separate headless call carried about 18,000 tokens of fixed overhead here, most of it reusable from cache within a session.
- A render script per layout, and the repair loop: `check_final_pick()` → `build_repair()` → one more answer.

## Sources

Platform policy, from the platforms:

- [Instagram: IG User Media reference (Reel specifications)](https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/media/)
- [Instagram: Ranking explained](https://about.instagram.com/blog/announcements/instagram-ranking-explained)
- [YouTube Help: Understand three-minute Shorts](https://support.google.com/youtube/answer/15424877?hl=en)
- [YouTube Help: Channel monetization policies (reused content)](https://support.google.com/youtube/answer/1311392?hl=en)
- [YouTube Help: Shorts monetization policies](https://support.google.com/youtube/answer/12504220?hl=en)
- [YouTube Help: License types](https://support.google.com/youtube/answer/2797468?hl=en)
- [Creative Commons: Recommended practices for attribution](https://wiki.creativecommons.org/wiki/Recommended_practices_for_attribution)
- [NASA: Media usage guidelines](https://www.nasa.gov/multimedia/guidelines/index.html)
- [Internet Archive: Prelinger Archive](https://help.archive.org/help/prelinger-archive/)

Reporting on platform changes:

- [PetaPixel: New Instagram policies target reposted content (30 Apr 2026)](https://petapixel.com/2026/04/30/new-instagram-policies-target-reposted-content/)
- [Social Media Today: Instagram updates algorithm to benefit original creators (30 Apr 2026)](https://www.socialmediatoday.com/news/instagram-updates-algorithm-to-benefit-original-creators/819016/)
- [Social Media Today: Instagram implements new limits on hashtag use](https://www.socialmediatoday.com/news/instagram-implements-new-limits-on-hashtag-use/808309/)
- [Social Media Today: Instagram expands Reels length to 3 minutes](https://www.socialmediatoday.com/news/instagram-officially-expands-reels-length-to-3-minutes/737766/)
- [SocialPilot: Instagram Reels algorithm (ranking signals named by Mosseri)](https://www.socialpilot.co/blog/instagram-reels-algorithm)
- [Buffer: How long should Instagram Reels be? (2.7 million Reels)](https://buffer.com/resources/instagram-reels-length)

Editing practice (tool vendors and practitioners; directional only):

- [OpusClip: Ideal YouTube Shorts length and format for retention](https://www.opus.pro/blog/ideal-youtube-shorts-length-format-retention)
- [QuickReel: We analysed 10,000 podcast clips](https://quickreel.io/blog/10000-clips-what-makes-one-travel)
- [Kapwing: Short-form video statistics 2026](https://www.kapwing.com/resources/short-form-video-statistics-tiktok-reels-and-shorts-by-the-numbers-in-2026/)
- [vidIQ: YouTube Shorts algorithm](https://vidiq.com/blog/post/youtube-shorts-algorithm/)
- [vidIQ: Reused content policy guide](https://vidiq.com/blog/post/youtube-reused-content-policy-guide/)
- [Descript: How to edit a comedy clip](https://descript.com/blog/article/learn-how-to-edit-a-comedy-clip-and-make-your-jokes-land)
- [ClipSpeed: Clipping comedy and stand-up](https://www.clipspeed.ai/blog/comedy-standup-clips-tiktok-shorts.html)
- [Eklipse: Editing stream highlights](https://eklipse.gg/help/what-are-the-best-practices-for-editing-stream-highlights)
- [Reap: Shorts, Reels and TikTok safe zones](https://reap.video/blog/short-form-video-safe-zones)
- [Blitzcut: Caption fonts](https://blitzcutai.com/blog/best-caption-fonts-tiktok)
- [OpusClip: What is Whop Content Rewards?](https://www.opus.pro/blog/whop-content-rewards)
- [Ollama: Structured outputs](https://ollama.com/blog/structured-outputs)
