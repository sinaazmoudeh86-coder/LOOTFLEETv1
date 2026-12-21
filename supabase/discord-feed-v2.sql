-- Loot Fleet 1.5 · Discord feed v2: database side
-- Events are written by triggers the moment they happen (no snapshot diffing),
-- and the discord-feed-v2 Edge Function drains the queue once a minute.
-- Safe to re-run.

create table if not exists public.feed_v2_events (
  id         bigserial primary key,
  kind       text not null,
  user_id    uuid,
  name       text,
  data       jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now(),
  posted_at  timestamptz
);
create index if not exists feed_v2_events_unposted on public.feed_v2_events (id) where posted_at is null;
alter table public.feed_v2_events enable row level security;   -- no policies: service role only

create table if not exists public.feed_v2_state (
  k text primary key,
  v jsonb not null default '{}'::jsonb,
  updated_at timestamptz not null default now()
);
alter table public.feed_v2_state enable row level security;

create or replace function public.feed_v2_name(p uuid) returns text
language sql stable security definer set search_path = public as $$
  select coalesce((select name from public.lb_v2 where user_id = p), 'A pilot')
$$;

-- ---- territory: every change of hands -------------------------------------------
create or replace function public.feed_v2_on_territory() returns trigger
language plpgsql security definer set search_path = public as $$
declare held int;
begin
  if tg_op = 'UPDATE' and old.owner_id = new.owner_id then return new; end if;
  select count(*) into held from public.territory_v2 where owner_id = new.owner_id;
  insert into public.feed_v2_events(kind, user_id, name, data) values (
    'capture', new.owner_id, new.owner_name,
    jsonb_build_object('tile', new.tile_id, 'ship', new.ship, 'power', new.power, 'held', held,
      'prev_id', case when tg_op = 'UPDATE' then old.owner_id end,
      'prev_name', case when tg_op = 'UPDATE' then old.owner_name end));
  return new;
end $$;
drop trigger if exists feed_v2_territory on public.territory_v2;
create trigger feed_v2_territory after insert or update of owner_id on public.territory_v2
  for each row execute function public.feed_v2_on_territory();

-- ---- saves: campaign, tiers, level, loot, hangar -----------------------------------
create or replace function public.feed_v2_save_facts(d jsonb) returns jsonb
language sql immutable as $$
  select jsonb_build_object(
    'lvl',   least(coalesce((d->>'lvl')::int, 1), 1000),
    'ct',    least(coalesce((d->>'ctMax')::int, 1), 50),
    'sing',  coalesce((d->'camp'->>'singularity')::int, 0) >= 3,
    'conq',  (select coalesce(jsonb_agg(k order by k), '[]'::jsonb) from jsonb_each_text(coalesce(d->'camp','{}'::jsonb)) as e(k,v) where v ~ '^\d+$' and v::int >= 3),
    'rar',   (select coalesce(max(k::int), -1) from jsonb_each_text(coalesce(d->'lseen','{}'::jsonb)) as e(k,v) where k ~ '^\d$' and v ~ '^\d+$' and v::int > 0),
    'fleet', (select coalesce(jsonb_agg(k order by k), '[]'::jsonb) from jsonb_object_keys(case when jsonb_typeof(d->'fleet') = 'object' then d->'fleet' else '{}'::jsonb end) as k),
    'ship',  left(coalesce(d->>'ship', 'razor'), 24))
$$;

create or replace function public.feed_v2_on_save() returns trigger
language plpgsql security definer set search_path = public as $$
declare a jsonb; b jsonb; nm text; w text; newships jsonb;
begin
  b := public.feed_v2_save_facts(new.data);
  nm := public.feed_v2_name(new.user_id);
  if tg_op = 'INSERT' then
    insert into public.feed_v2_events(kind, user_id, name, data) values ('new_pilot', new.user_id, nm, b);
    return new;
  end if;
  a := public.feed_v2_save_facts(old.data);
  -- worlds conquered
  for w in select jsonb_array_elements_text(b->'conq') except select jsonb_array_elements_text(a->'conq') loop
    if w = 'singularity' then
      insert into public.feed_v2_events(kind, user_id, name, data) values ('singularity', new.user_id, nm, jsonb_build_object('tier', (a->>'ct')::int, 'ship', b->>'ship', 'lvl', b->'lvl'));
    else
      insert into public.feed_v2_events(kind, user_id, name, data) values ('conquer', new.user_id, nm, jsonb_build_object('world', w, 'count', jsonb_array_length(b->'conq'), 'ship', b->>'ship'));
    end if;
  end loop;
  if (b->>'ct')::int > (a->>'ct')::int then
    insert into public.feed_v2_events(kind, user_id, name, data) values ('tier', new.user_id, nm, jsonb_build_object('tier', (b->>'ct')::int, 'ship', b->>'ship'));
  end if;
  if (b->>'lvl')::int > (a->>'lvl')::int then
    insert into public.feed_v2_events(kind, user_id, name, data) values ('level', new.user_id, nm, jsonb_build_object('from', (a->>'lvl')::int, 'to', (b->>'lvl')::int, 'ship', b->>'ship'));
  end if;
  if (b->>'rar')::int > (a->>'rar')::int and (b->>'rar')::int >= 5 then
    insert into public.feed_v2_events(kind, user_id, name, data) values ('loot', new.user_id, nm, jsonb_build_object('rar', (b->>'rar')::int, 'ship', b->>'ship'));
  end if;
  select coalesce(jsonb_agg(x), '[]'::jsonb) into newships from (select jsonb_array_elements_text(b->'fleet') x except select jsonb_array_elements_text(a->'fleet')) s;
  if jsonb_array_length(newships) between 1 and 3 then
    insert into public.feed_v2_events(kind, user_id, name, data) values ('ship', new.user_id, nm, jsonb_build_object('ships', newships, 'count', jsonb_array_length(b->'fleet')));
  end if;
  return new;
exception when others then
  return new;   -- the feed must never block a save
end $$;
drop trigger if exists feed_v2_saves on public.saves_v2;
create trigger feed_v2_saves after insert or update of data on public.saves_v2
  for each row execute function public.feed_v2_on_save();

-- ---- digest numbers for the daily report and the galaxy sitrep -----------------------
create or replace function public.feed_v2_stats(p_hours int default 24) returns jsonb
language sql stable security definer set search_path = public, auth as $$
  select jsonb_build_object(
    'new_accounts', (select count(*) from auth.users where created_at > now() - make_interval(hours => p_hours)),
    'pilots',       (select count(*) from public.lb_v2),
    'captures',     (select count(*) from public.feed_v2_events where kind = 'capture' and created_at > now() - make_interval(hours => p_hours)),
    'steals',       (select count(*) from public.feed_v2_events where kind = 'capture' and data->>'prev_id' is not null and created_at > now() - make_interval(hours => p_hours)),
    'conquests',    (select count(*) from public.feed_v2_events where kind in ('conquer','singularity') and created_at > now() - make_interval(hours => p_hours)),
    'held_total',   (select count(*) from public.territory_v2),
    'shields_down_1h', (select count(*) from public.territory_v2 where cooldown_until between now() and now() + interval '1 hour'),
    'top_power',    (select coalesce(jsonb_agg(t), '[]'::jsonb) from (select name, power, lvl, ship from public.lb_v2 order by power desc limit 5) t),
    'top_land',     (select coalesce(jsonb_agg(t), '[]'::jsonb) from (select max(owner_name) as name, count(*) as held from public.territory_v2 group by owner_id order by count(*) desc limit 5) t),
    'top_lvl',      (select coalesce(jsonb_agg(t), '[]'::jsonb) from (select name, lvl from public.lb_v2 order by lvl desc, power desc limit 3) t))
$$;
revoke all on function public.feed_v2_stats(int) from public, anon, authenticated;
revoke all on function public.feed_v2_name(uuid) from public, anon, authenticated;
revoke all on function public.feed_v2_on_save() from public, anon, authenticated;
revoke all on function public.feed_v2_on_territory() from public, anon, authenticated;
