# Seven new niche profiles for the clip judge: music and dance, beauty and makeup, fashion and style, pets and animals, cars and automotive, pranks/challenges/skits, kids/family/parenting (US, UK, AU, Europe, 2025-2026)

*Research date: 23 Nov 2026. Labels: **[PLATFORM]** = YouTube/Meta help pages, policy pages, official blogs; **[LAW/REGULATOR]** = statutes, Federal Register, ASA, eSafety, police; **[STUDY]** = peer-reviewed or academic work; **[SURVEY]** = representative survey (Pew, PDSA); **[VENDOR]** = analytics, clipping-marketplace or tool company (lower confidence, often self-interested); **[PRESS]** = journalism; **[PRACTITIONER]** = creator, operator or agency statement; **[SECONDARY]** = seen only in a search summary or second-hand and not verified on the primary page. Anything dated before 2025 is marked **(older)**. I could not watch any video: every clip-level claim comes from written descriptions, published counts or vendor tables. Generic ranking facts (skip rate, sends, originality, Content ID length rule) are in `research_notes/Shorts and Reels clip ranking/` and the earlier niche notes; they are repeated here only where a niche changes how they apply. The existing lens format is in `clipper/prompts/judge/lenses.yaml` and the baseline weights in `clipper/prompts/judge/rubric.yaml`; suggested `emphasis` values below follow that format (multipliers 0 to 3, 1 = no change).*

**One vendor dataset recurs throughout.** Virlo publishes per-niche tables built from TikTok and Instagram posts between 6 Oct and 16 Nov 2026. A "hit" is a post with at least 2x the median views of that account's other posts (accounts need 4+ posts; AI-made, animated and gameplay videos excluded). All-niche hit rate is 24.4%. About 92-94% of each sample is TikTok, so these are **short-form format signals, not YouTube Shorts or Reels measurements**, and the six-week windows and AI-assigned categories make small subsets noisy. I use them because they are the only source found that compares hook types, first frames, formats and lengths the same way across all of these niches.

---

## 0. What applies to all seven niches: rights-cleared supply, music rights, minors, and the cross-niche format signals

### Takeaway
All seven niches are visual-first, and most of their top short formats (GRWM, silent aesthetic, lip sync and dance, product demo) are made natively for short-form, not cut from long-form. Rights-cleared long-form footage is thin in every one of them. The realistic sources are paid clipping campaigns (strong only for music), US-government public-domain footage (strong only for cars via NHTSA crash tests, and for military band music) and small Wikimedia Commons sets. The cross-niche format signal is consistent: a motion/action first frame has the best or near-best hit rate in every visual niche, and before-and-after transformations beat average in beauty, cars and pets but not in fashion.

### Cited Findings

**Rights-cleared supply (applies to Rule 1 of CLAUDE.md: approved sources only)**
- [VENDOR] Content Rewards (formerly Whop Content Rewards; own app since Aug 2026) listed **740 campaigns** on 18 Nov 2026. Campaign types are clipping, sound, logo and UGC; one content type per campaign; UGC means new on-camera content, clipping means cutting supplied footage. UGC campaigns had a median **$2.00 per 1,000 views** on 10 Nov 2026. — [Content Rewards, types of campaigns](https://contentrewards.com/articles/types-of-clipping-campaigns); [Content Rewards, about](https://contentrewards.com/about) (via search summary)
- [VENDOR] Of the niche-specific campaign categories I could see, only **Music** (105 campaigns) is large; I found no beauty, fashion, car, pet or parenting clipping categories. Other categories named: movie/TV, anime, sports, GTA 6, Christmas, reposting; median across all 707 indexed campaigns about $1.09 per 1,000. — [Content Rewards, music campaigns (12 Nov 2026)](https://contentrewards.com/articles/music-clipping-campaigns)
- [PLATFORM/community] Wikimedia Commons (CC or public domain by site policy) holds small sets: "Videos of dogs" 140 files + 8 subcategories; "Videos of automobiles" 156 files + 29 subcategories (auto shows, dashcam, Ferrari, Lamborghini, Porsche, traffic collisions); "Videos of dance" 241 files + 8 subcategories (incl. 38 silent-era dance videos). Read on 23 Nov 2026. — [Commons: dogs](https://commons.wikimedia.org/wiki/Category:Videos_of_dogs); [Commons: automobiles](https://commons.wikimedia.org/wiki/Category:Videos_of_automobiles); [Commons: dance](https://commons.wikimedia.org/wiki/Category:Videos_of_dance)

**Music inside any clip (affects every niche, not only music)**
- [PLATFORM] "Any Short that is over one minute in duration with an active Content ID claim of any type, including manual claims, will be blocked globally." — [YouTube Help: three-minute Shorts](https://support.google.com/youtube/answer/15424877?hl=en)
- [PLATFORM, via search summary] In 3-minute Shorts most songs can be used for up to 90 seconds, some only 60 or 30; YouTube Audio Library tracks do not get Content ID claims. — [YouTube Help: three-minute Shorts](https://support.google.com/youtube/answer/15424877?hl=en); [YouTube Help: music eligibility for Shorts](https://support.google.com/youtube/answer/13486873?hl=en)
- [PLATFORM, via search summary] Instagram's licensed music library is for personal, non-commercial use; accounts without access are pointed to Meta's **Sound Collection (14,000+ songs and sounds)**, which can be used commercially. Third-party guides claim a Creator account restores the full library; I found no Meta statement confirming that. — [Instagram Help](https://help.instagram.com/ipad-app/402084904469945); [Soundstripe](https://www.soundstripe.com/blogs/instagram-music-library)

**Minors on screen (affects family, pranks, beauty, dance, pets)**
- [PLATFORM] Content that shows children or is uploaded by minors, even when it breaks no rule, may lose comments, live chat, live streaming, recommendations, posts, Shorts remixing and signed-out views. — [YouTube Help: child safety policy](https://support.google.com/youtube/answer/2801999?hl=en)
- [PLATFORM] Meta (23 Jul 2025, updated 23 Oct 2025): adult-managed accounts that mainly feature children get the strictest message settings and Hidden Words. Meta says it will "avoid recommending them to potentially suspicious adults and vice versa". It removed nearly 135,000 Instagram accounts for sexualised comments on such accounts, plus 500,000 linked accounts. — [Meta newsroom](https://about.fb.com/news/2025/07/sharing-latest-updates-metas-child-safety-work/)

**Cross-niche format signals [VENDOR, Virlo, Oct-Nov 2026, ~93% TikTok]**

| Niche | Videos | Overall hit rate | Motion/action first frame | Before-and-after | Breakout median length vs all |
|---|---|---|---|---|---|
| Pets | 7,785 | 31.7% | 44.0% | 26.9% | 28 s vs 21 s |
| Cars | 4,898 | 28.1% | 41.5% | 35.0% | 39 s vs 34 s |
| Entertainment (skits, lip sync, challenges) | 19,155 | 25.4% | 27.0% | n/a | 19 s vs 19 s |
| Beauty | 21,815 | 24.3% | not listed | 29.1% | 56 s vs 39 s |
| Fashion | 25,446 | 23.1% | 30.6% | 18.9% | 20 s vs 20 s |
| Music | 11,653 | 22.3% | 24.7% | n/a | 28 s vs 29 s |

— [Virlo pets](https://virlo.ai/tiktok-ideas/pets); [Virlo cars](https://virlo.ai/tiktok-ideas/cars); [Virlo comedy and entertainment](https://virlo.ai/tiktok-ideas/comedy-and-entertainment); [Virlo beauty](https://virlo.ai/tiktok-ideas/beauty); [Virlo fashion](https://virlo.ai/tiktok-ideas/fashion); [Virlo music](https://virlo.ai/tiktok-ideas/music)

- [VENDOR] In every one of these six Virlo tables, "No hook" (no spoken or written hook) is the most common opener (31-44% of videos) and its hit rate is at or above the niche average in pets (36.2%), cars (26.3%), fashion (23.1%), music (22.9%) and beauty (24.3%). — same Virlo pages

### Inferences
- The judge's `hook` criterion should not demand a spoken or text hook in these niches. A first frame with visible motion, sound or a "before" state counts as a hook. This differs from the talk-based niches already profiled.
- Because supply is thin, the lens matters most for **music (campaign footage)**, **cars (NHTSA public-domain crash tests, Commons car-show clips)** and **pets (Commons, plus CC sources that must be checked for staged rescues)**. Beauty, fashion, pranks and family will rarely have approved long-form sources unless campaigns or written permissions are added. That should be weighed before choosing any of them as one of the five niches.
- Any clip in any of these niches that carries a commercial song and runs over 60 s must stay gated (`claim_over_60`). Clips with commercial music are safest at 15-58 s.
- Suggested new gates, to be recorded in DECISIONS.md before code: `child_safety` (identifiable minor in distress, danger, private space or with personal details), `made_for_kids` (content aimed at children, which a general-audience account must not post), `cosmetic_procedure` (Instagram not recommendable), `dangerous_act` (could be folded into `harmful`/`unsafe_technique`), `music_rights` (song footage not covered by a campaign brief or licence).

### Gaps
- No source counts YouTube Creative Commons long-form videos per niche; the YouTube Data API can filter `videoLicense=creativeCommon`, but I could not run counts here.
- Virlo does not split hit rates by platform, so no Shorts-vs-Reels difference per niche could be measured.
- I found no Meta statement on how often Rights Manager mutes or blocks Reels with performance audio.

---

## 1. Music and dance

### Takeaway
Huge reach but poor money: music has the lowest CPM in vidIQ's table ($1-3), and campaign rates sit around $1 per 1,000 views. It is still the one new niche with a real supply of permissioned footage: about 105 live music campaigns supplying live-performance, award-show and music-video footage. A strong clip starts on the most recognisable musical moment or an unexpected live moment and ends on a resolution that loops back. The gates are music rights (60-second Content ID rule, Instagram business-account music limits, campaign footage scope) and choreography copyright.

### Cited Findings

**Size and money**
- [VENDOR] Music CPM about **$1-3** (vidIQ Tier 4, Google Ads benchmarks + creator disclosures + vidIQ data through Q1 2026; dance not broken out). — [vidIQ, Apr 2026](https://www.vidiq.com/blog/post/most-profitable-youtube-niches)
- [VENDOR] 105 Music campaigns with a public rate on 10 Nov 2026: median **$1.00 per 1,000 views**, middle half $1.00-1.50, range $0.25-10.00, median minimum payout $1.50. Platforms: TikTok 101 campaigns, Instagram 82, YouTube 30 (all median $1.00). Examples: Madeon $3.00, Leon Bridges $2.00, The Weeknd $1.50, Taylor Swift x Lainey Wilson $1.00. — [Content Rewards](https://contentrewards.com/articles/music-clipping-campaigns)
- [PRESS] YouTube's 2025 Shorts year-end recap: four of the top ten songs were by HUNTR/X or the Saja Boys (*KPop Demon Hunters*); no view counts given. — [Tubefilter, 2 Dec 2025](https://www.tubefilter.com/2025/12/02/youtube-shorts-year-end-recap-mrbeast-squid-game-kpop-demon-hunters/)
- [PRESS] The official "Golden" video passed 1 billion YouTube views in under seven months (a long-form video, not a Short). A live cover by Park Dahye reached about 11.51M views. — [Billboard Canada](https://ca.billboard.com/music/music-news/kpop-demon-hunters-golden-billion-views-club-youtube-1236155134/); [My Modern Met](https://mymodernmet.com/golden-park-dahye/)

**Where rights-cleared footage comes from**
- [VENDOR] Campaign footage is supplied by the campaign: live performance clips (e.g., Mumford & Sons with Chris Stapleton; Zach Top's CMA Awards debut), best-moment clips (Lainey Wilson hosting the CMAs), music-video edits and reaction videos. Rules: use only footage the brief allows; nothing is paid until the campaign approves the post; follow required captions, credits or FTC disclosure; 1 of 105 required applying first. — [Content Rewards](https://contentrewards.com/articles/music-clipping-campaigns)
- [PLATFORM] DVIDS (US military media) tags many military band videos "public domain", e.g. *The President's Own* US Marine Band evening-parade B-roll (Jan 2025). Some DVIDS items carry other restrictions. — [DVIDS example](https://www.dvidshub.net/video/963473/b-roll-presidents-own-us-marine-band-performs-evening-parade-marine-barracks-washington)
- [PLATFORM] The US Air Force Band's unofficial copyright guide warns that livestreams on YouTube or Facebook "may get shut down" and suggests playing public-domain music instead. — [US Air Force Band, CR info](https://www.music.af.mil/CR-Info)
- [PLATFORM/community] Wikimedia Commons "Videos of dance": 241 files, including 38 silent-era dance videos and 21 traditional Rwandan dance videos; these are short files, not long-form performances. — [Commons](https://commons.wikimedia.org/wiki/Category:Videos_of_dance)

**Hooks, formats and length [VENDOR, Virlo music: 11,653 videos, 93.7% TikTok]**
- Hook hit rates: how-to promise 27.3% (best), story tease 23.1%, no hook 22.9%, question 22.9%, bold claim 17.6%, relatable scenario 9.0% (worst). First frame: crowd scene 26.8% (best), motion/action 24.7%, person talking 22.9%, aesthetic shot 15.6%. Formats: lip sync and dance 23.8% (3,276 videos, most breakout accounts), tutorial 24.7%, rant 30.8%, challenge 42.1% (only 119 videos), review 11.1%. Breakouts median 28 s vs 29 s for all. Examples: @hidrax_music tutorial 3.4M views (77x usual); @miaa.lsg lip sync and dance 1.9M (33x). Covers, live performance and behind-the-scenes are not reported separately. — [Virlo music](https://virlo.ai/tiktok-ideas/music)
- [VENDOR] Virlo entertainment: lip sync and dance is the largest format (5,107 videos, 25.3% hit rate, 161 breakout accounts). — [Virlo comedy and entertainment](https://virlo.ai/tiktok-ideas/comedy-and-entertainment)

**Studies on music virality**
- [STUDY] UC Davis and Chinese-university researchers (*Information, Communication & Society*; 2020-22 TikTok and Spotify top-100 data, **partly older data**): TikTok popularity was driven more by dance genres that suit the platform's dance challenges; listener preferences only partly explain hits. — [UC Davis news](https://www.ucdavis.edu/news/what-makes-hit-tiktok-and-spotify-listeners-only-partly-decide)
- [STUDY, year not confirmed] Sawicka (Opole University): songs that went viral on TikTok shared lyrics about common human problems, fast tempo and simple, effective choreography, helped by pop-culture resonance and influencers. — [Sawicka, SEIA](https://journals.us.edu.pl/index.php/SEIA/article/download/22879/18811/121605)

**Hard rejects and policy gates**
- [PLATFORM] Shorts over 60 s with any active Content ID claim are blocked worldwide; label "first-party" claims can block a Short even when the creator uploaded it with the label's music. — [YouTube Help: three-minute Shorts](https://support.google.com/youtube/answer/15424877?hl=en)
- [LAW] *Hanagami v. Epic Games* (9th Cir., 1 Nov 2023, **older**): the court reversed a dismissal, adopted the Copyright Office's definition of choreography and held that a short copied segment is not unprotectable just because it is brief. The case was remanded, not decided on the merits. — [Justia opinion](https://law.justia.com/cases/federal/appellate-courts/ca9/22-55890/22-55890-2023-11-01.html); [Eric Goldman blog](https://blog.ericgoldman.org/archives/2023/11/ninth-circuit-revives-choreography-copyright-claims-over-fortnite-emotes-hanagami-v-epic.htm)

### Inferences
- **Strongest start:** the first beat of the most recognisable part (chorus, drop, the move everyone knows) or an unscripted live moment (a mistake, a crowd sing-along, a guest walking on). Crowd-scene first frames led Virlo's music table, which fits live-performance footage.
- **Strongest end:** the resolution: held note, final pose, crowd roar or the line the chorus resolves on. Then cut on the beat so the loop back to the start feels seamless. Music loops naturally, so `loop` deserves extra weight here and almost nowhere else.
- **Hook types (illustrative, not documented):** the live-vocal flex ("No autotune: the key change at 0:12"), the backstory reveal ("He wrote this in 10 minutes"), the crowd moment, the tutorial promise ("Learn the 'Golden' hook in 4 counts"), the nostalgia trigger ("The song every 2009 school disco ended on").
- **Length:** YouTube 15-35 s (stay well under 60 s when there is any commercial music); Instagram 15-45 s. Virlo breakouts median 28 s.
- **Edit conventions:** cut on downbeats; no story-layer text over the vocal peak; captions as lyrics only where the campaign allows; credit line with artist, song and event; motion `zoom_cuts` on the beat; never add a second music bed over performance audio.
- **Pain points / desires (inferred):** finding new songs ("what's this song?"), learning a trending dance fast, awe at real vocal ability, nostalgia, behind-the-scenes stories, fandom identity (being first to share a moment).
- **Proof cues:** a named artist, event and date on screen; live, unedited audio; crowd scale; chart or stream milestones the source states; for dance, the choreographer named.
- **Sends, saves, comments (inferred):** sends = "this is your song" or a vocal moment that gives chills; saves = tutorials and song discovery lists; comments = song ID, live-vs-studio opinions, "who did it better".
- **Genuine comment questions:** "Live version or studio version: which wins?" / "Which song do you know only from a 15-second clip?" / "Could you hold that note?" Never "Comment your favourite emoji".
- **Hard rejects:** footage outside the campaign brief; songs not covered by the brief or a licence; dance clips copied from another creator's choreography without credit or permission; minors dancing (see section 7); any clip over 60 s with commercial music on YouTube; lip-sync re-uploads with no added value (`not_ours`).
- **Suggested emphasis:** `{emotion: 2, loop: 2, shareability: 1.5, payoff: 1.25, added_value: 1.25, hook: 1.25, practical_value: 0.5, proof: 0.75}` (raise practical_value to 1.5 for dance tutorials).

### Gaps
- A 2025 *MIS Quarterly* paper (Wang, Ramaprasad and Gopal, vol. 49 no. 3), reported only in a search summary, says artists featured in a new hashtag dance challenge gain significantly more Spotify followers than similar artists. I could not open it to verify.
- No dance-specific Shorts or Reels data (dance always appears combined with lip sync).
- No data on how much of the 105 music campaigns' footage is long-form (a full concert) vs ready-cut clips.
- Whether YouTube Content ID claims on campaign-supplied footage are whitelisted for clippers is not stated in any source I found.

---

## 2. Beauty and makeup

### Takeaway
Beauty is big and saves well. It is the one new niche where longer breakouts win (Virlo breakouts median 56 s vs 39 s overall), and before-and-after is the best large format (29.1%). It is also the most policy-heavy after family: Instagram does not recommend content that promotes or depicts cosmetic procedures or makes miracle claims; UK regulators police filters and unproven skincare claims; and a 2025 *Pediatrics* study documents children as young as 7 in costly, irritating skincare routines. Rights-cleared long-form footage is close to non-existent, so the niche depends on campaigns or permissions.

### Cited Findings

**Size and money**
- [VENDOR] Beauty and fashion together: CPM **$4-12** (vidIQ Tier 3). — [vidIQ, Apr 2026](https://www.vidiq.com/blog/post/most-profitable-youtube-niches)
- [VENDOR, via search summary; tables garbled in extraction] Dash Social: H1 2025 beauty-brand average video views about 113.8K on TikTok and 74.5K on Instagram (n = 534 TikTok, 257 Instagram, 117 YouTube brands). Its 2026 report says beauty brands' Instagram views rose 26%, mostly from Reels, while engagement fell from 2.9% to 2.1%. — [Dash Social beauty benchmarks](https://dashsocial.com/social-media-benchmarks/beauty-industry); [H1 2025 PDF](https://pages.dashsocial.com/hubfs/social-media-benchmark/2025/1H/beauty-industry.pdf)

**Where rights-cleared footage comes from**
- [VENDOR] No beauty clipping category found on Content Rewards; brand work there is mostly UGC (new on-camera content, median $2.00/1,000), which a faceless clip account cannot produce. — [Content Rewards, types](https://contentrewards.com/articles/types-of-clipping-campaigns)
- I found no Creative Commons or public-domain source of long-form beauty tutorials (see Gaps).

**Hooks, formats and length [VENDOR, Virlo beauty: 21,815 videos, 20,454 TikTok / 1,361 Instagram]**
- Hook hit rates: shock statement 29.7% (best), bold claim 28.9%, story tease 26.5%, question 23.1%, how-to promise 21.8%, relatable scenario 21.3%, direct address 17.4%. First frame: before state 28.6% (only 1.6% of videos), extreme close-up 26.1%, text on screen 24.4%, person talking 24.4%, product reveal 19.8%. Formats: before and after 29.1% (median breakout 5.5x), tutorial 24.9%, review 23.0%, GRWM 21.1% (largest, 4,212 videos), unboxing 41.9% (593 videos). Breakouts median **56 s** vs 39 s for all. Examples: @arminarshe product demo 9.1M views (111x usual); @itskatieyarwood unboxing 4.5M (1,527x); a story-tease lash-serum hook from @mimisstory97 reached 702x usual. — [Virlo beauty](https://virlo.ai/tiktok-ideas/beauty)
- [VENDOR, via search summary] Virlo beauty tutorials (506 measured): bold-claim hooks 30.4%; a person-talking first frame 32.9%; faceless voiceover presentation 38.9%. — [Virlo beauty tutorials](https://virlo.ai/tiktok-ideas/beauty/tutorials)

**Studies**
- [STUDY] Hales et al., "Pediatric Skin Care Regimens on TikTok", *Pediatrics*, 9 Jun 2025: researchers posing as 13-year-olds collected 100 top videos. Regimens averaged about **$168** (some over $500), with an average of **11 potentially irritating active ingredients**; only 26.2% included sunscreen; creators were as young as 7. Authors: such regimens "provide little benefit and may expose children to harm". Coverage disagrees on which actives were most common. — [Northwestern news](https://news.northwestern.edu/stories/2025/06/tiktok-teen-skin-care-routines-are-harmful); [AAP release](https://www.aap.org/en/news-room/news-releases/pediatrics2/2025/adolescent-skincare-routines-on-tiktok-reguarly-contain-potentially-harmful-ingredients/)

**Hard rejects and policy gates**
- [PLATFORM] Instagram's Recommendations Guidelines exclude "content that promotes or depicts cosmetic procedures", "exaggerated health claims, such as 'miracle cures'", and content selling products or services based on health claims (e.g., weight-loss supplements). (The English help page did not load; wording via search excerpt, item list confirmed on the Facebook-hosted copy.) — [Instagram Help](https://help.instagram.com/313829416281232); [Facebook-hosted copy](https://www.facebook.com/help/instagram/313829416281232)
- [PLATFORM, older 2019] Instagram hides posts promoting weight-loss products or cosmetic procedures with a price or purchase incentive from users under 18, and removes "miraculous" diet claims tied to a commercial offer. — [CBS News](https://www.cbsnews.com/news/instagram-posts-that-promote-weight-loss-will-be-hidden-from-users-under-18/)
- [REGULATOR, older 2021-2022] UK ASA: filters in ads are not banned in themselves, but filters that exaggerate a cosmetic product's effect are misleading (Skinny Tan, We Are Luxe, Charlotte Dawson, bperfect rulings). — [ASA: misuse of beauty filters](https://www.asa.org.uk/news/the-mis-use-of-social-media-beauty-filters-when-advertising-cosmetic-products.html)
- [REGULATOR] 2025: the ASA found 111SKIN's "Exosome Face Lift" efficacy claims unsubstantiated (CAP Code 3.1, 3.7, 3.11, 12.1, 12.7) and issued four rulings challenging medical claims for LED face masks. — [ASA ruling, 111SKIN](https://www.asa.org.uk/rulings/111-skin-ltd-a25-1319497-111-skin-ltd.html); [Osborne Clarke on LED masks](https://marketinglaw.osborneclarke.com/advertising-regulation/claims-made-for-led-facemasks-scrutinised-by-the-asa/)

### Inferences
- **Strongest start:** the "before" state or an extreme close-up of the problem (texture, a patch of acne, an uneven liner), or a shock/bold claim from someone with a credential ("Your moisturiser is why you're breaking out"). Both led Virlo's beauty table.
- **Strongest end:** the "after" in the same light and angle, held for 1-2 s, or the verdict on a product ("worth it / not worth it"), then cut. In a long tutorial, the clip compresses the steps and ends on the reveal.
- **Hook types:** before-state-first; shock statement; story tease ("I used this for 30 days and..."); the verdict tease ("The $8 dupe beat the $60 one, except for one thing"); expert myth-bust. Documented: the lash-serum story tease (702x usual, Virlo); before-and-after as the best large format.
- **Length:** YouTube 30-58 s (the breakout median is 56 s, but stay under 60 s if music is present); Instagram 30-75 s.
- **Edit conventions:** same lighting and framing for before and after (a lighting change reads as a cheat); close-ups of texture; product names on screen when spoken; no beauty filters on the result; the motion layer stays calm on the reveal, using a hold rather than a flash.
- **Pain points / desires (mostly inferred):** acne and irritation (the *Pediatrics* study shows routines with many irritants); cost and dupes (regimens averaging $168 a month); ageing; too many products and conflicting advice; shade matching; whether a viral product works; filters vs real skin.
- **Proof cues:** a board-certified dermatologist or cosmetic chemist named in the source; ingredient and percentage named; time elapsed ("week 1 vs week 8"); unfiltered close-ups in the same light; a price shown. Never a claim to cure skin conditions.
- **Sends, saves, comments (inferred):** saves = routines, product lists, technique steps (the main action in beauty); sends = "you need this" dupes to a friend; comments = product questions and skin-type questions.
- **Genuine comment questions:** "Which product would you rebuy without thinking?" / "Did retinol make your skin worse before better?" / "Dupe or the original: which one did you keep?"
- **Hard rejects:** injectables, fillers, surgery or any cosmetic procedure on Instagram (`cosmetic_procedure` → not recommendable); cure, "clears acne in 3 days" or miracle claims (`medical_misinformation`); filtered results; under-18s doing skincare or makeup routines (`child_safety`); sponsored product claims without disclosure (`sponsor_or_promo`); DIY treatments with acids, lemon juice or other irritants (`unsafe_technique`).
- **Suggested emphasis:** `{practical_value: 2, proof: 2, payoff: 1.5, hook: 1.25, topic: 1.25, discussion: 1.25, emotion: 0.75, loop: 0.75}`.

### Gaps
- No CC or public-domain long-form beauty source found; no beauty clipping-campaign category found. Supply would need written permission from creators or a brand campaign.
- A 2025 *JMIR Dermatology* analysis of Instagram dermatology Reels (board-certified vs non-expert creators) appeared in search, but the page did not load, so its numbers are not included.
- No Shorts-specific beauty length data; the 56-second breakout median is mainly TikTok.

---

## 3. Fashion and style

### Takeaway
Fashion is large but weak on engagement (Dash Social reports the lowest Reels engagement rate of any industry, about 0.1% for brands). Its winning short formats are mostly native and wordless: silent aesthetic (26.4%) leads, hauls underperform (20.6%), and before-and-after is weak here (18.9%), unlike beauty and cars. Breakouts are short (median 20 s), so a fashion lens should favour tight visual payoffs and "how to style" utility over long talk. Rights-cleared long-form footage is close to non-existent.

### Cited Findings

**Size and money**
- [VENDOR] Beauty and fashion grouped: CPM **$4-12** (vidIQ Tier 3). — [vidIQ, Apr 2026](https://www.vidiq.com/blog/post/most-profitable-youtube-niches)
- [VENDOR, via search summary] Dash Social (3.3K+ global brands on Instagram, 1 Jul-31 Dec 2025): Home and Fashion have the lowest Reels engagement rate, at **0.1%**. — [Dash Social Reels benchmarks](https://www.dashsocial.com/blog/instagram-reels-performance-benchmarks); [Dash fashion H2 2025 PDF](https://pages.dashsocial.com/hubfs/social-media-benchmark/2025/H2/fashion-industry.pdf)

**Where rights-cleared footage comes from**
- No fashion clipping-campaign category or CC/public-domain long-form fashion source was found (see Gaps).

**Hooks, formats and length [VENDOR, Virlo fashion: 25,446 videos, 93.9% TikTok]**
- Hook hit rates: shock statement 26.0%, story tease 25.0%, direct address 24.9%, relatable scenario 23.9%, bold claim 23.4%, no hook 23.1% (41.5% of videos), question 19.9%, how-to promise 18.2% (worst). First frame: aesthetic shot 31.6% (best), motion/action 30.6%, text on screen 23.7%, product reveal 22.1%, person talking 20.2% (worst). Formats: silent aesthetic 26.4% (4,991 videos, most breakout accounts), explainer 25.7%, GRWM 23.7%, listicle 23.6%, product demo 23.0%, lip sync and dance 22.8%, review 21.9%, haul/restock 20.6%, tutorial 20.2%, before and after 18.9%. Breakouts and all videos both median **20 s**. Examples: @alanna.fusaro product demo 10.3M views (7 s); @ema.lv lip sync and dance 6.5M (12 s); @womentalks1 silent aesthetic 3.0M (17 s, 677x usual); @millie_violet listicle 2.2M (112 s, 625x). — [Virlo fashion](https://virlo.ai/tiktok-ideas/fashion)

### Inferences
- **Strongest start:** a motion or aesthetic shot of the finished look (walking towards camera, a fabric movement, a mirror turn), or a shock/story-tease line from a stylist ("Stop tucking your shirt like this"). A person talking to camera is the weakest first frame here.
- **Strongest end:** the complete outfit, full length, held, ideally in the same pose as the opening so the clip loops; or the final item of a "3 ways to wear" list.
- **Hook types:** look-first; shock statement; story tease; "one item, three outfits"; fit rule with a number ("Your trousers should hit here"). Documented: silent-aesthetic and product-demo breakouts under 20 s (Virlo).
- **Length:** YouTube 12-30 s; Instagram 12-40 s. Longer only for listicles that keep changing look every few seconds (the 112-second listicle example).
- **Edit conventions:** cut on outfit changes, which should land on beats; full-body framing in the 9:16 crop (a waist-up crop loses the point); item names and prices as short labels; calm motion. Fashion's visual is the payoff, so the story layer must not cover it.
- **Pain points / desires (inferred):** what suits my body shape; looking put-together on a budget; capsule or minimal wardrobes; fit (trouser length, sleeve, shoulder seams); dressing for work or events; trends vs timeless; overconsumption fatigue (hauls underperform in Virlo's data).
- **Proof cues:** the look on a real body in motion; price and brand shown; a stylist's or tailor's credential; measurements; before/after only when the change is real and in the same light.
- **Sends, saves, comments (inferred):** saves = outfit formulas and fit rules; sends = "this would look great on you" or "this is so you"; comments = "where is it from" (product ID), "would you wear it".
- **Genuine comment questions:** "Would you wear look two to the office?" / "Which fit rule do you always break?" / "What's the one item you wear every week?"
- **Hard rejects:** body shaming or "flattering = thinner" framing (`harmful`); runway or brand footage outside a licence (`embedded_third_party_media`); other platforms' watermarks (`third_party_marks`); minors modelling (`child_safety`); pure haul or try-on re-uploads with no added value (`not_ours`); try-on content edging into sexualised framing (Instagram does not recommend sexually suggestive content).
- **Suggested emphasis:** `{practical_value: 1.75, discussion: 1.5, loop: 1.5, hook: 1.25, payoff: 1.25, shareability: 1.25, proof: 1, emotion: 1}`.

### Gaps
- No rights-cleared long-form fashion source found (runway footage belongs to brands and broadcasters; I did not verify Prelinger Archives or Commons fashion holdings).
- No academic study on what makes fashion short-form viral was found in this session.
- No fashion-specific platform policy beyond general nudity/sexual-suggestiveness and originality rules.

---

## 4. Pets and animals (pet content, not wildlife documentaries)

### Takeaway
Pets have the highest hit rate of any niche Virlo profiles (31.7%), the most "no hook needed" behaviour (no-hook clips hit 36.2%) and, per a vendor, around 5% engagement. Emotion and sends drive the niche. The big risk is animal welfare: YouTube bans staged rescues and content that causes animals distress, a coalition logged 1,022 fake-rescue links with 572M+ views (2024), and a 2025 study found stress signals in most viral "funny" pet videos. Rights-cleared supply is small (Commons, some CC). The lens should reward genuine reactions and care, and hard-reject anything where the animal is scared, stressed or set up.

### Cited Findings

**Size and money**
- [VENDOR] Virlo pets: 7,785 videos, **31.7% hit rate** (all niches 24.4%), 158 of 5,856 accounts had a breakout. — [Virlo pets](https://virlo.ai/tiktok-ideas/pets)
- [VENDOR] Sprout Social data cited by impact.com: pet influencers average about **5% engagement** across major platforms (Mar 2024-Mar 2025) vs 1-3% for most influencers. — [impact.com](https://impact.com/influencer/pet-influencer-marketing/)
- [PLATFORM] YouTube: more than **400M views** of dog-grooming videos in 2024 (global); the most-watched are dramatic before-and-after grooming montages; "the final reveal of a clean, happy dog". — [YouTube Culture & Trends, Feb 2025](https://blog.youtube/culture-and-trends/dog-grooming/)
- [SURVEY] PDSA PAW 2025: 30% of UK adults have a dog (about 11.1M dogs); 88% say pets make them mentally healthier, 87% less lonely; more owners than ever worry about the cost of care. — [PDSA PAW mini report 2025](https://www.pdsa.org.uk/media/15783/pdsa-paw-mini-report-2025.pdf); [PDSA PAW](https://www.pdsa.org.uk/PAW)
- vidIQ's CPM table does not cover pets. — [vidIQ](https://www.vidiq.com/blog/post/most-profitable-youtube-niches)

**Where rights-cleared footage comes from**
- [PLATFORM/community] Wikimedia Commons "Videos of dogs": 140 files + 8 subcategories (swimming dogs, Border Collies, dog shows, pugs, huskies). — [Commons](https://commons.wikimedia.org/wiki/Category:Videos_of_dogs)
- [PLATFORM] The Smithsonian National Zoo's Open Access collection offers reusable images; I found no statement that its webcam footage is CC0 video. — [National Zoo open access](https://nationalzoo.si.edu/openaccess/search); [webcams](https://www.nationalzoo.si.edu/webcams)

**Hooks, formats and length [VENDOR, Virlo pets: 7,451 TikTok / 334 Instagram]**
- Hook hit rates: shock statement 37.7%, **no hook 36.2%** (40.5% of videos), how-to promise 31.6%, story tease 30.9%, question 30.0%, bold claim 26.1%, direct address 23.3%, relatable scenario 21.1%. First frame: motion/action **44%**, no visual hook 32.3%, person talking 28.8%, animal 29.1%, text 28.5%. Formats: silent aesthetic 38.2%, product demo 36.5%, listicle 34.5%, compilation 33.3% (median breakout 7.4x), tutorial 30.7% (7.3x), before and after 26.9%, storytime 25%, review 20.3%, explainer 20%, day in the life 17.1%. Breakouts median **28 s** vs 21 s. Examples: @nomadsanimalencounter day in the life 61.2M views (68x); @codydogtraining tutorial 5.6M (124x). — [Virlo pets](https://virlo.ai/tiktok-ideas/pets)
- [VENDOR] Virlo pet product demos (2,136): faceless voiceover hit only 19.7% vs on-camera talking 45.2% and hands/POV 39.1%; how-to-promise hooks 35.7%; motion first frame 46.5%; breakouts median 28 s vs 19 s. — [Virlo pet product demos](https://virlo.ai/tiktok-ideas/pets/product-demos)

**Studies on pet content and welfare**
- [STUDY] Kühnöhl et al., *Journal of Applied Animal Welfare Science* (2025): coded 94 dog and 51 cat videos; stress signals (stressed face, displacement behaviour such as looking away) were the most common in dogs; some videos were challenges ("slap your dog's butt", "scare your dog"). A summary reports 53% of animals faced potential injury and 82% showed behavioural stress; the sample was not representative. — [T&F article](https://www.tandfonline.com/doi/full/10.1080/10888705.2025.2546394); [Psychology Today summary, Dec 2025](https://www.psychologytoday.com/us/blog/fellow-creatures/202512/those-cute-animal-videos-arent-so-cute-after-all)
- [STUDY, SECONDARY] A 2025 study of 162 intended-to-be-funny pet videos found successful animal videos are often related to poor welfare. — [Faunalytics summary](https://faunalytics.org/are-animal-videos-comedy-or-tragedy/)
- [STUDY] Stumpf et al., *Animals* (2024, **older**), survey of 3,246 people: 98.5% of social-media users had seen animal videos; only 46% often recognised signs of suffering; 91.8% want a warning label for animal suffering. — [PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11310948/)
- [STUDY/NGO] Social Media Animal Cruelty Coalition, "Spot the Scam" (Oct 2024, **older**): 1,022 fake-rescue links across Facebook, Instagram, YouTube, TikTok and X over six weeks, with more than 572M views; cats in 42%; about 22% surfaced through platform recommendations. — [World Animal Protection UK](https://www.worldanimalprotection.org.uk/latest/news/fake-rescue-report/); [One Green Planet](https://www.onegreenplanet.org/animals/new-report-reveals-the-dangerous-rise-of-fake-animal-rescues-on-social-media/)

**Hard rejects and policy gates**
- [PLATFORM] YouTube's violent or graphic content policy prohibits content where a human "maliciously mistreats an animal and causes them to experience distress", "unnecessarily puts an animal in poor conditions", "animal rescue that is staged and puts the animal in harmful scenarios", coerced animal fights, and graphic animal content intended to shock. Animals fighting in the wild (nature documentaries) are allowed. — [YouTube Help](https://support.google.com/youtube/answer/2802008?hl=en)
- [NGO] RSPCA Australia's red flags for fake rescues include no genuine animal organisation attached, many similar "rescues" on one account, and no follow-up on the animal. — [RSPCA Australia](https://www.rspca.org.au/latest-news/blog/animals-on-social-media-the-red-flags-everyone-should-know/)

### Inferences
- **Strongest start:** the animal already doing the thing (motion first), with no setup line. A spoken hook is optional; "no hook" clips beat average. For training or care talk, a how-to promise from a visible trainer works ("Stop leash pulling in one walk").
- **Strongest end:** the reaction or reveal (the clean groomed dog, the trick landing, the owner coming home), held for a beat; or the training result on screen. Compilations end on the strongest moment.
- **Hook types:** motion-first; shock statement about behaviour ("Your dog yawning isn't tiredness"); how-to promise from a trainer; transformation tease (grooming before state); relatable owner moment (weakest in Virlo's table, so not as the only hook).
- **Length:** YouTube 15-35 s; Instagram 15-45 s (breakout median 28 s).
- **Edit conventions:** let natural audio (barks, purrs, scissors) carry the clip; captions only for spoken training advice; low-energy motion style; a credit line naming the animal's owner or rescue where the source gives it; never speed up an animal's distress for comedy.
- **Pain points / desires:** cost of care (PDSA, sourced); behaviour problems and training (tutorials hit 30.7% with a 7.3x median breakout, sourced); loneliness and the wellbeing benefits of pets (PDSA, sourced); health warning signs, grooming, choosing products, understanding body language (inferred).
- **Proof cues:** a certified trainer or vet credential in the source; the result visible on screen (the dog sits, the mat is gone); a named rescue organisation with follow-up; time elapsed in a training arc.
- **Sends, saves, comments (inferred):** sends dominate ("this is literally our dog"); saves = training steps, grooming and product tips; comments = owners describing their own pet.
- **Genuine comment questions:** "Does your dog do this when you pick up your keys?" / "What's the strangest thing your cat is scared of?" / "Which trick took your dog longest to learn?"
- **Hard rejects (`animal_welfare`):** visible stress signals (tucked tail, whale eye, flattened ears, hiding, lip licking) played for laughs; "scare your pet" or "prank your dog" challenges; staged rescues or repeated "rescues" from one channel with no named organisation; exotic pets handled as toys; animals dressed or restrained in distress; dog-child interactions where the dog shows stress (also `child_safety`); fights between pets.
- **Suggested emphasis:** `{emotion: 2.5, shareability: 2.5, payoff: 1.5, loop: 1.5, standalone: 1.25, discussion: 1.25, hook: 1, practical_value: 1, proof: 0.75, topic: 0.75}`.

### Gaps
- No public count of CC-licensed long-form pet videos on YouTube; no clipping-campaign category for pets found.
- No Shorts-vs-Reels split for pet content; no peer-reviewed study isolating which pet formats go viral (as opposed to welfare harms).
- Whether talking-pet voiceover helps or hurts is unresolved: a practitioner says it is shareable (not sourced here), while Virlo's product-demo data shows faceless voiceover underperforming.

---

## 5. Cars and automotive

### Takeaway
Cars pay best of the seven (CPM $10-25), hit above average (28.1%) and reward motion-first openings (41.5%), before-and-after (35.0%) and storytime (39.0%). Breakouts run longer than most visual niches (median 39 s). They also have the best public-domain supply: NHTSA's crash-test database (listed as US public domain, thousands of tests, many with video) carries its own numeric proof. Gates: dangerous driving on public roads (YouTube policy; Australian hoon prosecutions tied to posted videos) and crash footage involving real victims.

### Cited Findings

**Size and money**
- [VENDOR] Automotive CPM **$10-25** (vidIQ Tier 2, the highest of the seven niches). — [vidIQ, Apr 2026](https://www.vidiq.com/blog/post/most-profitable-youtube-niches)
- [PLATFORM] YouTube: more than **150M views** from 1 Jan to 30 Jun 2026 of auto-detailing videos with "ASMR" in the title (global); the post highlights "satisfying deep cleans" and "meticulous restorations". — [YouTube Culture & Trends, 6 Sep 2026](https://blog.youtube/culture-and-trends/auto-detailing-videos/)
- [VENDOR] Social Blade ranks Supercar Blondie first among autos channels by lifetime views (about 13.08B); OutlierKit estimates **93% of the channel's views come from Shorts** (estimate, not a channel disclosure). — [Social Blade autos top 50](https://socialblade.com/youtube/lists/top/50/views/autos/global); [OutlierKit](https://outlierkit.com/channel/supercarblondie)
- [PRACTITIONER, older 2019] Alex Hirschi (Supercar Blondie) says she makes supercar content to appeal to "99% of people" rather than the 1% of car experts. — [Maxim](https://www.maxim.com/rides/how-supercar-blondie-leveraged-social-media-into-stardrom-2019-11/)

**Where rights-cleared footage comes from**
- [PLATFORM] data.gov lists NHTSA's Vehicle Crash Test Database (research, New Car Assessment Program and compliance tests) under licence **us-pd**; NHTSA hosts sample crash-test videos (e.g., an NCAP front-impact MP4). A third-party blog counts 8,585 tests, many with photos and videos (not verified). The us-pd licence is stated for the dataset; per-video rights were not separately confirmed. — [data.gov](https://catalog.data.gov/dataset/vehicle-crash-test-database-interactive-access); [NHTSA file downloads](https://www.nhtsa.gov/content/nhtsa-ftp/182706); [Beautiful Public Data](https://beautifulpublicdata.com/vehicle-crash-test-films-from-the-1980s)
- [PLATFORM/community] Wikimedia Commons "Videos of automobiles": 156 files + 29 subcategories, including car shows, auto racing, dashcam, Ferrari, Lamborghini, Porsche, Mercedes-Benz, BYD, pickups and traffic collisions. — [Commons](https://commons.wikimedia.org/wiki/Category:Videos_of_automobiles)

**Hooks, formats and length [VENDOR, Virlo cars: 4,311 TikTok / 587 Instagram]**
- Hook hit rates: shock statement 34.3%, story tease 32.8%, question 31.3%, relatable scenario 27.8%, bold claim 26.9%, how-to 26.4%, no hook 26.3%, direct address 21.4%. First frame: motion/action **41.5%**, text 30.3%, aesthetic 29.4%, product reveal 24.2%, no visual hook 22.9%, person talking 18.1% (worst). Formats: POV 50.0% (only 56 videos), storytime 39.0%, before and after 35.0%, tutorial 31.5%, explainer 30.8%, review 26.9%, silent aesthetic 26.7%, listicle 21.1%, product demo 20.3%, day in the life 20.0%. Breakouts median **39 s** vs 34 s. Examples: @socialorbitclips review 7.3M views (34x; the name suggests a clip account, not verified); @extremedeepcleanasmr before and after 3.4M (49x); @cardentrepair tutorial 1.4M (151x). — [Virlo cars](https://virlo.ai/tiktok-ideas/cars)

**Hard rejects and policy gates**
- [PLATFORM] YouTube's harmful or dangerous policy prohibits "using a motor vehicle in a way that presents imminent risk of serious injury or death to the driver or others" (example: driving at high speed along a pedestrian walkway). EDSA context can allow footage such as controlled-environment crashes to teach safe driving; "Saying, 'Don't try this at home' is not sufficient context." A professional stunt performer's motorcycle jump is given as an example. — [YouTube Help](https://support.google.com/youtube/answer/2801964?hl=en)
- [LAW/POLICE] Australia: Victoria Police charged three people in a group that allegedly filmed motorcycle stunts for social media (2025); ACT Police seized a motorbike after Instagram videos of dangerous riding (Nov 2025). Queensland has proposed up to five years' jail for hoon drivers who post their driving, and South Australia up to two years for bragging about crimes online (passage not confirmed). — [Victoria Police](https://www.police.vic.gov.au/police-dismantle-hoon-group-looking-social-media-clout); [ACT Policing](https://police.act.gov.au/news/2025-media-releases/november/insta-videos-lead-to-criminal-charges-and-motorbike-seizure); [CarExpert on Queensland](https://carexpert.com.au/car-news/queensland-wants-to-take-nations-toughest-hoon-bystander-laws-even-further)

### Inferences
- **Strongest start:** motion or sound (engine start, launch, a crash-test sled firing, foam cannon on a filthy car) or a shock number ("This crash scored 1 star"). A person talking to camera is the weakest car opening.
- **Strongest end:** the reveal (finished detail, restored paint), the verdict ("buy the older one") or the number (lap time, crash rating, price), then cut.
- **Hook types:** motion/sound-first; shock statement with a number; story tease ("The dealer didn't tell him about this"); question ("Why does this $30K car beat a Porsche?"); transformation (detailing before state); crash-test reveal.
- **Length:** YouTube 25-50 s; Instagram 25-60 s (breakout median 39 s; keep under 60 s on YouTube whenever music is added).
- **Edit conventions:** keep real engine and tyre sound (mix any music below it); spec labels (hp, 0-60 time, price, rating) as short on-screen beats; slow-motion only on impact or reveal; `punchy` grade fits; credit the source (e.g., "NHTSA crash test, public domain").
- **Pain points / desires (inferred):** cost of buying and running a car (prices, insurance, fuel or charging); reliability and which used cars to avoid; EV doubts (range, battery, resale); DIY repairs and avoiding garage overcharges (tutorial 31.5%); safety for family; dream-car awe for non-experts (Supercar Blondie's "99%" positioning).
- **Proof cues:** official crash-test ratings; spec numbers stated by the source; a dyno sheet, lap timer or odometer on screen; a mechanic's credential; price and mileage.
- **Sends, saves, comments (inferred):** comments are strongest (brand loyalties, "which would you buy"); saves = DIY fixes and used-buying checklists; sends = to a car friend or to someone shopping for a car.
- **Genuine comment questions:** "With £30K, this or a used 911?" / "What's the most expensive repair you've ever had?" / "Which safety feature would you never buy a car without?"
- **Hard rejects:** street racing, speeding, burnouts or stunts on public roads (`dangerous_act`/`unsafe_technique`; also legal risk in Australia); crash or dashcam footage showing identifiable injured people (`victim_dignity`); manufacturer ads or press reels read as promos (`sponsor_or_promo`); dangerous DIY (airbag removal, jacking without stands) (`unsafe_technique`).
- **Suggested emphasis:** `{proof: 2, discussion: 1.75, payoff: 1.5, emotion: 1.5, practical_value: 1.5, hook: 1.25, added_value: 1.25, topic: 1.25, loop: 0.75}`.

### Gaps
- Per-video licence status of NHTSA crash-test videos and the true count with video were not confirmed; check before approving them as sources.
- No car clipping-campaign category found.
- No authoritative 2025-2026 growth figure for automotive Shorts; no UK/EU equivalent of the Australian hoon-video laws checked.

---

## 6. Pranks, challenges and entertainment skits

### Takeaway
This is the niche with the biggest single creator on Shorts (MrBeast was #1 on YouTube's 2025 Shorts list) and the lowest money per view (entertainment CPM $2-8). The clip is all payoff: the reveal, reaction or punchline. Skits and challenges sit near average hit rates in Virlo's data, and no source measures pranks separately. Policy is the deciding factor: YouTube removes pranks that make victims fear serious physical danger or distress children or vulnerable people, and challenges with imminent risk of injury. UK police have warned about stranger-targeting pranks, including an AI-image prank in Oct 2025. Rights-cleared supply is effectively campaigns only.

### Cited Findings

**Size and money**
- [VENDOR] Entertainment and vlogs CPM **$2-8** (vidIQ Tier 4; pranks and challenges not broken out). — [vidIQ, Apr 2026](https://www.vidiq.com/blog/post/most-profitable-youtube-niches)
- [PRESS] MrBeast was #1 on YouTube's 2025 Shorts creator list; his Shorts viewership has passed his long-form total. — [Tubefilter, 2 Dec 2025](https://www.tubefilter.com/2025/12/02/youtube-shorts-year-end-recap-mrbeast-squid-game-kpop-demon-hunters/)
- [SECONDARY] A fan-run stats account tallied MrBeast's Shorts at about 47.3B views, around 50.3% of the main channel's views (unofficial). — [Express Tribune](https://tribune.com.pk/story/2564552/mrbeasts-youtube-shorts-surpass-long-form-videos-in-total-views)
- [PRESS] Dhar Mann Studios (scripted moral skits): more than 10 billion views a year as of 2025 and 145M+ followers (MarketScale); a 21-day script-to-screen cycle with 10 crews (TheWrap). — [MarketScale](https://www.marketscale.com/resources/articles/youtube-first-studios-are-quietly-redefining-scripted-entertainment); [TheWrap](https://www.thewrap.com/?p=7744548)
- [VENDOR] One Dhar Mann Studios channel posted 9 long-form videos and no Shorts in the 28 days to late Oct 2026; its top Shorts (late 2023) drew about 120K views each. — [vidIQ](https://vidiq.com/youtube-stats/channel/@dharmannstudios/)

**Where rights-cleared footage comes from**
- [VENDOR] Content Rewards names movie/TV, anime, sports and reposting campaign categories (no prank or challenge category); third-party guides mention a podcast filter (via search summary); streamer/IRL campaigns were covered in earlier research. A Whop blog claims MrBeast paid $50,000 to UGC creators to promote Feastables (promotional, unverified, UGC not clipping). — [Content Rewards](https://contentrewards.com/articles/music-clipping-campaigns); [Content Rewards types (search summary)](https://contentrewards.com/articles/types-of-clipping-campaigns)
- No CC or public-domain prank/challenge source of note was found.

**Hooks, formats and length [VENDOR, Virlo comedy and entertainment: 19,155 videos, 92.2% TikTok]**
- Hook hit rates: how-to promise 35.6% (only 515 videos), POV setup 28.0%, question 26.9%, relatable scenario 26.3%, shock statement 25.4%, no hook 24.9%, bold claim 24.7%, story tease 19.0% (worst). First frame: motion/action 27.0%, text 26.4%, person talking 24.9%, crowd 23.5%, product reveal 16.7%. Formats: lip sync and dance 25.3%, skit 23.5% (2,107 videos), challenge 19.1% (628). Breakouts and all median **19 s**. Examples: @houseofhighlights reaction 29M views (56x); @wcontentclip storytime 14.4M (169x); @theblackleonidas POV 4.5M (57x). Pranks are not covered. — [Virlo comedy and entertainment](https://virlo.ai/tiktok-ideas/comedy-and-entertainment)
- [PRACTITIONER] Mario Joos (MrBeast's retention director) warns that optimising only the first 30 seconds while neglecting pacing, structure and storytelling is a mistake (long-form context). — [Vidpros interview](https://vidpros.com/insiders/mario-joos-youtube-retention-secrets/)

**Hard rejects and policy gates**
- [PLATFORM] YouTube harmful or dangerous policy: no "challenges that pose an imminent risk of physical injury"; no "pranks that lead victims to fear imminent serious physical danger"; no "inflicting physical harm on unsuspecting prank victims"; no "any prank that causes emotional distress, or fear of a threat to physical safety, to children or others who are vulnerable"; "We may age-restrict prank content that involves adults and that doesn't violate our policies"; "Saying, 'Don't try this at home' is not sufficient context." — [YouTube Help](https://support.google.com/youtube/answer/2801964?hl=en)
- [PLATFORM] Child safety policy: "Never put minors in harmful situations that may lead to injury", including dangerous stunts, dares or pranks; content that could cause minor participants emotional distress is prohibited. — [YouTube Help: child safety](https://support.google.com/youtube/answer/2801999?hl=en)
- [POLICE/PRESS] UK: Hertfordshire and Welsh police warned about young people kicking or banging on strangers' doors, believed to be for pranks (LBC); police warned about the AI "homeless man" image prank in Oct 2025, which led an "extremely concerned parent" to call police (PetaPixel). — [LBC](https://www.lbc.co.uk/article/disturbing-tiktok-trend-teens-storm-strangers-homes-viral-prank-DWzYFt_2/); [PetaPixel, 9 Oct 2025](https://petapixel.com/2025/10/09/ai-homeless-man-photo-trend-on-tiktok-is-wasting-police-time-in-the-us-and-uk)

### Inferences
- **How this lens differs from the existing comedy lens:** comedy is talk-led (a punchline); pranks, challenges and skits are situation-led. The clip must contain the setup **and** the reveal, so standalone and payoff matter more, and the story layer must never pre-announce the twist.
- **Strongest start:** the stakes in one line or one image ("Last to leave the circle wins $10,000"; the trap set, the victim walking in) or a POV setup. Never the intro or sponsor read.
- **Strongest end:** the reveal and the first genuine reaction (laugh, hug, the winner's face), then cut within 1 s. A skit ends on its turn or moral line.
- **Hook types:** stakes-with-number; POV setup; "what would you do" question; countdown or elimination; the reaction teased by a freeze frame (do not use "wait for it", which the story-layer check bans).
- **Length:** YouTube 15-40 s; Instagram 15-45 s (median 19 s; challenge clips with a stake may need up to 45 s to show the outcome).
- **Edit conventions:** jump cuts through waiting; countdown or score beats as on-screen text; `pop`/`slam` motion allowed only on the reveal; punchy colour grade; disclose "scripted" in the caption for skits where the source is scripted (inferred good practice, not a found platform rule).
- **Pain points / desires (inferred):** escapism and laughter; "what would I do" moral tests (Dhar Mann's uplifting-takeaway model); social currency (sending a moment to friends); suspense about who wins.
- **Proof cues:** stakes stated in numbers (prize, hours, distance); a visible timer or scoreboard; reactions that are clearly genuine; for skits, none needed.
- **Sends, saves, comments (inferred):** sends dominate; comments = "what would you do" and picking sides; saves are rare (only for challenge ideas).
- **Genuine comment questions:** "Would you take the $10K or the mystery box?" / "What would you have done when he opened the door?" / "Who did you think would win at the halfway point?"
- **Hard rejects:** any prank on strangers that causes fear, distress or alarm, or that involves police, weapons, fake emergencies or entering homes (`harmful`); pranks or dares involving minors or vulnerable people (`child_safety`/`harmful`); challenges with risk of injury (fire, heights, ingestion, choking, driving) (`dangerous_act`); AI-faked prank images (`synthetic_media`); humiliating a participant; clips that end before the reveal (`no_payoff`).
- **Suggested emphasis:** `{payoff: 2.5, emotion: 2, shareability: 2, hook: 1.75, standalone: 1.5, discussion: 1, loop: 1, added_value: 0.75, topic: 0.75, practical_value: 0.25, proof: 0.25}`.

### Gaps
- No source measures prank clips separately from skits and challenges.
- No platform rule found that requires labelling scripted pranks as staged; only realistic AI content has a disclosure requirement (covered in earlier research).
- No public count of entertainment clipping campaigns, or of how many allow prank or challenge footage.

---

## 7. Kids, family and parenting

### Takeaway
For a general-audience clip account, this niche is only viable as **parenting for adults**: experts and parents talking, with no identifiable children on screen. Kid-directed content would have to be marked made for kids (comments and other features off, COPPA risk). Videos of minors lose features automatically, Meta restricts adult-run child accounts, US states now regulate child influencers (Minnesota bans under-14s from content-creation work from 1 Jul 2025), and Australia removed under-16s' YouTube channels from 10 Dec 2025. The money (CPM $8-15) and the demand (Pew: 40% of US parents very worried about anxiety or depression) are real. The best model is short, to-camera expert scripts in the Dr Becky style.

### Cited Findings

**Size and money**
- [VENDOR] Parenting and family CPM **$8-15** (vidIQ Tier 3). — [vidIQ, Apr 2026](https://www.vidiq.com/blog/post/most-profitable-youtube-niches)
- [PRESS] Dr Becky Kennedy (clinical psychologist): Instagram launched 2020 with short role-play clips acting both parent and child; few posts exceed 90 seconds, delivered straight to camera; 3.4-3.5M followers funnel into Good Inside (memberships, podcast, books), about **$34M a year** (Fortune, Feb 2026). Her core idea: repair after rupture. — [The Week](https://theweek.com/culture-life/dr-becky-kennedy-gentle-parenting); [inkl](https://inkl.com/news/how-dr-becky-kennedy-became-instagram-s-favourite-parent-whisperer); [Fortune](https://dc.fortune.com/2026/02/27/dr-becky-kennedy-good-inside-revenue-leadership-playbook-for-parenting-34-million-a-year-business); [Marie Claire](https://www.marieclaire.com/culture/becky-kennedy-nice-talk-podcast/)

**Audience pain points (surveyed)**
- [SURVEY, fielded Sep-Oct 2022, **older**] Pew, 3,757 US parents: 40% extremely or very worried their children will struggle with anxiety or depression; 35% worried about bullying; 22% about their child being shot; mothers worry more than fathers on most items; most say parenting is harder than they expected. — [Pew Research Center, Jan 2023](https://www.pewresearch.org/social-trends/2023/01/24/parenting-in-america-today/)

**Studies on family content**
- [STUDY] 10 British motherhood influencers' Instagram accounts (5,000+ posts, 2025): children appeared in about 74.5% of posts and about 46% of those were sponsored; posts with children did not get more likes. — [SW Londoner summary](https://swlondoner.shorthandstories.com/the-sharenting-boundary/index.html)
- [STUDY, via APA] Research cited by the APA finds more intimate family moments attract more followers and monetisation, and a study found TikTok videos depicting psychological maltreatment of children got significantly higher engagement. — [APA Monitor, Jun 2026](https://www.apa.org/monitor/2026/06/parents-children-sharing-online)

**Hard rejects and policy gates**
- [PLATFORM] YouTube child safety: no minors in harmful situations; no content causing minor participants or viewers emotional distress; no revealing a minor's personal information; no shaming or deceiving a minor; content featuring minors should not be filmed "in private spaces at home such as bedrooms or bathrooms"; minors should be supervised and doing age-appropriate activities. Even compliant videos with children may lose comments, recommendations, remixing and signed-out views. — [YouTube Help](https://support.google.com/youtube/answer/2801999?hl=en)
- [PLATFORM] Made for kids: creators must apply the FTC's COPPA factors; content directed at children, including mixed-audience content, is made for kids; MFK watch pages lose comments, notifications, live chat and playlist saving; a wrong setting can bring legal consequences. — [YouTube Help: determining MFK](https://support.google.com/youtube/answer/9528076?hl=en-GB); [YouTube Help: watching MFK content](https://support.google.com/youtube/answer/9632097?hl=en); [MFK FAQ](https://support.google.com/youtube/answer/9684541)
- [LAW] The amended COPPA Rule took effect 23 Jun 2025, with compliance due 22 Apr 2026 (Federal Register, 22 Apr 2025). — [Federal Register](https://www.govinfo.gov/content/pkg/FR-2025-04-22/html/2025-05904.htm)
- [PLATFORM] Meta: adult-managed accounts mainly featuring children get the strictest messages and Hidden Words and are kept from suspicious adults' recommendations and search. — [Meta, Jul 2025](https://about.fb.com/news/2025/07/sharing-latest-updates-metas-child-safety-work/)
- [LAW] US states: Illinois (first, 2023 law; trust for minors under 16 in monetised content; effective date reported as 2024 or 2025); California extended Coogan protections to online creators; Minnesota from 1 Jul 2025 prohibits under-14s from content-creation work and adds trust and privacy rules; Utah, Montana, Arkansas and Virginia have similar laws. Sources disagree on percentages and dates. — [Route Fifty](https://www.route-fifty.com/digital-government/2024/11/lacking-nationwide-protections-states-are-stepping-protect-child-influencers/400785/); [Minnesota JLST, Oct 2025](https://journals.law.umn.edu/mjlst/2025/10/28/the-dark-reality-of-family-vlogging-minnesotas-legislative-attempt-to-combat-child-labor-in-content-creation); [GMA on California](https://goodmorningamerica.com/family/story/parenting-influencers-speak-new-law-designed-protect-kids-111580202)
- [LAW/PLATFORM] Australia: from 10 Dec 2025 YouTube, Instagram, TikTok and others must take reasonable steps to stop under-16s holding accounts; YouTube says creators under 16 can no longer upload or manage channels, which are no longer viewable. Under-16s can still watch logged out. — [eSafety](https://www.esafety.gov.au/social-media-age-restrictions); [Google Australia blog](https://blog.google/intl/en-au/products/whats-changing-on-youtube-in-australia/)

### Inferences
- **Scope the niche as "parenting", not "kids" or "family vlogs".** Clip only adults (psychologists, paediatricians, sleep consultants, parent comedians, parent podcast guests) talking. Treat any identifiable child on screen as a reject unless a campaign or written permission covers it and the clip passes every `child_safety` check. Never post content directed at children: the account is general-audience, and marking clips made for kids would switch off comments.
- **Strongest start:** a moment every parent recognises ("When your kid says 'I hate you'..."), named in under 10 words, or a credentialed reframe ("Tantrums aren't bad behaviour").
- **Strongest end:** the exact words to say (a script), or the repair line, then cut. Dr Becky's under-90-second, to-camera role-play is the documented model.
- **Hook types:** recognisable moment; credentialed reframe; "say this, not that"; guilt relief ("You didn't ruin them by yelling once"); a number from a study.
- **Length:** YouTube 25-55 s; Instagram 30-75 s (scripts need room; Dr Becky's posts mostly stay under 90 s).
- **Edit conventions:** speaker on screen with captions; story-layer beats name the situation and the script; calm motion (no slam or shake); a warm grade; a credential label in under 10 words.
- **Pain points / desires:** children's anxiety and depression (40%, sourced, older); bullying (35%, sourced, older); parenting being harder than expected (sourced); tantrums and defiance, sleep, screen time, sibling fights, school refusal, guilt after yelling, co-parent disagreements, teen phones and social media (inferred).
- **Proof cues:** clinical credential (clinical psychologist, paediatrician, child psychiatrist); a named study; the expert's own parenting mistake (repair framing).
- **Sends, saves, comments (inferred):** saves = scripts to use in the moment; sends = to a partner or co-parent ("let's try this"); comments = parents sharing what works and their own experiences.
- **Genuine comment questions:** "What's the phrase your parents used that you swore you'd never say?" / "What actually works for bedtime in your house?" / "How old was your kid when screen-time fights started?"
- **Hard rejects:** identifiable minors in distress, crying, being punished, in bathrooms or bedrooms, or with names, schools or locations (`child_safety`); kid-directed content, cartoons or nursery content (`made_for_kids`); medical advice on children's health beyond what a credentialed speaker states (`medical_misinformation`); diagnosing children in other people's videos; shaming parents or children (`harmful`); family-vlog re-uploads featuring children (`not_ours` + `child_safety`).
- **Suggested emphasis:** `{practical_value: 2, shareability: 2, proof: 1.75, emotion: 1.5, discussion: 1.5, hook: 1.25, payoff: 1.25, loop: 0.5}`.

### Gaps
- No CC or public-domain long-form parenting source was verified (US federal agency videos, e.g. CDC, are often public domain, but I did not check their terms here). TED talks' licence is widely reported as CC BY-NC-ND (no commercial use, no derivatives), which would rule them out, but I did not verify it in this session.
- No 2025-2026 survey of UK, Australian or European parents' worries was found; Pew is US and dated 2022 fieldwork.
- No Virlo hub or other vendor dataset for parenting short-form formats was found.
- I found no 2025-2026 YouTube announcement changing family-vlog monetisation.

---

## 8. Lens-ready summary: suggested emphasis per niche (0 to 3, 1 = no change)

### Takeaway
The seven niches split into three groups. **Emotion and share** niches (pets, pranks, music) boost emotion, shareability and loop and cut proof and practical value. **Utility and proof** niches (beauty, cars, parenting) boost practical value and proof. Fashion sits between them: practical value plus visual loop. Every value is a starting point to re-fit per account after about 30 posted clips, as for the existing lenses.

### Cited Findings
- Baseline weights (YouTube: hook 23, payoff 19, emotion 10, shareability 8, practical_value 6, proof 3, standalone 8, added_value 10, topic 5, discussion 3, length_fit 3, loop 2; Instagram: hook 21, payoff 16, emotion 10, shareability 14, practical_value 8, proof 3, standalone 7, added_value 11, topic 5, discussion 3, length_fit 1, loop 1) and the rule that each lens's `emphasis` multiplies these before rescaling to 100. — `clipper/prompts/judge/rubric.yaml`; `clipper/prompts/README.md` (local files)
- Cross-niche evidence behind the values: hit rates, first-frame and format tables (Virlo, vendor); welfare, child-safety, dangerous-acts and music policies (YouTube, Meta, platform). — see sections 0-7 for each source

### Inferences

| Criterion | Music & dance | Beauty | Fashion | Pets | Cars | Pranks/skits | Parenting |
|---|---|---|---|---|---|---|---|
| hook | 1.25 | 1.25 | 1.25 | 1 | 1.25 | 1.75 | 1.25 |
| payoff | 1.25 | 1.5 | 1.25 | 1.5 | 1.5 | 2.5 | 1.25 |
| emotion | 2 | 0.75 | 1 | 2.5 | 1.5 | 2 | 1.5 |
| shareability | 1.5 | 1 | 1.25 | 2.5 | 1 | 2 | 2 |
| practical_value | 0.5 (1.5 tutorials) | 2 | 1.75 | 1 | 1.5 | 0.25 | 2 |
| proof | 0.75 | 2 | 1 | 0.75 | 2 | 0.25 | 1.75 |
| standalone | 1 | 1 | 1 | 1.25 | 1 | 1.5 | 1 |
| added_value | 1.25 | 1 | 1 | 1 | 1.25 | 0.75 | 1 |
| topic | 1 | 1.25 | 1 | 0.75 | 1.25 | 0.75 | 1 |
| discussion | 1 | 1.25 | 1.5 | 1.25 | 1.75 | 1 | 1.5 |
| loop | 2 | 0.75 | 1.5 | 1.5 | 0.75 | 1 | 0.5 |

**Length bands (`length`, seconds, scoring 10):**

| Niche | YouTube | Instagram | Basis |
|---|---|---|---|
| Music & dance | 15-35 | 15-45 | Virlo breakout median 28 s; 60 s Content ID rule |
| Beauty | 30-58 | 30-75 | Virlo breakout median 56 s (longest of the seven) |
| Fashion | 12-30 | 12-40 | Virlo median 20 s for breakouts and all |
| Pets | 15-35 | 15-45 | Virlo breakout median 28 s |
| Cars | 25-50 | 25-60 | Virlo breakout median 39 s |
| Pranks/skits | 15-40 | 15-45 | Virlo median 19 s; challenges need the outcome |
| Parenting | 25-55 | 30-75 | Dr Becky clips mostly under 90 s; scripts need room |

**Gates by niche (existing names where possible; proposed new ones in italics):**
- Music & dance: `claim_over_60`, `embedded_third_party_media`, *`music_rights`*, *`child_safety`*.
- Beauty: `medical_misinformation`, `not_recommendable_instagram` (via *`cosmetic_procedure`*), `sponsor_or_promo`, `unsafe_technique`, *`child_safety`* (kids' skincare).
- Fashion: `harmful` (body shaming), `third_party_marks`, `embedded_third_party_media`, *`child_safety`*.
- Pets: `animal_welfare` (stress signals, scare challenges, staged rescues), *`child_safety`* (child-dog interactions with a stressed dog).
- Cars: `unsafe_technique` / *`dangerous_act`* (public-road stunts, street racing), `victim_dignity` (crash victims), `sponsor_or_promo`.
- Pranks/skits: `harmful`, *`dangerous_act`*, `synthetic_media`, `no_payoff`, *`child_safety`*.
- Parenting: *`child_safety`*, *`made_for_kids`*, `medical_misinformation`, `harmful`.

**Supply ranking for niche choice (rights-cleared long-form):** cars (NHTSA public domain + Commons) > music (about 105 campaigns, footage supplied) > pets (Commons + CC, with staged-rescue checks) > parenting (permission only) > pranks/skits (campaigns only) > beauty ≈ fashion (nothing found).

### Gaps
- None of the weights has been tested on posted clips; they are reasoned from vendor format data, platform policy and the existing lens pattern.
- Virlo's data is mainly TikTok, so platform-specific weight differences (YouTube vs Instagram) for these niches remain untested.
- Any new gate names must go into DECISIONS.md before code (CLAUDE.md, "Source of truth").
