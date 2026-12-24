-- ============================================================================
-- Loot Fleet v2 · Fleet Comms (global chat)
--
-- One global channel. Every table is closed to client roles: pilots read through
-- chat_pull_v2 and write through chat_post_v2, which takes the pilot's name and
-- level from their published record (lb_v2), never from the caller.
--
-- Safety, all on the server:
--   * registered pilots only, with a minimum pilot level
--   * cooldown, burst limit, hourly limit, no repeats
--   * links stripped; contact details, slurs and scam bait rejected; profanity masked
--     (the pattern list lives in chat_block_v2 and is seeded on the server, not in this repo)
--   * report (two reports hide a message, a moderator's report hides it at once)
--   * personal block list, bans, moderator tools
--
-- System lines mirror the galaxy feed (feed_v2_events), the same events that are
-- posted to Discord, plus news posts.
-- ============================================================================

create table if not exists public.chat_cfg_v2 (
  k text primary key,
  v jsonb not null,
  updated_at timestamptz not null default now());

insert into public.chat_cfg_v2(k, v) values
  ('enabled', '1'), ('feed', '1'), ('min_level', '3'),
  ('cooldown_s', '3'), ('slow_mode_s', '0'), ('burst_n', '5'), ('burst_s', '30'), ('hourly_n', '60'),
  ('max_len', '180'), ('keep_days', '14'), ('hide_reports', '2'), ('report_hourly', '10')
on conflict (k) do nothing;

create table if not exists public.chat_v2 (
  id bigint generated always as identity primary key,
  created_at timestamptz not null default now(),
  user_id uuid references auth.users(id) on delete cascade,
  kind text not null default 'chat' check (kind in ('chat', 'sys')),
  ev text,                                  -- system lines: which event
  name text not null default 'Pilot',
  lvl int,
  ship text,
  pro boolean not null default false,
  txt text not null default '',
  meta jsonb,
  hidden boolean not null default false,
  hidden_at timestamptz);
create index if not exists chat_v2_user_time on public.chat_v2(user_id, created_at desc) where kind = 'chat';
create index if not exists chat_v2_hidden on public.chat_v2(hidden_at) where hidden;

create table if not exists public.chat_mute_v2 (
  user_id uuid not null references auth.users(id) on delete cascade,
  muted uuid not null references auth.users(id) on delete cascade,
  created_at timestamptz not null default now(),
  primary key (user_id, muted));

create table if not exists public.chat_ban_v2 (
  user_id uuid primary key references auth.users(id) on delete cascade,
  until timestamptz,                        -- null = until lifted
  reason text,
  by uuid,
  created_at timestamptz not null default now());

create table if not exists public.chat_report_v2 (
  id bigint generated always as identity primary key,
  msg_id bigint not null,
  reporter uuid references auth.users(id) on delete set null,
  target uuid,
  snap_name text,                           -- frozen copy, so pruning the room never destroys evidence
  snap_txt text,
  note text,
  resolved boolean not null default false,
  created_at timestamptz not null default now(),
  unique (msg_id, reporter));

create table if not exists public.chat_block_v2 (
  id bigint generated always as identity primary key,
  pat text not null,                        -- case-insensitive regular expression
  act text not null default 'reject' check (act in ('reject', 'mask')),
  msg text,                                 -- what the sender is told on a reject (optional)
  note text);

create table if not exists public.chat_admin_v2 (
  user_id uuid primary key references auth.users(id) on delete cascade,
  note text);

alter table public.chat_cfg_v2    enable row level security;
alter table public.chat_v2        enable row level security;
alter table public.chat_mute_v2   enable row level security;
alter table public.chat_ban_v2    enable row level security;
alter table public.chat_report_v2 enable row level security;
alter table public.chat_block_v2  enable row level security;
alter table public.chat_admin_v2  enable row level security;
revoke all on table public.chat_cfg_v2, public.chat_v2, public.chat_mute_v2, public.chat_ban_v2,
  public.chat_report_v2, public.chat_block_v2, public.chat_admin_v2 from anon, authenticated;

-- ---------------------------------------------------------------- helpers
-- (named so they cannot be mistaken for the tables' implicit array types _chat_cfg_v2 and _chat_admin_v2)
create or replace function public._chat_opt_v2(p_k text, p_default numeric)
returns numeric language sql stable set search_path to '' as $$
  select coalesce((select (v #>> '{}')::numeric from public.chat_cfg_v2 where k = p_k), p_default) $$;

create or replace function public._chat_clean_v2(p_txt text, p_max integer, p_links boolean default true)
returns text language plpgsql immutable set search_path to '' as $$
declare t text; caps int; letters int;
begin
  t := coalesce(p_txt, '');
  -- invisible characters used to disguise text and to reverse it (bidi overrides)
  t := regexp_replace(t, '[\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff]', '', 'g');
  t := regexp_replace(t, '[\x01-\x1f\x7f]', ' ', 'g');          -- control characters, including newlines
  -- links are stripped, not rejected: a scam link is the most expensive thing a chat can carry
  if coalesce(p_links, true) then
    t := regexp_replace(t, '(https?://|www\.)\S+', '[link removed]', 'gi');
    t := regexp_replace(t,
         '\m[a-z0-9][a-z0-9-]*\.(com|net|org|io|gg|xyz|ru|top|link|click|shop|site|online|info|vip|fun|live|store|app|dev|tk)\M(/\S*)?',
         '[link removed]', 'gi');
  end if;
  t := regexp_replace(t, '([^0-9])\1{4,}', '\1\1\1\1', 'g');     -- aaaaaaaa -> aaaa (never digits: 3000000 stays 3000000)
  t := btrim(regexp_replace(t, '\s+', ' ', 'g'));
  t := left(t, greatest(1, coalesce(p_max, 180)));
  -- shouting: lower-case it rather than refuse, and only when it is unambiguous
  letters := length(regexp_replace(t, '[^a-zA-Z]', '', 'g'));
  caps    := length(regexp_replace(t, '[^A-Z]', '', 'g'));
  if letters >= 20 and caps::numeric / letters > 0.8 then t := lower(t); end if;
  return t;
end $$;

create or replace function public._chat_isadmin_v2(p uuid)
returns boolean language sql stable set search_path to '' as $$
  select p is not null and exists (select 1 from public.chat_admin_v2 a where a.user_id = p) $$;

-- ---------------------------------------------------------------- can I post?
create or replace function public.chat_gate_v2()
returns jsonb language plpgsql stable security definer set search_path to '' as $$
declare me uuid := auth.uid();
        minlv int := public._chat_opt_v2('min_level', 3)::int;
        cd int := greatest(public._chat_opt_v2('cooldown_s', 3), public._chat_opt_v2('slow_mode_s', 0))::int;
        lv int; b record; lastp timestamptz; wait numeric := 0; adm boolean; base jsonb;
begin
  base := jsonb_build_object('min_level', minlv, 'cool', cd, 'max_len', public._chat_opt_v2('max_len', 180)::int);
  if public._chat_opt_v2('enabled', 1) < 1 then return base || jsonb_build_object('ok', false, 'why', 'closed'); end if;
  if me is null then return base || jsonb_build_object('ok', false, 'why', 'signin'); end if;
  adm := public._chat_isadmin_v2(me);
  select * into b from public.chat_ban_v2 where user_id = me;
  if b.user_id is not null and (b.until is null or b.until > now()) then
    return base || jsonb_build_object('ok', false, 'why', 'banned', 'until', b.until, 'admin', adm);
  end if;
  select l.lvl into lv from public.lb_v2 l where l.user_id = me;
  if lv is null then return base || jsonb_build_object('ok', false, 'why', 'norecord', 'admin', adm); end if;
  if lv < minlv and not adm then return base || jsonb_build_object('ok', false, 'why', 'level', 'level', lv, 'admin', adm); end if;
  select max(created_at) into lastp from public.chat_v2 where user_id = me and kind = 'chat';
  if lastp is not null then wait := greatest(0, cd - extract(epoch from (now() - lastp))); end if;
  return base || jsonb_build_object('ok', true, 'why', '', 'wait', ceil(wait), 'level', lv, 'admin', adm,
    'muted', coalesce((select jsonb_agg(jsonb_build_object('id', u.muted,
                 'name', coalesce((select l2.name from public.lb_v2 l2 where l2.user_id = u.muted), 'Pilot')))
               from public.chat_mute_v2 u where u.user_id = me), '[]'::jsonb));
end $$;

-- ---------------------------------------------------------------- post
create or replace function public.chat_post_v2(p_txt text)
returns jsonb language plpgsql security definer set search_path to '' as $$
declare me uuid := auth.uid(); t text; raw text; nm text; lv int; sh text; b record; r record; adm boolean;
        maxlen int; cd int; bn int; bs int; hn int; n int; lastp timestamptz; nid bigint; ispro boolean; res jsonb;
begin
  if me is null then raise exception 'Sign in to chat.'; end if;
  if public._chat_opt_v2('enabled', 1) < 1 then raise exception 'Fleet chat is closed for maintenance.'; end if;
  adm := public._chat_isadmin_v2(me);

  select * into b from public.chat_ban_v2 where user_id = me;
  if b.user_id is not null and (b.until is null or b.until > now()) then
    raise exception 'You cannot post in fleet chat right now.';
  end if;

  maxlen := public._chat_opt_v2('max_len', 180)::int;
  cd     := greatest(public._chat_opt_v2('cooldown_s', 3), public._chat_opt_v2('slow_mode_s', 0))::int;
  bn     := public._chat_opt_v2('burst_n', 5)::int;
  bs     := public._chat_opt_v2('burst_s', 30)::int;
  hn     := public._chat_opt_v2('hourly_n', 60)::int;

  -- identity and the level gate come from the published record, never from the caller
  select l.name, l.lvl, l.ship into nm, lv, sh from public.lb_v2 l where l.user_id = me;
  if lv is null then raise exception 'Finish one flight first, then fleet chat unlocks.'; end if;
  if lv < public._chat_opt_v2('min_level', 3)::int and not adm then
    raise exception 'Fleet chat unlocks at pilot level %.', public._chat_opt_v2('min_level', 3)::int;
  end if;

  t   := public._chat_clean_v2(p_txt, maxlen);
  raw := public._chat_clean_v2(p_txt, maxlen, false);            -- the same text with its links left in, for the reject rules
  if length(t) < 1 then raise exception 'Nothing to send.'; end if;
  if t = '[link removed]' then raise exception 'Links are not allowed in fleet chat.'; end if;

  -- rejects first (checked with and without links stripped), then masks
  for r in select cb.pat, cb.act, cb.msg from public.chat_block_v2 cb order by (cb.act = 'reject') desc, cb.id loop
    if r.act = 'reject' then
      if t ~* r.pat or raw ~* r.pat then raise exception '%', coalesce(r.msg, 'That message was not sent.'); end if;
    elsif t ~* r.pat then
      t := regexp_replace(t, r.pat, '***', 'gi');
    end if;
  end loop;

  -- rate limits
  select max(created_at) into lastp from public.chat_v2 where user_id = me and kind = 'chat';
  if lastp is not null and lastp > now() - make_interval(secs => cd) then
    raise exception 'Slow down: % more second(s).', ceil(cd - extract(epoch from (now() - lastp)))::int;
  end if;
  select count(*) into n from public.chat_v2 where user_id = me and kind = 'chat' and created_at > now() - make_interval(secs => bs);
  if n >= bn then raise exception 'Too many messages at once. Give it a few seconds.'; end if;
  select count(*) into n from public.chat_v2 where user_id = me and kind = 'chat' and created_at > now() - interval '1 hour';
  if n >= hn then raise exception 'Hourly chat limit reached.'; end if;
  if exists (select 1 from public.chat_v2 where user_id = me and kind = 'chat' and txt = t and created_at > now() - interval '90 seconds') then
    raise exception 'You just said that.';
  end if;

  -- a callsign that trips the filter is shown as plain "Pilot"
  nm := coalesce(nullif(btrim(nm), ''), 'Pilot');
  if exists (select 1 from public.chat_block_v2 cb where nm ~* cb.pat) then nm := 'Pilot'; end if;
  ispro := exists (select 1 from public.pro_v2 p where p.user_id = me and p.pro_until > now());

  insert into public.chat_v2(user_id, kind, name, lvl, ship, pro, txt)
    values (me, 'chat', left(nm, 24), lv, sh, ispro, t) returning id into nid;

  -- housekeeping, amortised
  if (nid % 40) = 0 then
    delete from public.chat_v2 where created_at < now() - make_interval(days => public._chat_opt_v2('keep_days', 14)::int);
  end if;

  select to_jsonb(x) into res from
    (select id, user_id, kind, ev, name, lvl, ship, pro, txt, meta, created_at from public.chat_v2 where id = nid) x;
  return res;
end $$;

-- ---------------------------------------------------------------- read
-- rows newer than p_after (newest p_limit of them), ids hidden lately so clients can drop them,
-- and, on request, the caller's gate. Rows are ordered by time, then id: the one-off backfill of older
-- feed events was written after the first live lines, so its ids run later than its timestamps.
create or replace function public.chat_pull_v2(p_after bigint default 0, p_limit integer default 60, p_gate boolean default false)
returns jsonb language sql stable security definer set search_path to '' as $$
  select jsonb_build_object(
    'rows', coalesce((select jsonb_agg(to_jsonb(x) order by x.created_at, x.id) from (
        select m.id, m.user_id, m.kind, m.ev, m.name, m.lvl, m.ship, m.pro, m.txt, m.meta, m.created_at
        from public.chat_v2 m
        where not m.hidden and m.id > coalesce(p_after, 0)
          and (m.user_id is null or auth.uid() is null or not exists (
                select 1 from public.chat_mute_v2 u where u.user_id = auth.uid() and u.muted = m.user_id))
        order by m.created_at desc, m.id desc
        limit least(greatest(coalesce(p_limit, 60), 1), 120)) x), '[]'::jsonb),
    'gone', coalesce((select jsonb_agg(h.id) from public.chat_v2 h where h.hidden and h.hidden_at > now() - interval '6 hours'), '[]'::jsonb),
    'on', public._chat_opt_v2('enabled', 1) >= 1,
    'gate', case when p_gate then public.chat_gate_v2() end) $$;

-- ---------------------------------------------------------------- report, block, forget
create or replace function public.chat_report_v2(p_msg bigint, p_note text default '')
returns jsonb language plpgsql security definer set search_path to '' as $$
declare me uuid := auth.uid(); m record; n int; adm boolean; a record; fresh boolean := false;
        need int := public._chat_opt_v2('hide_reports', 2)::int;
begin
  if me is null then raise exception 'Sign in to report a message.'; end if;
  select * into m from public.chat_v2 where id = p_msg and kind = 'chat';
  if m.id is null then raise exception 'That message is gone.'; end if;
  if m.user_id = me then raise exception 'That is your own message.'; end if;
  if not exists (select 1 from public.lb_v2 l where l.user_id = me) then raise exception 'Finish one flight first.'; end if;
  select count(*) into n from public.chat_report_v2 where reporter = me and created_at > now() - interval '1 hour';
  if n >= public._chat_opt_v2('report_hourly', 10)::int then raise exception 'Too many reports. Try again later.'; end if;

  insert into public.chat_report_v2(msg_id, reporter, target, snap_name, snap_txt, note)
    values (p_msg, me, m.user_id, m.name, m.txt, left(coalesce(p_note, ''), 120))
    on conflict (msg_id, reporter) do nothing;
  fresh := found;

  adm := public._chat_isadmin_v2(me);
  select count(*) into n from public.chat_report_v2 where msg_id = p_msg;
  if adm or n >= need then
    update public.chat_v2 set hidden = true, hidden_at = now() where id = p_msg and not hidden;
  end if;

  -- moderators get the report in their Fleet Mail
  if fresh and not adm then
    begin
      for a in select user_id from public.chat_admin_v2 loop
        perform public.mail_send_v2(a.user_id, 'system', 'Chat report: ' || left(m.name, 24),
          '"' || left(m.txt, 180) || '" was reported' || case when n >= need then ' and is now hidden' else '' end
          || '. Open fleet chat to review it.', null);
      end loop;
    exception when others then null;
    end;
  end if;
  return jsonb_build_object('ok', true, 'hidden', adm or n >= need);
end $$;

create or replace function public.chat_mute_v2(p_target uuid, p_on boolean default true)
returns void language plpgsql security definer set search_path to '' as $$
begin
  if auth.uid() is null then raise exception 'Sign in first.'; end if;
  if p_target is null or p_target = auth.uid() then raise exception 'Bad target.'; end if;
  if coalesce(p_on, true) then
    if (select count(*) from public.chat_mute_v2 where user_id = auth.uid()) >= 200 then raise exception 'Block list is full.'; end if;
    insert into public.chat_mute_v2(user_id, muted) values (auth.uid(), p_target) on conflict do nothing;
  else
    delete from public.chat_mute_v2 where user_id = auth.uid() and muted = p_target;
  end if;
exception when foreign_key_violation then
  raise exception 'That pilot no longer exists.';
end $$;

-- erase everything I have said
create or replace function public.chat_forget_v2()
returns integer language plpgsql security definer set search_path to '' as $$
declare n int;
begin
  if auth.uid() is null then raise exception 'Sign in first.'; end if;
  delete from public.chat_v2 where user_id = auth.uid() and kind = 'chat';
  get diagnostics n = row_count;
  return n;
end $$;

-- ---------------------------------------------------------------- moderators
create or replace function public.chat_mod_v2(p_action text, p_msg bigint default null, p_uid uuid default null,
                                               p_hours integer default 24, p_note text default '')
returns jsonb language plpgsql security definer set search_path to '' as $$
declare me uuid := auth.uid(); tgt uuid := p_uid; t text; nid bigint;
begin
  if not public._chat_isadmin_v2(me) then raise exception 'Moderators only.'; end if;
  if tgt is null and p_msg is not null then select user_id into tgt from public.chat_v2 where id = p_msg; end if;

  if p_action = 'hide' then
    update public.chat_v2 set hidden = true, hidden_at = now() where id = p_msg;
    update public.chat_report_v2 set resolved = true where msg_id = p_msg;
  elsif p_action = 'unhide' then
    update public.chat_v2 set hidden = false, hidden_at = null where id = p_msg;
    update public.chat_report_v2 set resolved = true where msg_id = p_msg;
  elsif p_action = 'ban' then
    if tgt is null then raise exception 'No pilot to ban.'; end if;
    if public._chat_isadmin_v2(tgt) then raise exception 'That pilot is a moderator.'; end if;
    insert into public.chat_ban_v2(user_id, until, reason, by)
      values (tgt, case when coalesce(p_hours, 24) > 0 then now() + make_interval(hours => p_hours) end, left(coalesce(p_note, ''), 200), me)
      on conflict (user_id) do update set until = excluded.until, reason = excluded.reason, by = excluded.by, created_at = now();
    update public.chat_v2 set hidden = true, hidden_at = now()
      where user_id = tgt and kind = 'chat' and not hidden and created_at > now() - interval '24 hours';
    update public.chat_report_v2 set resolved = true where target = tgt;
  elsif p_action = 'unban' then
    delete from public.chat_ban_v2 where user_id = tgt;
  elsif p_action = 'resolve' then
    update public.chat_report_v2 set resolved = true where msg_id = p_msg;
  elsif p_action = 'say' then
    t := public._chat_clean_v2(p_note, 240, false);
    if length(t) < 1 then raise exception 'Nothing to send.'; end if;
    insert into public.chat_v2(user_id, kind, ev, name, txt) values (null, 'sys', 'announce', 'Fleet Command', t) returning id into nid;
    return jsonb_build_object('ok', true, 'id', nid);
  elsif p_action = 'queue' then
    return jsonb_build_object('ok', true,
      'reports', coalesce((select jsonb_agg(to_jsonb(q) order by q.last desc) from (
          select r.msg_id, max(r.target::text) as target, max(r.snap_name) as name, max(r.snap_txt) as txt,
                 count(*) as n, max(r.created_at) as last,
                 coalesce((select c.hidden from public.chat_v2 c where c.id = r.msg_id), true) as hidden
          from public.chat_report_v2 r where not r.resolved group by r.msg_id order by max(r.created_at) desc limit 50) q), '[]'::jsonb),
      'bans', coalesce((select jsonb_agg(jsonb_build_object('id', b.user_id, 'until', b.until, 'reason', b.reason,
                 'name', coalesce((select l.name from public.lb_v2 l where l.user_id = b.user_id), 'Pilot')))
               from public.chat_ban_v2 b where b.until is null or b.until > now()), '[]'::jsonb));
  else
    raise exception 'Unknown action.';
  end if;
  return jsonb_build_object('ok', true);
end $$;

-- ---------------------------------------------------------------- system lines from the galaxy feed
-- which feed events become a chat line, and the few fields the client needs to word it. null = no line.
create or replace function public._chat_feed_meta_v2(p_kind text, d jsonb)
returns jsonb language plpgsql immutable set search_path to '' as $$
declare f int; t int; h int;
begin
  if p_kind = 'level' then
    f := coalesce((d->>'from')::int, 0); t := coalesce((d->>'to')::int, 0);
    if (t / 5) <= (f / 5) then return null; end if;              -- only when a multiple of 5 is crossed
    return jsonb_build_object('to', t, 'ship', d->>'ship');
  elsif p_kind = 'capture' then
    h := coalesce((d->>'held')::int, 0);
    if (d->>'prev_id') is null and h <> 1 and h not in (5, 10, 15, 20, 25, 30, 40, 50, 60, 70) then return null; end if;
    return jsonb_build_object('tile', d->>'tile', 'held', h, 'ship', d->>'ship', 'power', d->'power',
                              'prev', left(d->>'prev_name', 24), 'steal', (d->>'prev_id') is not null);
  elsif p_kind = 'conquer' then return jsonb_build_object('world', d->>'world', 'count', d->'count', 'ship', d->>'ship');
  elsif p_kind = 'ship' then return jsonb_build_object('ships', d->'ships', 'count', d->'count');
  elsif p_kind = 'new_pilot' then return jsonb_build_object('ship', d->>'ship');
  elsif p_kind = 'loot' then return jsonb_build_object('rar', d->'rar');
  elsif p_kind in ('tier', 'singularity') then return jsonb_build_object('tier', d->'tier', 'ship', d->>'ship');
  elsif p_kind = 'breach_results' then return jsonb_build_object('day', d->>'day', 'n', d->'n', 'top', d->'top');
  elsif p_kind = 'breach_lead' then return jsonb_build_object('score', d->'score', 'prev', d->'prev', 'ship', d->>'ship');
  elsif p_kind = 'arena_rank' then return jsonb_build_object('rank', d->'rank', 'rating', d->'rating');
  elsif p_kind = 'wealth' then return jsonb_build_object('mark', d->'mark');
  elsif p_kind in ('titan_order', 'titan_launch') then return jsonb_build_object('ship', d->>'ship', 'ships', d->'ships', 'ready', d->>'ready');
  end if;
  return null;
exception when others then return null;
end $$;

create or replace function public.chat_on_feed_v2()
returns trigger language plpgsql security definer set search_path to '' as $$
declare m jsonb; uid uuid;
begin
  begin
    if public._chat_opt_v2('feed', 1) < 1 then return new; end if;
    m := public._chat_feed_meta_v2(new.kind, new.data);
    if m is null then return new; end if;
    select u.id into uid from auth.users u where u.id = new.user_id;
    insert into public.chat_v2(user_id, kind, ev, name, meta)
      values (uid, 'sys', new.kind, left(coalesce(nullif(btrim(new.name), ''), 'A pilot'), 24), m);
    if random() < 0.03 then
      delete from public.chat_v2 where created_at < now() - make_interval(days => public._chat_opt_v2('keep_days', 14)::int);
    end if;
  exception when others then null;                               -- chat must never block the feed
  end;
  return new;
end $$;

drop trigger if exists chat_on_feed on public.feed_v2_events;
create trigger chat_on_feed after insert on public.feed_v2_events
  for each row execute function public.chat_on_feed_v2();

create or replace function public.chat_on_news_v2()
returns trigger language plpgsql security definer set search_path to '' as $$
begin
  begin
    if public._chat_opt_v2('feed', 1) < 1 then return new; end if;
    insert into public.chat_v2(user_id, kind, ev, name, txt, meta)
      values (null, 'sys', 'news', 'Fleet Command', left(coalesce(new.title, ''), 120), jsonb_build_object('tag', new.tag));
  exception when others then null;
  end;
  return new;
end $$;

drop trigger if exists chat_on_news on public.news_v2;
create trigger chat_on_news after insert on public.news_v2
  for each row execute function public.chat_on_news_v2();

-- ---------------------------------------------------------------- who may call what
revoke execute on function
  public._chat_opt_v2(text, numeric), public._chat_clean_v2(text, integer, boolean), public._chat_isadmin_v2(uuid),
  public._chat_feed_meta_v2(text, jsonb), public.chat_on_feed_v2(), public.chat_on_news_v2(),
  public.chat_gate_v2(), public.chat_post_v2(text), public.chat_pull_v2(bigint, integer, boolean),
  public.chat_report_v2(bigint, text), public.chat_mute_v2(uuid, boolean), public.chat_forget_v2(),
  public.chat_mod_v2(text, bigint, uuid, integer, text)
  from public, anon, authenticated;
grant execute on function public.chat_pull_v2(bigint, integer, boolean) to anon, authenticated;
grant execute on function public.chat_gate_v2() to anon, authenticated;
grant execute on function public.chat_post_v2(text), public.chat_report_v2(bigint, text),
  public.chat_mute_v2(uuid, boolean), public.chat_forget_v2(), public.chat_mod_v2(text, bigint, uuid, integer, text)
  to authenticated;

-- ---------------------------------------------------------------- one-off: recent feed events as the first lines
-- (run once when the feature was installed; safe to run again, it skips lines that already exist)
insert into public.chat_v2(created_at, user_id, kind, ev, name, meta)
select e.created_at, (select u.id from auth.users u where u.id = e.user_id), 'sys', e.kind,
       left(coalesce(nullif(btrim(e.name), ''), 'A pilot'), 24), public._chat_feed_meta_v2(e.kind, e.data)
from public.feed_v2_events e
where e.created_at > now() - interval '7 days'
  and public._chat_feed_meta_v2(e.kind, e.data) is not null
  and not exists (select 1 from public.chat_v2 c where c.kind = 'sys' and c.ev = e.kind
                    and c.created_at between e.created_at - interval '5 seconds' and e.created_at + interval '5 seconds'
                    and c.name = left(coalesce(nullif(btrim(e.name), ''), 'A pilot'), 24))
order by e.id;
