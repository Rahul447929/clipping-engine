# Virality science for short clips cut from long-form talk content

Scope: what the evidence says makes short clips (from podcasts, interviews, talks, documentaries, streams) get watched to the end, rewatched and shared, turned into scoring criteria for an AI editor. Researched 2026-11-19.

Evidence tags used throughout:
- **[Strong]**: peer-reviewed, large sample, randomised or natural experiment, or replicated / meta-analysed.
- **[Moderate]**: peer-reviewed but small lab samples or a single study, or platform-internal data with undisclosed methods.
- **[Weak]**: practitioner lore, vendor blogs, surveys commissioned by ad sellers, self-report.
- **[Transfer: text→video]**: the finding comes from articles, headlines or tweets, not video. Applying it to clips is an inference.
- **[Transfer: CN]**: the data come from Chinese platforms (Kuaishou and others). It may not transfer to US, UK, Australian and European audiences on YouTube Shorts and Instagram Reels.

Sources marked "(DOI; not fetched this session)" are well-known papers cited from their DOI. Their content was not re-checked in this session.

---

## 1. Emotion and sharing: what makes someone send a clip to a friend?

### Takeaway
The strongest content predictor of sharing is how much physiological arousal the content causes, not whether it is positive or negative. Awe, amusement, excitement, anger and anxiety all raise sharing, while sadness lowers it. Practical usefulness and interest are about as strong as the high-arousal emotions. These are large, partly causal effects, but most of the data comes from text (news articles) and ads, not from talk clips. Grabbing attention, holding attention and getting shared are separate outcomes with partly different drivers, so they should get separate scores.

### Cited Findings
- **[Strong][Transfer: text→video] Berger & Milkman (2012), *Journal of Marketing Research*.** Data: all 6,956 New York Times home-page articles from 30 Aug to 30 Nov 2008, of which 20% reached the most-e-mailed list. A subsample of 2,566 articles was hand-coded for specific emotions. Effect of a +1 SD increase in each content trait on the fitted probability of reaching the list (Figure 2):
  - anger +34%
  - awe +30%
  - practical value +30%
  - interest +25%
  - anxiety +21%
  - emotionality +18%
  - surprise +14%
  - positivity +13%
  - sadness −16%
  - For comparison, +1 SD of time as the top story on the home page gave +20%.

  The text says +1 SD of anger matches an extra 2.9 hours as the lead story, about four times the average time articles spend there. The emotion effects hold after controlling for practical value, interest and surprise, and for where and how long articles were featured. — [Berger & Milkman 2012 (author PDF)](https://faculty.wharton.upenn.edu/wp-content/uploads/2011/11/Virality.pdf)
- **[Moderate] Berger & Milkman's lab experiments (same paper)** showed cause and effect, but with small samples (N ≈ 47–49 per study):
  - A high-amusement version of an ad story raised sharing intent compared with a low-amusement version (M = 3.97 vs 2.92, F(1,47) = 10.89). Arousal mediated the effect.
  - A high-sadness version of a news story *lowered* sharing intent (2.39 vs 3.80, F(1,46) = 10.78). Lower arousal mediated this effect too (Sobel z = −2.32).
  - The authors read this as arousal, not emotional intensity as such, driving sharing.

  — [Berger & Milkman 2012](https://faculty.wharton.upenn.edu/wp-content/uploads/2011/11/Virality.pdf)
- **Replication status:** a quick search found no independent direct replication or meta-analysis of the Berger & Milkman arousal effect. Secondary sources that call it "replicated" are only restating the original dataset. — [search summary of secondary sources; e.g. brisktool blog](https://brisktool.pages.dev/blog/psychology-of-viral-content)
- **[Strong][Transfer: text→video] Moral-emotional language and sharing, with its replication history.**
  - Brady et al. (2017) reported that moral-emotional words increase retweets.
  - Burton, Cruz & Hahn (2021, *Nature Human Behaviour*) argued that the model predicted no better than a nonsense "XYZ" letter-count model.
  - A pre-registered direct replication (Brady, Rathje, Globig & Van Bavel, 2025, *PNAS Nexus*; N = 849,266 posts) plus a meta-analysis of 27 studies estimated a pooled IRR of 1.12 (95% CI 1.06–1.19), about 12% more shares per moral-emotional word. The original study's estimate was IRR 1.20, so the true effect is real but about 40% smaller than first reported.

  — [Kellogg summary of the 2025 replication](https://www.kellogg.northwestern.edu/academics-research/research/detail/2025/estimating-the-effect-size-of-moral-contagion-in-online/); [Burton et al. critique (CBS record)](https://research.cbs.dk/en/publications/reconsidering-evidence-of-moral-contagion-in-online-social-networ/)
- **[Strong-Moderate] Tellis, MacInnis, Tirunillai & Zhang (2019), *Journal of Marketing*,** on what drives sharing of YouTube ads. They coded 11 emotion measures and 60+ ad characteristics for ads from 109 brands, and validated the model on a separate holdout sample.
  - Informational appeals *reduce* sharing, except for products with purchase risk.
  - Inspiration, warmth, amusement and excitement strongly increase sharing.
  - Drama, plot, surprise, and characters such as babies and animals evoke emotion and sharing.
  - Prominent, early or intermittent branding reduces sharing; late placement shares best.
  - Emotional ads are shared more on Facebook and Twitter, informational ads more on LinkedIn.
  - Only 7% of the ads studied evoked positive emotions.

  — [AMA press release](https://www.ama.org/2019/06/06/press-release-from-the-journal-of-marketing-the-hidden-secrets-of-creating-a-viral-youtube-ad/); [AMA Research Insight](https://ama.org/research-insights/research-insight-what-drives-sharing-of-digital-content)
- **[Strong][Transfer: text→video] Berger, Moe & Schweidel (2023), *Journal of Marketing*, "What holds attention?"** Data: NLP on more than 600,000 reading sessions across 35,000 pieces of content, plus experiments.
  - Anxious, exciting and hopeful language keeps people reading; sad language makes them stop.
  - The effects run through arousal and uncertainty.
  - Language that conveys certainty raises likes and shares but *hurts* sustained attention.
  - Easier-to-process language holds attention.
  - What holds attention is not always what grabs it or what gets shared.

  — [AMA press release](https://www.ama.org/2023/03/21/the-challenge-of-keeping-an-audience-engaged-how-language-shapes-attention/); [ScienceDaily](https://sciencedaily.com/releases/2023/03/230322082758.htm)
- **[Strong][Transfer: text→video] Robertson et al. (2023), *Nature Human Behaviour*: what drives clicks, not shares.** Data: 12,448 Upworthy headline A/B tests covering 53,699 headlines, 205M impressions and 2.78M clicks.
  - Each negative word raised click-through by about 2.3%; each positive word lowered it by about 1.0%.
  - Sadness words increased clicks, fear words decreased them, and anger words had no significant effect.
  - The effects weakened over 2012–2015.
  - Note the contrast with Berger & Milkman: sadness helps clicks here but hurts sharing there. This supports scoring "grab" and "share" separately.

  — [Nature Human Behaviour](https://www.nature.com/articles/s41562-023-01538-4); [Nieman Lab](https://www.niemanlab.org/2023/03/negative-words-in-news-headlines-generate-more-clicks-but-sad-words-are-more-effective-than-angry-or-scary-ones/)
- **[Moderate] Berger, Kim & Meyer (2021), *Journal of Consumer Research*:** sentiment *volatility* makes content more engaging. Volatility means how often a story swings between positive and negative. In experiments that reordered movie scenes, versions with more swings were rated more engaging. A 2026 *JAMS* follow-up found that changes in emotional direction raise engagement with long-form content. — [Berger, Kim & Meyer (author PDF)](https://faculty.wharton.upenn.edu/wp-content/uploads/2016/11/Emotional-Volatility-1.pdf); [JAMS 2026 follow-up](https://link.springer.com/article/10.1007/s11747-026-01147-3)

### Inferences
- **"Would someone send this to a friend?" (shareability) score.** Base the weights on Berger & Milkman's per-SD effect sizes, the only head-to-head comparison found:

  | Component | Suggested weight | Basis |
  |---|---|---|
  | High-arousal emotion (awe, amusement, excitement, inspiration; anxiety allowed) | ~30% | +30% to +34% per SD |
  | Practical value ("I need to send this to X") | ~25% | +30% per SD |
  | Interest / novelty | ~20% | +25% per SD |
  | Surprise | ~10% | +14% per SD |
  | Positive valence | ~10% | +13% per SD |
  | Low arousal (sad, melancholic, flat) | penalty of about −15% | −16% per SD |

  Anger has the largest single effect, but it is capped for platform and brand risk (see section 7).
- **Separate scores for three outcomes.** Score **grab** (first seconds), **hold** (completion) and **share** separately, because the evidence shows they have different drivers:
  - Sadness can help clicks but hurts shares.
  - Certainty helps shares but hurts holding attention.
- **Talk content** (podcasts, interviews) tends to be informational, and Tellis et al. found that information alone reduces sharing. A clip needs an emotional charge *or* a strong practical payoff to be shareable. Prefer moments where the speaker shows visible emotion (laughing, indignation, awe, excitement) over calm explanation.
- **Emotional swings within a clip** (setback, then turn; tension, then laugh) are a plausible positive feature for hold and payoff scores. The evidence is moderate and comes from longer narratives, not 30–60 s clips.

### Gaps
- No primary source was fetched for Berger's **STEPPS** framework (*Contagious*, 2013: Social currency, Triggers, Emotion, Public, Practical value, Stories). It is a trade-book synthesis. Its Emotion and Practical value parts rest on the peer-reviewed work above. The Social currency, Triggers and Public parts were not checked against effect sizes here.
- No peer-reviewed study was found that measures **DM sends / "send to a friend"** on Shorts or Reels by emotion type. All the sharing evidence comes from email (NYT), retweets or ad sharing.
- Identity-signalling and humour as motives for sharing (for example the "why people share" survey literature) were not searched separately.
- No independent replication of the Berger & Milkman arousal effect on video was found.

---

## 2. Attention in the first seconds: early drop-off, and the role of faces, motion, text and speech

### Takeaway
Large logged datasets confirm that most skips on short-video feeds happen in the first few seconds, mostly within 5 s. However, those datasets come from Chinese platforms, and they do not give exact percentages. Rigorous evidence on *which* features in the first 1–3 seconds (faces, motion, on-screen text, speech) prevent the swipe is thin. What exists comes from still images, ads, or vendor analyses. The best-supported opening levers are a moment of surprise, a human face, easy-to-process language, and keeping branding or set-up late.

### Cited Findings
- **[Strong-Moderate][Transfer: CN] Fine-grained skip behaviour (arXiv 2504.03107, 2025).** Datasets:
  - MVA: 12,739 users, 58,291 videos, 342,694 interactions.
  - KuaiRand-Pure (Kuaishou): 27,285 users, 7,583 videos, 1.19M interactions with randomly inserted videos.

  "Most skips occur within the first five seconds" in both datasets, while video durations were spread fairly evenly. On another Kuaishou dataset (KuaiRec), many skips happen after 10 s. The paper reports this only as a figure, not as exact proportions. — [arXiv 2504.03107](https://arxiv.org/html/2504.03107)
- **[Moderate] Dashlet (arXiv 2204.12954):** modelling of TikTok-style swipe traces. Swipe timing is fairly consistent per video across users, and swipes cluster soon after the video starts. This suggests early drop-off is mostly a property of the *video*, which means it is predictable from content. — [Dashlet, arXiv 2204.12954](https://arxiv.org/pdf/2204.12954)
- **[Moderate] TikTok ad viewing (HT '24 paper):** one e-commerce advertiser's TikTok Ads data, analysed with logistic regression. Average ad length was about 57 s, and most viewers left within the first quarter of the video. This is a single-advertiser sample. — [Univ. of Vaasa repository](https://osuva.uwasa.fi/bitstreams/c544c632-31e2-4fed-80bd-f6044705ce51/download)
- **[Moderate] Teixeira, Wedel & Pieters (2012), *Journal of Marketing Research*.** Method: automated facial-expression reading, eye tracking and zapping (skipping away) recorded at 250 ms intervals, for 28 internet video ads with about 50 viewers.
  - Surprise concentrates attention; its *level* matters most.
  - Joy keeps viewers watching (lowers zapping); its *rate of change* matters most.
  - Practical advice from the study: open with a short surprise, then sustain joy through several bursts in a row rather than one long stretch.

  — [Tilburg University record](https://research.tilburguniversity.edu/en/publications/emotion-induced-engagement-in-internet-video-ads/); [HBS Working Knowledge summary](https://hbswk.hbs.edu/item/6807.html)
- **[Moderate][Transfer: still images] Li & Xie (2020), *Journal of Marketing Research*:** images with human faces, and images relevant to the accompanying text, increased engagement on Twitter. Image effects depended on the platform. A slide deck reports large per-category lifts (for example +87% likes on air-travel posts), but those figures were not checked against the paper. — [Baylor Keller Center summary](https://kellercenter.hankamer.baylor.edu/news/story/2021/using-images-increase-social-media-engagement)
- **[Strong-Moderate] Brand and set-up timing:** in YouTube ads, early, long or intermittent brand presence reduced sharing; late placement shared best (Tellis et al. 2019). — [AMA press release](https://www.ama.org/2019/06/06/press-release-from-the-journal-of-marketing-the-hidden-secrets-of-creating-a-viral-youtube-ad/)
- **[Strong][Transfer: text→video] Processing ease holds attention;** content that takes more effort to process loses readers (Berger, Moe & Schweidel 2023). — [AMA press release](https://www.ama.org/2023/03/21/the-challenge-of-keeping-an-audience-engaged-how-language-shapes-attention/)
- **[Moderate] Micro-video popularity prediction (Chen et al. 2016, ACM Multimedia, "Micro tells macro"):** 303,242 Vine videos, with social, visual, acoustic and textual features combined in a transductive model. Later work, such as a 2025 model built on TikTok-style data for an INFORMS challenge, uses the same multimodal feature families. These papers are about predicting popularity, not about which opening feature causes retention. — [Chen et al. 2016 PDF](https://liqiangnie.github.io/paper/p898-chen.pdf); [3M model, arXiv 2502.17038](https://arxiv.org/pdf/2502.17038)
- **[Weak] Practitioner and vendor claims:**
  - OpusClip says 50–60% of viewers who drop off do so in the first 3 seconds (internal Shorts analysis). — [OpusClip blog](https://www.opus.pro/blog/ideal-youtube-shorts-length-format-retention)
  - A 2,421-video TikTok analysis says on-screen text helped small accounts but made no measurable difference above 1,000 followers, and question-style hooks did worst. — [Clipspeed blog](https://www.clipspeed.ai/blog/tiktok-hooks-ranked-by-data.html)
  - A 31% "abandoned within 3 s" figure circulates via a secondhand citation of an Akamai measurement. It probably concerns streaming and startup behaviour, not content, and could not be verified. — [ResearchGate listing](https://www.researchgate.net/publication/357596501_Measurement_of_a_Large-Scale_Short-Video_Service_Over_Mobile_and_Wireless_Networks)

### Inferences
- **Hook-strength score (first ~3 s of the clip).** Reward:
  - (a) a face visible and *speaking* at frame 0, with no silent lead-in;
  - (b) a surprising or counter-intuitive statement in the first sentence;
  - (c) a short, plain-language opening sentence that is easy to process;
  - (d) no set-up, preamble, greeting or "so, um" filler.

  Penalise clips whose first line depends on earlier context ("And that's why he…").
- Because swipe timing is consistent per video (Dashlet), a hook classifier trained on our own retention curves (from Phase 5 analytics) should eventually beat any of these priors. Treat the priors as a cold-start heuristic only.
- The "most skips within 5 s" finding comes from Kuaishou and similar apps. The pattern (heavy early drop-off) almost certainly holds on Shorts and Reels too, but the exact thresholds should be recalibrated on our own US, UK, Australian and European account data.

### Gaps
- No peer-reviewed study was found that isolates **faces vs no faces, motion, or burned-in text in the first 1–3 seconds of short videos** as a cause of retention on TikTok, Shorts or Reels.
- No public Meta, YouTube or TikTok research giving exact first-second drop-off percentages was found.
- Exact skip-time proportions are not reported in the arXiv skip paper.

---

## 3. Curiosity gaps, open loops, surprise and story arcs

### Takeaway
Information-gap theory (Loewenstein 1994) is well established. Curiosity comes from a specific, noticeable gap in knowledge that feels closable. Experiments on curiosity headlines, however, are mixed:
- Specific "missing information" framing raises curiosity and intent to click.
- Exaggerated or sensational framing and question headlines lower it or draw negative reactions.
- The effects fade as audiences get used to them.

The popular "Zeigarnik effect" (people remember unfinished things better) did *not* hold up in a 2025 meta-analysis. The related tendency to *resume* interrupted tasks did hold up. Surprise reliably captures attention, and narrative transportation persuades, but evidence specific to 15–60 s clips is missing.

### Cited Findings
- **[Strong theory] Loewenstein (1994), *Psychological Bulletin*: information-gap theory.** Curiosity is a deprivation-like state triggered when attention is drawn to a gap between what one knows and what one wants to know. It is strongest when the gap is specific and seems closable. — [DOI 10.1037/0033-2909.116.1.75 (DOI; not fetched this session)](https://doi.org/10.1037/0033-2909.116.1.75)
- **[Moderate] Engaging News Project (Scacco & Muddiman):** experiment with 2,057 US adults. Forward-referencing headlines ("This is why…") drew the *same* reactions and engagement intentions as traditional headlines: no penalty, but no benefit either. Question-based headlines drew *more negative* reactions. — [Engaging News Project](https://engagingnewsproject.org/research/clickbait-headlines/); [journalism.co.uk](https://www.journalism.co.uk/readers-perceive-question-based-headlines-more-negatively-study-shows/)
- **[Moderate] Mixed clickbait findings:**
  - One computational and experimental paper found clickbait headlines did *not* produce more curiosity than non-clickbait ones in 2 of 3 studies. — [NSF PAR copy](https://par.nsf.gov/servlets/purl/10257092)
  - Another study found copy pointing to *missing information* raised curiosity and click intention, while *exaggerated or sensational* copy lowered both. — [Atlantic Marketing Journal](https://digitalcommons.kennesaw.edu/amj/vol13/iss1/7)
  - Researchers define clickbait differently, which may explain the inconsistent results. — [Penn State CHI'21 paper](https://pike.psu.edu/publications/chi21.pdf)
- **[Strong] Habituation:** in the Upworthy natural experiments, the effects of headline wording declined over 2012–2015. — [Nieman Lab](https://www.niemanlab.org/2023/03/negative-words-in-news-headlines-generate-more-clicks-but-sad-words-are-more-effective-than-angry-or-scary-ones/)
- **[Strong] Zeigarnik and Ovsiankina effects (Ghibellini & Meier 2025, meta-analysis):** *no* general memory advantage for unfinished tasks (the Zeigarnik effect), but a general tendency to *resume* interrupted tasks (the Ovsiankina effect). — [RePEc record](https://ideas.repec.org/a/pal/palcom/v12y2025i1d10.1057_s41599-025-05000-w.html)
- **[Moderate] Surprise:**
  - The level of surprise concentrates visual attention, and surprise briefly reduces zapping, though partly at the cost of distraction. — [Tilburg record](https://research.tilburguniversity.edu/en/publications/emotion-induced-engagement-in-internet-video-ads/); [Teixeira dissertation](https://deepblue.lib.umich.edu/bitstream/handle/2027.42/63678/teixeira_1.pdf?sequence=1)
  - Surprise also adds +14% per SD to news sharing (Berger & Milkman 2012). — [Berger & Milkman 2012](https://faculty.wharton.upenn.edu/wp-content/uploads/2011/11/Virality.pdf)
  - In YouTube ads, surprise, drama and plot evoke emotion and sharing (Tellis et al. 2019). — [AMA press release](https://www.ama.org/2019/06/06/press-release-from-the-journal-of-marketing-the-hidden-secrets-of-creating-a-viral-youtube-ad/)
- **[Strong theory] Narrative transportation.**
  - Green & Brock (2000) established that being "transported" into a story increases story-consistent beliefs. — [DOI 10.1037/0022-3514.79.5.701 (DOI; not fetched this session)](https://doi.org/10.1037/0022-3514.79.5.701)
  - van Laer et al. (2014, *JCR*) meta-analysed 132 effect sizes from 76 articles on what causes and follows transportation. Its persuasion effect sizes were not extracted here. — [City Research Online (open access)](https://openaccess.city.ac.uk/id/eprint/6755/)
- **[Moderate] Story arcs:** shifts in emotional direction raise engagement (Berger, Kim & Meyer 2021). — [author PDF](https://faculty.wharton.upenn.edu/wp-content/uploads/2016/11/Emotional-Volatility-1.pdf)

### Inferences
- **Curiosity / hook criterion.** Reward an opening line that creates a *specific, concrete* gap that the clip itself closes, for example "The reason most startups die isn't money. It's this." Penalise:
  - vague teasers ("You won't believe…");
  - exaggerated claims the clip doesn't back up;
  - question openers. The evidence that questions hurt is weak to moderate but points the same way across sources.
- **Payoff score.** Require the gap to be *resolved inside the clip*, ideally in the last third. A gap left unresolved (an "open loop") is not supported as a memory or retention device by the Zeigarnik meta-analysis. The resumption tendency could justify ending on a natural cliffhanger *only* if a part 2 exists. Treat that as an experiment, not a rule.
- **Story arc criterion** for 30–60 s clips: set-up → complication or turn → resolution or punchline, with at least one emotional shift. This is supported by the transportation and volatility findings, but neither was tested at Shorts length.
- The clickbait effects fading over time suggests heavily formulaic hooks will lose effectiveness. Vary hook styles and re-test them using our own analytics.

### Gaps
- No study was found that tests curiosity-gap openings *inside short videos*. All the curiosity-gap experiments use headlines.
- Narrative transportation effect sizes for very short video (under 60 s) were not found.
- Persuasion and engagement effect sizes from the van Laer meta-analysis were not extracted.

---

## 4. Humour: benign violations, timing, laughter

### Takeaway
Humour comes from "benign violations": something that feels wrong or threatening while also feeling safe or acceptable. The right psychological distance depends on how severe the violation is. Hearing *real* laughter makes the same joke rated funnier: about +10% with canned laughter and +15–20% with spontaneous laughter, in a small lab study. Amusement is a high-arousal emotion that causally increases sharing. No rigorous evidence was found on where a punchline should sit inside a short clip.

### Cited Findings
- **[Moderate-Strong] Benign violation theory (McGraw & Warren 2010, *Psychological Science*).** Humour arises when something threatens a person's well-being, identity or norms but also seems okay. Three things make a violation feel benign:
  - an alternative norm that makes it acceptable;
  - weak commitment to the norm that was broken;
  - psychological distance from the violation.

  — [McGraw abstract (Wharton)](https://marketing.wharton.upenn.edu/wp-content/uploads/2020/07/Title-and-Abstract-McGraw-Peter-02-11-2013.pdf); [APS release](https://www.psychologicalscience.org/news/releases/too-soon-too-late-psychological-distance-matters-when-it-comes-to-humor.html)
- **[Moderate] Distance × severity (McGraw et al. 2012, *Psychological Science*):** distance makes tragedies funnier by reducing threat, while closeness makes mild mishaps funnier by keeping some threat. Severe violations were funnier when set "five years ago"; mild ones when set "yesterday". — [APS release](https://www.psychologicalscience.org/news/releases/too-soon-too-late-psychological-distance-matters-when-it-comes-to-humor.html); [BPS Research Digest](https://www.bps.org.uk/research-digest/locating-sweet-spot-when-jokes-about-tragedy-are-seen-funny)
- **[Moderate] "Too soon" curve (McGraw, Williams & Warren 2014, Hurricane Sandy):** humour about the disaster rose, peaked, then fell over time. Sources disagree on the exact days. — [PsyPost](https://www.psypost.org/time-tragedy-violation-and-humor-psychologists-discover-a-comedic-sweet-spot/)
- **[Moderate] Laughter contagion (Cai et al. 2019, *Current Biology*).**
  - Design: 40 deliberately weak "dad jokes", 72 participants (48 neurotypical, 24 autistic).
  - Added canned laughter raised funniness ratings by about 10%; spontaneous laughter by about 15–20%. Spontaneous laughter beat posed laughter.
  - The jokes were weak on purpose to avoid ceiling effects, so the lift on strong material may be smaller.

  — [NPR](https://www.npr.org/2019/07/23/744335651/a-study-confirms-that-laugh-tracks-make-jokes-seem-funnier); [EurekAlert](https://www.eurekalert.org/news-releases/884052)
- **[Moderate] Amusement raises sharing intent, mediated by arousal:** 3.97 vs 2.92 on the sharing-intent scale (Berger & Milkman 2012, Study 2a). — [Berger & Milkman 2012](https://faculty.wharton.upenn.edu/wp-content/uploads/2011/11/Virality.pdf)
- **[Strong-Moderate] Amusement is one of the four emotions that most strongly drive YouTube ad sharing** (Tellis et al. 2019). — [AMA press release](https://www.ama.org/2019/06/06/press-release-from-the-journal-of-marketing-the-hidden-secrets-of-creating-a-viral-youtube-ad/)

### Inferences
- **Comedy clip criteria:**
  - (a) Keep the *genuine* laughter of hosts, guests and audience in the cut; don't trim it off. Real laughter beats canned, and canned should not be added.
  - (b) End the clip within about 1–2 s after the laugh peaks, so the payoff is the final beat. This is an inference; no direct evidence was found.
  - (c) Prefer violations that are clearly "benign" for a broad Western audience: mild mishaps, absurdity, self-deprecation.
  - (d) Penalise jokes about recent tragedies or about specific vulnerable groups ("too soon" or "too close" risk), which also carry platform and brand risk.
- The clip must include enough of the set-up for the violation to make sense. This links humour scoring to the standalone-clarity score (section 5).

### Gaps
- No peer-reviewed evidence was found on **punchline timing or placement** in video, or on how long after a punchline a clip should end.
- No study was found on humour sharing specifically on Shorts, Reels or TikTok.

---

## 5. Standalone context, captions and sound-off viewing

### Takeaway
No direct study was found showing that clips needing prior context underperform. The closest strong evidence is that easier-to-process content holds attention longer. The case for captions is plausible but weaker than often claimed:
- The "69% sound-off" figure is real, but it comes from a 2019 survey commissioned by ad sellers and refers to viewing *in public places*. In private, the figure was 25%.
- Facebook's "+12% view time from captions" comes from undisclosed internal tests.
- The "captions benefit everyone" review covers 100+ studies, but critics note those studies are mostly on foreign-language viewers, special populations, or self-report.

### Cited Findings
- **[Weak-Moderate] Verizon Media + Publicis Media (2019) survey:** online survey of 5,616 US adults aged 18–54, April 2019.
  - 69% watch with sound off *in public*; 25% in private.
  - 80% say they are more likely to watch an entire video when captions are available.
  - 37% say captions encourage them to turn the sound on.
  - 80% of caption users are not hearing-impaired.
  - Quality: self-reported intentions, US only, commissioned by ad sellers, not specific to short-form, and some secondary sources misstate it as a general preference.

  — [Streaming Media](https://www.streamingmedia.com/Articles/News/Online-Video-News/80-of-Video-Caption-Users-Arent-Hearing-Impaired-Finds-Verizon-131860.aspx); [MarketingCharts](https://www.marketingcharts.com/digital/video-108656/page/2?et_blog); [3Play Media](https://www.3playmedia.com/blog/verizon-media-and-publicis-media-find-viewers-want-captions/); [Kapwing](https://kapwing.com/resources/subtitle-statistics)
- **[Weak-Moderate] Facebook (2016):** in internal tests, adding captions to video ads raised view time by 12% on average. Facebook also said 80% of people react negatively to ads that autoplay with sound, and 41% of videos were basically meaningless without sound. Methods and samples were not disclosed. — [The Drum](https://www.thedrum.com/news/2016/02/10/facebook-rolls-out-auto-video-captions-catalyse-longer-engagement-times-ads); [Business Insider](https://www.businessinsider.in/facebook-wants-advertisers-to-get-a-lot-better-at-silent-video/articleshow/50936233.cms)
- **[Moderate, contested] Gernsbacher (2015), *Policy Insights from the Behavioral and Brain Sciences*:** more than 100 empirical studies show captions improve comprehension of, attention to, and memory for video. A critique notes that most of these studies concern foreign-language captions, non-neurotypical learners or college students, or rely on self-report. It also raises the redundancy principle: on-screen text duplicating speech can add cognitive load. — [Gernsbacher 2015 PDF](https://successforkidswithhearingloss.com/wp-content/uploads/2020/04/Video-Captions-Benefit-Everyone_2015.pdf); [Learning and the Brain critique](https://www.learningandthebrain.com/blog/video-captions-benefit-everyone-an-investigation/)
- **[Strong][Transfer: text→video] Processing ease holds attention** (Berger, Moe & Schweidel 2023). — [AMA press release](https://www.ama.org/2023/03/21/the-challenge-of-keeping-an-audience-engaged-how-language-shapes-attention/)
- **[Weak] On-screen text:** one vendor analysis says on-screen text helped only small accounts. Another says dropping it and relying only on the spoken hook gave the weakest median views. — [Clipspeed blog](https://www.clipspeed.ai/blog/tiktok-hooks-ranked-by-data.html)

### Inferences
- **Standalone-clarity score.** Penalise clips that:
  - open with unresolved references (pronouns or "that" referring to things outside the clip, "like I said", "going back to");
  - depend on visuals or slides not shown;
  - use in-jokes from earlier in the episode;
  - leave the clip's claim unfinished.

  Reward clips where a first-time viewer can state the point after one watch. An LLM check: "Can a stranger summarise the point of this clip without the episode?"
- Burned-in captions (already the plan: ASS word-by-word captions) are justified mainly as a low-cost hedge for sound-off viewing in public. They should not be presented as proven to raise completion by a specific amount. Keep caption text short and in sync, so it doesn't add the redundancy load the critique warns about.
- The "41% of videos meaningless without sound" claim suggests talk clips are especially exposed: without captions, a talking-head clip carries almost no information when muted.

### Gaps
- No peer-reviewed study was found on **"context collapse" or missing context causing short clips to underperform**.
- **Kruger et al.'s subtitle and eye-tracking work** was not retrieved or checked in this session.
- No rigorous same-language-caption RCT was found for short-form social video retention in US, UK, Australian or European audiences.

---

## 6. Loops and rewatches

### Takeaway
No peer-reviewed or platform-published evidence was found that seamless loops, or endings that reframe the opening, increase replays or reach. Claims that replays "count 2–3× in the algorithm" are unverified practitioner lore. A replay can also mean confusion (re-watching to understand) rather than enjoyment. Treat loopability as a low-weight, experimental feature.

### Cited Findings
- **[Weak]** CapCut's explainer says platforms have not stated that repeat views add a fixed recommendation weight, and that replays are weak evidence unless paired with strong retention and engagement. — [CapCut](https://www.capcut.com/create/short-form-video-loop-count)
- **[Weak]** A TikTok course claims replays are weighted 2–3× more than views. No primary source is given, and it could not be verified. — [course page](https://goviralontiktok.lovable.app/course/retention-architecture/loops-and-payoffs)
- **[Weak]** YouTube does not publish a "loop rate" metric; third-party tools estimate it. Tutorials and educational content get repeat views because viewers review steps, so a replay may reflect review, not enjoyment. — [VidAnalyze glossary](https://vidanalyze.com/glossary/loop-rate)
- **[Strong, indirect]** The Ovsiankina effect (resuming interrupted tasks) is supported by meta-analysis, while the Zeigarnik memory effect is not. This weakly suggests that an ending which feels "unfinished" might prompt a replay, but it has not been tested on video. — [RePEc record](https://ideas.repec.org/a/pal/palcom/v12y2025i1d10.1057_s41599-025-05000-w.html)

### Inferences
- Give loopability a small bonus weight (for example ≤5% of the total), applied only when it costs nothing: the last line naturally leads back into the first, or the opening is reframed by the ending. Measure it on our own data (average view duration above 100% of clip length) before increasing the weight.
- Don't create artificial confusion to force replays. It may raise replays but hurts standalone clarity and probably shares.

### Gaps
- No peer-reviewed study of loop endings or rewatch drivers in short video was found.
- No official YouTube, Instagram or TikTok documentation was found quantifying how replays are weighted.

---

## 7. Controversy, negativity and the risk limits

### Takeaway
Controversy increases discussion only up to a moderate level; beyond that, discomfort suppresses it (an inverted U). Out-group animosity is the strongest single predictor of political shares found, at +67% odds per out-group term. Moral-emotional language adds about 12% per word after replication. Negativity raises clicks, but anger specifically did not in the Upworthy data. These effects are real, but optimising for them carries brand-safety, platform-policy and welfare costs. Moderate controversy (debate, surprising contrarian claims) is the target; outrage and attacks on out-groups are not.

### Cited Findings
- **[Strong-Moderate] Chen & Berger (2013), *Journal of Consumer Research* 40(3):580–593.** Five field and lab studies.
  - Controversy raises the likelihood of discussion at low levels, but beyond a moderate level it lowers it.
  - Two forces oppose each other: interest (more talk) and discomfort (less talk).
  - Anonymity and talking with friends reduce the discomfort, which shifts the peak toward more controversial topics.
  - Under identifiability, people preferred non-controversial topics.

  — [IDEAS/RePEc abstract](https://ideas.repec.org/a/oup/jconrs/doi10.1086-671465.html); [Psychology Today summary](https://www.psychologytoday.com/us/blog/ulterior-motives/201309/controversy-and-conversation)
- **[Strong] Rathje, Van Bavel & van der Linden (2021), *PNAS*.** Data: Facebook and Twitter posts from US news-media accounts and members of Congress.
  - Each term referring to the political *out-group* raised the odds of a share or retweet by 67%.
  - Out-group language was the strongest predictor tested: about 4.8× the effect of negative-affect language and about 6.7× the effect of moral-emotional language.
  - Out-group language strongly predicted "angry" reactions; in-group language predicted "love".
  - The effect held across platforms and political orientation.

  — [NASA ADS abstract](https://ui.adsabs.harvard.edu/abs/2021PNAS..11824292R/abstract); [PMC full text](https://pmc.ncbi.nlm.nih.gov/articles/8256037)
- **[Strong] Moral-emotional words:** pooled IRR 1.12 per word, from a pre-registered replication plus meta-analysis of 27 studies. — [Kellogg](https://www.kellogg.northwestern.edu/academics-research/research/detail/2025/estimating-the-effect-size-of-moral-contagion-in-online/)
- **[Strong] Negativity and clicks:** +2.3% CTR per negative word, but anger words had no significant effect and fear words reduced clicks (Upworthy, 2012–2015). — [Nature Human Behaviour](https://www.nature.com/articles/s41562-023-01538-4)
- **[Strong][Transfer: text→video] Anger raised NYT sharing** by +34% per SD (Berger & Milkman 2012). — [Berger & Milkman 2012](https://faculty.wharton.upenn.edu/wp-content/uploads/2011/11/Virality.pdf)
- **[Moderate] Welfare risk:** Berger, Moe & Schweidel's simulation suggests that recommendation systems optimising for sustained attention would promote angry and anxious content, with possible harm to consumers. — [AMA press release](https://www.ama.org/2023/03/21/the-challenge-of-keeping-an-audience-engaged-how-language-shapes-attention/)

### Inferences
- **Controversy score** should peak at a *moderate* level (inverted U): a contrarian or debatable claim, a mild disagreement between guests, or a surprising take on a familiar topic. Clips should lose points at the extremes: personal attacks, slurs, political out-group bashing, or health and safety misinformation.
- Cap anger and outrage contributions to the share score. This project's money model depends on clipping-program campaigns (which have brand rules) and on monetisable accounts in the US, UK, Australia and Europe. The upside in shares is unlikely to justify the risk of strikes, demonetisation or campaign rejection.
- Comment-bait (moderate controversy) can raise comments even when it doesn't raise sends. Score "discussion potential" separately from "send to a friend".

### Gaps
- Platform policy limits (YouTube advertiser-friendly guidelines, Meta recommendation guidelines, campaign brand-safety rules) were not researched here. They need a separate check.
- No study was found on controversy in short video specifically, as opposed to text or social posts.

---

## 8. Length vs completion

### Takeaway
No peer-reviewed study was found that establishes an optimal length for Shorts or Reels. Two things are consistent across sources:
- Completion rate falls as length rises, so very short clips complete most.
- Total watch time rises with length, and recommender research treats duration as a *confounder* that biases both metrics.

Vendor data suggests completion is highest under about 10 s and engagement peaks around 30–90 s, but this is low-confidence.

### Cited Findings
- **[Strong][Transfer: CN] Zhan et al. (2022), KDD, "Deconfounding Duration Bias in Watch-time Prediction" (Kuaishou).**
  - Watch time is confounded by video duration. Optimising for watch time biased impressions toward longer videos over time.
  - The duration-grouped quantile method (D2Q) raised total watch time by 0.57–0.75% in live A/B tests.
  - Implication: raw watch time favours long videos, completion rate favours short ones, and neither is a fair comparison across lengths without adjusting for duration.

  — [arXiv 2206.06003](https://arxiv.org/pdf/2206.06003)
- **[Moderate]** In one advertiser's TikTok ads (average about 57 s), most viewers left in the first quarter. — [Univ. of Vaasa repository](https://osuva.uwasa.fi/bitstreams/c544c632-31e2-4fed-80bd-f6044705ce51/download)
- **[Weak] Vendor and practitioner data:**
  - Fanpage Karma: 0–10 s videos have by far the highest completion rate, and completion falls roughly linearly with length. Interaction rate peaks at 30–90 s. No universally optimal length. — [Fanpage Karma](https://www.fanpagekarma.com/insights/optimal-tiktok-video-length/)
  - TT Calculator gives about 89% completion at 7 s versus about 8% at 10 min, but says these are "representative estimates", not measured data. — [TT Calculator](https://ttcalculator.net/data/engagement/completion-rate-by-video-length/)
  - Focus Digital reports −4.71 percentage points of completion each time length doubles, for website and ad video, not TikTok. — [search summary of Focus Digital](https://focus-digital.co/?p=9497)
- **[Strong-Moderate, different format]** Tellis et al. recommended 1.0–1.5 min for shareable YouTube *ads*. That is not Shorts-specific. — [AMA press release](https://www.ama.org/2019/06/06/press-release-from-the-journal-of-marketing-the-hidden-secrets-of-creating-a-viral-youtube-ad/)

### Inferences
- **Length should be decided by the payoff, not targeted.** Cut to the shortest span that contains hook → payoff and stands alone. Within that, prefer about 20–45 s for talk clips. Shorter clips complete more; longer ones risk early drop-off unless there are emotional beats throughout. Clips over 60 s should need a clear multi-beat arc.
- When comparing clips in Phase 5 analytics, use **duration-adjusted** retention (for example, completion compared with other clips of similar length, or watch-time quantile within a duration bucket, as in D2Q). Raw completion or raw watch time will mislead.

### Gaps
- No peer-reviewed or platform-published optimal length was found for YouTube Shorts or Instagram Reels, and no length-vs-completion curve from Western platforms.
- Douyin and TikTok length studies in Chinese-language literature were not searched.

---

## 9. Synthesis: scoring criteria for hook, payoff, emotional pull, shareability and standalone clarity

### Takeaway
The evidence supports five sub-scores, each with explicit priors. Arousal and practical value, as drivers of sharing, have the strongest support. Specific opening features (faces, on-screen text) and loops have the weakest. Every weight below is a cold-start prior to be re-fitted on our own retention and send data once Phase 5 analytics exist.

### Cited Findings
- Grabbing, holding and getting shared have different drivers (sadness helps clicks but hurts shares; certainty helps shares but hurts holding attention). — [Nature Human Behaviour 2023](https://www.nature.com/articles/s41562-023-01538-4); [Berger & Milkman 2012](https://faculty.wharton.upenn.edu/wp-content/uploads/2011/11/Virality.pdf); [AMA on Berger, Moe & Schweidel 2023](https://www.ama.org/2023/03/21/the-challenge-of-keeping-an-audience-engaged-how-language-shapes-attention/)
- Effect sizes per +1 SD on sharing: anger +34%, awe +30%, practical value +30%, interest +25%, anxiety +21%, surprise +14%, positivity +13%, sadness −16%. — [Berger & Milkman 2012](https://faculty.wharton.upenn.edu/wp-content/uploads/2011/11/Virality.pdf)
- Most skips happen within the first 5 s [Transfer: CN]. — [arXiv 2504.03107](https://arxiv.org/html/2504.03107)

### Inferences
Suggested rubric, with each sub-score from 0 to 10. Evidence strength is in brackets.

1. **Hook strength (first ~3 s)** [Moderate]
   - Speaker's face on screen and talking from frame 0.
   - First sentence is a surprising, specific claim, or opens a concrete information gap.
   - Plain, easy-to-process wording.
   - No preamble or greeting.
   - Penalties: question openers [Weak-Moderate], vague or hyped teasers [Moderate], openings that depend on outside context [Inference].
2. **Payoff** [Moderate]
   - The gap opened in the hook is resolved inside the clip, ideally near the end.
   - At least one emotional shift or turn.
   - For comedy: ends just after the genuine laugh.
   - Penalty: "clickbait mismatch", where the hook promises more than the clip delivers.
3. **Emotional pull** [Strong for direction, Moderate for size]
   - Arousal intensity of the moment: awe, amusement, excitement, inspiration, anxiety or tension.
   - Visible emotion from the speaker.
   - Penalty: low arousal (sad, flat, purely explanatory).
4. **Shareability: "would someone send this?"** [Strong-Moderate]
   - Weights: ~30% arousal emotion, ~25% practical value, ~20% interest/novelty, ~10% surprise, ~10% positivity, ~5% identity or social currency ("this is so us").
   - Penalty: −15% for low arousal.
   - Cap the anger/out-group contribution, and apply moderate-controversy logic.
5. **Standalone clarity** [Inference + Strong indirect]
   - No unresolved references.
   - A stranger can summarise the point after one viewing.
   - Works muted with burned-in captions.
   - Treat as a gate: clips below a threshold are rejected whatever their other scores.

Overall clip score (prior):

- Standalone clarity as a gate, plus
- 0.30 × hook + 0.20 × payoff + 0.20 × emotional pull + 0.25 × shareability + 0.05 × loopability bonus.

Hook gets the largest weight because most skips happen in the first seconds. Shareability is high because sends and DMs are the main growth lever, but its anger component is capped.

### Gaps
- None of the weights above have been validated on short-form talk clips. They are informed priors from text, ad and lab studies.
- The plan to compare Llama shortlists with Claude's picks after two weeks (CLAUDE.md) should be extended to compare these sub-scores against actual retention and send data per clip.
