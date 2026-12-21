-- =============================================================================
--  Loot Fleet: Bring-a-friend referrals
--  Run ONCE in Supabase → SQL Editor → New query → Run. Safe to re-run.
--
--  How it works
--   * A player shares  https://lootfleet.com/?ref=<their user id>
--   * The friend signs up, finishes the training flight, and the game calls
--     ref_claim(referrer). One referral per new account, only for accounts
--     younger than 14 days, never yourself.
--   * The referrer's game calls ref_collect() on login and gets the number of
--     new friends since last time. Both sides then get the Ally paint and
--     +20% credits for 3 days (granted in the game save).
--  The table has row-level security on and no policies, so it is reachable
--  only through these two functions.
-- =============================================================================

create table if not exists public.referrals_v2 (
  referee          uuid primary key references auth.users(id) on delete cascade,
  referrer         uuid not null references auth.users(id) on delete cascade,
  created_at       timestamptz not null default now(),
  referrer_claimed boolean not null default false
);
create index if not exists referrals_v2_referrer on public.referrals_v2 (referrer);
alter table public.referrals_v2 enable row level security;

create or replace function public.ref_claim(p_ref uuid)
returns jsonb language plpgsql security definer set search_path = public as $$
declare
  me uuid := auth.uid();
  my_created timestamptz;
  n int;
begin
  if me is null then return jsonb_build_object('ok', false, 'why', 'auth'); end if;
  if p_ref is null or p_ref = me then return jsonb_build_object('ok', false, 'why', 'self'); end if;
  if not exists (select 1 from auth.users where id = p_ref) then
    return jsonb_build_object('ok', false, 'why', 'unknown');
  end if;
  select created_at into my_created from auth.users where id = me;
  if my_created < now() - interval '14 days' then
    return jsonb_build_object('ok', false, 'why', 'old');
  end if;
  select count(*) into n from public.referrals_v2 where referrer = p_ref;
  if n >= 50 then return jsonb_build_object('ok', false, 'why', 'cap'); end if;
  insert into public.referrals_v2 (referee, referrer) values (me, p_ref)
    on conflict (referee) do nothing;
  if not found then return jsonb_build_object('ok', false, 'why', 'used'); end if;
  return jsonb_build_object('ok', true);
end $$;

create or replace function public.ref_collect()
returns jsonb language plpgsql security definer set search_path = public as $$
declare
  me uuid := auth.uid();
  fresh int;
  total int;
begin
  if me is null then return jsonb_build_object('new', 0, 'total', 0); end if;
  with c as (
    update public.referrals_v2 set referrer_claimed = true
    where referrer = me and not referrer_claimed
    returning 1
  ) select count(*) into fresh from c;
  select count(*) into total from public.referrals_v2 where referrer = me;
  return jsonb_build_object('new', fresh, 'total', total);
end $$;

revoke all on function public.ref_claim(uuid) from public, anon;
revoke all on function public.ref_collect() from public, anon;
grant execute on function public.ref_claim(uuid) to authenticated;
grant execute on function public.ref_collect() to authenticated;
