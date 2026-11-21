# YouTube Shorts ranking and platform conventions (2025-2026), for scoring candidate clips

Research date: 19 Nov 2026. Confidence labels: **[Primary]** = YouTube Help Center, YouTube/Google blogs, YouTube staff on record; **[Press]** = reputable reporting of YouTube statements; **[Vendor]** / **[Creator]** = third-party data or analysis, lower confidence. Items older than 2025 are marked **(older)** with a note on whether they still hold.

## 1. What signals does the Shorts feed use, and how are Shorts views counted now?

### Takeaway
YouTube confirms only a broad signal list (viewing behaviour, likes, subscriptions, feedback including satisfaction surveys, channel reputation and quality) and has never published weights or thresholds for Shorts. The metric that matters most in practice is whether viewers "stay to watch" past the opening seconds. That decides whether a play becomes an "engaged view", and average view duration (AVD) and average percentage viewed (APV) are measured only over those engaged viewers. Since 31 Mar 2025 the public view count counts every start or replay, so it is inflated and should not be used for scoring.

### Cited Findings
**Official signal list**
- YouTube's general recommendations explainer names "viewing behaviour, likes, dislikes, subscriptions and feedback", including "feedback, including from satisfaction surveys", plus "reputation and the quality of a channel" as inputs. It uses external evaluators to judge quality. The page does not mention Shorts, location or language, and gives no weights. [Primary] — [YouTube: How YouTube Works, Recommendations](https://www.youtube.com/howyoutubeworks/product-features/recommendations/)
- Shorts and long-form have **separate recommendation systems**, "optimized for each". The systems "understand cross-format viewing" but "primarily focus on serving the unique viewing patterns of each format". Viewers "engage with a broader range of content in the fast-paced Shorts feed". YouTube says it has seen no evidence of Shorts hurting long-form performance. Published 6 May 2025. [Primary] — [YouTube Official Blog, "Shorts truths: Debunking common myths"](https://blog.youtube/creator-and-artist-stories/debunking-common-myths-about-youtube-shorts/)
- Todd Sherman (Shorts Product Lead) named watch time, re-watches, likes, shares and comments as signals, and said Shorts matching is broader than in the main feed. His advice was to "think audience, not algorithm" ("The audience is the algorithm"). **(older: Aug 2023; still the most detailed on-record staff statement, and consistent with the 2025 blog post.)** [Press] — [Social Media Today, 24 Aug 2023](https://www.socialmediatoday.com/news/youtube-advice-for-shorts-creators-hashtags-algorithm/691835/); [Search Engine Journal, 28 Aug 2023](https://www.searchenginejournal.com/youtube-explains-how-shorts-algorithm-works/494953/)
- Sherman said a Shorts view should reflect "intent of watching". The exact view thresholds are deliberately not public, to prevent gaming. **(older: 2023)** [Press] — [Search Engine Journal](https://www.searchenginejournal.com/youtube-explains-how-shorts-algorithm-works/494953/)

**Viewed vs swiped away / Stayed to watch**
- In Studio's reach report, "Viewed (vs. swiped away)" is "the percentage of times viewers viewed your Shorts versus swiped away". The content report shows it under "How many chose to view". [Primary] — [YouTube Help: Understand your video reach](https://support.google.com/youtube/answer/9314355?hl=en) (definition taken from the search snippet); [YouTube Help: content performance](https://support.google.com/youtube/answer/12220281)
- Current Help definitions: **Engaged views** = "how many times viewers stayed to watch past the initial seconds, not including any loops" (co-views also excluded). **Stayed to watch** = the percentage of viewers who continued past the opening seconds. **AVD** = "average minutes watched among those who stayed to watch". **APV** = "average percentage of a video watched among those who stayed to watch". The page does not say how many seconds count as "initial seconds", or whether APV can exceed 100%. [Primary] — [YouTube Help 12220281](https://support.google.com/youtube/answer/12220281)
- YouTube publishes **no official benchmark** for viewed vs swiped away. Third-party guides suggest aiming for 75-80% "viewed". [Vendor, low confidence; no sample given] — [Subscribr](https://subscribr.ai/youtube-strategy/youtube-shorts-analytics-metrics-viral)

**View-count change (31 Mar 2025)**
- From 31 Mar 2025, a Shorts view counts "the number of times a Short starts to play or replay", with "no minimum watch time requirement". The old metric was renamed "Engaged views" and is shown in Analytics (Advanced mode). YPP eligibility and Shorts revenue sharing use **engaged** views (the threshold is 1,000 subscribers plus 10M qualified Shorts views in 90 days). YouTube advises comparing pre- and post-change Shorts on engaged views. [Primary] — [YouTube Help 10059070](https://support.google.com/youtube/answer/10059070?hl=en); [TechCrunch, 26 Mar 2025](https://techcrunch.com/2025/03/26/youtube-is-changing-how-youtube-shorts-views-are-counted); [Tubefilter](https://www.tubefilter.com/2025/03/26/youtube-shorts-views-counting-stats/)
- From **Nov 2026**, public view counts on watch pages also include estimated TV co-views. [Primary] — [YouTube Help 12220281](https://support.google.com/youtube/answer/12220281)
- Shorts revenue: each creator's share of the Creator Pool is based on their share of eligible engaged views **per country**. Creators keep 45% of their allocated revenue. A Short with music sends half (1 track) or two-thirds (2 tracks) of its pool contribution to music licensing. [Primary] — [YouTube Help 12504220, Shorts monetisation](https://support.google.com/youtube/answer/12504220?hl=en)

**Likes, dislikes, "not interested" (July 2026 change)**
- On 3 Jul 2026 (Creator Insider), Shorts **dropped the dislike button** and replaced the thumbs-up with a heart. 2x speed, mute and clear-screen controls were added. Rene Ritchie said the overlapping buttons caused viewer confusion and "ambiguity for our recommendation systems over when which is being used for what". "Not interested" and "Don't recommend this channel" remain, with more granular feed-tuning controls in the three-dot menu. No weights were given. [Press, quoting Ritchie] — [PPC Land, 5 Jul 2026](https://ppc.land/youtube-kills-shorts-dislike-button-adds-2x-speed-and-mute-today/)

**Unofficial claims about ranking shifts**
- Creator analyst Mario Joos (not a YouTube employee) claimed that from ~7 Sep 2025 the objective moved from "expected watch time per impression" to "expected satisfied watch time per click from impressions", citing declines in 7 large Shorts channels. Creators also reported ~30% view drops in Aug 2025. YouTube gave **no official explanation**. [Creator, low confidence] — [PPC Land, 2 Dec 2025](https://ppc.land/youtube-creators-report-drops-in-shorts-viewership-after-september-algorithm-change/)
- Google's Q3 2025 earnings call: recommendation systems are driving Shorts watch-time growth, and Gemini models are improving discovery. Pichai said US Shorts now earn more revenue per watch hour than traditional in-stream. [Primary, earnings call as reported] — [PPC Land](https://ppc.land/youtube-creators-report-drops-in-shorts-viewership-after-september-algorithm-change/)

### Inferences
- For scoring, the most useful proxy target is **P(stay past opening seconds) × APV among stayers**, with rewatch/loop potential and share/comment-worthiness as secondary terms. Likes now give a cleaner positive signal (no dislike). Satisfaction surveys and "not interested" penalise clickbait that fails to pay off.
- Public Shorts view counts after Mar 2025 (and TV co-views from Nov 2026) are not comparable to pre-change data. Any feedback loop in the dashboard should store **engaged views, stayed-to-watch %, AVD and APV**, not public views.
- Because engaged views exclude loops, a high loop rate inflates public views but not engaged views or revenue. It may still help ranking: Sherman listed re-watches as a signal in 2023.

### Gaps
- No official numeric thresholds exist for stayed-to-watch %, APV, like or share rates, or the length of "initial seconds". YouTube deliberately withholds them.
- No official confirmation of relative weights (shares vs likes vs comments vs subscribes after viewing), or of exactly how satisfaction surveys are used for Shorts.
- Not confirmed whether APV can exceed 100% under the post-2025 definitions.
- Creator-circulated benchmarks (e.g. "50-60% viewed is average", "strong hooks get 3-5x impressions per Creator Insider") could not be traced to a primary or attributable source.

## 2. What have YouTube's own people said about hooks, the first seconds, testing new audiences, and why a Short stops getting views?

### Takeaway
YouTube's on-record line is consistent: a new Short is shown to an exploratory audience, distribution continues only while successive audiences keep watching rather than swiping, and early views can fall off as the system searches for the right audience. YouTube now ships pre-publish tools aimed squarely at the hook and pacing, which confirms the opening seconds matter, but staff give no numeric hook rule.

### Cited Findings
- Sherman: a Short may get "a few hundred or a few thousand views" and then fall off while the system looks for an audience. He called these early views exploratory. **(older: 2023)** [Press] — [Search Engine Journal](https://www.searchenginejournal.com/youtube-explains-how-shorts-algorithm-works/494953/)
- Ritchie (in a Think Media interview, as summarised) described the earliest Shorts views as closer to impressions than to traditional views. He said the system can find new audiences, but those audience pools can be exhausted, so a Short's performance appears to drop. [Secondary summary, medium-low confidence] — [Recapio digest of Think Media interview](https://recapio.com/digest/youtube-employee-reveals-the-real-reason-you-re-not-getting-views-by-think-media)
- Long-form viewers choose videos, while Shorts viewers mostly arrive by swiping through the feed. Most Shorts traffic comes from the feed, not the Shorts shelf. **(older: 2023)** [Press] — [Search Engine Journal](https://www.searchenginejournal.com/youtube-explains-how-shorts-algorithm-works/494953/)
- **"Get feedback" (pre-publish, Shorts):** a button in the Shorts upload flow gives private suggestions on the opening **hook, pacing and visuals** before posting. YouTube Help now lists it ("analyzes the video's hook, pacing, and more"). It rolled out around Aug-Sep 2026; sources disagree on the exact date and on whether it is AI-based. It does not predict views. [Primary + Press] — [YouTube Help 10059070](https://support.google.com/youtube/answer/10059070?hl=en); [Search Engine Journal](https://www.searchenginejournal.com/youtube-gives-you-feedback-on-shorts-before-publishing/589088/); [TechWyse](https://www.techwyse.com/news/platform-updates/youtube-shorts-pre-publish-feedback-retention)
- At Made on YouTube 2026, YouTube said creators will be able to test **up to three video cuts** to see which hook performs best ("coming soon"). PPC Land reports this covers Shorts too. The launch date is unverified. [Primary, via search excerpt; Press] — [YouTube Blog, Made on YouTube 2026](https://blog.youtube/news-and-events/made-on-youtube-new-tools-power-creation-journey/); [PPC Land](https://ppc.land/youtube-to-test-up-to-3-versions-of-one-video-on-real-viewers-shorts-too/)
- Related-video links: YouTube's own guide warns that if a viewer clicks through and "has to hunt" for the promised content, they will swipe away. The payoff should come immediately. [Primary] — [YouTube Blog, related videos traffic guide](https://blog.youtube/creator-and-artist-stories/youtube-related-videos-traffic-guide/)
- Sherman: there is no ideal length; prioritise the story over hitting a duration. **(older: 2023, when Shorts were capped at 60 s)** [Press] — [Search Engine Journal](https://www.searchenginejournal.com/youtube-explains-how-shorts-algorithm-works/494953/)

### Inferences
- Rubric item: **the hook must land in the first ~1-3 seconds** (the "initial seconds" gate). Clips that open on a mid-sentence fragment, a setup without tension, or dead air should be penalised heavily. The seconds figure is a practitioner convention; YouTube publishes no number.
- Rubric item: **the payoff must arrive within the clip and match the hook**. YouTube's satisfaction framing and its "don't make them hunt" advice both penalise bait-and-switch.
- A Short "stopping" after a few hundred or thousand views is expected behaviour (an exploratory pool that did not convert), not a penalty. Pre-post scoring should therefore aim at the first-pool stay rate.

### Gaps
- No 2025-2026 on-record Todd Sherman interview was found. The detailed Sherman material dates from 2023.
- I could not obtain a transcript of Ritchie's "why Shorts stop getting views" remarks, only secondary summaries.
- No official figure for how many seconds count as the "initial seconds" for engaged views.

## 3. Length: what is known about length vs reach, and the Content ID rule for Shorts over 1 minute?

### Takeaway
Shorts can be up to 3 minutes for uploads on or after 15 Oct 2024. Any Short over 60 s with **any** active Content ID claim, manual claims included, is blocked worldwide: it cannot be played, recommended or monetised. YouTube says there is no ideal length. The only large vendor dataset (108k Shorts) shows median views peaking at 11-20 s and collapsing past 60 s. That data is correlational and from a vendor.

### Cited Findings
- Three-minute Shorts: uploads on or after **15 Oct 2024** (Official Artist Channels: on or after 8 Dec 2025) with a square or vertical aspect ratio, up to 3 min, are Shorts. [Primary] — [YouTube Help 15424877](https://support.google.com/youtube/answer/15424877?hl=en)
- **Content ID rule:** a Short over 1 minute "with an active copyright claim of any type, including manual claims" is "blocked globally". It is not playable, not recommended and not monetised until the claim is resolved, with no channel penalty. Shorts under 1 minute are unchanged. [Primary] — [YouTube Help 15424877](https://support.google.com/youtube/answer/15424877?hl=en)
- Shorts audio library: most songs can be used for up to **90 s** in a 3-minute Short; "some tracks may be limited to 60 or 30 seconds". YouTube Audio Library royalty-free music "won't receive a Content ID claim". [Primary] — [YouTube Help 15424877](https://support.google.com/youtube/answer/15424877?hl=en)
- Claimed Shorts over 1 minute are listed as ineligible for monetisation. [Primary] — [YouTube Help 12504220](https://support.google.com/youtube/answer/12504220?hl=en)
- **Quso.ai dataset**: 108,138 "matured" Shorts (live 14+ days), from a 508k-post, 1,900-creator, 80-country dataset covering about 12 months, published 29 Jun 2026. Median views by length:

  | Length | Median views |
  |---|---|
  | 0-10 s | 514 |
  | 11-20 s | **901** |
  | 21-30 s | 542 |
  | 31-45 s | 347 |
  | 46-60 s | 188 |
  | 61-90 s | 186 |
  | 90 s+ | 51 |

  No retention data, no niche breakdown, correlational only. [Vendor, medium-low confidence] — [Quso.ai research](https://quso.ai/research/youtube-shorts-length)
- A secondhand claim of a 2025 study of ~5,400 Shorts found 50-60 s Shorts drew far more views than those under 10 s. The original study could not be checked. It conflicts with Quso. [Vendor, unverified] — [Fluxnote](https://fluxnote.io/guides/how-long-should-youtube-shorts-be-viral)
- An Adobe survey (Mar 2026) found 46% of creators *believe* under 30 s is ideal. This is opinion, not performance data. [Survey, low relevance] — [Adobe Express](https://www.adobe.com/express/learn/blog/youtube-shorts-length-study)
- OpusClip claims 15-30 s Shorts "consistently" get the highest retention, often over 80%, with no sample or method shown. [Vendor, unsupported] — [OpusClip blog](https://opus.pro/blog/ideal-youtube-shorts-length-format-retention)
- A Bytecap evidence review concludes there is no universal winning duration, and notes that public datasets measure what creators made, not randomised outcomes. [Vendor] — [Bytecap](https://www.bytecap.io/research/best-youtube-shorts-length)

### Inferences
- **Hard gate for the rubric:** any candidate over 60 s must have **zero Content ID risk**. That means no background music, stream overlays with licensed tracks, TV or film inserts, or third-party audio. One manual claim makes the clip globally invisible. For podcast, stream and documentary sources, keep clips at or under 60 s unless the audio is verified clean.
- **Soft length prior:** reward 15-35 s where the moment fits and stays complete. Apply a mild penalty for 46-60 s and a strong penalty above 60 s unless the story clearly needs it. Treat this as a prior, not a rule, given the conflicting vendor data and YouTube's "no ideal length".
- Shorter clips raise APV and loop rate mechanically. That likely explains part of the short-length advantage, but it does not mean truncating a payoff is good.

### Gaps
- No YouTube-published data on length vs reach, and no first-party 3-minute Shorts performance data.
- No vendor study with retention or engaged-view outcomes (rather than raw views) by length at a large sample size.
- No niche-level length data (e.g. podcast and interview clips vs general content).

## 4. Titles, descriptions, hashtags, on-screen text, search and discovery, thumbnails, audio and captions

### Takeaway
On-platform metadata matters less for the swipe feed than for search, channel pages and related-video surfaces. YouTube's firm rules are: titles up to 100 characters, more than 60 hashtags means all are ignored, custom Shorts thumbnails exist (since July 2026, YPP channels, desktop) but cannot be A/B tested, and royalty-free Audio Library music avoids Content ID. YouTube says trending sounds help discovery but are not required. YouTube has issued nothing on whether burned-in captions affect ranking.

### Cited Findings
**Titles, descriptions, hashtags**
- Shorts titles are limited to **100 characters**. [Primary] — [YouTube Help 10059070](https://support.google.com/youtube/answer/10059070?hl=en)
- If a video has **more than 60 hashtags, YouTube ignores all of them**. Only a few appear above the title. [Primary, via search excerpt] — [YouTube Help: hashtags](https://support.google.com/youtube/answer/6390658?hl=en)
- Sherman: hashtags are optional. They can help when tied to a real-world event or a topic. **(older: 2023)** [Press] — [Social Media Today](https://www.socialmediatoday.com/news/youtube-advice-for-shorts-creators-hashtags-algorithm/691835/)
- No YouTube statement found (2025-2026) that `#shorts` is needed for classification. Classification is by aspect ratio (square or vertical) and length up to 3 min. [Primary] — [YouTube Help 15424877](https://support.google.com/youtube/answer/15424877?hl=en)

**Search and discovery surfaces**
- Shorts surface in the Shorts feed, **search results across devices (including smart TVs and consoles)**, the homepage, the channel page and subscriptions. [Primary] — [YouTube Help 10059070](https://support.google.com/youtube/answer/10059070?hl=en)
- Search ranking weighs "relevance, engagement and quality". [Primary] — [How YouTube Works](https://www.youtube.com/howyoutubeworks/product-features/recommendations/)
- Jan 2026 search-filter update: a **"Shorts" option under Type** (so viewers can include or exclude Shorts), "Sort by" renamed "Prioritize", "View count" renamed "Popularity", and sort-by-upload-date and "Last hour" removed. [Press] — [9to5Google, 8 Jan 2026](https://9to5google.com/2026/01/08/youtube-search-filters/); [BetaNews](https://betanews.com/2026/01/09/youtube-introduces-new-search-filters-with-the-option-to-avoid-shorts/)

**Related video link, remix**
- A Short can carry **one related-video link** to another video on the same channel (long-form, live or Short). **(older: introduced 2023; still current per 2025-2026 guides)** [Press] — [Search Engine Land](https://searchengineland.com/youtube-enables-linking-shorts-long-form-videos-430655); [YouTube Blog guide](https://blog.youtube/creator-and-artist-stories/youtube-related-videos-traffic-guide/)
- YouTube released an AI "remix" tool (Mar 2026) for reimagining other channels' videos. After the Oct 2026 originality update it is unclear whether remixes are still recommended. [Press] — [9to5Google, 2 Oct 2026](https://9to5google.com/2026/10/02/youtube-wont-recommend-unoriginal-shorts/)

**Thumbnail / cover frame**
- Sherman: Shorts can use a chosen frame as the thumbnail, and most traffic comes from the feed (where the thumbnail is not shown). **(older: 2023)** [Press] — [Search Engine Journal](https://www.searchenginejournal.com/youtube-explains-how-shorts-algorithm-works/494953/)
- Late July 2026: **custom thumbnail uploads for Shorts** rolled out to YPP channels on desktop. Picking any frame is mobile-only, Studio offers 3 suggested frames, and **Test & Compare (A/B) does not work for Shorts thumbnails**. [Press] — [Tubefilter, 24 Jul 2026](https://www.tubefilter.com/2026/07/24/youtube-shorts-custom-thumbnails-neal-mohan-feature-update/amp/); [PPC Land](https://ppc.land/youtube-ends-2-year-wait-for-shorts-thumbnails-but-blocks-a-b-testing/); [Relevant Audience](https://www.relevantaudience.com/social-media-marketing/youtube-shorts-custom-thumbnails-no-ab-testing/)

**Audio**
- "Shorts only work with trending sounds" is a myth per YouTube. Trending sounds help discoverability but are not required, and original content can succeed (May 2025). [Primary] — [YouTube Blog myths post](https://blog.youtube/creator-and-artist-stories/debunking-common-myths-about-youtube-shorts/)
- Music has a revenue cost: 1 track sends half of that Short's pool contribution to music licensing, 2 tracks send two-thirds. YouTube says a creator's own allocation from the Creator Pool is not reduced by music use. [Primary] — [YouTube Help 12504220](https://support.google.com/youtube/answer/12504220?hl=en)

**Captions and on-screen text**
- No YouTube Help or blog guidance was found on burned-in captions or on-screen text as a ranking factor. Auto-captions are a viewer-controlled toggle whose position and style creators cannot control. [Vendor] — [Reap safe-zones guide](https://reap.video/blog/short-form-video-safe-zones)
- Vendor safe-zone numbers disagree, e.g. a caption band at ~40-75% from the top vs a start at ~55% from the top, and a bottom dead zone of ~300 px vs 310-450 px on a 1080×1920 frame. [Vendor, low confidence] — [Reap](https://reap.video/blog/short-form-video-safe-zones); [Eklipse](https://blog.eklipse.gg/beginner-guide-2/youtube-shorts-caption-placement-safe-zone.html)

### Inferences
- Rubric: title (≤100 chars) should be **searchable** (speaker name, topic, a question) as well as hook-like, because Shorts rank in search across devices and the Jan 2026 filter makes Shorts-only searches easier. Use 3-5 relevant hashtags, never anywhere near 60. `#shorts` is optional.
- Thumbnail quality is a low-weight rubric item for feed reach, but a non-zero one for search, channel-page and related surfaces. Choose a frame with a clear face and expression. Custom upload needs YPP.
- Burned-in word-by-word captions (the project's plan) are a practitioner convention for sound-off viewing, not a documented ranking factor. Keep text inside the centre band, clear of the bottom ~20% and right-side UI.
- Avoid adding licensed music to podcast or interview clips: it adds Content ID risk (fatal over 60 s) and diverts revenue, for no documented ranking benefit.

### Gaps
- No primary data on whether hashtags, title keywords or descriptions affect *feed* (not search) distribution of Shorts.
- No primary statement on captions, on-screen text, or text-heavy hooks and ranking.
- Related-video-link click-through figures circulating (e.g. ~0.05%, or "a few hundred per 100k views") are anecdotal and could not be traced to a reliable source.
- No official safe-zone spec for Shorts UI overlays was found.

## 5. Posting cadence, channel-level effects (new channels, consistency, niche) and audience geography

### Takeaway
YouTube says posting volume alone does not raise or lower reach, but mass low-quality output, deleting and re-uploading, and channels that mainly re-upload others' clips are penalised. Channel reputation and quality is an official recommendation input. YouTube has published nothing on how it chooses which countries see a Short. The only levers are the language of the content, dubbing, and whom the early audiences turn out to be.

### Cited Findings
- Sherman: posting more does not by itself expand or shrink reach, but many low-quality clips can hurt ("making a better video and fewer of them"). Re-uploading "gets seen as spam in our systems". On deleting and reposting: "I would not advise that." **(older: 2023; consistent with the 2025-2026 originality and inauthentic-content moves)** [Press] — [Social Media Today](https://www.socialmediatoday.com/news/youtube-advice-for-shorts-creators-hashtags-algorithm/691835/)
- Posting time reportedly has no influence on Shorts visibility (Sherman, as summarised). **(older: 2023)** [Press, secondary] — [Blog du Modérateur](https://www.blogdumoderateur.com/youtube-explique-comment-fonctionne-algorithme-shorts/)
- "Reputation and the quality of a channel" is weighed in deciding how, when and to whom content is surfaced. [Primary] — [How YouTube Works](https://www.youtube.com/howyoutubeworks/product-features/recommendations/)
- **Oct 2026 originality update** (channel-level): channels "primarily aggregating or reuploading" other creators' videos "without significant changes" get reduced reach (see Q6). [Press, quoting YouTube] — [Dexerto](https://www.dexerto.com/youtube/youtube-cracks-down-on-clipping-channels-in-shorts-update-prioritizing-original-content-3415700/); [Search Engine Journal](https://searchenginejournal.com/youtube-original-shorts-reposted-clips-reach/591774/)
- Shorts can help a channel grow by introducing it to new audiences. Responding to comments builds community (May 2025). [Primary] — [YouTube Blog myths post](https://blog.youtube/creator-and-artist-stories/debunking-common-myths-about-youtube-shorts/)

**Geography and language**
- The recommendations explainer does not mention country, location or language. [Primary] — [How YouTube Works](https://www.youtube.com/howyoutubeworks/product-features/recommendations/)
- Shorts revenue is allocated per country, based on each creator's share of engaged views in that country. Audience geography therefore affects earnings directly. [Primary] — [YouTube Help 12504220](https://support.google.com/youtube/answer/12504220?hl=en)
- Auto-dubbing has been available to everyone since Feb 2026 (27 languages). YouTube says dubbing has "no negative impact" on the original video's discovery and may help discovery in other languages. ~6M daily viewers watched 10+ min of auto-dubbed content in Dec 2025. [Primary + Press] — [Google blog (India)](https://blog.google/intl/en-in/products/platforms/unlocking-a-global-audience-with-auto-dubbing/); [TBS News](https://www.tbsnews.net/node/1353236)
- Pichai (Q3 2025): in the **US**, Shorts earn more revenue per watch hour than traditional in-stream. [Primary, earnings call as reported] — [PPC Land](https://ppc.land/youtube-creators-report-drops-in-shorts-viewership-after-september-algorithm-change/)

### Inferences
- Per-channel cadence should be chosen for quality per clip, not volume. A rubric with a strict quality cutoff (post only the top-scored clips) fits YouTube's stated position better than a fixed daily quota. Never delete and re-post a weak Short.
- Niche focus is not an explicit YouTube rule. However, "the audience is the algorithm" and exploratory seeding imply that a coherent channel gives later Shorts a better-matched starting audience. This is an inference, not a YouTube statement.
- For US, UK, AU and EU targeting, the controllable levers are: English speech and English on-screen text, culturally Western-relevant topics and speakers, English titles, and possibly auto-dubbing for non-English EU markets. No primary source confirms how strongly these steer country distribution.

### Gaps
- No primary or press source explains how YouTube chooses the countries or languages of a Short's seed audience, or whether channel location or upload IP matters.
- No primary data on new-channel "cold start" behaviour for Shorts in 2025-2026.
- No primary statement on an ideal posting frequency (YouTube explicitly declines to give one).

## 6. Changes announced in 2025-2026

### Takeaway
The changes that matter most for a podcast and interview clipping operation are the **Oct 2026 originality update** (reduced reach for channels that mainly re-upload others' clips without significant changes, where minor technical edits or template edits are not enough) and the **July 2025 "inauthentic content" rename** (monetisation). Next in importance are the Mar 2025 view-count change, the July 2026 removal of Shorts dislikes, custom Shorts thumbnails (July 2026), more prominent AI labels (May 2026), pre-publish hook feedback (Aug-Sep 2026), and the Jan 2026 search filters.

### Cited Findings
**Timeline**
- **26/31 Mar 2025:** Shorts views count every start or replay. "Engaged views" is kept for YPP and monetisation. [Primary] — [YouTube Help 10059070](https://support.google.com/youtube/answer/10059070?hl=en); [TechCrunch](https://techcrunch.com/2025/03/26/youtube-is-changing-how-youtube-shorts-views-are-counted)
- **6 May 2025:** YouTube blog confirms separate Shorts and long-form recommendation systems, and says trending sounds are helpful but not required. [Primary] — [YouTube Blog](https://blog.youtube/creator-and-artist-stories/debunking-common-myths-about-youtube-shorts/)
- **15 Jul 2025:** the YPP "repetitious content" guideline was renamed **"inauthentic content"**, clarifying that mass-produced or repetitive content (e.g. near-identical narrated stories, slideshows with repeated narration) is not monetisable. YouTube's liaison said reaction and commentary formats with meaningful creative input are not targeted, and the policy applies however the content is made, AI or not. [Press] — [Plagiarism Today, 8 Jul 2025](https://www.plagiarismtoday.com/2025/07/08/youtube-targets-inauthentic-content/); [Search Engine Journal](https://www.searchenginejournal.com/youtube-monetization-update-spam-not-reaction-channels/550755/); [exchange4media](https://www.exchange4media.com/digital-news/youtube-issues-clarification-on-monetisation-policy-update-after-creator-backlash-145327.html)
- **Standing Shorts monetisation rule:** ineligible content includes "non-original Shorts, such as unedited clips from others' movies or TV shows", re-uploads of other creators' content from YouTube or other platforms, and compilations with no original content added. [Primary] — [YouTube Help 12504220](https://support.google.com/youtube/answer/12504220?hl=en)
- **Aug-Sep 2025:** creators reported Shorts declines and an alleged shift to "satisfied watch time". **Unconfirmed by YouTube.** [Creator] — [PPC Land](https://ppc.land/youtube-creators-report-drops-in-shorts-viewership-after-september-algorithm-change/)
- **8-9 Jan 2026:** search filters added a Shorts type filter and removed sort-by-upload-date. [Press] — [9to5Google](https://9to5google.com/2026/01/08/youtube-search-filters/)
- **Feb 2026:** auto-dubbing opened to all creators (27 languages). [Primary] — [Google blog](https://blog.google/intl/en-in/products/platforms/unlocking-a-global-audience-with-auto-dubbing/)
- **May 2026:** AI labels became more prominent. On Shorts the label is an **overlay on the video**. YouTube may auto-apply labels to undisclosed realistic AI content. YouTube says a label alone does not change recommendation or monetisation eligibility. (The disclosure requirement itself has been in place since 2024-25.) [Primary + Press] — [Google blog, Improving AI labels](https://blog.google/intl/en-in/products/platforms/improving-ai-labels-for-viewers-and-creators/); [PPC Land](https://ppc.land/youtube-shifts-generative-ai-labels-to-spots-viewers-will-actually-see/); [Social Media Today](https://www.socialmediatoday.com/news/youtube-introduces-more-prominent-ai-labels/821305/)
- **3 Jul 2026:** Shorts dislike button removed and the like became a heart. Ritchie said the old overlapping buttons created ambiguity for the recommendation systems. [Press] — [PPC Land](https://ppc.land/youtube-kills-shorts-dislike-button-adds-2x-speed-and-mute-today/)
- **Late Jul 2026:** custom Shorts thumbnails for YPP channels (desktop), with no A/B testing. [Press] — [Tubefilter](https://www.tubefilter.com/2026/07/24/youtube-shorts-custom-thumbnails-neal-mohan-feature-update/amp/)
- **Aug-Sep 2026:** pre-publish Shorts "Get feedback" (hook, pacing, visuals). Three-cut hook testing announced as "coming soon". [Primary + Press] — [YouTube Help 10059070](https://support.google.com/youtube/answer/10059070?hl=en); [Search Engine Journal](https://www.searchenginejournal.com/youtube-gives-you-feedback-on-shorts-before-publishing/589088/)
- **1 Oct 2026 originality update:** Rene Ritchie (Creator Insider) and a YouTube Help Community post said Shorts recommendations will "further prioritize original content and reduce the reach of content re-uploaded from other creators". Channels "primarily aggregating or reuploading" others' videos "without significant changes" get less reach. Remixers must add their own value, "not just VO descriptions of what's happening on screen, minor technical edits, or template-based bulk changes". Suggested value-adds are commentary, analysis and storytelling. This affects reach, not monetisation (the reused-content policy already covers that). No start date, no threshold for "enough", and no dashboard showing whether a channel is affected. No mention of clipping programs, rights-holder-authorised clips, or creators clipping their own long-form. [Press, quoting YouTube] — [Search Engine Journal](https://searchenginejournal.com/youtube-original-shorts-reposted-clips-reach/591774/); [9to5Google](https://9to5google.com/2026/10/02/youtube-wont-recommend-unoriginal-shorts/); [Dexerto](https://www.dexerto.com/youtube/youtube-cracks-down-on-clipping-channels-in-shorts-update-prioritizing-original-content-3415700/); YouTube Help Community thread as cited by 9to5Google (not opened directly): [support.google.com thread 470890423](https://support.google.com/youtube/thread/470890423/prioritizing-original-content-on-shorts?hl=en)
- **Nov 2026:** watch-page public view counts include estimated TV co-views. [Primary] — [YouTube Help 12220281](https://support.google.com/youtube/answer/12220281)

### Inferences
- **The biggest risk for a clip-from-others operation is the Oct 2026 update plus the inauthentic and reused-content rules.** A pipeline that only cuts, reframes to 9:16 and burns captions with a template is close to what YouTube calls "minor technical edits or template-based bulk changes". Reach can then be reduced at the **channel** level, beyond any one clip's score. The rubric should include an explicit **"added value" criterion**: original framing or commentary hook, on-screen context, a narrative edit that combines moments, or analysis. The clipper's caption and hook-writing step should produce real context, not just transcription.
- Clipping-program campaigns (rights-holder approved) may or may not be treated differently. YouTube's wording targets re-uploads of "other creators'" content and says nothing about authorisation, so it is safest to assume no exemption until confirmed.
- For open-content sources (CC or public domain), a licence makes re-use *legal*, but it does not make the clip *original* in YouTube's sense. Reach and monetisation rules still apply.
- AI labels are not relevant to real footage with AI-chosen cuts and captions. They become relevant only if synthetic visuals or voices are added. YouTube says the label itself does not reduce reach.

### Gaps
- No primary definition of "significant changes", or of how YouTube detects re-uploads (fingerprinting vs channel classification).
- Unknown whether rights-holder-authorised clipping (e.g. paid clipping campaigns) or official clip channels are exempt from the Oct 2026 reach reduction.
- No official confirmation of a Sep 2025 objective change for Shorts ranking.
- No primary YouTube page found with the exact wording of the Oct 2026 announcement (only press quotes and a Help Community thread reference).
