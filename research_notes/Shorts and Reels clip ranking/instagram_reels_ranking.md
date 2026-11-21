# Instagram Reels: ranking signals and platform conventions for clips (2025-2026)

Research date: 19 November 2026. Confidence labels used below:
- **[Primary]** = Instagram/Meta's own page, system card, developer doc or announcement.
- **[Reporting]** = established tech/marketing press (TechCrunch, Social Media Today, Engadget, PetaPixel, Marketing Dive) describing Instagram statements.
- **[Vendor]** = analytics-tool study (Buffer, Later, Metricool, Socialinsider, etc.). Lower confidence; sample sizes given where known.
- **[Secondary/low]** = blogs paraphrasing Mosseri or others without a primary link. Lowest confidence.

---

## 1. Top ranking signals according to Instagram itself

### Takeaway
Instagram's own statements and system cards agree that Reels are ranked on predicted watch behaviour (skip in under 3 seconds, watch-through relative to reels of the same length, time spent) plus predicted sends/reshares, likes, comments, follows and audio reuse. Mosseri's January 2025 shorthand is "watch time, likes, sends", judged per person reached, with likes mattering slightly more for followers and sends slightly more for non-followers. Instagram publishes no weights. The "sends are worth 3-5x a like" figure that circulates has no primary source.

### Cited Findings

**Mosseri's top three signals (January 2025, still the current official framing)**
- On 22 Jan 2025, in the first video of a new Instagram explainer series, Mosseri named watch time, likes and sends as the three signals that "matter most for ranking". He told creators to check **average watch time, likes per reach and sends per reach** in Insights. [Reporting] — [Social Media Today, 22 Jan 2025](https://www.socialmediatoday.com/news/instagram-shares-algorithm-insights-2025/738034/)
- In the same video he said likes are slightly more important for "connected" content (from accounts you follow), and sends are slightly more important for "unconnected" content (shown to non-followers). He added that placement and audience cause some variation. He did not mention comments, hooks, length, frequency or originality in that video. [Reporting] — [Social Media Today](https://www.socialmediatoday.com/news/instagram-shares-algorithm-insights-2025/738034/)
- His wording was "slightly" more important. The widely repeated "sends weigh 3-5x a like" has no named source. [Secondary/low, but useful as a debunk] — [Creatorlane](https://creatorlanehq.com/blog/instagram-algorithm-2026-mosseri-vs-measured); [Kompozy](https://kompozy.io/news/instagram-mosseri-ranking-signals-guidance)
- A 2024 Mosseri Q&A is said to contain the remark that sends per reach "correlate more ... with overall reach than anything else". I could not reach the primary quote. [Secondary/low] — summarised in search results citing Social Media Today; not verified.
- **"Per reach" matters.** Ranking uses engagement as a rate among accounts reached, not raw totals, so a small account is not penalised for size on these ratios. This is a secondary interpretation of Mosseri's "per reach" wording. [Secondary/low] — [Kompozy](https://kompozy.io/news/instagram-mosseri-ranking-signals-guidance)

**The first seconds**
- Mosseri is reported (Inman, Mar 2025, updated Aug 2025) as saying "The first three seconds of a reel are super important" (the hook). His first suggestion for the hook was to put **text on the video**. He also suggested using music, especially on photos and carousels. I could not fetch the primary post (403). [Secondary/low] — [Inman](https://www.inman.com/2025/03/07/head-of-instagram-reveals-secrets-to-social-media-success/)
- Instagram's own Insights now track this directly. **Skip rate** is the % of views where the viewer skipped within the first 3 seconds (skipped views ÷ initial views). It came with a **retention chart** in Reels Insights in 2025 (one source dates the rollout to August 2025) and replaced the older "view rate" (% watching past 3 s). It is Reels-only. [Reporting/Vendor] — [Social Samosa](https://www.socialsamosa.com/news-2/instagram-retention-chart-skip-rate-new-performance-metrics-reels-9730992); [Social Media Today](https://www.socialmediatoday.com/news/instagram-adds-retention-insights-reels/758464/); [Metricool](https://metricool.com/instagram-reel-analytics/)
- Meta added "Reels Skip Rate" to the Instagram API Insights endpoint in December 2025. The 3-second window is fixed. Meta does not publish the minimum number of views needed before the metric is shown. [Primary, via summary] — [Meta for Developers blog, 3 Dec 2025](https://developers.facebook.com/blog/post/2025/12/03/instragram-api-updates/); [Storrito](https://storrito.com/resources/how-instagram-marketing-api-metrics-work/)

**Meta Transparency Centre system cards (the most concrete primary source)**
- Meta publishes Instagram system cards for Feed, Stories, Explore, **Reels Chaining** (the Reels tab), Search, Feed Recommendations, Suggested Accounts, Notifications, Comments and the Threads Feed. There is no card titled just "Reels". [Primary] — [Meta Transparency Centre index](https://transparency.meta.com/features/explaining-ranking/)
- **Instagram Reels (Reels tab) card, updated 11 Nov 2025.** It names these predictions, in page order [Primary] — [IG Reels Chaining card](https://transparency.meta.com/features/explaining-ranking/ig-reels-chaining/):
  1. likelihood to use the reel's audio in a reel you create
  2. likelihood to **watch less than three seconds** of a reel
  3. likelihood to tap "Interested"
  4. likelihood to **comment**
  5. likelihood to **watch more of a reel than 95% of users who watched reels of the same length**
  6. likelihood to click a tall reel in Explore
  7. use the audio (repeated)
  8. likelihood to **reshare** a reel
  9. likelihood to **share a reel off Instagram**
  10. likelihood to **follow the author**
- The same card's process: candidates come from accounts you follow plus reels similar to ones you recently engaged with. A lightweight model narrows these to about 100 reels. Integrity processes remove "non-recommendable" content. The ~100 are then scored and ordered by relevance. Input signals include **reel length**, similarity to other reels, watch time, whether viewers watched at least 3 s, likes, saves, comments, reshares, dismissals, profile clicks and authors the viewer has skipped. Some signals are used only "where data privacy laws permit", which affects the EU/UK. "Like" and "visit profile" are inputs here, not named predictions. [Primary] — [IG Reels Chaining card](https://transparency.meta.com/features/explaining-ranking/ig-reels-chaining/)
- **Instagram Explore card, updated 22 Jun 2026.** It lists four recommender stages with 36 named predictions. Those most relevant to a clip are [Primary] — [IG Explore card](https://transparency.meta.com/features/explaining-ranking/ig-explore/):
  - view a post **for more than 5 seconds**
  - watch **more than 95%** of a video
  - **watch more of a reel than 95% of users** watching reels of the same length
  - **predicted time spent watching** a reel
  - watch **less than three seconds**
  - watch **at least three seconds**
  - watch a reel **for more than 11 seconds** (or a non-reel for more than 6 s)
  - click a tall reel, watch **over three seconds**, and swipe to the next reel
  - watch the **full length** of a reel
  - like; comment; save a post; reshare; **share off Instagram**
  - follow the author
  - click "Interested" / "Not Interested"
  - save the reel's audio; use the audio in a new reel
  - scroll to the next reel; media-chaining depth (beyond the 80th percentile per session)
  
  Its input signals include sound-on viewing, profile visits, and post-level totals (how many people saw, watched or commented on the post).
- Meta's general note on system cards: each lists the most important prediction models, and these "change frequently over time". [Primary] — [Meta AI blog on system cards](https://ai.facebook.com/blog/how-ai-powers-experiences-facebook-instagram-system-cards)

**Instagram's ranking explainer (May 2023, still published, older)**
- For Reels, the signals in order of importance are: (1) the viewer's own activity (reels liked, saved, reshared or commented on); (2) the viewer's history with the poster; (3) information about the reel (audio, visuals, popularity); (4) information about the poster (follower count, engagement level). The most important predictions are "how likely you are to reshare a reel, watch a reel all the way through, like it", plus visiting the audio page. [Primary, 2023 — consistent with the 2025-26 cards] — [Instagram Ranking Explained](https://about.instagram.com/blog/announcements/instagram-ranking-explained)
- For Explore, the most important predictions are likes, saves and shares. How quickly others like, comment, share and save a post "matter much more in Explore" than in Feed. [Primary, 2023] — [same](https://about.instagram.com/blog/announcements/instagram-ranking-explained)

**Instagram @creators / creators.instagram.com (Jan 2025)**
- Instagram says creators of all sizes have an equal chance to reach new audiences, and that consistent original posting is one of the most effective ways to grow. [Primary] — [Instagram for Creators, 21 Jan 2025](https://creators.instagram.com/blog/the-latest-with-instagram)

### Inferences
- A rubric can map directly onto the named predictions. For a candidate clip, score: (a) **hook strength**, i.e. the probability a viewer stays past 3 s (skip-rate proxy); (b) **relative completion**, meaning watch-through compared with other reels of the same length (the system normalises by length, so a long clip is not penalised just for being long if it holds attention); (c) **shareability**, i.e. "would someone DM this to a friend" (sends and off-platform shares); (d) **comment-worthiness**; (e) **follow intent**, meaning the clip makes the viewer want more from the source or account; (f) **likes**. On fresh accounts nearly all distribution is to non-followers, so sends and watch time should be weighted above likes.
- The 5 s and 11 s watch thresholds in the Explore card suggest a clip should deliver a clear payoff or open loop well before 11 seconds.

### Gaps
- Instagram publishes no numeric weights, no "good" skip-rate or completion-rate benchmark, and no minimum sends-per-reach target. Any threshold in the rubric has to be calibrated on the accounts' own Insights data.
- I could not read Mosseri's primary video or Threads posts directly (403s and missing links). The quotes above come from Social Media Today and secondary coverage.
- The Reels card lists "like" only as an input, while Mosseri lists it as a top-three signal. I found nothing that explains the difference.

---

## 2. How recommendation to non-followers works (eligibility, Account Status, Trial Reels, smaller/original creators)

### Takeaway
A Reel reaches non-followers only if both the content and the account are "recommendable". Instagram checks this against its Recommendation Guidelines and its originality rules, and creators can see the result in Account Status. Recommended reels are first shown to a small test audience and then widened if they perform. Since 2024, and much more firmly since 30 Apr 2026, accounts that mainly repost others' content are cut off from recommendations. Near-identical copies are swapped out for the original. "Material edits" are the test of originality, and burned-in captions, borders, watermarks, speed changes and credit lines do not count. Trial Reels let a creator test a reel on non-followers only.

### Cited Findings

**Eligibility and Account Status**
- Professional accounts can see whether their content may be recommended under **Settings > Account > Account Status**. They can view a sample of flagged posts, edit or delete them, and request a review. Being eligible doesn't guarantee a post will be recommended, and ineligible content is still shown to followers. [Primary/Reporting] — [Instagram Help: Account Status](https://help.instagram.com/539126347315373); [What Creators Need To Know About Instagram Recommendations](https://creators.instagram.com/blog/instagram-recommendations-eligibility-tips-creators)
- **How distribution expands:** recommended reels are first shown to a small audience who may like them, whether or not they follow the creator, and top performers then go to progressively wider audiences. Recommendable content must be original, must follow the Community Guidelines and Recommendation Guidelines, and must have **no visible watermarks**. Accounts that repeatedly post violating content may become ineligible. [Primary, 30 Apr 2024] — [Instagram: Helping Creators Find New Audiences](https://creators.instagram.com/recommendations-and-originality)
- Content not recommended includes engagement bait and clickbait, low-quality repurposed content, sensitive topics (self-harm, violence, sexually suggestive content, regulated goods), exaggerated health claims, misleading business models, false claims rated by fact-checkers, and **content "potentially linked to politics, laws, elections or social issues"**. [Primary] — [same](https://creators.instagram.com/recommendations-and-originality)
- If an account repeatedly breaks the guidelines, "none of their posts will be eligible for recommendation for a period of time". [Primary, 2023] — [Instagram Ranking Explained](https://about.instagram.com/blog/announcements/instagram-ranking-explained)

**Originality: the 2024 Reels rules**
- In May 2024, Instagram said aggregators and large accounts had been getting more recommendation reach than smaller original creators. Its fixes: **replace reposted copies with the original in recommendations** (only where the copies are near-identical), **label reposts** with a link to the original creator, and **remove aggregator accounts from recommendations** (aggregators a user already follows are unaffected). [Reporting] — [Engadget](https://www.engadget.com/instagrams-algorithm-overhaul-will-reward-original-content-and-penalize-aggregators-130018977.html)
- Matching is based on **audio and visual similarity**. Edited versions are **not** replaced if they are substantially changed, for example turned into a meme or parody compilation, given a **new voiceover**, or **remixed to react**. Licensed publishers with permissions are excluded from the aggregator rule. [Primary, 30 Apr 2024] — [Instagram: Helping Creators Find New Audiences](https://creators.instagram.com/recommendations-and-originality)
- Mosseri has acknowledged that Instagram can't know for certain whether something is original: "We build classifiers to predict how likely something is to be original". [Reporting] — summarised from [Engadget](https://www.engadget.com/instagrams-algorithm-overhaul-will-reward-original-content-and-penalize-aggregators-130018977.html)

**Originality: the 30 Apr 2026 expansion and the current Original Content Guidelines**
- On 30 Apr 2026, Instagram extended the aggregator crackdown from Reels to **photos and carousels**. Accounts that regularly repost content they didn't create are not eligible for recommendations anywhere in the app (Feed recommendations, Explore/"Discover"). Followers still see their posts. Low-effort edits that **don't** count: **adding watermarks, changing video speed, posting a screenshot with the creator's username as credit**. Instagram quote: an original meme "transforms another creator's photo or video". [Reporting] — [TechCrunch, 30 Apr 2026](https://techcrunch.com/2026/04/30/instagram-restricts-reach-of-content-aggregators-in-new-crackdown/); [Social Media Today](https://www.socialmediatoday.com/news/instagram-updates-algorithm-to-benefit-original-creators/819016/); [PetaPixel](https://petapixel.com/2026/04/30/new-instagram-policies-target-reposted-content/)
- **Original Content Guidelines (current page, © 2026):** original means content you fully created or that reflects your unique perspective, including third-party content you **materially edited**. What counts: commentary, voiceover, creative edits, and **overlaid text that "does more than describe what is on screen"**, as well as narrative or graphics that **meaningfully recontextualise** the material or add information. What does **not** count: **borders, watermarks, speed changes, crediting the original creator, or adding a different caption or superficial elements alone**. If an account **mainly posts unoriginal reels, photos or carousels**, its content may not be recommended to non-followers. It becomes eligible again once a "significant percentage" of recent posts are original within a **30-day rolling window** (no percentage is given). Users can appeal. The guidelines don't affect what followers see. [Primary] — [Instagram Original Content Guidelines](https://creators.instagram.com/original-content-guidelines/)
- Reported but not confirmed in the primary text I read: Instagram assesses accounts **month by month**; "**75% of recommendations in the US**" now come from original posts; and licensed publishers are exempt via "a set of publishers we've identified". The TechCrunch article I fetched did not contain these. [Reporting, unverified] — [search summary citing TechCrunch/PetaPixel](https://techcrunch.com/2026/04/30/instagram-restricts-reach-of-content-aggregators-in-new-crackdown/)
- Blog claims of a fixed "10 reposts in 30 days" threshold and "40-80% reach drops" are **not** found in primary coverage. Treat them as unverified. [Secondary/low] — [Keywords Everywhere tracker](https://keywordseverywhere.com/news/instagram-algorithm-updates/)
- Mosseri's year-end memo (late Dec 2025 / Jan 2026) called authenticity increasingly scarce in the AI era and said ranking should weight **originality** more strongly. He also said a flawless, polished look increasingly reads as artificial, while raw, imperfect content signals authenticity. [Reporting] — [HORIZONT, 12 Jan 2026](https://www.horizont.net/medien/nachrichten/that-feed-is-dead-adam-mosseris-10-creator-tipps-fuer-instagram-2026-232698); [Business Today, 2 Jan 2026](https://www.businesstoday.in/technology/news/story/instagram-chief-adam-mosseri-warns-online-authenticity-is-at-risk-amid-ai-boom-509084-2026-01-02)

**Trial Reels**
- Trial Reels were launched in Dec 2024. They are shown **only to non-followers** at first, and the creator can then share the reel with followers if happy with the results (Instagram describes them as a way to test content types or editing styles). [Primary] — [Instagram for Creators, Jan 2025](https://creators.instagram.com/blog/the-latest-with-instagram); [eMarketer](https://www.emarketer.com/content/instagram-launches-trial-reels-empower-creators-test-new-formats)
- About 24 hours after posting, the creator sees views, likes, comments and shares. The reel doesn't appear on the profile grid or in followers' feeds during the trial. [Reporting] — [eMarketer](https://www.emarketer.com/content/instagram-launches-trial-reels-empower-creators-test-new-formats); [Lindsey Gamble](https://lindseygamble.com/blog/instagram-launches-trial-reels-to-help-creators-test-content-with-non-followers-first)
- **API support:** the Content Publishing API takes `trial_params` with `graduation_strategy` = `MANUAL` (graduate in the app) or `SS_PERFORMANCE` (**graduates automatically if it performs well**). [Primary] — [Meta for Developers: IG User Media](https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/media)
- Disputed details: the automatic-graduation window (reported as 72 hours), eligibility (most sources say public professional accounts with **at least 1,000 followers**, opened to all such creators in mid-2025; one says 200), and whether trial reels skip hashtag pages. There is no Instagram Help Centre page in my results. [Vendor/Secondary, conflicting] — [Outfy](https://outfy.com/blog/instagram-trial-reels); [Storrito](https://storrito.com/resources/how-instagram-trial-reels-work-72-hours/); [Social Samosa](https://www.socialsamosa.com/news-2/instagram-introduces-wider-access-trial-reels-9493132)
- Buffer suggests using trial reels for A/B tests (two versions, identical apart from the variable being tested, compared at ~24 h). [Vendor] — [Buffer](https://buffer.com/resources/instagram-reels-length)

**Shift towards smaller and original creators**
- The May 2024 ranking change was framed as giving smaller original creators more reach than aggregators and big accounts. Instagram has never defined what counts as a "small creator". [Reporting] — [Engadget](https://www.engadget.com/instagrams-algorithm-overhaul-will-reward-original-content-and-penalize-aggregators-130018977.html); [eMarketer](https://www.emarketer.com/content/instagram-courting-smaller-creators-us-tiktok-ban-looms-it-s-delicate-balance)
- Reels that a follower's friends have noted or liked can appear at the top of the Reels tab, which exposes them to non-followers. [Primary, Jan 2025] — [Instagram for Creators](https://creators.instagram.com/blog/the-latest-with-instagram)

### Inferences
- **This is the biggest risk for this project.** A clip cut from someone else's podcast, interview or talk, with only burned-in word-by-word captions, matches the source on audio and visuals. Under the current guidelines, transcribing the speech is text that only "describes what is on screen", so it probably does **not** count as a material edit. If the source's own account (or another clipper) posts the same moment, Instagram may recommend that copy instead of ours. If most of an account's posts are classed as unoriginal, the **whole account** loses non-follower reach on a rolling 30-day basis.
- To protect eligibility, a rubric should reward clips that add something: a hook or title card giving context the clip itself doesn't, on-screen text that frames or explains, a voiceover or commentary, or a narrative edit combining moments. It should penalise near-verbatim lifts of moments the source has already posted as its own Reels. A "transformation score" is worth having alongside a "virality score".
- Clipping-program permission or a CC licence does **not** reach Instagram's classifier. The licensed-publisher exemption applies only to publishers Instagram itself has identified, so having rights does not protect reach. Rights still matter legally, and the project's Rule 1 still applies.
- Clips about politics, elections or social issues are, by default, not recommended to non-followers. Score them down for growth accounts.
- Trial Reels via `SS_PERFORMANCE` are a natural fit for automated testing: post a variant to non-followers only and let it graduate automatically.

### Gaps
- What "significant percentage" of original posts means for regaining eligibility is unpublished, as is how originality is scored for podcast and interview clips specifically. Instagram doesn't address TV, podcast or interview clips directly.
- The official Trial Reels eligibility threshold and auto-graduation criteria are not public, beyond "performs well".
- The "75% of US recommendations are original" figure and the month-by-month assessment need checking against Instagram's own 30 Apr 2026 blog post, which I did not reach.

---

## 3. Length and format (limits, length vs reach, aspect ratio, safe zones, specs, Edits, covers and grid)

### Takeaway
The hard rule: **Reels longer than 3:00 are not recommended to non-followers** (90 s before 21 Jan 2025). Uploads can be longer (the API allows 3 s-15 min, and some accounts get up to 20 min), but past 3 minutes the reel reaches followers only. Under 3 minutes, length matters little for reach in the largest 2026 vendor study (90-179 s did best, +7% vs the account's baseline). Use 9:16, 1080x1920, H.264/HEVC, 23-60 fps, no letterboxing. Covers are 9:16 but the profile grid shows a centre 3:4 crop (since Jan 2025).

### Cited Findings

**Length limits**
- From 21 Jan 2025, creators (US first) can publish Reels up to **3 minutes**. Previously only reels up to **90 seconds** were eligible for recommendation; now reels up to **3 minutes** are eligible for non-followers in the Reels tab and Explore. [Primary] — [Instagram for Creators, 21 Jan 2025](https://creators.instagram.com/blog/the-latest-with-instagram); [Social Media Today](https://www.socialmediatoday.com/news/instagram-officially-expands-reels-length-3-minutes/737766/)
- At its NYC creator events, Instagram advised avoiding Reels over 90 s (May 2024). On 5 Mar 2025 it repeated "the exact same list" of tips with one change: don't post Reels longer than 3 minutes. [Reporting] — [Social Media Today, Mar 2025](https://www.socialmediatoday.com/news/instagram-reels-tips-3-minutes-unfiltered-nyc/741722/); [Marketing Dive](https://www.marketingdive.com/news/instagram-reels-tips-3-minutes-unfiltered-nyc/742335/)
- **In-app warning** for reels over 180 s: "Reels over 3 minutes won't be recommended to new audiences." Some accounts can upload up to **20 minutes** (gradual rollout), while others are still capped at 90 s or 3 min. [Vendor, quoting the app] — [Buffer, 12 Nov 2026](https://buffer.com/resources/instagram-reels-length)
- The minimum length is 3 s. This is an upload floor, not a ranking rule. I found **no** official 2025 rule saying very short or static reels are excluded from recommendations; the claim in the brief is unconfirmed. [Vendor/Secondary] — [Ordinal](https://www.tryordinal.com/blog/how-long-can-an-instagram-reel-be); [Meta for Developers](https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/media)

**Length vs reach (vendor studies)**
- **Buffer (published 12 Nov 2026):** 2,730,166 reels (reach analysis) and 2,463,999 (engagement analysis), posted 1 Jan-15 Aug 2026. Each account is compared with its own baseline, with log-transformed reach. Reach vs baseline: **90-179 s +7.4%** (typical account ~+4%), 30-59 s +2.7%, 60-89 s +1.6%, 15-29 s −0.9%, <15 s −1.5%, **≥180 s −49.3% reach and −45.9% views**. Reels of 180 s or more had the highest engagement rate (+2.65 percentage points). Below 90 s, all buckets were within about 3% of baseline. [Vendor] — [Buffer](https://buffer.com/resources/instagram-reels-length)
- **Socialinsider (2026, business pages):** Reels of 30-60 s had the highest average reach rate (5.60%). Sample reported as ~140,000 Reels, Jan-Jun 2026. [Vendor, via secondary summary — conflicts with Buffer on the best bucket] — [Socialinsider 2026 benchmarks](https://www.socialinsider.io/blog/instagram-reels-benchmarks/)

**Specs (Meta Content Publishing API)**
- MOV/MP4 container, moov atom at the front, no edit lists. **H.264 or HEVC**, progressive, closed GOP, 4:2:0. **23-60 fps**. Max **1920 px horizontal**. Aspect ratio 0.01:1-10:1, with **9:16 recommended** "to avoid cropping or blank space". VBR **≤25 Mbps**. **AAC**, ≤48 kHz, mono or stereo, 128 kbps. **3 s-15 min**. **≤300 MB**. [Primary] — [Meta for Developers: IG User Media](https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/media)
- **Cover:** JPEG ≤8 MB, sRGB, 9:16 recommended. If it isn't 9:16, the middle 9:16 is used, and for feed shares the middle 1:1. `thumb_offset` picks a frame (default: the first frame). `cover_url` overrides it. `share_to_feed=true` allows the reel in both Feed and Reels but doesn't guarantee placement. Up to 3 `collaborators`. [Primary] — [same](https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/media)

**Grid and covers**
- In January 2025 the profile grid changed from square to **3:4 vertical** (after tests from Aug 2024). Mosseri said most uploads are vertical and cropping them to square is "pretty brutal". Grid thumbnails are centre-cropped to 3:4; the full image shows when opened. [Reporting] — [PetaPixel, 23 Jan 2025](https://petapixel.com/2025/01/23/instagram-swaps-square-profile-grids-for-rectangles/); [RouteNote](https://routenote.com/blog/instagrams-new-profile-grid-layout-from-squares-to-rectangles/)

**Safe zones**
- Third-party tools consistently cite Meta's Reels ads guide as recommending that roughly **14% at the top, 35% at the bottom and 6% at each side** be kept free of key text and faces. On 1080x1920 that is about 269 px top, 672 px bottom and 65 px each side. Some tools widen the right margin to about 120 px for the button column. I could not reach Meta's own spec page. [Vendor, unverified against Meta] — [Hopper HQ](https://www.hopperhq.com/blog/instagram-reel-size/); [ContentStudio](https://contentstudio.io/blog/instagram-reel-size); [socialync](https://www.socialync.io/tools/safe-zones/instagram-reels)

**Edits app**
- Announced Jan 2025 and released **22-24 Apr 2025** on iOS and Android, free. Exports carry no watermark. It has a timeline editor, captures up to 10 min, publishes directly to Instagram/Facebook and integrates Reels insights. [Reporting] — [9to5Mac, 22 Apr 2025](https://9to5mac.com/2025/04/22/instagram-edits-launch-app-store/); [Social Media Today](https://www.socialmediatoday.com/news/instagram-announces-launch-edits-video-editing-app/745956/); [Instagram for Creators](https://creators.instagram.com/blog/the-latest-with-instagram)

### Inferences
- Rubric hard gate: **duration ≤ 179 s** (leave margin under 180 s). Within that range, length is weak on its own. What matters is completion *relative to reels of the same length* (system card). So pick the length the moment needs, not a target length, and penalise padding. Vendor data mildly favours 30-60 s (Socialinsider) or 90-179 s (Buffer). The evidence conflicts, so give length little weight.
- Render 1080x1920 9:16 H.264 at 30 fps, AAC 48 kHz, under 25 Mbps and 300 MB. Never letterbox a 16:9 source with bars (see section 5 on borders); reframe it. Keep captions and hook text clear of the bottom ~35% and top ~14%, and put the hook text near the vertical centre so it survives the 3:4 grid crop.
- Set an explicit `cover_url` or `thumb_offset` showing a face and a readable 3:4-safe title, because the default is the first frame.

### Gaps
- Instagram states no official "ideal length" beyond the 3-minute recommendation ceiling.
- Meta's own safe-zone spec page was not verified. Instagram publishes no official 3:4 cover-safe guidance.
- The 20-minute upload rollout appears only in vendor reports, with no Instagram announcement in my results.

---

## 4. Captions, on-screen text, keywords and search, hashtags, audio, auto-captions

### Takeaway
Hashtags are capped at **5 per post or reel** (announced 18 Dec 2025, rolling out gradually). Mosseri says they don't increase reach and only help classify a post. Keywords in captions (and alt text) matter more for Instagram search and, since July 2025, for Google. On-screen text in the hook is Mosseri's own top hook tip. The ranking cards reward audio that people save or reuse, and Instagram's 2023 explainer says muted reels are shown less. Business accounts are limited to Meta's royalty-free Sound Collection.

### Cited Findings

**Hashtags**
- On 18 Dec 2025, Instagram said it will "gradually update the number of hashtags" allowed in a caption for "a reel or post" to **five**. It had tested a 3-hashtag cap with many users during 2025. [Reporting] — [Social Media Today, 18 Dec 2025](https://www.socialmediatoday.com/news/instagrams-implementing-new-limits-on-hashtag-use/808309/); [Business Today, 19 Dec 2025](https://www.businesstoday.in/technology/news/story/no-more-hashtag-stuffing-instagram-limits-hashtag-usage-to-just-5-per-reel-and-post-507444-2025-12-19)
- Mosseri said in Feb 2025 that hashtags "don't work" to increase reach. In May 2025 he said they don't improve visibility but are "a great way to let people know what a post is about". [Reporting] — [Social Media Today](https://www.socialmediatoday.com/news/instagrams-implementing-new-limits-on-hashtag-use/808309/)
- Conflict: Meta's API reference still says captions allow a maximum of **30** hashtags (along with 2,200 characters and 20 @mentions). The doc is probably out of date relative to the app-side cap. Some blogs claim 3, and some still say 30. [Primary doc vs Reporting] — [Meta for Developers](https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/media); [Lilach Bullock](https://www.lilachbullock.com/instagram-hashtag-limit/); [Storrito](https://storrito.com/resources/instagram-hashtag-limit-30-to-3-what-users-are-seeing/)
- Claims that posts with more than 5 hashtags get "suppressed reach" have no official confirmation. [Secondary/low] — [Digital Applied](https://www.digitalapplied.com/blog/instagram-limits-hashtags-5-organic-reach-strategy-2026)

**Keywords, search, Google indexing**
- Mosseri is reported to have said hashtags are a categorisation tool, that keywords in captions matter more for discovery, and that Instagram's search "isn't great" but is improving. Captions, comments, profile info and alt text are said to feed search. [Secondary/low, no primary transcript] — [Phable](https://www.phable.io/phable-labs/instagram-hashtags-keywords-discovery); [Inro](https://www.inro.social/blog/instagram-hashtags)
- From **10 Jul 2025**, public posts and Reels from **professional accounts** (owner 18+) can appear in Google and other search engines. This is on by default, and accounts can opt out under Settings > Privacy. Some sources say Instagram's Help Centre has allowed indexing of eligible public posts since 2020, so the July 2025 change may be a widening rather than a new policy (conflicting). [Reporting/Vendor] — [Metricool](https://metricool.com/instagram-indexing-on-google/); [ppc.land](https://ppc.land/instagrams-google-indexing-creates-new-seo-opportunities-but-challenges/); [Search Engine World](https://www.searchengineworld.com/its-live-instagram-posts-are-ranking-and-showing-in-google-and-bing-seo-meets-social)
- Meta publishes a separate Instagram **Search** system card. [Primary] — [IG Search card](https://transparency.meta.com/features/explaining-ranking/ig-search/) (not read in detail)

**On-screen text and captions**
- Mosseri's first hook tip is reported to be "have text on your video". [Secondary/low] — [Inman](https://www.inman.com/2025/03/07/head-of-instagram-reveals-secrets-to-social-media-success/)
- Instagram's 2023 explainer says reels that are "mostly text" get less visibility. [Primary, 2023] — [Instagram Ranking Explained](https://about.instagram.com/blog/announcements/instagram-ranking-explained)
- Under the originality rules, overlaid text counts towards originality only when it "does more than describe what is on screen". [Primary] — [Original Content Guidelines](https://creators.instagram.com/original-content-guidelines/)

**Audio**
- The Reels and Explore cards both predict the **likelihood of using the reel's audio in a new reel**, and the Explore card also predicts **saving the audio**. Sound-on viewing and "Use audio" clicks are input signals. [Primary] — [IG Reels Chaining card](https://transparency.meta.com/features/explaining-ranking/ig-reels-chaining/); [IG Explore card](https://transparency.meta.com/features/explaining-ranking/ig-explore/)
- Instagram's 2023 explainer: **muted** reels get less visibility, and "visiting the audio page" is one of the predictions (as a proxy for being inspired to make a reel). [Primary, 2023] — [Instagram Ranking Explained](https://about.instagram.com/blog/announcements/instagram-ranking-explained)
- Adding audio to photos and carousels can make them eligible for the Reels tab. [Primary, Jan 2025] — [Instagram for Creators](https://creators.instagram.com/blog/the-latest-with-instagram)
- **Business accounts** see Meta's **Sound Collection** (royalty-free, cleared for commercial use, reportedly 14,000+ tracks, licensed for Meta apps only) instead of the popular licensed music catalogue. Personal and creator accounts can use licensed music. "Original audio" taken from others' reels may contain uncleared music. [Vendor/Secondary] — [Soundstripe](https://www.soundstripe.com/blogs/instagram-music-library); [Third Chair](https://usethirdchair.com/blog/instagram-sound-library-rules-for-creators-and-brands)
- API: music tagging is available only for original audio, and `audio_name` can be renamed once. [Primary] — [Meta for Developers](https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/media)

### Inferences
- Rubric: at most **5 hashtags**, topical and niche-specific. Put a plain-language keyword sentence (subject, speaker name, topic) in the first line of the caption, because that is what search (in-app and Google) reads.
- Podcast and interview clips are speech-led, so the "audio" signal comes from the voice. A low music bed is optional and must be from the Sound Collection if the accounts are Business accounts. Choosing **Creator** accounts keeps access to licensed music, which matters if the team wants trending audio. Never post a reel with the audio muted.
- On-screen text: a short hook headline in the first 1-3 seconds, plus burned-in captions (most viewers start muted). Avoid reels that are mostly text.

### Gaps
- I found no primary source on Instagram's auto-captions (whether they're on by default, or whether they're indexed for search or ranking). It's unknown whether burned-in captions are read by OCR for ranking.
- There is no primary evidence that trending audio lifts reach. The "use trending audio" advice comes from vendors.
- Whether alt text on Reels affects ranking is unconfirmed (it is reported to feed search).

---

## 5. What reduces reach

### Takeaway
According to Instagram's own sources, the following reduce or remove non-follower reach: **visible watermarks** (e.g. TikTok/CapCut logos), **low resolution or blur**, **borders**, **muted audio**, **mostly-text reels**, **reposted or unoriginal content** (copies are replaced by the original; aggregator accounts are cut off), **engagement bait and clickbait**, **sensitive, political or social-issue content**, and repeated guideline violations (account-level). Reels longer than 3 minutes are excluded from non-follower recommendation. The "reels under 3 seconds or static aren't recommended" rule from the brief is **not** confirmed.

### Cited Findings
- Reels that are **low-resolution, watermarked, muted, bordered or mostly text** are shown less, and reels already posted on Instagram are deprioritised. [Primary, May 2023, never retracted] — [Instagram Ranking Explained](https://about.instagram.com/blog/announcements/instagram-ranking-explained)
- Recommendable content must have **no visible watermarks**. Engagement bait, clickbait and low-quality repurposed content are not recommended. [Primary, 30 Apr 2024] — [Helping Creators Find New Audiences](https://creators.instagram.com/recommendations-and-originality)
- Instagram's creator guidance: "Don't post reels that contain watermarks, that are blurry or otherwise low quality". [Primary] — [What Creators Need To Know About Instagram Recommendations](https://creators.instagram.com/blog/instagram-recommendations-eligibility-tips-creators)
- **Borders, watermarks, speed changes, credit lines and swapped captions** don't make reposted content original. [Primary, 2026 page] — [Original Content Guidelines](https://creators.instagram.com/original-content-guidelines/); [TechCrunch, 30 Apr 2026](https://techcrunch.com/2026/04/30/instagram-restricts-reach-of-content-aggregators-in-new-crackdown/)
- Reels over **3 minutes** are not recommended to new audiences (in-app warning). Reels of 180 s or more had 49.3% less reach than the account's own baseline. [Vendor quoting app] — [Buffer](https://buffer.com/resources/instagram-reels-length)
- Content "potentially linked to politics, laws, elections or social issues" is not recommended to non-followers. [Primary] — [Helping Creators Find New Audiences](https://creators.instagram.com/recommendations-and-originality)
- The minimum length is 3 s (upload floor). I found no official rule excluding short or static reels from recommendation. The ranking cards' prediction of "watch less than 3 seconds" penalises quick skips instead. [Primary + finding of no evidence] — [Meta for Developers](https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/media); [IG Reels Chaining card](https://transparency.meta.com/features/explaining-ranking/ig-reels-chaining/)
- Exporting from Edits produces no watermark. Instagram itself frames this as a reason to use Edits instead of other editors that stamp a logo. [Reporting] — [Instagram for Creators](https://creators.instagram.com/blog/the-latest-with-instagram); [9to5Mac](https://9to5mac.com/2025/04/22/instagram-edits-launch-app-store/)
- A higher predicted chance of "Not Interested" taps is a negative prediction in Explore. [Primary] — [IG Explore card](https://transparency.meta.com/features/explaining-ranking/ig-explore/)

### Inferences
- Hard-fail checks for the rubric: any visible third-party logo or watermark (including the podcast network's own bug or a TV channel logo; crop or mask it where rights allow); letterbox or blurred-pillarbox **borders** around a 16:9 frame; output under 1080 px tall or visibly soft; duration > 180 s; no audio; a text-only slide reel.
- Soft penalties: near-verbatim duplicates of a moment already widely posted; political or social-issue topics; bait captions ("comment X to get…", "wait for the end").
- Instagram's statements don't make clear whether a source channel's own burned-in logo counts as a "watermark". Treat it as one.

### Gaps
- Instagram publishes no resolution threshold for "low resolution" and no numeric demotion size for any of these factors.
- The brief's "2025 rule that reels under 3 s or static don't get recommended" could not be confirmed. No primary source was found.

---

## 6. Audience geography and posting time

### Takeaway
Instagram has published **nothing** on how it chooses which countries see a Reel. The system cards rank on each viewer's own interests and engagement, not on the creator's location. In practice, reach spreads to wherever early viewers engage, and language is the main limiter. Meta's free AI dubbing (English/Spanish/Portuguese/Hindi, with lip sync) is the only official tool for crossing languages. Posting-time studies contradict each other and are vendor-only.

### Cited Findings
- Neither the Reels nor the Explore system card names country or location as a prediction. Candidates come from followed accounts plus reels similar to what the viewer recently engaged with. [Primary] — [IG Reels Chaining card](https://transparency.meta.com/features/explaining-ranking/ig-reels-chaining/); [IG Explore card](https://transparency.meta.com/features/explaining-ranking/ig-explore/)
- Some signals (e.g. off-platform shares) are used only "where data privacy laws permit". This may make the signal mix slightly different for EU/UK viewers. [Primary] — [IG Explore card](https://transparency.meta.com/features/explaining-ranking/ig-explore/); [IG Reels Chaining card](https://transparency.meta.com/features/explaining-ranking/ig-reels-chaining/)
- A secondary summary of Mosseri's comments says recommendations "stay domestic" unless foreign viewers engage, and advises turning on translations and watching country-level Insights. [Secondary/low] — [Kontentino](https://www.kontentino.com/q-and-a/instagram-global-reach/)
- **Meta AI translations:** free AI dubbing with optional lip sync. It launched Aug 2025 (English↔Spanish) and added Hindi and Portuguese by 9 Oct 2025. It is available to **all public Instagram accounts** in countries where Meta AI is available. Translated reels are labelled, and viewers can switch translations off. A per-language view metric was reported as planned. [Primary/Reporting] — [Meta newsroom, Oct 2025](https://about.fb.com/news/2025/10/translate-dub-and-lip-sync-your-reels-between-hindi-and-english-now-on-instagram-and-facebook/); [Meta for Creators](https://creators.facebook.com/blog/meta-ai-translations); [9to5Mac, 19 Aug 2025](https://9to5mac.com/2025/08/19/facebook-and-instagram-now-offer-ai-powered-dubbing-for-video-creators)
- "Your Algorithm" topic controls went global **in English** on 15 Apr 2026 (Explore) and 10 Jun 2026 (all of Instagram), so the US, UK and Australia get them first. [Primary] — [Instagram: Your Algorithm](https://about.instagram.com/blog/announcements/reels-algorithm-control)
- **Posting time (vendor, conflicting):**
  - **Later**, 6M+ posts: about 5 AM in the audience's local time is best overall; its Reels-specific slot is reported as Monday early hours (summaries disagree on 12 AM vs 4 AM). Updated 21 Apr 2026. [Vendor] — [Later](https://later.com/blog/best-time-to-post-on-instagram/)
  - **Buffer**, 9.6M posts (reported secondhand): Thu 9 AM, Wed 12 PM, Wed 6 PM. [Vendor, unverified] — [socialk.it citing Buffer](https://socialk.it/en/best-time-to-post/instagram)
  - **Metricool**, ~24M posts: engagement peak Tue 8 PM. [Vendor] — [Metricool](https://metricool.com/best-time-to-post-instagram/)
  - **Adobe Express**, 20,247 Reels: 3 AM ET averaged the most views; its figures are internally inconsistent. [Vendor] — [ppc.land](https://ppc.land/instagram-reels-posted-at-3-a-m-gain-2-1-times-the-views-of-9-p-m-posts/)

### Inferences
- For US/UK/AU/EU targets, the levers that matter are: English (or dubbed) audio; on-screen text in English; topics, references and speakers relevant to those markets; and posting so that the first test audience is awake. A practical window: about 07:00-09:00 UK time catches the UK/EU morning and the end of the Australian evening, and 12:00-14:00 US Eastern catches the US midday and the UK/EU evening. This is an inference, not a published rule. Posting time should carry low weight in a pre-post score.
- The accounts' own Insights (top countries, active times) are the only reliable source and should feed back into the rubric (Phase 5).
- For the India share of the audience, Meta's English↔Hindi dubbing is a free way to reuse the same clip.

### Gaps
- There is no primary statement on whether creator location, account country, language detection or the IP of early viewers sets a Reel's geography.
- There is no reliable cross-vendor agreement on posting time, and studies differ in time-zone basis and metric (views vs engagement rate).
- I found no US/UK/AU/EU-specific Instagram ranking differences other than the privacy-law signal note and the English-first rollout of Your Algorithm.

---

## 7. Posting cadence, account-level effects, and "Your Algorithm" / topic controls

### Takeaway
Mosseri gives no number for posting frequency: posting more tends to add reach, but consistency and quality matter more and burnout is a risk. The account-level effects that are documented are recommendation **eligibility** (originality over a rolling 30 days, repeat guideline breaches) and the poster's follower and engagement history as a Reels input. Vendor data shows reach *rate* falls as accounts grow. "Your Algorithm" (Dec 2025, now app-wide in English) lets viewers pick topics, which makes clear topic classification of each clip more important.

### Cited Findings

**Cadence**
- Mosseri, answering "How often should you post?" in a Reel, said it depends on the creator. Some succeed posting once a month, others post five Reels a day. Posting more tends to increase reach, but not everyone can sustain it, and burnout is a risk. [Reporting] — [RouteNote](https://routenote.com/blog/how-often-you-should-post-on-instagram/)
- Inman (2025) reports Mosseri putting quality ahead of quantity and recommending whatever schedule lets you post consistently for your ideal follower. [Secondary/low] — [Inman](https://www.inman.com/2025/03/07/head-of-instagram-reveals-secrets-to-social-media-success/)
- Instagram: consistent original posting is one of the most effective ways to grow. [Primary, Jan 2025] — [Instagram for Creators](https://creators.instagram.com/blog/the-latest-with-instagram)
- API limit: 400 media containers per rolling 24 hours per account. This is not a practical constraint for 1-3 Reels a day. [Primary] — [Meta for Developers](https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/media)

**Account-level effects**
- Information about the poster (follower count, engagement level) and the viewer's history with the poster are Reels ranking inputs. [Primary, 2023] — [Instagram Ranking Explained](https://about.instagram.com/blog/announcements/instagram-ranking-explained)
- Accounts that **mainly** post unoriginal content lose non-follower recommendations until a "significant percentage" of posts in a **30-day rolling window** are original. Repeated guideline breaches make "none of their posts" eligible "for a period of time". [Primary] — [Original Content Guidelines](https://creators.instagram.com/original-content-guidelines/); [Instagram Ranking Explained](https://about.instagram.com/blog/announcements/instagram-ranking-explained)
- **Socialinsider 2026 (business pages, Jan-Jun 2026, ~140k Reels via secondary summary):** Reel reach rate (reach ÷ followers) is 9.78% at 1k-5k followers, 7.55% at 5k-10k, 7.10% at 10k-50k and about 5% at 100k-1M. Reels engagement is about 0.48% per post in Q2 2026 (down two quarters running). Carousels are about 0.50%. [Vendor] — [Socialinsider](https://www.socialinsider.io/blog/instagram-benchmark-study/)

**Your Algorithm / topic controls**
- **10 Dec 2025:** launched in the US on Reels. Users see an AI-generated summary of the topics shaping their recommendations, and can type topics to see more or less of. Access is via the icon at the top right of Reels or Settings > Content preferences. **15 Apr 2026:** expanded to Explore, globally in English. **10 Jun 2026:** "live across all of Instagram" (Feed, Reels, Explore), globally in English. Feed recommendations now carry labels such as "From Running". Changes carry across surfaces. Instagram says nothing about how topics are assigned to creators' posts. [Primary] — [Instagram: Introducing a new way to see and control your algorithm](https://about.instagram.com/blog/announcements/reels-algorithm-control); [TechCrunch, 10 Dec 2025](https://techcrunch.com/2025/12/10/instagrams-new-your-algorithm-tool-gives-you-more-control-over-the-reels-you-see); [Engadget](https://www.engadget.com/social-media/instagram-will-let-you-control-which-topics-its-algorithm-recommends-133002612.html)
- The Explore card lists "Tune Your Algorithm", "Not Interested" and "Interested" as user controls. "Interested" and "Not Interested" taps are also predictions in the ranking. [Primary] — [IG Explore card](https://transparency.meta.com/features/explaining-ranking/ig-explore/)

### Inferences
- With five niches and one Instagram account each, keep each account tightly on one topic so the topic classifier (now visible to viewers as "From <topic>" labels) files every clip under the niche's topics. Off-topic clips risk "Not Interested" taps and weak classification. A rubric item for **topic clarity** (is the topic obvious from audio, on-screen text and caption within the first seconds?) is justified.
- Cadence: 1-2 Reels a day per account is consistent with Mosseri's "more tends to help if quality holds". The binding constraint is the ratio of original to unoriginal posts over 30 days, not the count. Watch Account Status weekly and treat an "ineligible for recommendation" flag as a stop signal for that account.
- Expect follower-relative reach to fall as accounts grow. Judge clips on per-reach ratios (sends/reach, likes/reach, average watch time, skip rate), not raw views.

### Gaps
- There is no primary statement that posting too often hurts reach, and no evidence that deleting or archiving underperforming reels helps or hurts. Instagram doesn't say whether one ineligible post affects the account's other posts beyond the stated rules.
- How Instagram assigns topics to a reel for Your Algorithm is undocumented.
- Mosseri's cadence Reel is undated in the coverage I found.
