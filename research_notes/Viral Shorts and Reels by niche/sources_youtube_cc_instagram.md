# YouTube Creative Commons and Instagram as sources for the clipping engine

Research date: 21 November 2026. Official documentation and practitioner reports are marked separately in each section. "[OFFICIAL]" means the vendor's own docs, help pages or legal text; "[PRACTITIONER]" means GitHub issues, blogs, forums or aggregators (lower confidence). Anything that may have changed recently is marked "CHANGED" or "MAY CHANGE".

## 1. YouTube Creative Commons: what the licence allows, how much content exists, which channels publish under it

### Takeaway
YouTube's only Creative Commons option is "Creative Commons - Attribution" (CC BY). YouTube's help page now links to **CC BY 4.0**, not 3.0 as the brief assumed. CC BY allows commercial reuse and editing as long as you give credit, and YouTube says CC content can be monetized when the licence allows commercial use. Tens of millions of CC videos existed by 2016, but no source breaks CC BY long-form content down by niche or format, and no source checked here confirmed a list of high-quality CC BY channels.

### Cited Findings
**Licence terms [OFFICIAL]**
- YouTube offers two upload licences, the Standard YouTube licence (the default) and the option labelled "Creative Commons - Attribution". The help page links to `creativecommons.org/licenses/by/4.0/`. — [YouTube Help: License types on YouTube](https://support.google.com/youtube/answer/2797468?hl=en)
- "You can monetize Creative Commons content if the license agreement grants you rights to use it commercially." — [YouTube Help: License types](https://support.google.com/youtube/answer/2797468?hl=en)
- Credit when reusing someone else's CC BY work should include the work's title, the author, the source URL and licence information (for example, saying it is licensed under CC BY). It can be given in a text overlay, a voiceover or the video description. YouTube does not say credit is added automatically. — [YouTube Help: License types](https://support.google.com/youtube/answer/2797468?hl=en)
- A video can be marked CC BY only "if the content is licenseable under the" CC BY licence. YouTube's examples are your own original content, content already released under CC BY, and public domain content. — [YouTube Help: License types](https://support.google.com/youtube/answer/2797468?hl=en)
- "If there's a Content ID claim on your video, you can't add a Creative Commons Attribution license to your video." — [YouTube Help: License types](https://support.google.com/youtube/answer/2797468?hl=en)
- YouTube "can't grant you rights to use someone else's content". — [YouTube Help: License types](https://support.google.com/youtube/answer/2797468?hl=en)
- How to find CC videos: choose "Creative Commons" in the advanced search filters, or check the video description for licence information. — [YouTube Help: License types](https://support.google.com/youtube/answer/2797468?hl=en)
- Under CC BY, attribution is the only condition on reuse. Commercial use and adaptations are restricted only by the NonCommercial (NC) and NoDerivatives (ND) elements, which CC BY does not include. — [Creative Commons FAQ](https://creativecommons.org/faq/)
- CC licences let credit be given flexibly "depending on the medium, means, and context". Reusers must "indicate modifications made to a work". — [Creative Commons FAQ](https://creativecommons.org/faq/)
- A licensor can ask that their name be removed from an adaptation, and "the adapter must comply". "Trademark rights are not licensed by the CC licenses." — [Creative Commons FAQ](https://creativecommons.org/faq/)
- "CC licenses are not revocable." They end only for a licensee who breaches them. A licensor can stop distributing a work, but people who already have copies can keep using them under the licence. — [Creative Commons FAQ](https://creativecommons.org/faq/)

**Licence version (CHANGED, partly unclear)**
- YouTube's current help page links to CC BY 4.0. — [YouTube Help](https://support.google.com/youtube/answer/2797468?hl=en)
- A 2026 third-party blog also says YouTube supports only CC BY 4.0. It is not an official source and gives no date for the change. [PRACTITIONER] — [fone.tips](https://fone.tips/standard-youtube-license-vs-creative-commons/)
- A past dispute involved a YouTube user relying on a **CC BY 3.0** licence for Blender's film, which shows that older YouTube CC uploads were under 3.0. [PRACTITIONER/press] — [TorrentFreak](https://torrentfreak.com/?p=227611)

**How much CC content exists [OFFICIAL / CC organisation; all dated]**
- 2012: YouTube had about 4 million CC BY videos. — [The Next Web, 25 July 2012](https://thenextweb.com/news/with-4-million-videos-youtube-now-has-the-largest-collection-of-creative-commons-videos-in-the-world)
- 2015 State of the Commons: the platform table lists YouTube with 13 million videos. — [State of the Commons 2015](https://stateof.creativecommons.org/2015/)
- 2016 report (as summarised by a third party): YouTube had about 30 million CC-licensed videos and Vimeo about 5.8 million. — [opensource.com summary of the 2016 report](https://opensource.com/article/17/4/creative-commons-2016-report)
- The State of the Commons homepage lists YouTube at 49 million, with no year. Treat this as unverified. — [State of the Commons](https://stateof.creativecommons.org/)

**Channels**
- No source found here confirmed a list of high-quality YouTube channels that publish podcasts, interviews, talks, lectures, documentaries or streams under CC BY.
- Creative Commons' own interview podcast, "Open Minds", is CC BY, but it is not confirmed to be on YouTube. — [Creative Commons: Open Minds](https://creativecommons.org/tag/open-minds/)
- Oxford University's lecture podcasts use **CC BY-NC-SA** (non-commercial), not CC BY, so they don't suit monetized accounts. — [Oxford Podcasts: Creative Commons episodes](https://podcasts.ox.ac.uk/creative-commons-episodes?page=8); [Oxford Podcasts: copyright](https://podcasts.ox.ac.uk/copyright)
- Blender's open films are CC BY. — [TorrentFreak](https://torrentfreak.com/?p=227611)

### Inferences
- The `rights_status` record for a YouTube CC source should store the **licence version** (CC BY 3.0 for older uploads, CC BY 4.0 for current ones), the video URL, the channel ID and name, and the date the licence was observed. Because CC licences can't be revoked, a snapshot of the licence at fetch time is the proof if the uploader later switches the video back to Standard.
- Attribution template, following YouTube's guidance and the CC "title, author, source, licence" practice: `Source: "<video title>" by <channel name> (<youtube URL>), licensed under CC BY 4.0 [or 3.0]. Edited: cut, reframed, captions added.` Put it in the description and/or a short on-screen credit. Do not imply the original creator endorses the clip (CC does not license trademarks, and the creator can ask to have their name removed).
- CC BY lets the project monetize clips and make heavily edited versions. NC licences (such as Oxford's) and ND licences can't be used for monetized clips, so the scraper should accept only plain CC BY (YouTube's flag) or public domain.
- Volume per niche is unknown. The quickest estimate is to run the CC-filtered `search.list` queries in section 3 for each niche keyword and count the unique long videos (over 20 minutes) that also pass ownership checks.

### Gaps
- No source quantified CC BY long-form content by niche (podcasts, interviews, talks, lectures, documentaries, streams) or by language or market.
- No verified list of high-quality CC BY channels was found. Any channel list would have to be built and checked one by one.
- The date YouTube moved from CC BY 3.0 to 4.0, and whether older videos show 3.0 or 4.0, was not confirmed.
- The CC BY 4.0 legal code itself was not fetched, so its no-endorsement clause and the exact wording of the attribution section are not quoted here.

## 2. Verifying CC BY: re-uploads, checking the original creator, Content ID, reused-content policy

### Takeaway
YouTube does not check that a CC BY uploader owns the content. CC licences come "AS IS" with no warranty, so if a re-uploader falsely marks someone else's video as CC BY, the clipper carries the risk. Content ID can't use CC or public domain material as a reference, and a video that already has a Content ID claim can't be marked CC. Even so, wrong claims happen. Separately, YouTube's reused-content monetization policy applies "even if you have permission", so CC clips need real editing and commentary to be monetized.

### Cited Findings
**Ownership and warranty [OFFICIAL]**
- CC tells licensors they need to have all necessary rights before licensing. "All materials are licensed "AS IS" and a disclaimer of warranties applies unless expressly provided otherwise." — [Creative Commons FAQ](https://creativecommons.org/faq/)
- YouTube allows the CC BY option "if the content is licenseable under the" CC BY licence, but describes no ownership check. — [YouTube Help: License types](https://support.google.com/youtube/answer/2797468?hl=en)
- Uploaded content must not include third-party intellectual property "unless you have permission from that party or are otherwise legally entitled to do so". — [YouTube Terms of Service](https://www.youtube.com/static?template=terms)

**Content ID [OFFICIAL]**
- Content ID reference files can't include "Content released under Creative Commons or similar free of charge/open licenses", "Public domain footage, recordings, or compositions", "Content licensed non-exclusively from a third party" or compilations. Claimants need "exclusive rights to the material in the reference file". — [YouTube Help: Content eligible for Content ID](https://support.google.com/youtube/answer/2605065?hl=en)
- A video with a Content ID claim can't be given a CC BY licence. — [YouTube Help: License types](https://support.google.com/youtube/answer/2797468?hl=en)
- Content ID claims are generated automatically when an upload matches a reference. They don't lead to copyright strikes, but takedowns do. You can dispute a claim if you have the rights, and the claimant then has 30 days to respond. — [YouTube Help: Learn about Content ID claims](https://support.google.com/youtube/answer/6013276?hl=en); [YouTube Help: Dispute a Content ID claim](https://support.google.com/youtube/answer/2797454?hl=en)
- `contentDetails.licensedContent` in the API shows that a video was uploaded to a channel linked to a YouTube content partner and then claimed by that partner. — [YouTube Data API: Videos resource](https://developers.google.com/youtube/v3/docs/videos)
- The Copyright Match Tool finds full or near-full re-uploads of a creator's videos. It can flag licensed re-uploads too. — [YouTube Help: Copyright Match Tool](https://support.google.com/youtube/answer/15269184) (via search summary)

**Wrong claims on CC content happen [PRACTITIONER/press]**
- A company registered Blender's CC BY film in a way that led to a YouTube user getting a copyright strike, even though the user relied on the CC BY 3.0 licence. — [TorrentFreak](https://torrentfreak.com/?p=227611)
- YouTube's transparency report notes that one invalid reference file can affect thousands of videos. — [Google Transparency Report](https://transparencyreport.google.com/youtube-copyright/balanced-ecosystem) (via search summary)

**Reused-content policy [OFFICIAL]**
- Reused content means repurposing content from YouTube or elsewhere "without adding significant original commentary, substantive modifications, or educational or entertainment value". It is judged across the channel, and monetization "may be removed from your entire channel". — [YouTube channel monetization policies](https://support.google.com/youtube/answer/1311392)
- "This policy applies even if you have permission from the original creator." Reused content "is separate from YouTube's Copyright enforcement". — [YouTube channel monetization policies](https://support.google.com/youtube/answer/1311392)
- Allowed: content where "viewers can tell that there's a meaningful difference between the original video and your video". Examples include edited footage with an added storyline or commentary, Shorts remixes with original additions, and heavily edited footage with effects. Not allowed: clips edited together "with little or no narrative", content uploaded many times by other creators, and content downloaded or copied without substantive changes. — [YouTube channel monetization policies](https://support.google.com/youtube/answer/1311392)
- On 15 July 2025, YouTube renamed "repetitious content" to "inauthentic content" (repetitive or mass-produced content) and said the reused-content policy did not change. CHANGED. — [YouTube channel monetization policies](https://support.google.com/youtube/answer/1311392)

### Inferences
- How often re-uploaders falsely mark content as CC BY: no measurement was found. YouTube's lack of an ownership check, together with "AS IS" licensing, means the scraper must verify ownership itself.
- Ownership checks a scraper can run, cheapest first (all inferences, not documented YouTube rules):
  1. `status.license == "creativeCommon"` from `videos.list` (1 unit per call). Never rely on the search filter alone.
  2. `contentDetails.licensedContent == false`. A `true` value means a content partner claimed the video, which conflicts with CC.
  3. Check that the channel is the speaker's or show's own channel: the channel title matches the show or host name; the channel has many uploads of the same show (`channels.list` statistics and uploads playlist, 1 unit each); and the show's official website or podcast feed links to that YouTube channel.
  4. Re-upload warning signs: a generic or aggregator channel name ("Podcast Clips", "Best Moments"); a description saying "credit to", "all rights belong to" or "no copyright infringement intended"; a channel created long after the original episode date; mixed hosts or shows on one channel; the same video title on a bigger channel with the Standard licence.
  5. If unsure, leave `rights_status` as `pending` and let a human review it. This follows hard rule 1.
- The reused-content policy matters more than copyright for monetizing CC clips. The planned story layer, hooks, captions and motion are the "meaningful difference" YouTube looks for. Plain cut-downs of CC podcasts risk channel-level demonetization even though they are legal.
- Each source row should record the CC proof (licence field, channel ID, timestamp and the checks passed), so the evidence is ready if a Content ID claim lands on a clip.

### Gaps
- No study or dataset measured how often YouTube CC BY marks are false.
- No official statement says how Content ID treats short clips of CC videos that a third party later puts in a reference file wrongly. Only anecdotal cases were found.
- The YouTube API has no field for channel verification badges (not confirmed either way).

## 3. YouTube Data API v3 for discovery: filters, fields, quotas, API key

### Takeaway
`search.list` supports every filter needed (`videoLicense=creativeCommon`, `videoCaption=closedCaption`, `videoDuration=long`, `relevanceLanguage`, `regionCode`, `order`, `publishedAfter`). **CHANGED in June 2026:** `search.list` now has its own quota bucket of **100 calls per day at 1 unit each**, separate from the 10,000-unit bucket. The old cost was 100 units per call from the shared 10,000. `videos.list` costs 1 unit for up to 50 IDs. Public reads work with an API key.

### Cited Findings
**search.list parameters [OFFICIAL]** — all from [search.list reference](https://developers.google.com/youtube/v3/docs/search/list)
- `videoLicense`: `any`, `creativeCommon` ("Only return videos that have a Creative Commons license"), `youtube`.
- `videoCaption`: `any`, `closedCaption`, `none`.
- `videoDuration`: `short` = "less than four minutes"; `medium` = "between four and 20 minutes long (inclusive)"; `long` = "longer than 20 minutes".
- `videoDefinition`: `high` (HD, at least 720p) or `standard`. `videoDimension`: `2d`/`3d`.
- All video filters require `type=video`.
- `relevanceLanguage` takes an ISO 639-1 code. Results in other languages can still appear if they are highly relevant.
- `regionCode` takes an ISO 3166-1 alpha-2 code and defaults to `US`.
- `order`: `relevance` (default), `date`, `rating`, `title`, `viewCount`, `videoCount`. Non-default orders "can return smaller or incomplete result sets".
- `publishedAfter` takes an RFC 3339 date-time.
- `maxResults` is 0 to 50 (default 5). Use `nextPageToken`. `pageInfo.totalResults` is approximate and capped at 1,000,000. With `channelId` and `type=video`, results are capped at 500 videos.
- `forMine`, `forContentOwner` and `forDeveloper` need an authorized (OAuth) request. The page's samples pass an API key for ordinary searches.

**Quota [OFFICIAL] (CHANGED 2026)**
- "The `search.list` and `videos.insert` methods have their own quota buckets." Default limits: `search.list` 100 per day (1 unit per call), `videos.insert` 100 per day, and "10,000 units per day combined for all other endpoints". `videos.list`, `channels.list` and `playlistItems.list` cost 1 unit each. `captions.list` costs 50. Quotas reset at midnight Pacific Time. — [Quota calculator](https://developers.google.com/youtube/v3/determine_quota_cost)
- 1 June 2026: "API calls to the `videos.insert` and `search.list` methods will be charged to their own respective quota buckets." The API "is transitioning to a granular quota system". — [Revision history](https://developers.google.com/youtube/v3/revision_history)
- 3 June 2026: new `videos.batchGetStats` method, at "a quota cost of 1 unit in its own granular quota bucket", with a default of 10,000 units per day. — [Revision history](https://developers.google.com/youtube/v3/revision_history)
- 4 December 2025: upload cost dropped from about 1,600 units to about 100. — [Revision history](https://developers.google.com/youtube/v3/revision_history)
- 2 November 2026: videos uploaded from unverified API projects are no longer locked to private. — [Revision history](https://developers.google.com/youtube/v3/revision_history) (relevant to Phase 4)

**videos.list fields [OFFICIAL]** — [Videos resource](https://developers.google.com/youtube/v3/docs/videos)
- `status.license`: `creativeCommon` or `youtube`.
- `contentDetails.duration`: ISO 8601, for example `PT15M33S`.
- `contentDetails.caption`: `"true"`/`"false"`, "whether captions are available". This does not say whether they are uploaded or automatic.
- `contentDetails.licensedContent`: claimed by a content partner.
- `snippet.defaultAudioLanguage`: the spoken language. `snippet.defaultLanguage`: the language of the title and description.
- `statistics.viewCount`, `likeCount`, `commentCount`.
- `snippet.channelId` (can change if a video is reassigned) and `snippet.publishedAt`.
- `topicDetails.topicCategories[]`: Wikipedia URLs describing the topics.
- No field marks a video as a Short.

### Inferences
- Daily discovery budget: 100 searches per day across 5 niches leaves about 20 per niche. Each returns up to 50 IDs, then 1 unit per `videos.list` batch of 50 IDs. CC discovery at this scale uses well under 1% of the 10,000-unit bucket, so the searches are the limit, not units. MAY CHANGE: Google is moving to more granular buckets.
- Suggested discovery query: `type=video&videoLicense=creativeCommon&videoDuration=long&videoCaption=closedCaption&relevanceLanguage=en&regionCode=US` (or GB or AU), with `publishedAfter` for freshness and `order=viewCount` or `relevance`. Then call `videos.list?part=snippet,contentDetails,status,statistics,topicDetails&id=...` to re-check the licence, duration, caption flag and language.
- `videoCaption=closedCaption` may leave out videos with only automatic captions. Running some searches without this filter, and checking for automatic captions with yt-dlp (section 5), would find more sources. This is an inference; the docs don't say whether automatic captions count as `closedCaption`.
- An API key is enough for all discovery reads (`search.list`, `videos.list`, `channels.list`, `playlistItems.list`). OAuth is needed only for captions endpoints and uploads.

### Gaps
- The docs pages fetched don't say outright that an API key is enough for public `videos.list` reads. That is inferred from the samples and long-standing behaviour.
- Whether `videoCaption=closedCaption` matches videos with only automatic captions is not documented.
- Whether the 100-call `search.list` bucket can be raised through the free quota-extension form is not confirmed.

## 4. YouTube captions: official API or yt-dlp; automatic versus uploaded captions

### Takeaway
The official API can't read captions of other people's videos. `captions.list` needs OAuth (50 units), and `captions.download` needs OAuth (200 units) plus "permission to edit the video". For CC videos from other channels, captions must come from yt-dlp's subtitle extraction. That path now may need a PO token for some YouTube clients.

### Cited Findings
- `captions.list` needs OAuth scope `youtube.force-ssl` or `youtubepartner`, and costs 50 units. — [captions.list reference](https://developers.google.com/youtube/v3/docs/captions/list); [Quota calculator](https://developers.google.com/youtube/v3/determine_quota_cost) [OFFICIAL]
- `captions.download` costs 200 units, needs OAuth (`youtube.force-ssl` or `youtubepartner`), and "requires the user to have permission to edit the video". A 403 means "the permissions associated with the request are not sufficient to download the caption track." — [captions.download reference](https://developers.google.com/youtube/v3/docs/captions/download) [OFFICIAL]
- `videos.list` `contentDetails.caption` only says whether captions exist. — [Videos resource](https://developers.google.com/youtube/v3/docs/videos) [OFFICIAL]
- yt-dlp options: `--write-subs` ("Write subtitle file"); `--write-auto-subs` ("Write automatically generated subtitle file"); `--sub-langs` (supports regex or "all"); `--sub-format` (for example "srt" or "ass/srt/best"); `--list-subs`; `--skip-download` ("Do not download the video but write all related files"); `--sleep-subtitles`. — [yt-dlp man page](https://man.archlinux.org/man/yt-dlp.1.en) [OFFICIAL project docs]
- PO tokens: the `web` client needs a PO token for **Subs** (subtitle requests) and for GVS (video streaming). — [yt-dlp PO Token Guide, edited 12 July 2026](https://github.com/yt-dlp/yt-dlp/wiki/PO-Token-Guide) [OFFICIAL project wiki]

### Inferences
- Caption reading for CC sources should run through yt-dlp. `yt-dlp -j --skip-download <url>` gives JSON with the subtitle and automatic-caption URLs. Reading those URLs into memory follows the "captions read into memory" rule, with no video saved.
- Prefer an uploaded (manual) English track when one exists. Fall back to automatic captions. YouTube's automatic captions usually have little punctuation and don't separate speakers, so moment selection may need punctuation restored. The planned mlx-whisper fallback already covers sources whose captions are unusable. (The quality comparison is an inference; no source measured it.)
- The API's `contentDetails.caption` flag is only a pre-filter. It doesn't say whether a track is manual or automatic.

### Gaps
- No official or measured comparison of YouTube automatic-caption quality against uploaded captions was found.
- The exact JSON fields (`subtitles`, `automatic_captions`) and whether caption URLs need a PO token for the default yt-dlp clients in late 2026 were not confirmed from docs.

## 5. yt-dlp in late 2025 to 2026: stream links without downloading, JS runtime, bot checks, ToS

### Takeaway
Since **yt-dlp 2025.11.12**, full YouTube support needs an external JavaScript runtime: **Deno** (the only one on by default) plus the bundled **yt-dlp-ejs** scripts. yt-dlp can print stream and caption URLs without downloading. Best quality comes as separate DASH video and audio streams, which ffmpeg can read as two inputs, each seeking only to the clip's time range. The only combined format reliably reported is format 18 (360p). googlevideo URLs carry an expiry and appear tied to the requesting IP (practitioner reports). Home IPs fare better than datacenter IPs. **YouTube's Terms of Service forbid downloading and automated access "except as expressly authorized"**, and a CC licence doesn't change that contract.

### Cited Findings
**JavaScript runtime and EJS [OFFICIAL project docs] (CHANGED Nov 2025)**
- Announcement "External JavaScript runtime now required for full YouTube support", opened 12 November 2025, came with release 2025.11.12. Without a runtime, YouTube support is "deprecated": downloads work to some degree but formats are limited, the maintainers expect this to get worse, and it won't be treated as a bug. — [yt-dlp issue #15012](https://github.com/yt-dlp/yt-dlp/issues/15012)
- Only Deno is on by default. Others (Node, QuickJS, QuickJS-ng, Bun) must be turned on explicitly with `--js-runtimes`. — [yt-dlp issue #15012](https://github.com/yt-dlp/yt-dlp/issues/15012); [man page](https://man.archlinux.org/man/yt-dlp.1.en)
- Minimum versions differ between sources. Announcement (Nov 2025): Deno 2.0.0, Node 20.0.0, Bun 1.0.31. EJS wiki (edited 12 July 2026): **Deno 2.3.0**, **Node 22.0.0**, Bun 1.2.11 (deprecated; versions after 1.3.14 unsupported), QuickJS 2023-12-9 (versions before 2025-4-26 can take minutes). The wiki is newer. — [EJS wiki](https://github.com/yt-dlp/yt-dlp/wiki/EJS); [issue #15012](https://github.com/yt-dlp/yt-dlp/issues/15012)
- Installing EJS: official standalone binaries already include yt-dlp-ejs. With pip, install `pip install -U "yt-dlp[default]"`. As fallbacks, `--remote-components ejs:npm` (Deno or Bun only) or `ejs:github`. The runtime can be named with a path, for example `--js-runtimes "deno:/path/to/deno"`. The wiki recommends putting `--js-runtimes` and `--remote-components` in the yt-dlp config file. — [EJS wiki](https://github.com/yt-dlp/yt-dlp/wiki/EJS)
- yt-dlp-ejs is pinned per yt-dlp release and has its own licence (ISC/MIT). — [issue #15012](https://github.com/yt-dlp/yt-dlp/issues/15012)

**PO tokens and clients [OFFICIAL project wiki]** — [PO Token Guide, edited 12 July 2026](https://github.com/yt-dlp/yt-dlp/wiki/PO-Token-Guide)
- Without a required PO token, requests may fail with HTTP 403, or the account or IP may be blocked.
- `web` needs PO tokens for Subs and GVS and offers only SABR formats. `web_safari` needs one for GVS, but its HLS formats currently don't. `mweb` needs one for GVS. `tv`, `web_embedded` and `android_vr` don't need PO tokens. The `tv` client needs cookies, or all its formats are DRM-protected.
- Tokens are bound to the session (visitor ID) or to the video ID, and may last as little as 12 hours. The wiki recommends a provider plugin such as **bgutil-ytdlp-pot-provider** (maintained by a yt-dlp maintainer) with the `mweb` client. Neither listed plugin is affiliated with yt-dlp.

**Getting URLs without downloading [OFFICIAL project docs]** — [yt-dlp man page](https://man.archlinux.org/man/yt-dlp.1.en)
- `-j, --dump-json`: "Quiet, but print JSON information for each video. Simulate unless --no-simulate is used".
- `--print`: "Field name or output template to print to screen". (`--print urls` prints the chosen format URLs. `-g/--get-url` did not appear in the fetched option list; see Gaps.)
- `--download-sections "*START-END"` downloads only a time range. This is a download to disk, so it doesn't fit the project's no-save rule.
- Default selection "is generally equivalent to using -f bestvideo*+bestaudio/best". ffmpeg is "Required for merging separate video and audio files". — [man page](https://man.archlinux.org/man/yt-dlp.1.en); [README](https://github.com/yt-dlp/yt-dlp/blob/master/README.md)
- Politeness options: `--sleep-requests`, `--sleep-interval`, `--sleep-subtitles`, `--limit-rate`. — [man page](https://man.archlinux.org/man/yt-dlp.1.en)

**Combined versus separate formats [PRACTITIONER]**
- When SABR-only streaming applies, yt-dlp can be left with only **format 18**, a 360p combined MP4 (H.264 and AAC), with other formats skipped "because they lacked a URL". Retries often bring back the full format list. — [yt-dlp issue #16150](https://github.com/yt-dlp/yt-dlp/issues/16150); [format 18 details (2020 gist)](https://gist.github.com/IRGC/52e0c57c85c8f2ca2fb316b9a891557f)

**ffmpeg reading two inputs and seeking [OFFICIAL]** — [ffmpeg documentation](https://ffmpeg.org/ffmpeg.html)
- ffmpeg "reads from an arbitrary number of inputs". "One demuxer instance is created for each -i option". Inputs can include "network streams".
- `-ss` before `-i` "seeks in this input file to position". With accurate seek (the default when transcoding), the stretch between the nearest seek point and the target "will be decoded and discarded".
- `-t` before `-i` "limit[s] the duration of data read from the input file".
- `-map` selects streams. Once used, "only user-mapped streams are included".

**URL lifetime and IP binding [PRACTITIONER, not documented by YouTube]**
- googlevideo URLs carry an `expire` timestamp (a few hours) and an `ip` value set to the client's address. A 403 that happens on only one network and goes away after switching IP fits IP binding. — [yt-dlp issue #16747](https://github.com/yt-dlp/yt-dlp/issues/16747); [node-ytdl-core discussion #1000](https://www.github.com/fent/node-ytdl-core/discussions/1000); [FFmpeg trac #11108](https://trac.ffmpeg.org/ticket/11108)

**Bot checks and rate limits [PRACTITIONER]**
- The same command worked from a home ISP (residential) IP but failed from a cloud datacenter IP with "Sign in to confirm you're not a bot". IP reputation was the only difference. (The author goes on to promote a commercial proxy.) — [DEV Community (osovsky)](https://dev.to/osovsky/i-was-building-a-cloud-video-service-youtube-turned-me-into-an-ip-trafficker-1l9o)
- Switching IP (for example to a mobile hotspot) fixed failures. Backing off before retrying is also recommended. — [yt-dlp issue #16747](https://github.com/yt-dlp/yt-dlp/issues/16747); [VRChat forum](https://ask.vrchat.com/t/specifically-youtube-videos-not-playing-as-of-yesterday/41893/10)
- Widespread 403s began on 17 August 2026. yt-dlp removed the affected client from its defaults, and the fix shipped in stable **2026.08.19**. — [VideoProc guide](https://www.videoproc.com/resource/yt-dlp-not-working.htm) (lower confidence; not checked against yt-dlp release notes)

**YouTube Terms of Service [OFFICIAL]** — [YouTube Terms of Service (effective 5 January 2022)](https://www.youtube.com/static?template=terms)
- Users may not "access, reproduce, download, distribute, transmit, broadcast, display, sell, license, alter, modify" content "except as expressly authorized by the Service" or "with prior written permission from YouTube and, if applicable, the respective rights holders".
- Users may not "access the Service using any automated means (such as robots, botnets or scrapers)" except public search engines following robots.txt, or "with YouTube's prior written permission".
- Users may not "circumvent, disable, … or otherwise interfere with" features that "prevent or restrict the copying or other use of Content".
- The terms don't mention Creative Commons.

### Inferences
- Pipeline that fits the no-save rule: (1) `yt-dlp -j --skip-download <url>` (or `--print` with a template) to get the chosen format URLs and caption URLs, called just before cutting because URLs expire after a few hours; (2) ffmpeg with two inputs, `-ss <start> -t <len> -i <video_url> -ss <start> -t <len> -i <audio_url> -map 0:v -map 1:a ...`, so only the needed seconds are read; (3) run ffmpeg on the **same Mac and IP** that ran yt-dlp, because of the reported IP binding.
- Highest combined quality is about 360p (format 18), which is too low for 1080x1920 Shorts after a 9:16 crop. The project should use separate DASH video (720p or 1080p) and audio.
- Install on the Mac: the official yt-dlp binary (EJS bundled) or `uv add "yt-dlp[default]"`, plus Deno 2.3 or newer. Both are free. Config file line: `--js-runtimes deno`.
- Run yt-dlp only on the Mac's home connection, never in GitHub Actions. Datacenter IPs are the reported trigger for bot checks. Keep volume low (the clipper does at most 2 sources per run, which is already small). Use `--sleep-requests`. Avoid cookies or accounts, which hard rule 6 and the no-cookies brief rule out anyway.
- **ToS risk:** using yt-dlp to stream from YouTube is outside YouTube's ToS ("except as expressly authorized by the Service"), even for CC BY videos. The CC licence grants copyright permission from the creator, but it doesn't change the user's contract with YouTube. The realistic consequence for a personal home IP is blocking or rate limiting, not a copyright problem. It should still be recorded as a known risk in DECISIONS.md. Sources with direct, permitted links (NASA, Internet Archive) avoid it.
- yt-dlp changes often (2025.11.12 JS runtime, 2026.08.19 client fix). Plan for weekly `yt-dlp -U` or `uv lock --upgrade-package yt-dlp`, and treat 403 and format-18-only results as retryable failures.

### Gaps
- No official YouTube documentation on googlevideo URL lifetime or IP binding was found. The practitioner reports are consistent but not authoritative.
- The exact current help text for `-g/--get-url` was not retrieved. It is believed to be an older alias of `--print urls`, but this was not confirmed.
- Which clients yt-dlp uses by default in late 2026, and whether they need PO tokens for guest (no cookies) use, is not stated in the PO Token Guide.
- No measured rate limit (requests per hour) for home IPs was found.
- The 17 August 2026 breakage and the 2026.08.19 fix come from a secondary source and were not checked against the yt-dlp release notes.

## 6. Instagram as a source of videos to clip

### Takeaway
Instagram has no Creative Commons or similar reuse licence. Legal routes are: (a) paid clipping-program campaigns that grant clip rights, (b) written permission from the creator, (c) the project's own content, or (d) CC or public domain material that also exists elsewhere. Fetching other accounts' videos with yt-dlp or scrapers conflicts with Instagram's ban on automated collection. Even the official API withholds `media_url` for reels with licensed audio or with downloads turned off.

### Cited Findings
- Instagram's Terms of Use bar users from accessing or collecting information "in unauthorized ways", including collecting information "in an automated way without [Instagram's] express permission". — [Instagram Terms of Use (court-filed copy)](https://www.lb7.uscourts.gov/documents/19-1861URL1Termsofuse.pdf); [Instagram Help: Terms of Use](https://help.instagram.com/581066165581870) [OFFICIAL, but the court copy may be an older version]
- Instagram's Help Center defines scraping as "the automated access and collection of data from a website or app" and says it has teams that detect and block scraping. — [Instagram Help (scraping)](https://help.instagram.com/740480200552298) (via search summary, not fetched directly)
- The official API returns `media_url` for other users' media with exceptions. It is omitted for "video media that contains copyrighted or licensed audio" and for "reels whose owner has turned off reel downloads". — [Business Discovery reference](https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/business_discovery); [Hashtag top_media](https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-hashtag/top-media) [OFFICIAL]
- YouTube's reused-content policy lists "Short videos compiled from other social media sites" as not allowed for monetization. — [YouTube channel monetization policies](https://support.google.com/youtube/answer/1311392) [OFFICIAL]

### Inferences
- Treat Instagram as a **trend signal and a posting destination**, not a video source. For Instagram-originated clips, the only rights-safe routes are clipping-program campaigns that supply the source file or link with clip rights, and written permission, recorded as `rights_status = 'approved'` with the permission document.
- Downloading through the API's `media_url` would still need the creator's permission to reuse the video, because API access is not a copyright licence. It is also blocked for reels with licensed audio or downloads turned off.
- Using yt-dlp's Instagram extractor on other accounts is automated collection without permission, against Instagram's terms. It should not be part of the pipeline.

### Gaps
- The current (2025 to 2026) wording and date of Instagram's Terms of Use were not retrieved directly; the help page didn't render.
- Meta's "Automated Data Collection Terms" were mentioned by a secondary source but not checked.

## 7. Instagram as a source of trend data: Hashtag Search and Business Discovery

### Takeaway
Both Hashtag Search (`ig_hashtag_search`, `top_media`, `recent_media`) and Business Discovery are available **only with "Instagram API with Facebook Login"**. That setup needs a Facebook Page linked to the Instagram professional account. Hashtag Search is listed as **"Not supported"** with Instagram Login (the project's current no-Page setup). Hashtag Search also needs the **Instagram Public Content Access** feature and is limited to **30 unique hashtags per 7 days**. It returns no usernames and no view counts. Business Discovery returns `like_count`, `comments_count` and `view_count` for named business and creator accounts.

### Cited Findings
**Which login supports what [OFFICIAL]** — [Instagram Platform overview](https://developers.facebook.com/docs/instagram-platform/overview)
- Hashtag search: Instagram Login "Not supported", Facebook Login "Supported". Facebook Page: Instagram Login "Not required", Facebook Login "Required". Product tagging is not supported with Instagram Login.
- "The Instagram Public Content Access feature allows your app to access Instagram Graph API's Hashtag Search endpoints". It is listed only under Facebook Login.
- Standard Access suits apps that serve only accounts you own or manage. Advanced Access, for accounts you don't own or manage, needs Meta App Review.
- Instagram Login scopes: `instagram_business_basic`, `instagram_business_content_publish`, `instagram_business_manage_messages`, `instagram_business_manage_comments`. "This API setup cannot access ads or tagging." — [Instagram API with Instagram Login](https://developers.facebook.com/docs/instagram-platform/instagram-api-with-instagram-login)

**Hashtag Search [OFFICIAL]**
- `GET /ig_hashtag_search?user_id=<IG_USER_ID>&q=<hashtag>` returns a hashtag ID. IDs are "static and global". Needs a Facebook User token, `instagram_basic` and the Instagram Public Content Access feature. "You can query a maximum of 30 unique hashtags within a 7 day period." Sensitive hashtags return a generic error. — [IG Hashtag Search](https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-hashtag-search)
- `top_media` fields: `caption`, `children`, `comments_count`, `id`, `like_count` (left out if likes are hidden), `media_type`, `media_url` (not for albums; left out for licensed audio or downloads turned off), `permalink`, `timestamp`. Public media only, no ads, and "You cannot request the `username` field". Up to 50 per page. It counts toward the 30-hashtag limit. — [IG Hashtag top_media](https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-hashtag/top-media)
- **MAY CHANGE, 16 February 2027:** `top_media` "returns at most 200 results per query", uses a newer search algorithm that may include related posts without the hashtag, refreshes about hourly, and includes Reels. — [IG Hashtag top_media](https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-hashtag/top-media)
- `recent_media` "Only returns media objects published within 24 hours of query execution". It has the same fields as `top_media`, up to 50 per page, and results are not always in time order. It counts toward the 30-hashtag limit "even when you already have its ID". — [IG Hashtag recent_media](https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-hashtag/recent-media)

**Business Discovery [OFFICIAL]** — [Business Discovery reference](https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/business_discovery)
- "Available for the Instagram API with Facebook Login." Needs `instagram_basic`, `instagram_manage_insights` and `pages_read_engagement`.
- Reads public data of other Instagram **Business or Creator** accounts by username. Fields include `followers_count`, `media_count`, and media `like_count`, `comments_count` and `view_count`. Age-gated accounts are not returned. Pagination uses `before`/`after` cursors that you build yourself.

### Inferences
- Under the current decision (Instagram Login, no Facebook Page), **neither Hashtag Search nor Business Discovery is available**. To use them, the project would need a Facebook Page linked to one Instagram professional account (for example, one per niche, or one "research" account), a Facebook Login app, and probably App Review for the Public Content Access feature. All of this is free, but the Page and the accounts must be created by hand (hard rule 6). This is a decision for DECISIONS.md.
- For "the latest 10 viral Instagram trends in a niche", the best free official mix is: (a) Business Discovery on a hand-picked list of 10 to 30 leading creator accounts per niche, ranking their recent reels by `view_count` and engagement. This needs no hashtag quota and gives views. (b) Hashtag `top_media` for about 5 hashtags per niche each week (5 niches × 6 = 30, the full 7-day limit), using likes, comments and captions as trend signals. Hashtag results have no views and no usernames.
- `like_count` is left out when owners hide likes, and Hashtag Search gives no view counts, so trend scoring should weight comments and use Business Discovery `view_count` where possible.
- Scraping Instagram for trends (outside the API) is ruled out by the terms in section 6.

### Gaps
- Whether the Instagram Public Content Access feature needs App Review when used only with the app owner's own account at Standard Access was not confirmed.
- Whether Business Discovery `view_count` covers Reels plays consistently, and how it is defined, is not explained in the docs.
- Rate limits for Business Discovery calls are not given on its reference page.
- No practitioner reports on how long App Review for Public Content Access takes in 2026 were found.

## 8. YouTube as a source of trend data: most-viewed recent Shorts in a niche

### Takeaway
The Data API can't directly filter for Shorts. The practical method is `search.list` with `type=video&videoDuration=short&order=viewCount&publishedAfter=<7 days ago>&q=<niche terms>`, then `videos.list` to read durations and statistics. Each search now uses 1 of only **100 daily search calls**, and `videos.list` costs 1 unit per 50 IDs. Two recent changes affect the numbers: the `mostPopular` chart is no longer usable for niche trends, and Shorts view counting changed.

### Cited Findings
- `videoDuration=short` = under 4 minutes. `order=viewCount` is supported but non-default orders "can return smaller or incomplete result sets". — [search.list](https://developers.google.com/youtube/v3/docs/search/list) [OFFICIAL]
- Since 15 October 2024, square or vertical uploads up to three minutes are treated as Shorts. — [YouTube Help: three-minute Shorts](https://support.google.com/youtube/answer/15424877?hl=en) [OFFICIAL]
- The videos resource has no field marking a video as a Short. — [Videos resource](https://developers.google.com/youtube/v3/docs/videos) [OFFICIAL]
- `search.list` has its own bucket of 100 calls per day at 1 unit each. `videos.list` costs 1 unit. — [Quota calculator](https://developers.google.com/youtube/v3/determine_quota_cost); [Revision history, 1 June 2026](https://developers.google.com/youtube/v3/revision_history) [OFFICIAL, CHANGED]
- `videos.batchGetStats` (added 3 June 2026) costs 1 unit in its own bucket of 10,000 per day. It is useful for re-polling statistics. — [Revision history](https://developers.google.com/youtube/v3/revision_history) [OFFICIAL]
- Shorts view counting (from 31 March 2025): "views will count the number of times your Short starts to play or replay, with no minimum watch time requirement." 27 August 2026: public view counting was aligned across formats, counting from the first frame. 16 November 2026: co-views are counted in public view counts. — [Revision history](https://developers.google.com/youtube/v3/revision_history); [Videos resource](https://developers.google.com/youtube/v3/docs/videos) [OFFICIAL, CHANGED]
- From 21 July 2025, the `mostPopular` chart switched to Trending Music, Movies and Gaming content, tied to the Trending page being retired. — [Revision history, 10 July 2025](https://developers.google.com/youtube/v3/revision_history) [OFFICIAL, CHANGED]

### Inferences
- Shorts filter after `videos.list`: duration of 180 seconds or less (from `contentDetails.duration`), plus `#shorts` in the title or description as a weak signal. Vertical aspect ratio can't be read from the API; a thumbnail or player check would be needed. This is an inference, since no API field marks Shorts.
- Budget: about 2 to 4 searches per niche per day for trends (10 to 20 of the 100 daily searches), leaving about 80 for CC source discovery. Each trend search gives up to 50 videos, and the `videos.list` cost (1 unit per 50) is negligible.
- Views are not comparable over time because of the 2025 and 2026 counting changes (Shorts replays count, co-views since November 2026). Rank by views per hour since `publishedAfter`, within one time window, not against older baselines.
- `regionCode` (US, GB, AU, or a European country) and `relevanceLanguage=en` fit the target markets. Results still lean on relevance, so use several keyword sets per niche.

### Gaps
- No official way to confirm that a result is a Short (vertical, 3 minutes or less) through the Data API was found.
- How "incomplete" `order=viewCount` results are for narrow niche queries is not quantified.

## 9. Other free, legal sources of long-form content with direct links and captions (brief)

### Takeaway
Public domain and openly licensed archives avoid both the re-upload risk and the YouTube ToS issue, because they serve direct file links. NASA's library is already the project's first source. The Internet Archive (especially the Prelinger collection) and Wikimedia Commons are the obvious additions. Licences and third-party elements (music, likenesses) must still be checked per file. C-SPAN is not public domain.

### Cited Findings
- Internet Archive: the Prelinger Archive collection is generally public domain, but the Archive itself grants no permission, so reusers take on the risk. Other items mix copyrighted, CC and public domain material, so check each file. Background music in public domain footage may not be public domain. [PRACTITIONER/aggregator] — [Tuts+ public domain footage sources](https://photography.tutsplus.com/articles/top-10-free-public-domain-footage-sources-to-use-for-your-videos--cms-108448); [No Film School](https://nofilmschool.com/public-domain-videos)
- Wikimedia Commons hosts public domain and freely licensed video, but some CC licences bar commercial use. [PRACTITIONER/aggregator] — [No Film School](https://nofilmschool.com/public-domain-footage); [Monash University CC guide](https://guides.lib.monash.edu/CreativeCommons/Audiovisual)
- NASA footage is broadly reusable, but NASA can't grant rights to the names or likenesses of people shown, and endorsement limits apply. [PRACTITIONER/aggregator] — [Tuts+](https://photography.tutsplus.com/articles/top-10-free-public-domain-footage-sources-to-use-for-your-videos--cms-108448)
- C-SPAN is not public domain and has its own licensing. [PRACTITIONER/aggregator] — [No Film School](https://nofilmschool.com/public-domain-videos)
- The US National Archives keeps a list of motion-picture source and permission contacts. [OFFICIAL] — [National Archives](https://www.archives.gov/research/motion-pictures/source-and-permission-contacts)
- Vimeo had about 5.8 million CC-licensed videos in 2016. — [opensource.com summary of the 2016 State of the Commons report](https://opensource.com/article/17/4/creative-commons-2016-report)
- Oxford University lecture podcasts are CC BY-NC-SA (non-commercial). — [Oxford Podcasts](https://podcasts.ox.ac.uk/creative-commons-episodes?page=8)

### Inferences
- Priority for talk-heavy niches: NASA (existing) → Internet Archive collections with explicit public domain or CC BY marks and caption or transcript files → Wikimedia Commons video (CC BY or CC BY-SA, plus public domain) → YouTube CC BY (most volume, but needs the ownership checks and carries the yt-dlp ToS risk). BY-SA would require clips to be shared under the same licence, so check it against the project's posting plans before approving.
- NC or ND licensed sources (for example Oxford lecture podcasts) are not usable for monetized accounts.

### Gaps
- The Internet Archive's and Wikimedia Commons' own APIs (licence metadata fields, direct-link and caption availability) were not researched here because of the tool-call budget.
- Vimeo's API licence filter and its free-tier terms were not checked.
- Licence terms for TED, MIT OpenCourseWare and other well-known lecture sources were not checked in this pass.
