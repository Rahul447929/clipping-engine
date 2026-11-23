-- 0003_agents_clip_from_link.sql
-- Phase 2 and 3: the scraper agent and the clipping agent, Eyes (named 'clipper' before 24 Nov 2026).
--
-- Agents clip straight from links: the source video is never saved, so a
-- source now records the direct video link and its captions link (or, for a
-- YouTube video, only its page link: stream links expire and are resolved
-- right before clipping). Every clip
-- carries the judge's card, the edit and the post text, so the review screen
-- can show why it was picked before a human approves it.
--
-- Additive only: no rows are changed or removed.

-- ---------------------------------------------------------------------------
-- sources: the links the clipper reads, and what the scraper saw
-- ---------------------------------------------------------------------------
alter table public.sources
  add column media_url      text,         -- direct link to the video file; ffmpeg reads only the seconds it needs
  add column captions_url   text,         -- SRT or WebVTT captions for the video
  add column description    text,
  add column language       text,
  add column published_at   timestamptz,
  add column discovered_by  text,         -- the scraper provider (youtube_cc, manual, ...)
  add column channel_id     text,         -- the uploader's channel; YouTube Creative Commons videos are approved per channel
  add column notes          text;         -- why a source was skipped, held for review, and so on

alter table public.sources drop constraint sources_platform_check;
alter table public.sources add constraint sources_platform_check
  check (platform in ('youtube', 'instagram', 'tiktok', 'vimeo', 'archive_org', 'nasa', 'wikimedia', 'other'));

alter table public.sources drop constraint sources_status_check;
alter table public.sources add constraint sources_status_check
  check (status in ('discovered', 'queued', 'downloaded', 'transcribed', 'clipped', 'deleted', 'failed', 'skipped'));

-- ---------------------------------------------------------------------------
-- clips: the judge's verdict, the edit and the post text
-- ---------------------------------------------------------------------------
alter table public.clips
  add column job_id       uuid references public.jobs (id) on delete set null,
  add column niche        text,
  add column title        text,
  add column rank         integer check (rank >= 1),
  add column route        text[] not null default '{}' check (route <@ array['youtube', 'instagram']::text[]),
  add column totals       jsonb not null default '{}'::jsonb,   -- judge total per platform, 0-100
  add column judge        jsonb not null default '{}'::jsonb,   -- the judge's card: scores, gates, evidence
  add column edit         jsonb not null default '{}'::jsonb,   -- story layer, motion, layout, timeline
  add column post         jsonb not null default '{}'::jsonb,   -- titles, captions and hashtags per platform
  add column reviewed_at  timestamptz,
  add column review_note  text;

-- Clipping the same source again never creates the same clip twice.
alter table public.clips
  add constraint clips_source_span_key unique (source_id, start_seconds, end_seconds);

create index clips_review_idx on public.clips (approval_status, niche, rank);

-- ---------------------------------------------------------------------------
-- jobs: a payload for the worker and a result for the log
-- ---------------------------------------------------------------------------
alter table public.jobs
  add column payload  jsonb not null default '{}'::jsonb,
  add column result   jsonb;

-- At most one open job of each type for the same row.
create unique index jobs_one_open_per_ref
  on public.jobs (type, ref_id)
  where status in ('queued', 'running');

-- ---------------------------------------------------------------------------
-- agent_runs: whether the run finished
-- ---------------------------------------------------------------------------
alter table public.agent_runs
  add column status text not null default 'running'
  check (status in ('running', 'done', 'stopped', 'failed'));

-- ---------------------------------------------------------------------------
-- agent_runs: the clipping agent is called Eyes ('clipper' stays valid for old rows)
-- ---------------------------------------------------------------------------
alter table public.agent_runs drop constraint agent_runs_agent_check;
alter table public.agent_runs add constraint agent_runs_agent_check
  check (agent in ('scraper', 'eyes', 'clipper', 'poster', 'stats'));
