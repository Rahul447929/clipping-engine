-- 0001_initial_schema.sql
-- Phase 0, Step 5: core tables for the clipping engine.
-- Every table: uuid id, created_at/updated_at, Row Level Security enabled with
-- NO policies (no public access; agents use the secret key / DB password).
-- Never add password, token or API-key columns to any table.

-- ---------------------------------------------------------------------------
-- Shared trigger: keep updated_at current
-- ---------------------------------------------------------------------------
create or replace function public.set_updated_at()
returns trigger
language plpgsql
set search_path = ''
as $$
begin
  new.updated_at := now();
  return new;
end;
$$;

-- ---------------------------------------------------------------------------
-- campaigns: clipping-program campaigns
-- ---------------------------------------------------------------------------
create table public.campaigns (
  id            uuid primary key default gen_random_uuid(),
  name          text not null,
  platform      text not null check (platform in ('youtube', 'instagram', 'both')),
  niche         text,
  url           text,
  rules         text,
  payout_notes  text,
  status        text not null default 'active' check (status in ('active', 'paused', 'ended')),
  created_at    timestamptz not null default now(),
  updated_at    timestamptz not null default now()
);

-- ---------------------------------------------------------------------------
-- sources: long videos that clips are cut from
-- ---------------------------------------------------------------------------
create table public.sources (
  id                 uuid primary key default gen_random_uuid(),
  url                text not null unique,
  platform           text not null check (platform in ('youtube', 'instagram', 'tiktok', 'vimeo', 'archive_org', 'other')),
  platform_video_id  text not null,
  creator            text,
  niche              text,
  title              text,
  duration_seconds   integer check (duration_seconds > 0),
  campaign_id        uuid references public.campaigns (id) on delete restrict,
  license_type       text check (license_type in ('campaign', 'cc-by', 'cc-by-sa', 'cc0', 'public-domain')),
  rights_status      text not null default 'pending' check (rights_status in ('pending', 'approved', 'rejected')),
  rights_proof       text,
  local_path         text,
  status             text not null default 'discovered'
                     check (status in ('discovered', 'downloaded', 'transcribed', 'clipped', 'deleted', 'failed')),
  created_at         timestamptz not null default now(),
  updated_at         timestamptz not null default now(),
  -- Deduplication: the same video can have several URLs, but one platform ID.
  constraint sources_platform_video_id_key unique (platform, platform_video_id),
  -- Rule 3: a source can only be approved with recorded proof and a basis
  -- (a campaign, or a recorded open licence).
  constraint sources_approved_needs_proof check (
    rights_status <> 'approved'
    or (
      nullif(btrim(rights_proof), '') is not null
      and (campaign_id is not null or license_type is not null)
    )
  )
);

-- ---------------------------------------------------------------------------
-- clips: short clips cut from a source, awaiting human approval
-- ---------------------------------------------------------------------------
create table public.clips (
  id                  uuid primary key default gen_random_uuid(),
  source_id           uuid not null references public.sources (id) on delete restrict,
  start_seconds       numeric(10, 3) not null check (start_seconds >= 0),
  end_seconds         numeric(10, 3) not null,
  transcript_excerpt  text,
  hook                text,
  caption             text,
  model_used          text,
  score               numeric,
  file_path           text,
  storage_path        text,
  approval_status     text not null default 'pending' check (approval_status in ('pending', 'approved', 'rejected')),
  created_at          timestamptz not null default now(),
  updated_at          timestamptz not null default now(),
  constraint clips_end_after_start check (end_seconds > start_seconds)
);

-- ---------------------------------------------------------------------------
-- accounts: the 10 posting accounts. NO passwords or tokens, ever.
-- ---------------------------------------------------------------------------
create table public.accounts (
  id                   uuid primary key default gen_random_uuid(),
  platform             text not null check (platform in ('youtube', 'instagram')),
  handle               text not null,
  platform_account_id  text,  -- YouTube channel ID / Instagram user ID (public identifiers only)
  niche                text,
  status               text not null default 'planned' check (status in ('planned', 'active', 'paused')),
  created_at           timestamptz not null default now(),
  updated_at           timestamptz not null default now(),
  constraint accounts_platform_handle_key unique (platform, handle),
  constraint accounts_platform_account_id_key unique (platform, platform_account_id)
);

-- ---------------------------------------------------------------------------
-- posts: one clip posted (or scheduled) on one account
-- ---------------------------------------------------------------------------
create table public.posts (
  id                uuid primary key default gen_random_uuid(),
  clip_id           uuid not null references public.clips (id) on delete restrict,
  account_id        uuid not null references public.accounts (id) on delete restrict,
  scheduled_at      timestamptz,
  posted_at         timestamptz,
  platform_post_id  text,
  status            text not null default 'scheduled'
                    check (status in ('scheduled', 'posting', 'posted', 'failed', 'manual_upload')),
  error             text,
  created_at        timestamptz not null default now(),
  updated_at        timestamptz not null default now(),
  constraint posts_clip_account_key unique (clip_id, account_id)
);

-- ---------------------------------------------------------------------------
-- metrics: performance snapshots of a post over time
-- ---------------------------------------------------------------------------
create table public.metrics (
  id                uuid primary key default gen_random_uuid(),
  post_id           uuid not null references public.posts (id) on delete cascade,
  captured_at       timestamptz not null default now(),
  views             bigint check (views >= 0),
  likes             bigint check (likes >= 0),
  comments          bigint check (comments >= 0),
  shares            bigint check (shares >= 0),
  retention         numeric(5, 2) check (retention between 0 and 100),  -- average % watched
  followers_gained  integer,
  created_at        timestamptz not null default now(),
  updated_at        timestamptz not null default now()
);

-- ---------------------------------------------------------------------------
-- jobs: the queue the agents share
-- ---------------------------------------------------------------------------
create table public.jobs (
  id          uuid primary key default gen_random_uuid(),
  type        text not null check (type in ('scrape', 'download', 'transcribe', 'clip', 'post', 'stats')),
  ref_id      uuid,  -- the row this job is about (table depends on type), so no foreign key
  status      text not null default 'queued' check (status in ('queued', 'running', 'done', 'failed')),
  attempts    integer not null default 0 check (attempts >= 0),
  error       text,
  locked_at   timestamptz,
  created_at  timestamptz not null default now(),
  updated_at  timestamptz not null default now()
);

-- ---------------------------------------------------------------------------
-- agent_runs: one summary row per agent run
-- ---------------------------------------------------------------------------
create table public.agent_runs (
  id           uuid primary key default gen_random_uuid(),
  agent        text not null check (agent in ('scraper', 'clipper', 'poster', 'stats')),
  started_at   timestamptz not null default now(),
  finished_at  timestamptz,
  summary      text,
  counts       jsonb not null default '{}'::jsonb,
  created_at   timestamptz not null default now(),
  updated_at   timestamptz not null default now(),
  constraint agent_runs_finished_after_start check (finished_at is null or finished_at >= started_at)
);

-- ---------------------------------------------------------------------------
-- Indexes
-- ---------------------------------------------------------------------------
create index sources_campaign_id_idx on public.sources (campaign_id);
create index sources_status_idx      on public.sources (rights_status, status);
create index clips_source_id_idx     on public.clips (source_id);
create index clips_approval_idx      on public.clips (approval_status);
create index posts_clip_id_idx       on public.posts (clip_id);
create index posts_account_id_idx    on public.posts (account_id);
create index posts_status_idx        on public.posts (status, scheduled_at);
create index metrics_post_id_idx     on public.metrics (post_id, captured_at);
create index jobs_queue_idx          on public.jobs (status, type, created_at);
create index jobs_ref_id_idx         on public.jobs (ref_id);
create index agent_runs_agent_idx    on public.agent_runs (agent, started_at);

-- ---------------------------------------------------------------------------
-- updated_at triggers and Row Level Security (no policies = no public access)
-- ---------------------------------------------------------------------------
do $$
declare
  t text;
begin
  foreach t in array array['campaigns', 'sources', 'clips', 'accounts', 'posts', 'metrics', 'jobs', 'agent_runs']
  loop
    execute format(
      'create trigger set_updated_at before update on public.%I
         for each row execute function public.set_updated_at()', t);
    execute format('alter table public.%I enable row level security', t);
  end loop;
end;
$$;
