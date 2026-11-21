# The seven "Claude prompts for Instagram growth" as clip-judge criteria: evidence, thresholds and platform conflicts

*Researched 21 Nov 2026 for the clipper judge (`clipper/prompts/judge/rubric.yaml`).*

*Evidence labels:*
- ***[PLATFORM]*** *YouTube, Meta or Instagram's own page, or an executive on record.*
- ***[PEER-REVIEWED]*** *Academic study.*
- ***[VENDOR]*** *Data from an analytics or clipping-tool company. Lower confidence.*
- ***[PRACTITIONER]*** *Creator or agency opinion, or an anecdote.*
- ***[SECONDARY]*** *Press or blog summary of something I did not check at source.*

*Other markers:*
- ***(prior notes)*** *Carried over from `research_notes/Shorts and Reels clip ranking/`. Those pages were fetched on 19 Nov 2026 and not re-fetched today.*
- ***(not fetched)*** *Cited from a DOI or a search snippet only.*
- ***(older)*** *Published before 2025.*

*How the pipeline shapes these notes. The judge scores moments cut from long-form talk, so it cannot change what the speaker said. The edit stage writes the hook card, the story text and the closing line only after the judge has chosen the clips (DECISIONS.md / CLAUDE.md: "Clipper screen and judge" comes before "Clipper edit"). Each of the seven lines therefore becomes one or more of:*
- *(a) something the judge can score in the moment itself;*
- *(b) a rule for the edit writer, checked by an edit check;*
- *(c) a gate.*

---

## 1. Shares and trends (line 1: "analyse the latest 10 viral trends, create 5 explosive ideas with high share potential")

### Takeaway
**Sends.** Instagram's head names sends per reach as one of the three signals that matter most. Sends count slightly more for non-followers, and nearly all of a new clip account's reach comes from non-followers. YouTube lists shares among its Shorts signals but publishes no weight.

**Trends.** No primary evidence shows that trend formats such as trending audio or meme templates lift reach, and they suit talk clips poorly. Trending *topics* might help, but the judge can't know what is trending without a live, dated data feed.

**Estimating share potential.** The transcript carries the content traits that predict sharing in peer-reviewed work: practical value, awe, interest, amusement and surprise. Anger and out-group hostility also raise sharing, but they carry policy and brand risk.

### Cited Findings
**Instagram: how much sends weigh**
- [PLATFORM via SECONDARY] On 22 Jan 2025, Mosseri named watch time, likes and sends as the three signals that "matter most". He told creators to read them as average watch time, likes per reach and sends per reach. Likes are "slightly" more important for connected content (from accounts you follow) and sends "slightly" more important for unconnected content (shown to non-followers). No weights were given. — [Social Media Today, 22 Jan 2025](https://www.socialmediatoday.com/news/instagram-shares-algorithm-insights-2025/738034/) (prior notes)
- [PLATFORM via SECONDARY] Mosseri, quoted as speaking in spring 2024 (no venue given): "More important than watch time or like and comment counts is send rates." The same Feb 2025 report says he later narrowed this: likes matter somewhat more for connected content, sends for recommended content. — [t3n / OnlineMarketing.de, 3 Feb 2025](https://t3n.de/news/?p=1671110)
- [SECONDARY, debunk] The common claim that "a send is worth 3-5 likes" has no named source. — [Creatorlane](https://creatorlanehq.com/blog/instagram-algorithm-2026-mosseri-vs-measured) (prior notes)
- [PLATFORM] Instagram's Explore system card (updated 22 Jun 2026) lists predictions for reshare and share off Instagram next to like, comment, save, follow and several watch thresholds. It publishes no weights. Some signals, such as off-platform shares, are used only "where data privacy laws permit", so the mix may differ for EU and UK viewers. — [Meta Transparency Centre: IG Explore](https://transparency.meta.com/features/explaining-ranking/ig-explore/) (prior notes)

**YouTube: how much shares weigh**
- [PLATFORM via press] *(older, Aug 2023)* Shorts product lead Todd Sherman named watch time, re-watches, likes, shares and comments as signals, and said "the audience is the algorithm". This is still the most detailed on-record statement from YouTube staff. — [Search Engine Journal](https://www.searchenginejournal.com/youtube-explains-how-shorts-algorithm-works/494953/) (prior notes)
- [PLATFORM] YouTube's recommendations explainer lists viewing behaviour, likes, dislikes, subscriptions and feedback, including satisfaction surveys, with no weights. — [How YouTube Works: Recommendations](https://www.youtube.com/howyoutubeworks/product-features/recommendations/) (prior notes)

**Trends**
- [PLATFORM] On 6 May 2025 YouTube called "Shorts only work with trending sounds" a myth: trending sounds can help discoverability but are not required. — [YouTube Official Blog](https://blog.youtube/creator-and-artist-stories/debunking-common-myths-about-youtube-shorts/) (prior notes)
- [PLATFORM via press] *(older, Apr 2023)* Instagram added a Reels trends page to the Professional Dashboard showing top trending songs, topics and hashtags. — [TechCrunch, 14 Apr 2023](https://techcrunch.com/2023/04/14/instagram-reels-creator-focused-updates-dedicated-trending-section)
- [SECONDARY] The earlier research found no primary evidence that trending audio lifts Instagram reach; the advice comes from vendors. — (prior notes, `instagram_reels_ranking.md` §4)
- [PLATFORM] Since Dec 2025, "Your Algorithm" shows Reels viewers the topics shaping their recommendations and lets them add or remove topics, so clips are matched to declared topics as well as to behaviour. — [Instagram: Your Algorithm](https://about.instagram.com/blog/announcements/reels-algorithm-control) (prior notes)

**What predicts sharing (estimable from a transcript)**
- [PEER-REVIEWED] *(older, 2012; from text, not video)* Berger & Milkman studied 6,956 New York Times articles. For each +1 SD of a trait, the chance of reaching the most-emailed list changed by:
  - anger +34%
  - awe +30%
  - **practical value +30%**
  - interest +25%
  - anxiety +21%
  - surprise +14%
  - positivity +13%
  - sadness −16%

  — [Berger & Milkman 2012 (author PDF)](https://faculty.wharton.upenn.edu/wp-content/uploads/2011/11/Virality.pdf) (prior notes)
- [PEER-REVIEWED] *(2025)* A pre-registered replication plus a meta-analysis of 27 studies found about +12% shares per moral-emotional word (IRR 1.12). That is about 40% smaller than first reported. — [Kellogg summary](https://www.kellogg.northwestern.edu/academics-research/research/detail/2025/estimating-the-effect-size-of-moral-contagion-in-online/) (prior notes)
- [PEER-REVIEWED] *(older, 2021)* In Rathje et al., each term about the political out-group raised the odds of a share by 67%. It was the strongest predictor tested, and it drove "angry" reactions. — [NASA ADS abstract](https://ui.adsabs.harvard.edu/abs/2021PNAS..11824292R/abstract) (prior notes)
- [PEER-REVIEWED] *(older, 2013)* Chen & Berger found that controversy raises discussion up to a moderate level and lowers it beyond that (an inverted U). — [RePEc abstract](https://ideas.repec.org/a/oup/jconrs/doi10.1086-671465.html) (prior notes)
- [PEER-REVIEWED] *(2023)* Berger, Moe & Schweidel found that language conveying certainty raises likes and shares but hurts sustained attention. — [AMA press release](https://www.ama.org/2023/03/21/the-challenge-of-keeping-an-audience-engaged-how-language-shapes-attention/) (prior notes)

### Inferences
- **Line 1 asks for something the judge cannot do.** "Analyse the latest 10 viral trends" needs live data. The judge sees only a transcript, and the model's knowledge stops at its training cutoff. Any trend score it produces is a guess presented as analysis. Recommendation: no trend criterion. Allow an optional timeliness bonus inside the existing `topic` criterion (at most +2 of its 10 points), and only when the pipeline passes in a dated trend list, for example from the YouTube Data API or the scraper.
- **"Explosive" maps onto high arousal,** which the existing `emotion` criterion already covers. Keep anger and out-group hostility from scoring: they raise shares but lead toward the `harmful` gate, Instagram's political/social-issue non-recommendation, and campaign brand rules.
- **Trend formats** (dances, lip-sync audio, meme templates) don't fit clips cut from talk. The nearest equivalent is a recognisable *frame* the hook card can use, such as "myth vs fact", "hot take" or "story with a twist". That belongs to the edit, not the judge.
- **Estimating share potential from a transcript.** Keep the existing `recipient` evidence field ("who would be sent this, and why"). Score the share trigger:
  - useful to a specific person (practical value);
  - identity ("this is so you");
  - awe or surprise (a fact worth passing on);
  - a real laugh;
  - a moderate, debatable claim.

  If the only reason to send the clip is outrage at a group, score it 0 for shareability and check the `harmful` gate.
- **Platform weighting.** Keep sends weighted higher on Instagram than on YouTube. Instagram has said sends weigh more for non-followers; YouTube has given no weight at all.

### Gaps
- Neither platform publishes the weight of shares relative to likes or watch time.
- No 2025-2026 YouTube statement on how much shares weigh for Shorts.
- No evidence either way on whether trending *topics* lift reach for clips cut from long-form.
- A 2026 "Trending topics" insight in Instagram's Edits app (for accounts with more than 10,000 followers) appeared only in a search summary and is not verified.

---

## 2. Pain-point hooks (line 2: "10 pain points → hooks of at most 10 words, direct and provocative, no clichés")

### Takeaway
**What helps.** Openings that are specific and framed around a problem or a negative get more clicks: in 12,448 Upworthy A/B tests, each negative word raised click-through by about 2.3%. Framing that points to specific missing information raises curiosity.

**What hurts.** Exaggeration, sensationalism and question-style openers lower curiosity or draw negative reactions.

**What's missing.** No study tests "pain-point hooks" in short video directly.

**How far "provocative" can go.** Three things set the ceiling:
- Instagram does not recommend clickbait or engagement bait.
- YouTube removes "malicious clickbait".
- Both platforms collect "Not interested" and satisfaction feedback, which penalises a hook the clip doesn't pay off.

### Cited Findings
**Evidence on hook framing**
- [PEER-REVIEWED] *(2023; headlines, not video)* Robertson et al., *Nature Human Behaviour*, studied 12,448 Upworthy headline A/B tests:
  - each negative word raised click-through by about 2.3%;
  - each positive word lowered it by about 1.0%;
  - sadness words raised clicks, fear words lowered them, and anger words had no significant effect;
  - the effects weakened over 2012-2015 (habituation).

  — [Nature Human Behaviour](https://www.nature.com/articles/s41562-023-01538-4) (prior notes)
- [PEER-REVIEWED, theory] *(older, 1994)* Loewenstein's information-gap theory: curiosity is strongest when the gap is specific and seems closable. — [DOI 10.1037/0033-2909.116.1.75](https://doi.org/10.1037/0033-2909.116.1.75) (not fetched; prior notes)
- [PEER-REVIEWED] Copy that points to *missing information* raised curiosity and click intention; *exaggerated or sensational* copy lowered both. — [Atlantic Marketing Journal](https://digitalcommons.kennesaw.edu/amj/vol13/iss1/7) (prior notes)
- [PEER-REVIEWED-style experiment] *(older)* In an Engaging News Project experiment with 2,057 US adults, question headlines drew more negative reactions. Forward-referencing headlines ("This is why…") brought neither a penalty nor a benefit. — [Engaging News Project](https://engagingnewsproject.org/research/clickbait-headlines/) (prior notes)
- [VENDOR] In a 2,421-video TikTok analysis, question-style hooks did worst. — [Clipspeed](https://www.clipspeed.ai/blog/tiktok-hooks-ranked-by-data.html) (prior notes)
- [PLATFORM via SECONDARY] Mosseri (Mar 2025): "The first three seconds of a reel are super important." His first hook tip was text on the video. — [Inman](https://www.inman.com/2025/03/07/head-of-instagram-reveals-secrets-to-social-media-success/) (prior notes; the primary post was not reachable)

**Platform ceilings on "provocative"**
- [PLATFORM] Instagram does not recommend engagement bait, clickbait, exaggerated health claims, misleading business models, fact-checked false claims, or content "potentially linked to politics, laws, elections or social issues". — [Instagram: Recommendations and originality](https://creators.instagram.com/recommendations-and-originality) (prior notes)
- [PLATFORM] YouTube's spam policy (en-GB page read 21 Nov 2026) bans "Malicious clickbait: Using maliciously misleading titles, thumbnails, descriptions or imagery to trick users into clicking". Its example is a title offering a full sports match when the video shows only a clip. — [YouTube Help: Spam, deceptive practices and scams](https://support.google.com/youtube/answer/2801973?hl=en-GB)
- [PLATFORM] *(Dec 2024)* YouTube announced stronger enforcement against "egregious clickbait": titles or thumbnails with promises or claims the video doesn't deliver, especially for breaking news. It started in India, initially removing videos without strikes, and gave no date for other countries. — [Google India blog](https://blog.google/intl/en-in/products/platforms/strengthening-enforcement-against-egregious-clickbait-on-youtube/); [TechCrunch, 18 Dec 2024](https://techcrunch.com/2024/12/18/youtube-says-it-will-start-cracking-down-on-videos-with-clickbait-titles-in-india)
- [PLATFORM] Instagram's Explore ranking includes a predicted "Not Interested" tap as a negative signal. — [IG Explore card](https://transparency.meta.com/features/explaining-ranking/ig-explore/) (prior notes)
- [PLATFORM] YouTube uses feedback, including satisfaction surveys, in recommendations. — [How YouTube Works](https://www.youtube.com/howyoutubeworks/product-features/recommendations/) (prior notes)

**Rage-bait risk**
- [PEER-REVIEWED] Out-group terms add +67% odds of a share and predict angry reactions (Rathje 2021). — [NASA ADS](https://ui.adsabs.harvard.edu/abs/2021PNAS..11824292R/abstract) (prior notes)
- [PEER-REVIEWED] *(2023)* A simulation suggests that systems optimising for sustained attention would promote angry and anxious content. — [AMA press release](https://www.ama.org/2023/03/21/the-challenge-of-keeping-an-audience-engaged-how-language-shapes-attention/) (prior notes)

### Inferences
- **What a pain-point hook needs.** It works when the pain is specific and the clip contains the answer, which is a closable gap in Loewenstein's sense. The judge's job is to decide whether the *moment* names a problem the niche audience actually has, and whether it resolves that problem. The edit writer then states the problem on the hook card. A pain point the clip never answers fails the existing `no_payoff` gate.
- **"Provocative" anchors for the hook criterion:**
  - Reward specific, surprising or contrarian claims the speaker actually makes.
  - Penalise:
    - a promise the clip doesn't keep;
    - fear with no resolution;
    - contempt for a group;
    - politics or social issues (Instagram won't recommend these);
    - a question as the opener.
- **"No clichés" has evidence behind it.** Headline effects decayed over 2012-2015, so formulaic hooks lose force. The edit writer should vary its hook frames, and the edit check should flag reused templates ("Nobody talks about…", "Stop doing X", "This will change your life").
- **"Direct" means a statement, not a question.** Both the experiment and the vendor data put question hooks last.
- **Length.** Ten words is a usable upper bound for the hook card, but reading-speed norms favour about 7 words (see §10).

### Gaps
- No peer-reviewed or platform study compares pain-point hooks with other hook types on Shorts or Reels retention.
- I found no 2025-2026 platform document that defines "rage bait" or gives its demotion for Reels or Shorts; only the general engagement-bait and clickbait rules.
- The YouTube clickbait rule's reach outside India (US, UK, AU, EU) is unconfirmed, though the global spam policy's "malicious clickbait" clause applies everywhere.

---

## 3. Hook, story and CTA in about 30 seconds (line 3)

### Takeaway
**Length.** A 30-second default is defensible on both platforms. Neither platform states an ideal length, and both compare completion against videos of similar length.
- **YouTube Shorts:** the largest vendor dataset peaks at 11-20 s and falls past 45 s. Any Short over 60 s with any Content ID claim is blocked worldwide.
- **Instagram Reels:** anything under 3 minutes can be recommended to non-followers. Vendor data conflict on the best length (30-60 s vs 90-179 s).

**Story and language.** Story arcs with a turn raise engagement (moderate evidence, from longer narratives). Plain, easy language holds attention (strong evidence, from text).

**Where "short sentences" applies.** In this pipeline the rule covers the on-screen text the edit writes. The judge can only favour speakers who make the point plainly.

### Cited Findings
**Length**
- [PLATFORM] Shorts can run up to 3 minutes (uploads from 15 Oct 2024). A Short over 1 minute with "an active copyright claim of any type, including manual claims" is "blocked globally". — [YouTube Help 15424877](https://support.google.com/youtube/answer/15424877?hl=en) (prior notes)
- [PLATFORM via press] *(older, 2023)* Sherman: there is no ideal length; prioritise the story. — [Search Engine Journal](https://www.searchenginejournal.com/youtube-explains-how-shorts-algorithm-works/494953/) (prior notes)
- [VENDOR] *(Jun 2026)* Quso.ai studied 108,138 Shorts. Median views by length:

  | Length | Median views |
  |---|---|
  | 0-10 s | 514 |
  | 11-20 s | 901 |
  | 21-30 s | 542 |
  | 31-45 s | 347 |
  | 46-60 s | 188 |

  The data are correlational, with no retention figures. — [Quso.ai](https://quso.ai/research/youtube-shorts-length) (prior notes)
- [PLATFORM] Since 21 Jan 2025, Reels of up to 3 minutes are eligible for recommendation. The in-app warning says Reels over 3 minutes "won't be recommended to new audiences". — [Instagram for Creators](https://creators.instagram.com/blog/the-latest-with-instagram); [Buffer, 12 Nov 2026](https://buffer.com/resources/instagram-reels-length) (prior notes)
- [VENDOR] *(Nov 2026)* Buffer compared about 2.7M Reels with each account's own baseline reach:
  - 90-179 s: +7.4%
  - 30-59 s: +2.7%
  - 15-29 s: −0.9%
  - under 15 s: −1.5%
  - 180 s or more: −49.3%

  — [Buffer](https://buffer.com/resources/instagram-reels-length) (prior notes)
- [VENDOR] *(2026)* In Socialinsider's data, 30-60 s Reels had the highest average reach rate (5.60%). This conflicts with Buffer. — [Socialinsider](https://www.socialinsider.io/blog/instagram-reels-benchmarks/) (prior notes)
- [PLATFORM] Instagram predicts whether a viewer will "watch more of a reel than 95% of users watching reels of the same length". Completion is judged within a length bucket. — [IG Explore card](https://transparency.meta.com/features/explaining-ranking/ig-explore/) (prior notes)

**Story arc**
- [PEER-REVIEWED] *(older, 2021)* Berger, Kim & Meyer: stories that swing more often between positive and negative are more engaging. — [author PDF](https://faculty.wharton.upenn.edu/wp-content/uploads/2016/11/Emotional-Volatility-1.pdf) (prior notes)
- [PEER-REVIEWED] *(older, 2019)* Tellis et al.: in YouTube ads, early, long or intermittent branding reduced sharing, and late placement shared best. — [AMA press release](https://www.ama.org/2019/06/06/press-release-from-the-journal-of-marketing-the-hidden-secrets-of-creating-a-viral-youtube-ad/) (prior notes)
- [PEER-REVIEWED] *(2025)* A meta-analysis found no general memory advantage for unfinished tasks (the Zeigarnik effect), but a reliable urge to *resume* interrupted ones. Cliffhangers motivate; they don't make content more memorable. — [RePEc record](https://ideas.repec.org/a/pal/palcom/v12y2025i1d10.1057_s41599-025-05000-w.html) (prior notes)

**Short sentences and processing fluency**
- [PEER-REVIEWED] *(2023; text)* Berger, Moe & Schweidel: content that is easier to process holds attention; effortful content loses readers. — [AMA press release](https://www.ama.org/2023/03/21/the-challenge-of-keeping-an-audience-engaged-how-language-shapes-attention/) (prior notes)
- [PEER-REVIEWED] *(older, 2009 review)* Alter & Oppenheimer: information that is easier to process tends to be judged more true and more likeable. — [DOI 10.1177/1088868309341564](https://doi.org/10.1177/1088868309341564) (not fetched)
- [PEER-REVIEWED] *(older, 2006)* Oppenheimer: needlessly complex wording lowers readers' judgements of the writer's intelligence. — [DOI 10.1002/acp.1178](https://doi.org/10.1002/acp.1178) (not fetched)

### Inferences
- **For clips, "hook → short story → CTA" maps onto existing criteria:**
  - `hook`: the first 3 s.
  - `payoff`: setup → turn → payoff inside the moment, ending 1-4 s after it lands.
  - The closing line: written by the edit, judged by the edit check in §7.

  The story has to exist in the moment already. Prefer moments with a turn (myth → fact, setback → resolution, expectation → reversal).
- **Length.** Don't force 30 s. The existing `length_fit` already prefers 15-35 s on YouTube and is flat up to 179 s on Instagram. About 30 s is a sensible default when a clip goes to both platforms. A clip that needs 50 s is fine on YouTube only if its audio carries no Content ID risk (existing `claim_over_60` gate).
- **"Short simple sentences, no fluff"** becomes an edit-check rule:
  - each story-text line is at most about 8 words;
  - one idea per line;
  - everyday words, no jargon left undefined.

  In the judge it is part of `standalone`: a speaker who states the point plainly beats one who builds up to it.
- **The CTA belongs at the end.** Late placement of a brand shared best in YouTube ads (Tellis). By analogy, a request placed early costs attention before the payoff.

### Gaps
- No study compares clips with and without a story arc on Shorts or Reels retention.
- No study measures how sentence length in on-screen text affects short-video retention.
- No independent large-sample study gives retention (rather than views) by length for talk clips.

---

## 4. Social proof and curiosity on screen (line 4: "5 on-screen phrases of at most 10 words that communicate social proof and curiosity")

### Takeaway
Evidence that on-screen credentials, results or numbers raise short-video retention or sharing is thin and mixed. A few recent studies of TikTok-style videos test expertise cues. They find expertise sometimes raises credibility, but the speaker's apparent reliability matters as much or more, and none measures retention.

The firmer constraints come from platforms and regulators:
- Instagram does not recommend misleading business models, exaggerated health claims or fact-checked false claims.
- YouTube removes maliciously misleading titles and imagery.
- Australia's consumer regulator found consumer-law concerns in most influencer posts it reviewed.

So any "proof" text must be a true fact the source supports: who the speaker is, and what result the clip itself shows. Popularity claims ("10M people…") should be avoided.

### Cited Findings
**Short-video studies of expertise cues**
- [PEER-REVIEWED] *(2024, Health Communication)* An experiment used 30-second TikTok-style correction videos. It varied whether the speaker was a medical expert or an ordinary person, and whether a scientific study was cited. Only the search abstract was available; the publisher page returned 403, so the effect sizes are unknown. — [Health Communication, DOI 10.1080/10410236.2023.2301201](https://www.informahealthcare.com/doi/full/10.1080/10410236.2023.2301201) (not fetched)
- [PEER-REVIEWED] *(2026, JMIR Formative Research)* A study of #NaturalRemedies TikTok videos coded likes, comments, shares and saves against creator type (credentialed expert, medical professional or influencer). Results were not retrieved. — [JMIR Formative Research](https://formative.jmir.org/2026/1/e83274/XML) (not fetched)
- [THESIS, low weight] A Dutch master's thesis on beauty influencers found that reliability predicted credibility, while expertise and attractiveness did not consistently. — [Erasmus thesis](https://thesis.eur.nl/pub/76670/34338.pdf) (not fetched; search summary)

**Persuasion and curiosity**
- [PEER-REVIEWED] *(2023)* Language conveying certainty raises likes and shares but hurts sustained attention. — [AMA press release](https://www.ama.org/2023/03/21/the-challenge-of-keeping-an-audience-engaged-how-language-shapes-attention/) (prior notes)
- [PEER-REVIEWED] Copy that points to *missing information* raises curiosity; exaggerated copy lowers it. — [Atlantic Marketing Journal](https://digitalcommons.kennesaw.edu/amj/vol13/iss1/7) (prior notes)

**Platform rules on misleading claims**
- [PLATFORM] Instagram does not recommend misleading business models, exaggerated health claims or fact-checked false claims. — [Instagram: Recommendations and originality](https://creators.instagram.com/recommendations-and-originality) (prior notes)
- [PLATFORM] YouTube's spam policy bans misleading titles, thumbnails, descriptions or imagery used "to trick users into clicking". On-screen hook text is imagery. — [YouTube Help: Spam policy](https://support.google.com/youtube/answer/2801973?hl=en-GB)
- [PLATFORM] Instagram's originality rules count overlaid text towards originality only when it "does more than describe what is on screen". Context and proof text can do that; restating the speaker cannot. — [Instagram: Original content guidelines](https://creators.instagram.com/original-content-guidelines/) (prior notes)

**Regulators**
- [PLATFORM/REGULATOR] *(older, Dec 2023)* Australia's ACCC reviewed 118 influencers and found 81% made posts raising Australian Consumer Law concerns. — [ACCC media release](https://www.accc.gov.au/media-release/scrutiny-of-influencers-and-businesses-for-misleading-advertising-and-online-reviews-continues) (prior notes)

**Project policy**
- [PROJECT] The judge's `business_money` lens already rejects "Income claims nobody can check". — `clipper/prompts/judge/lenses.yaml`

### Inferences
- **"Social proof" covers three different kinds of text:**
  - **(a) Speaker authority:** who is talking and why they would know, e.g. "NASA flight director, Apollo 13". It supports standalone clarity, is low risk when taken from source metadata, and earns originality credit because it adds context.
  - **(b) Result proof:** a number or outcome the speaker states or shows in the clip.
  - **(c) Popularity proof:** "millions watched this", "the clip everyone's talking about". It can't be checked, adds no context, and risks being misleading. The edit writer should never use it.
- **A small `proof` criterion for the judge** (does the moment carry its own evidence: a demonstration, a number, a stated credential?). Weight it low (about 3) because the retention evidence is mixed. It mostly works through `hook` and `standalone`.
- **A hard gate for the edit check:** `claim_not_in_source`. Every name, credential, number and result in the hook card or story text must appear in the transcript or the source metadata (for NASA sources, NASA's own record). Otherwise the edit is rejected. This protects against Instagram's misleading-claims non-recommendation, YouTube's malicious-clickbait clause and consumer-law exposure in the UK, US, Australia and Europe.
- **"5 phrases of at most 10 words".** At about 3 words per second, a 10-word phrase needs about 3.5 s on screen (see §10). For a 30 s clip that means about 3-5 story-text beats, not five dense ones.
- **Curiosity on screen** should point to specific missing information the clip then supplies (the closable-gap rule). It should not tease a result that is never shown.

### Gaps
- No study measures retention or shares for on-screen credential labels on Reels or Shorts.
- Cialdini's social-proof and authority principles were not fetched this session. Most of their evidence base predates short video and comes from lab or field persuasion work.
- US FTC and UK CMA rules on fake social proof (for example, rules on fake reviews and fake social-media indicators) were not fetched. Their exact scope for on-screen claims in organic clips is unconfirmed here.
- The effect sizes of the 2024 Health Communication experiment are not retrieved.

---

## 5. Saves (line 5: "5 practical, little-known tips of at most 12 words, impossible not to save")

### Takeaway
**Instagram.** Saves are a ranking input: Instagram's Explore system card predicts "save a post", and in 2023 Instagram called likes, saves and shares the most important predictions for Explore. But saves are not among Mosseri's 2025 "top three". He has said likes weigh more than saves "because there are a lot more likes". Claims that saves outrank likes in 2026 have no primary source.

**YouTube.** YouTube names no save signal for Shorts.

**What earns a save.** Practical value is one of the strongest content predictors of sharing (+30% per SD), and it drives saves on Instagram, sends on both platforms and watch time. For talk clips, a save comes from a specific, reusable takeaway in the moment, not from asking for it.

### Cited Findings
**Instagram**
- [PLATFORM] *(older, 2023)* Instagram Ranking Explained: for Explore, the most important predictions are likes, saves and shares, and how quickly people like, comment, share and save a post "matter much more in Explore" than in Feed. — [Instagram Ranking Explained](https://about.instagram.com/blog/announcements/instagram-ranking-explained) (prior notes)
- [PLATFORM] The Explore card (updated 22 Jun 2026) includes a "save a post" prediction among 36 predictions, with no weights. — [IG Explore card](https://transparency.meta.com/features/explaining-ranking/ig-explore/) (prior notes)
- [PLATFORM via SECONDARY] In an "Ask Me Anything" video reported on 3 Feb 2025, Mosseri said likes, saves and share rates are ranking signals, and that Instagram looks at likes more "because there are a lot more likes". The report adds that saves show strong interest but give the system less data. — [t3n, 3 Feb 2025](https://t3n.de/news/?p=1671110)
- [PLATFORM via SECONDARY] Mosseri's Jan 2025 top three (watch time, likes per reach, sends per reach) do not include saves. — [Social Media Today](https://www.socialmediatoday.com/news/instagram-shares-algorithm-insights-2025/738034/) (prior notes)
- [SECONDARY] Several 2026 guides say Instagram now weights saves "substantially higher" or "meaningfully higher" than likes. None attributes this to Instagram or Mosseri. — [eClincher](https://www.eclincher.com/articles/how-the-instagram-algorithm-works-in-2026); [CreatorFlow](https://creatorflow.so/blog/instagram-algorithm/) (search summaries)

**YouTube**
- [PLATFORM via press] *(older, 2023)* YouTube's named Shorts signals (watch time, re-watches, likes, shares, comments) do not include saves or playlist adds. — [Search Engine Journal](https://www.searchenginejournal.com/youtube-explains-how-shorts-algorithm-works/494953/) (prior notes)

**What drives saving and sharing**
- [PEER-REVIEWED] *(older, 2012)* Practical value: +30% chance of reaching the most-emailed list per +1 SD, about as strong as awe and close to anger. — [Berger & Milkman 2012](https://faculty.wharton.upenn.edu/wp-content/uploads/2011/11/Virality.pdf) (prior notes)

### Inferences
- **Merge lines 2 and 5 into one new `practical_value` criterion.** Score whether the moment gives a specific, little-known, actionable answer to a problem the niche audience has. On Instagram that predicts both saves and sends ("send this to a friend who needs it"). On YouTube it works through shares and watch time. Splitting it from `shareability` stops the judge double-counting usefulness with social or identity sends.
- **"Impossible not to save" can't be judged from the moment alone.** Use a test the judge can apply: "Would a viewer want to come back to this, or use it within a week?"
- **Gates come first.** Money, health and fitness "tips" must clear `financial_advice`, `not_recommendable_instagram` and `harmful` before any practical-value credit.
- **"5 tips of at most 12 words" is a carousel format,** not a clip format. In a clip, the story text can carry one tip per beat, taken from the speaker's own words.
- **Weights.** Practical value gets more weight on Instagram (saves and sends both count) than on YouTube.

### Gaps
- Neither platform publishes the weight of saves. YouTube has no documented save-type signal for Shorts.
- No 2025-2026 peer-reviewed study of what makes short talk clips get saved.
- Vendor figures on save rates by format (e.g. carousels vs Reels) were not retrieved this session.

---

## 6. Repurposing (line 6: "turn one text into a 7-second Reel, a 5-slide carousel and a static post")

### Takeaway
Platforms do not penalise repurposing your own idea across formats or across platforms. What they penalise:
- re-posting content that isn't yours without meaningful change;
- mass-produced, repetitive uploads;
- duplicate copies, where the original gets the reach.

For this project the judge-relevant risks are:
- posting the same moment to more than one of its own accounts on the same platform (duplicate detection favours the first poster, and YouTube's spam policy names "coordinated networks of channels");
- very short cuts. A 7-second cut rarely holds a complete idea from a talk, and vendor data put sub-10-15 s clips below baseline.

Carousels and static posts are outside the clip judge.

### Cited Findings
**YouTube**
- [PLATFORM] The spam policy (read 21 Nov 2026) covers "coordinated networks of channels". Under automated or synthetic mass production it says: "we don't allow use of these tools to flood our platform with repetitive content". — [YouTube Help: Spam policy](https://support.google.com/youtube/answer/2801973?hl=en-GB)
- [PLATFORM] The YPP reused-content rule requires "meaningful added value" even with permission. From 15 Jul 2025, "repetitious content" became "inauthentic content" (mass-produced or repetitive). — [YouTube Help: YPP policies](https://support.google.com/youtube/answer/1311392) (prior notes)
- [PLATFORM via press] From 1 Oct 2026, channels "primarily aggregating or reuploading" others' videos "without significant changes" get less Shorts reach. Remixes need more than "VO descriptions of what's happening on screen, minor technical edits, or template-based bulk changes". — [Search Engine Journal](https://searchenginejournal.com/youtube-original-shorts-reposted-clips-reach/591774/) (prior notes)

**Instagram and Meta**
- [PLATFORM] Instagram recommends the original of identical content and replaces copies. Aggregator accounts lose recommendation eligibility, and since 30 Apr 2026 this covers photos and carousels as well as Reels. Visible watermarks make content non-recommendable. — [Instagram: Recommendations and originality](https://creators.instagram.com/recommendations-and-originality); [Tubefilter, 30 Apr 2026](https://tubefilter.com/2026/04/30/instagram-removes-algorithm-recommendations-repost-content-aggregator) (prior notes)
- [PLATFORM] Meta (Jul 2025): accounts that repeatedly reuse content without credit or meaningful change get reduced distribution, and duplicate copies get less distribution. — [Meta for Creators](https://creators.facebook.com/blog/combating-unoriginal-content) (prior notes)

**Very short clips**
- [VENDOR] On Instagram, Reels under 15 s had −1.5% reach against the account's own baseline (Buffer). On YouTube, Shorts of 0-10 s had a median of 514 views against 901 for 11-20 s (Quso). — [Buffer](https://buffer.com/resources/instagram-reels-length); [Quso.ai](https://quso.ai/research/youtube-shorts-length) (prior notes)

### Inferences
- **Not a scoring criterion; a gate plus a note:**
  - New gate `duplicate_across_accounts`: the same moment must not go to two of the project's niche accounts on the same platform.
  - Posting one clip to its niche's YouTube *and* Instagram is fine as long as there are no watermarks.
- **No 7-second target.** Keep the existing `length_fit` (0-10 s scores 5/10). Allow under 10 s only when a complete joke or fact fits.
- **Originality is what repurposing puts at risk,** and the existing `added_value` criterion is the safeguard. Repurposing must not reduce the story layer to a template bulk change.

### Gaps
- No platform statement deals specifically with one owner posting the same Reel to several of their own accounts, beyond duplicate matching and spam-network rules.

---

## 7. CTAs (line 7: "10 short, creative, direct calls to comment or save, using curiosity and immediate action")

### Takeaway
**Meta and Instagram.** Both platforms allow ordinary calls to action, but Meta treats engagement requests made just to get engagement as bait. Meta's guideline covers posts that "explicitly request engagement (such as votes, shares, comments, tags, likes, or other reactions)" for purposes "other than a specific call to action". In 2024 Instagram's @creators account warned that asking people to comment a specific word, number or emoji in order to game reach can make content non-recommendable. It then clarified that earnest engagement and DM tools are fine.

**YouTube.** "It's okay to ask viewers to like, comment or subscribe." Rewards for engagement and sub-for-sub schemes are banned.

**Effect.** No platform or peer-reviewed evidence shows that comment or save CTAs raise reach, and comments are not in Mosseri's top three signals.

**What works.** A defensible CTA is a genuine, specific question about the clip's claim, or a true reason to save, placed at the end.

### Cited Findings
**Meta and Instagram rules**
- [PLATFORM] Meta's Content Distribution Guidelines on engagement bait (read 21 Nov 2026):
  - They cover "Posts that explicitly request engagement (such as votes, shares, comments, tags, likes, or other reactions)" made "for purposes other than a specific call to action".
  - They exclude engagement requests "to show they do or do not support an issue", "time-sensitive information regarding natural disasters and life-threatening events", and calls to action such as finding missing people or property, raising money or sharing a petition.
  - The stated reason: "Feedback shows people dislike spammy posts on Facebook that ask them to interact."
  - The excerpt I could read names only Facebook; the type-by-type breakdown and enforcement section were truncated.

  — [Meta Transparency Centre: Engagement bait](https://transparency.meta.com/features/approach-to-ranking/content-distribution-guidelines/engagement-bait/)
- [PLATFORM] *(older, Dec 2017; updated Nov 2019)* Facebook's original engagement-bait announcement:
  - It demotes individual posts and applies stricter demotions to Pages that "systematically and repeatedly" use engagement bait.
  - It planned to extend detection to comments and video audio.
  - Its example was "LIKE this if you're an Aries!"
  - Posts asking for help, advice or recommendations are not affected.

  — [Meta Newsroom, 18 Dec 2017](https://about.fb.com/news/2017/12/news-feed-fyi-fighting-engagement-bait-on-facebook/)
- [PLATFORM] Instagram's recommendation rules list engagement bait and clickbait as not recommended. — [Instagram: Recommendations and originality](https://creators.instagram.com/recommendations-and-originality) (prior notes)
- [PLATFORM via press] *(older, 5 Jun 2024)* The @creators episode:
  - A video said content that "explicitly asks for engagement", such as "asking people to comment with a specific word, number, or emoji", won't be recommended.
  - Instagram deleted it, reposted it, and said third-party tools such as ManyChat are fine and its recommendation guidelines had not changed.
  - The target is content that tries to "game the system". "Earnestly engaging with your audience in the comments and DMs" is "not considered to be engagement bait".
  - Instagram declined to say which terms are penalised.

  — [Social Media Today, 5 Jun 2024](https://www.socialmediatoday.com/news/instagram-clarifies-advice-on-single-word-ctas-and-longer-reels/718151/)
- [PLATFORM via SECONDARY] Mosseri (reported Jul 2025): saying "link in bio" does not affect reach either way. — [ARY News](https://arynews.tv/instagram-reach-and-link-in-bio-myth-explained) (search summary)

**YouTube rules**
- [PLATFORM] YouTube's spam policy (read 21 Nov 2026):
  - "It's okay to ask viewers to like, comment or subscribe."
  - Prohibited: "offering rewards in exchange for likes, views or subscribers" and "coordinated 'sub-for-sub' schemes".

  — [YouTube Help: Spam policy](https://support.google.com/youtube/answer/2801973?hl=en-GB)
- [PLATFORM] YouTube's fake engagement policy prohibits content that exists solely to incentivise engagement. — [YouTube Help: Fake engagement policy](https://support.google.com/youtube/answer/3399767?hl=en) (search summary; not fetched)

**How much comments weigh**
- [PLATFORM via SECONDARY] Comments are not in Mosseri's Jan 2025 top three. Instagram's Explore card does predict "comment". — [Social Media Today](https://www.socialmediatoday.com/news/instagram-shares-algorithm-insights-2025/738034/); [IG Explore card](https://transparency.meta.com/features/explaining-ranking/ig-explore/) (prior notes)
- [PLATFORM via press] *(older, 2023)* YouTube's Sherman lists comments among Shorts signals. — [Search Engine Journal](https://www.searchenginejournal.com/youtube-explains-how-shorts-algorithm-works/494953/) (prior notes)

**Evidence on CTA effects**
- [PEER-REVIEWED] *(older, 2013)* Moderate controversy maximises discussion (Chen & Berger). — [RePEc](https://ideas.repec.org/a/oup/jconrs/doi10.1086-671465.html) (prior notes)
- [PEER-REVIEWED] *(older, 2019)* Late branding placement shared best in YouTube ads (Tellis et al.). — [AMA](https://www.ama.org/2019/06/06/press-release-from-the-journal-of-marketing-the-hidden-secrets-of-creating-a-viral-youtube-ad/) (prior notes)
- [PRACTITIONER, anecdotal] One author reports that engagement-bait wording got 58% fewer Explore impressions in their own test. There is no method or sample; treat it as an anecdote. — [DEV Community](https://dev.to/synergistdigitalmedia/instagrams-discovery-feed-algorithm-what-actually-gets-you-featured-not-what-instagram-says-1m1n) (search summary)

**Project policy**
- [PROJECT] The existing `sponsor_or_promo` gate already rejects source moments containing "a call to like and subscribe". That is a project quality choice: YouTube itself allows such calls.

### Inferences
- **The CTA is written after judging, so it can't be in the judge's weighted total.**
  - The judge's proxy is the existing `discussion` criterion: does the moment end on a debatable claim or a usable takeaway that invites a real reply?
  - The edit writer's closing line is then scored by a separate **edit check** (§11) that has a CTA sub-score and an `engagement_bait` gate.
- **Banned CTA patterns** (gate):
  - "Comment [word/emoji]…"
  - "Type YES if…"
  - "Like if you agree" / "Like if…"
  - "Tag a friend who…"
  - "Share this with 3 people"
  - "Vote A or B in the comments"
  - "Follow for part 2" when no part 2 exists
  - "Save this or you'll regret it"
  - "Wait for the end"
  - any reward, giveaway or follow-back offer

  The first eight match Meta's "explicitly request engagement… for purposes other than a specific call to action" and Instagram's 2024 example. The last breaks YouTube's no-rewards rule.
- **Allowed CTA forms:**
  - an open question about the clip's own claim ("Would you have taken the deal?");
  - a question asking for the viewer's experience ("What's the worst money advice you were given?");
  - a save line only when `practical_value` ≥ 7 and it states the reason ("Worth keeping for your next pitch").
- **Placement:** last 2-3 s, or the caption. Never in the first 3 s.
- **Spoken CTAs.** Facebook said in 2017 that it would detect engagement bait in video audio, so a speaker's own "comment below" in the source could also be caught. The existing gate covers it.
- **Don't expect CTAs to drive reach.** Comments are a lesser signal on Instagram, and bait carries a demotion risk. Score the CTA for quality and safety only.

### Gaps
- I found no 2025-2026 platform or peer-reviewed evidence on whether genuine comment or save CTAs raise comments, saves or reach on Reels or Shorts.
- Meta publishes no list of penalised phrases. It is unknown whether Meta's detection reads on-screen text in Reels (it has mentioned captions, comments and audio).
- The full type-by-type section of Meta's current engagement-bait page (vote, react, share, tag and comment baiting, with examples) was truncated in the fetch.

---

## 8. Credibility of "194K followers with these prompts", and which parts hold up

### Takeaway
**The claim is unverifiable and inconsistent with itself.** The caption says 2 months, the video says 4 months, and no public source corroborates the 194K figure. Claims like it are a common marketing device for prompt packs. One prompt (line 1) asks the model for something it cannot do without live data.

**Prompts can't explain the growth anyway.** Platforms rank on viewer behaviour (watch, sends, likes), and social-influence experiments show success is partly unpredictable. A creator's growth is weak evidence for the prompts that supposedly caused it.

**What holds up and what conflicts.**
- Holds up, because it matches platform-stated signals: share-worthiness, strong specific openings, practical value and plain language.
- Conflicts with platform rules: comment and save CTAs written as bait, "provocative" taken to clickbait or rage, unsourced "social proof", duplicate repurposing, and 7-second cuts.

### Cited Findings
**The claim itself**
- [SEARCH RESULT] Searches for the 194K claim found no corroborating source. Results were prompt libraries and guides. One match, a Notion page titled "Willywandersss × Claude IG Growth Prompt Package", offers copy-paste prompts. It is unconfirmed that this is the creator in question. — [Notion page](https://app.notion.com/p/willywandersss_IG_Prompts-3c236444e68c80eaaef1c5315658bc9d) (not fetched); [Multilogin prompt list](https://multilogin.com/blog/claude-prompts-for-instagram/) (search summary)
- [PRACTITIONER] Similar claims circulate, for example a blog saying a creator earned $17,444 in a week with "4 Claude prompts that generated 1.4M views". It is a third-party claim with no audit. — [InstantDM](https://instantdm.com/blog/claude-prompts-that-generated-instagram-views) (search summary)

**Why individual success stories are weak evidence**
- [PEER-REVIEWED] *(older, 2006)* Salganik, Dodds & Watts, *Science*: in an artificial music market, showing download counts (social influence) made success both more unequal and less predictable. The same songs had different fates in parallel "worlds". — [DOI 10.1126/science.1121066](https://doi.org/10.1126/science.1121066) (not fetched)
- [PLATFORM/REGULATOR] *(older, Dec 2023)* The ACCC found that 81% of 118 influencers reviewed made posts raising Australian Consumer Law concerns. — [ACCC](https://www.accc.gov.au/media-release/scrutiny-of-influencers-and-businesses-for-misleading-advertising-and-online-reviews-continues) (prior notes)

**What the platforms say they rank on**
- [PLATFORM via SECONDARY] Instagram: watch time, likes and sends per reach. — [Social Media Today](https://www.socialmediatoday.com/news/instagram-shares-algorithm-insights-2025/738034/) (prior notes)
- [PLATFORM via press] *(older, 2023)* YouTube: watch time, re-watches, likes, shares and comments; "the audience is the algorithm". — [Search Engine Journal](https://www.searchenginejournal.com/youtube-explains-how-shorts-algorithm-works/494953/) (prior notes)

### Inferences
- **Credibility verdict:** low. There is no audit trail, the timeline contradicts itself, the creator has a commercial interest if the prompts are sold, the sample is one account (survivorship), and the growth cannot be attributed to the prompts rather than to niche, timing, posting volume or luck.
- **Line by line against platform-stated signals:**

| Line | Holds up? | Platform-stated signal it maps to | Conflict / caveat |
|---|---|---|---|
| 1 Viral ideas / share potential | Partly | Sends per reach (IG); shares (YT) | "Latest 10 trends" needs live data; trend formats don't fit talk clips; "explosive" can slide into rage |
| 2 Pain → hook ≤10 words | Mostly | 3 s skip rate (IG); stayed-to-watch (YT) | "Provocative" risks clickbait demotion or removal; question hooks underperform |
| 3 30 s hook-story-CTA | Mostly | Completion vs same-length reels; watch time | CTA part: see line 7; 30 s is a reasonable default, not a rule |
| 4 Social proof on screen | Weakly | None directly; it supports hook and clarity | Misleading-claims rules; unverifiable results; popularity claims |
| 5 Saves / practical tips | Mostly | Saves (IG Explore card); sends; practical value | Saves rank below likes in Mosseri's account; no YT save signal; tip lists suit carousels |
| 6 Repurpose (7 s, carousel, static) | Partly | None | Duplicates and repetitive content are penalised; 7 s is usually too short for talk clips |
| 7 Comment/save CTAs | Weakly | Comments are a minor signal | Meta engagement-bait demotion; Instagram's 2024 warning on comment-a-word prompts; YouTube allows asks, bans rewards |

- **The underlying ideas hold up better than the prompts.** Audience pain, share-worthiness and practical value match the evidence. The prompts' framing ("explosive", "impossible not to save", "provocative", "immediate action") pushes toward exactly the bait patterns platforms demote.

### Gaps
- The account's follower history could not be checked; that needs the handle and a third-party follower tracker.
- No independent test shows that any prompt set changes Reels or Shorts outcomes.

---

## 9. What a judge can and cannot assess from a transcript alone

### Takeaway
**From a time-stamped transcript the judge can assess:**
- the first spoken line;
- how specific the claim is, and whether it is a pain point;
- whether a curiosity gap opens and closes;
- the story turn and payoff;
- practical value;
- proof stated in words;
- debate potential;
- dangling references (standalone clarity);
- speech rate.

**It cannot assess** much of what platforms penalise or reward visually or aurally:
- whether the speaker is on screen in the first frame;
- faces and reactions;
- visual demonstrations;
- watermarks, logos and borders;
- resolution;
- laughter and vocal energy;
- music (Content ID risk);
- whether on-screen text is readable and stays inside safe zones.

Hook-card and CTA quality is assessed on the edit, not the transcript.

### Cited Findings
**Signals that depend on picture and sound**
- [PLATFORM] Instagram's Explore card uses watch-based predictions (3 s, 5 s, 11 s, full length, more than 95% of same-length reels) and an input signal for sound-on viewing. — [IG Explore card](https://transparency.meta.com/features/explaining-ranking/ig-explore/) (prior notes)
- [PLATFORM] Instagram reduces non-follower reach for visible watermarks, low resolution or blur, borders, muted audio and mostly-text reels. — [Instagram: Recommendations and originality](https://creators.instagram.com/recommendations-and-originality) (prior notes)
- [PLATFORM via SECONDARY] Mosseri's first hook tip was text on the video. — [Inman](https://www.inman.com/2025/03/07/head-of-instagram-reveals-secrets-to-social-media-success/) (prior notes)
- [PLATFORM] YouTube's pre-publish Shorts "Get feedback" button (2026) analyses the opening hook, pacing and visuals. — [YouTube Help 10059070](https://support.google.com/youtube/answer/10059070?hl=en) (prior notes)
- [PEER-REVIEWED] *(older, 2020; still images on Twitter)* Li & Xie: images with human faces, and images relevant to the text, raised engagement. — [Baylor Keller Center summary](https://kellercenter.hankamer.baylor.edu/news/story/2021/using-images-increase-social-media-engagement) (prior notes)

**Sound and Content ID**
- [PLATFORM] Any claim on a Short over 60 s blocks it worldwide, and the claim usually comes from audio such as music or broadcast inserts, which a transcript doesn't reveal. — [YouTube Help 15424877](https://support.google.com/youtube/answer/15424877?hl=en) (prior notes)

### Inferences
**Judge criteria, by input they need**

| Criterion | Transcript-only reliability | Needs picture/audio for |
|---|---|---|
| hook (spoken line, specificity, pain point) | High | Speaker on screen at frame 1, motion, face |
| payoff / story arc | High | Visual reveal or demo payoffs |
| emotion | Medium | Laughter, voice energy, visible reactions |
| shareability (sends) | Medium-high | Visual "wow" moments |
| practical_value (new) | High | Demos that show the how-to |
| proof (new) | Medium | Shown evidence (charts, objects, records) |
| standalone | High | Who's speaking if unnamed; visual references ("this one here") |
| added_value | Medium (plan only) | Actual edit quality |
| discussion | High | — |
| loop | Medium | Visual continuity |
| gates: watermarks, borders, claim risk | Low | Frames, audio fingerprint, source metadata |

- **Give the judge cheap non-transcript facts where possible.** The existing `source facts` and `claim_risk` inputs are the right pattern. Useful additions: a first-frame face-detection flag (MediaPipe is already in the stack), an audio-event flag for laughter or music, and a speech-rate figure (words per second from caption timestamps).
- **The judge must not guess visual facts.** When a criterion depends on the picture, it should say "unknown" rather than invent. Visual hard fails stay with pipeline checks.

### Gaps
- No study measures how well transcript-only scoring predicts short-video retention compared with multimodal scoring for talk clips. Micro-video popularity research (prior notes) uses combined visual, acoustic and text features and does not isolate text.

---

## 10. Concrete, citable thresholds

### Takeaway
Few thresholds are platform-stated. These are:
- the 3-second skip window and Instagram's 3, 5 and 11 s watch predictions;
- YouTube's 60 s Content ID block and 3-minute Shorts cap;
- Instagram's 3-minute recommendation cap;
- at most 5 hashtags on Instagram;
- YouTube's 100-character title limit.

Hook-card and on-screen-text word limits have no platform source. The best basis is subtitle reading-speed norms: about 160-180 words per minute (≈3 words/s), or about 17-20 characters per second for adult English. On those norms, a 10-word hook card takes about 3.3-3.75 s to read, which is the whole skip window, so about 7 words is the safer target.

### Cited Findings
**Platform-stated**
- [PLATFORM] Instagram's skip rate counts views skipped within the first 3 seconds. The Explore card predicts watching under 3 s, at least 3 s, more than 5 s and more than 11 s. — [Social Samosa](https://www.socialsamosa.com/news-2/instagram-retention-chart-skip-rate-new-performance-metrics-reels-9730992); [IG Explore card](https://transparency.meta.com/features/explaining-ranking/ig-explore/) (prior notes)
- [PLATFORM] Shorts are capped at 3 min; any Short over 60 s with a claim is blocked worldwide. — [YouTube Help 15424877](https://support.google.com/youtube/answer/15424877?hl=en) (prior notes)
- [PLATFORM] Reels over 3 minutes are not recommended to new audiences. — [Instagram for Creators](https://creators.instagram.com/blog/the-latest-with-instagram) (prior notes)
- [PLATFORM via press] Instagram allows at most 5 hashtags per post or reel (announced 18 Dec 2025, rolling out). — [Social Media Today, 18 Dec 2025](https://www.socialmediatoday.com/news/instagrams-implementing-new-limits-on-hashtag-use/808309/) (prior notes)

**Reading-speed norms**
- [SECONDARY] BBC subtitle guidance: 160-180 words per minute, or 0.33-0.375 s per word. It is mandatory only for BBC caption makers and aimed at deaf and hard-of-hearing viewers. — [Clevercast summary of BBC guidelines](https://www.clevercast.com/bbc-subtitling-guidelines) (search summary)
- [PEER-REVIEWED citing PLATFORM] Netflix's maximum speed for English adult subtitles is 20 characters per second. — [Szarkowska et al. (UEA eprint)](https://ueaeprints.uea.ac.uk/id/eprint/100082/1/6_Szarkowska_et_al.pdf) (search summary)
- [PLATFORM] Netflix's Portuguese style guide sets adult programmes at 200 wpm / 17 characters per second and children's programmes at 160 wpm / 13 characters per second. Limits are set per language and are stricter for some. — [Netflix Portuguese Timed Text Style Guide](https://backlothelp.netflix.com/hc/en-us/articles/216787938-Portuguese-Timed-Text-Style-Guide) (search summary)

**Vendor length data**
- [VENDOR] Shorts median views peak at 11-20 s (Quso). For Reels, Buffer finds 90-179 s best and Socialinsider 30-60 s; the two conflict. — see §3 (prior notes)

### Inferences
**Proposed thresholds** (inferred starting values, to be re-fitted on the accounts' own data):

| Item | Proposed limit | Basis |
|---|---|---|
| Hook card | ≤ 7 words (hard max 10), ≤ ~40 characters, on screen from 0.0 s for ≥ 2.5 s | 3 s skip window; ≈3 words/s; Netflix 20 cps → 40 chars ≈ 2 s; speech plays at the same time, so leave headroom |
| First spoken words | Specific claim, number or problem within the first ~8 words (~3 s at a typical speech rate) | 3 s skip window |
| Story-text beat | ≤ 8 words; on screen ≥ (words ÷ 3) + 0.5 s; ≥ 1.5 s minimum | BBC wpm; reading while listening |
| Story-text beats per 30 s | 3-5 | Display-time arithmetic |
| Closing line / CTA | ≤ 10 words, final 2-3 s, a statement or a genuine question | Tellis (late placement); engagement-bait rules |
| Clip length (both platforms) | Default 20-40 s; YouTube ≤ 60 s unless audio is verified clean; Instagram < 180 s | Content ID block; IG 3 min cap; vendor peaks |
| Minimum length | ≥ 10 s unless a complete joke or fact | Vendor sub-10-15 s data |
| Hashtags (IG) | ≤ 5 | Platform cap |

- **Words per second are a fair upper bound** because most viewers read captions while hearing speech, and the hook card competes with burned-in word-by-word captions. An exact "words per second on Reels" figure would need our own testing.

### Gaps
- Neither platform publishes a hook-text word limit, a display-time rule or an ideal clip length.
- Reading-speed norms come from TV subtitling, not mobile short video. The BBC and Netflix figures were read via secondary sources.
- No study tests hook-card length against skip rate.

---

## 11. Turning the seven lines into judge criteria: anchors and suggested weights

### Takeaway
Don't add seven criteria. The seven lines collapse into three kinds of change.

**(1) Judge changes:**
- sharpen the anchors on existing `hook`, `payoff`, `shareability` and `discussion`;
- add two small new criteria, `practical_value` (lines 2 and 5) and `proof` (line 4);
- add one optional bonus, timeliness inside `topic` (line 1), used only with live trend data.

**(2) A new edit check** scores the hook card, story text and closing line the edit writer produces (lines 2, 3, 4 and 7). It has hard gates for unsourced claims and engagement bait.

**(3) New gates** for duplicates across the project's accounts and clips that are too short (line 6).

Weights move a few points from `emotion`, `shareability` and `topic` into `practical_value` and `proof`. Instagram keeps the heavier send and save weighting.

### Cited Findings
- [PROJECT] The current judge weights (sum 100):
  - YouTube: hook 25, payoff 20, emotion 12, shareability 10, standalone 8, added_value 10, topic 6, discussion 3, length_fit 4, loop 2.
  - Instagram: hook 22, payoff 17, emotion 12, shareability 18, standalone 7, added_value 12, topic 6, discussion 3, length_fit 1, loop 2.
  - The file says every number is "an inferred starting value, to be re-fitted on the accounts' own results".

  — `clipper/prompts/judge/rubric.yaml`
- The supporting evidence for each change is cited in §1-§10 above:
  - sends: Mosseri 2025;
  - practical value +30% per SD: Berger & Milkman;
  - saves as an Explore prediction: Explore card / 2023 explainer;
  - clickbait and engagement-bait rules: Instagram, Meta, YouTube;
  - certainty and shares: Berger, Moe & Schweidel;
  - moderate controversy: Chen & Berger;
  - reading speed: BBC and Netflix.

### Inferences
**A. Mapping of the seven lines**

| Line | Becomes | Where |
|---|---|---|
| 1 Viral ideas / share | Sharper `shareability` anchors (share triggers); optional timeliness bonus in `topic` only with a dated trend feed | Judge |
| 2 Pain into hook | `hook` anchors reward a named, specific problem; new `practical_value`; hook-card rules | Judge + edit check |
| 3 30 s script | `payoff` anchors require a turn; `length_fit` unchanged; story-text and closing-line rules | Judge + edit check |
| 4 Social proof / curiosity | New `proof` (small weight); `claim_not_in_source` gate; no popularity claims | Judge + edit gate |
| 5 Saves | New `practical_value` (shared with line 2) | Judge |
| 6 Repurpose | `duplicate_across_accounts` gate; ≥ 10 s floor | Gates |
| 7 CTAs | `discussion` stays the judge proxy; CTA sub-score and `engagement_bait` gate | Edit check |

**B. New and revised judge criteria (0-10 anchors)**

`practical_value` (new; lines 2 and 5)
- **Question:** Does the moment give a specific, little-known, usable answer to a problem the niche audience has, something a viewer would keep or send to someone facing that problem?
- **0-2:** No takeaway; or "advice" everyone already knows ("work hard", "drink water").
- **5:** A sensible point, but general or familiar; nothing to act on today.
- **8:** One specific, concrete step, rule of thumb or number that answers a named problem; stated plainly; safe.
- **10:** All of that, plus something non-obvious (it reverses a common belief), and it is complete inside the clip. A viewer could act on it from the clip alone.
- **Rules:** Health, money and fitness tips must clear the `financial_advice`, `not_recommendable_instagram` and `harmful` gates first, or score 0.

`proof` (new; line 4)
- **Question:** Does the moment carry its own evidence, so a stranger can see why to believe it?
- **0:** The appeal rests on a boast or claim nobody can check ("I made millions doing this").
- **3:** Assertion only; the speaker's standing is unclear.
- **5:** The speaker's relevant role is clear from the clip or the source metadata.
- **8:** A concrete result, number or first-hand experience is stated in the clip by a speaker whose standing is clear.
- **10:** The evidence is shown or checkable (a demo, a named study, a record), and the payoff depends on it.
- **Rules:** Never reward popularity claims. Credentials come only from the transcript or source metadata.

`hook`: revised anchors (line 2)
- **8:** Speaker on screen from the first frame. A specific claim, number, conflict *or named audience problem* in the first sentence (about 8 words).
- **10:** All of that, plus a concrete, closable gap the clip answers.
- **Penalties:**
  - −3 for a question opener;
  - −3 for a promise the clip doesn't keep;
  - −5 and check `harmful` for contempt for a group or fear with no resolution;
  - the Instagram gate for politics or social issues.

`payoff`: revised anchor (line 3)
- **8:** One idea with a turn (myth → fact, setback → resolution), the payoff in the final third, ending 1-4 s after it.

`shareability`: revised anchors (line 1)
- **8:** A named recipient and a named trigger (useful to them, "this is so you", awe or surprise, a laugh, a fair debate).
- **10:** An instant send to a specific group chat.
- **0:** Outrage at a group is the only reason to send it.
- **Rule:** Usefulness now scores in `practical_value`, not here, to avoid double counting.

`topic`: optional timeliness bonus (line 1)
- Up to +2 within the 0-10, only when the pipeline passes a dated list of currently rising topics and the clip's subject is on it. Otherwise ignore trends entirely.

**C. Suggested weights** (sum 100; inferred starting values, to be re-fitted)

```yaml
weights:
  youtube:   {hook: 23, payoff: 19, emotion: 10, shareability: 8,  practical_value: 6, proof: 3, standalone: 8, added_value: 10, topic: 5, discussion: 3, length_fit: 3, loop: 2}
  instagram: {hook: 21, payoff: 16, emotion: 10, shareability: 14, practical_value: 8, proof: 3, standalone: 7, added_value: 11, topic: 5, discussion: 3, length_fit: 1, loop: 1}
```

Reasoning:
- **Hook and payoff stay dominant** because survival past 3 s and completion against same-length videos are the most consistently stated signals on both platforms.
- **Shareability plus practical_value together:** 14 on YouTube (was 10) and 22 on Instagram (was 18). The increase is small because the evidence on shares is directional and comes from text.
- **Instagram gets more practical_value** because saves are an Explore prediction there and YouTube has no save signal.
- **proof stays at 3** because the evidence is mixed. Its main job is done by the edit gate.
- **Emotion drops slightly** because `practical_value` now captures part of what it was absorbing.

**D. New edit check** (runs on the edit writer's output for kept clips; pass/fail plus a 0-10 score)

Gates (any one fails the edit; the edit writer rewrites):
- `claim_not_in_source`: a name, credential, number or result in the hook card, story text or title that is not in the transcript or source metadata.
- `engagement_bait`: any banned CTA pattern from §7; any reward or follow-back offer; "wait for the end".
- `clickbait_mismatch`: the hook card promises something the clip doesn't deliver (YouTube's malicious and egregious clickbait; Instagram's clickbait non-recommendation).
- `popularity_claim`: "viral", "millions watched", "everyone's talking about".

Score (0-10), the average of four sub-scores:
- **Hook card:**
  - 0: a question, cliché template, or more than 10 words;
  - 5: accurate but generic;
  - 8: ≤ 7 words, a statement, names the specific problem or claim;
  - 10: also adds context the clip itself doesn't give (originality credit).
- **Story text:**
  - 0: restates the speech word for word, or is dense;
  - 5: readable but descriptive;
  - 8: ≤ 8 words per beat, 3-5 beats per 30 s, each on screen ≥ (words ÷ 3) + 0.5 s;
  - 10: also adds stakes or context that "does more than describe what is on screen".
- **Proof text:**
  - 0: unsourced;
  - 5: a speaker name only;
  - 8: name plus a relevant, sourced role;
  - 10: also a sourced result that sets up the payoff.
- **Closing line / CTA:**
  - 0: bait;
  - 3: generic ("Thoughts?", "Follow for more");
  - 6: a specific question about the clip's claim;
  - 8: a question with two defensible sides, or one asking for the viewer's own experience;
  - 10: all of that and it lands the clip's point. A save line is allowed only if `practical_value` ≥ 7.

**E. New gates**
- `duplicate_across_accounts` (both platforms): the same moment is already queued or posted on another of the project's accounts on that platform.
- `too_short` (both): under 10 s and not a complete joke or fact. The pipeline can apply it from the length.

**F. Recalibration hooks** (to add to `recalibrate`)
- `practical_value`: Instagram saves per reach and sends per reach; YouTube shares per engaged view.
- `proof`: no direct metric. Check that it does not *lower* the 3 s survival rate (a credential card before the hook could cost attention); drop it if it shows no relationship after about 30 clips.
- Edit-check CTA sub-score: comments per reach. Watch for any fall in non-follower reach after bait-like CTAs; it should not happen if the gate works.

### Gaps
- Every weight and anchor here is inferred. No public study lets weights be fitted for talk clips on Shorts or Reels. They must be re-fitted on the accounts' own results, as `rubric.yaml` already plans.
- The ordering problem (the judge picks before the edit is written) means the judge can't fully assess lines 2, 4 and 7. Whether a second judge pass on finished edits is worth its cost is untested.
