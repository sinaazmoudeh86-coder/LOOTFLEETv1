-- =============================================================================
--  Loot Fleet v2 — accounts, cloud saves and leaderboard
--  Run ONCE in Supabase → SQL Editor → New query → Run. Safe to re-run.
--
--  Uses NEW tables (saves_v2, lb_v2) so the original Loot Fleet's `saves`
--  and leaderboard data are never touched. Same auth users, so anyone who
--  already has a Loot Fleet account can log straight into v2.
-- =============================================================================

-- ---- 1. cloud saves -----------------------------------------------------------
create table if not exists public.saves_v2 (
  user_id    uuid primary key references auth.users(id) on delete cascade,
  data       jsonb not null default '{}'::jsonb,
  rev        bigint not null default 0,
  updated_at timestamptz not null default now()
);
alter table public.saves_v2 enable row level security;
drop policy if exists "saves_v2_select_own" on public.saves_v2;
drop policy if exists "saves_v2_insert_own" on public.saves_v2;
drop policy if exists "saves_v2_update_own" on public.saves_v2;
create policy "saves_v2_select_own" on public.saves_v2 for select using (auth.uid() = user_id);
create policy "saves_v2_insert_own" on public.saves_v2 for insert with check (auth.uid() = user_id);
create policy "saves_v2_update_own" on public.saves_v2 for update using (auth.uid() = user_id) with check (auth.uid() = user_id);

-- Read this player's save and its revision.
create or replace function public.save2_pull()
returns jsonb language sql stable security invoker set search_path = public as $$
  select coalesce(
    (select jsonb_build_object('data', data, 'rev', rev) from public.saves_v2 where user_id = auth.uid()),
    '{}'::jsonb)
$$;

-- Compare-and-set write. p_rev = the revision the client last read.
-- If another device wrote in between, nothing is written and the caller
-- gets {ok:false, conflict:true, rev, data} to merge and retry.
-- p_rev < 0 means "first write from this device".
create or replace function public.save2_push(p_rev bigint, p_data jsonb)
returns jsonb language plpgsql security invoker set search_path = public as $$
declare cur public.saves_v2;
begin
  if auth.uid() is null then return jsonb_build_object('ok', false, 'error', 'not signed in'); end if;
  if pg_column_size(p_data) > 600000 then return jsonb_build_object('ok', false, 'error', 'save too large'); end if;
  select * into cur from public.saves_v2 where user_id = auth.uid() for update;
  if not found then
    insert into public.saves_v2 (user_id, data, rev) values (auth.uid(), p_data, 1);
    return jsonb_build_object('ok', true, 'rev', 1);
  end if;
  if p_rev >= 0 and cur.rev <> p_rev then
    return jsonb_build_object('ok', false, 'conflict', true, 'rev', cur.rev, 'data', cur.data);
  end if;
  if p_rev < 0 and cur.rev > 0 and cur.data <> '{}'::jsonb then
    return jsonb_build_object('ok', false, 'conflict', true, 'rev', cur.rev, 'data', cur.data);
  end if;
  update public.saves_v2 set data = p_data, rev = cur.rev + 1, updated_at = now() where user_id = auth.uid();
  return jsonb_build_object('ok', true, 'rev', cur.rev + 1);
end $$;

revoke all on function public.save2_pull() from public, anon;
revoke all on function public.save2_push(bigint, jsonb) from public, anon;
grant execute on function public.save2_pull() to authenticated;
grant execute on function public.save2_push(bigint, jsonb) to authenticated;

-- ---- 2. leaderboard (fleet power) -----------------------------------------------
create table if not exists public.lb_v2 (
  user_id    uuid primary key references auth.users(id) on delete cascade,
  name       text not null default 'Pilot' check (char_length(name) between 1 and 24),
  power      integer not null default 0 check (power between 0 and 100000000),
  lvl        integer not null default 1 check (lvl between 1 and 1000),
  ship       text not null default 'kestrel' check (char_length(ship) <= 24),
  hi         integer not null default 0,
  endless    integer not null default 0,
  updated_at timestamptz not null default now()
);
create index if not exists lb_v2_power_idx on public.lb_v2 (power desc);
alter table public.lb_v2 enable row level security;
drop policy if exists "lb_v2_read_all"   on public.lb_v2;
drop policy if exists "lb_v2_insert_own" on public.lb_v2;
drop policy if exists "lb_v2_update_own" on public.lb_v2;
create policy "lb_v2_read_all"   on public.lb_v2 for select using (true);
create policy "lb_v2_insert_own" on public.lb_v2 for insert with check (auth.uid() = user_id);
create policy "lb_v2_update_own" on public.lb_v2 for update using (auth.uid() = user_id) with check (auth.uid() = user_id);
grant select on public.lb_v2 to anon, authenticated;
grant insert, update on public.lb_v2 to authenticated;
