-- 0002_guardrails.sql
-- Phase 0, Step 5: database-enforced rules from CLAUDE.md / DECISIONS.md,
-- plus the job-queue claim function.
--   Rule 1: a clip's source must have rights_status = 'approved'.
--   Rule 2: new clips must start as approval_status = 'pending'.
--   Rule 3: approved sources need proof + basis (check constraint in 0001).
--   Rule 4: a post can only be created for an approved clip.

-- ---------------------------------------------------------------------------
-- Rules 1 and 2: clips
-- ---------------------------------------------------------------------------
create or replace function public.enforce_clip_rules()
returns trigger
language plpgsql
set search_path = ''
as $$
declare
  src_rights text;
begin
  -- Rule 1: rights first
  select s.rights_status into src_rights
  from public.sources s
  where s.id = new.source_id;

  if src_rights is distinct from 'approved' then
    raise exception 'Rights rule: source % has rights_status = %, clips need an approved source',
      new.source_id, coalesce(src_rights, 'missing')
      using errcode = 'check_violation';
  end if;

  -- Rule 2: the clipper only produces pending clips; a human approves later
  if tg_op = 'INSERT' and new.approval_status <> 'pending' then
    raise exception 'Approval rule: new clips must have approval_status = pending (got %)',
      new.approval_status
      using errcode = 'check_violation';
  end if;

  return new;
end;
$$;

create trigger enforce_clip_rules
before insert or update of source_id, approval_status on public.clips
for each row execute function public.enforce_clip_rules();

-- ---------------------------------------------------------------------------
-- Rule 4: posts need an approved clip
-- ---------------------------------------------------------------------------
create or replace function public.enforce_post_rules()
returns trigger
language plpgsql
set search_path = ''
as $$
declare
  clip_approval text;
begin
  select c.approval_status into clip_approval
  from public.clips c
  where c.id = new.clip_id;

  if clip_approval is distinct from 'approved' then
    raise exception 'Approval rule: clip % has approval_status = %, only approved clips can be posted',
      new.clip_id, coalesce(clip_approval, 'missing')
      using errcode = 'check_violation';
  end if;

  return new;
end;
$$;

create trigger enforce_post_rules
before insert or update of clip_id on public.posts
for each row execute function public.enforce_post_rules();

-- ---------------------------------------------------------------------------
-- claim_next_job: atomically claim the oldest queued job of a type.
-- Safe for several agents at once (FOR UPDATE SKIP LOCKED).
-- Returns the claimed row, or no row when the queue is empty.
-- ---------------------------------------------------------------------------
create or replace function public.claim_next_job(job_type text)
returns setof public.jobs
language plpgsql
set search_path = ''
as $$
begin
  if job_type not in ('scrape', 'download', 'transcribe', 'clip', 'post', 'stats') then
    raise exception 'claim_next_job: unknown job type %', job_type
      using errcode = 'invalid_parameter_value';
  end if;

  return query
  update public.jobs j
     set status    = 'running',
         attempts  = j.attempts + 1,
         locked_at = now()
   where j.id = (
           select q.id
             from public.jobs q
            where q.status = 'queued'
              and q.type = job_type
            order by q.created_at, q.id
            limit 1
            for update skip locked
         )
  returning j.*;
end;
$$;

-- Only server-side roles may call these functions; nothing is exposed to the
-- public (anon) or logged-in (authenticated) API roles.
revoke all on function public.claim_next_job(text)   from public, anon, authenticated;
revoke all on function public.enforce_clip_rules()   from public, anon, authenticated;
revoke all on function public.enforce_post_rules()   from public, anon, authenticated;
revoke all on function public.set_updated_at()       from public, anon, authenticated;
grant execute on function public.claim_next_job(text) to service_role;
