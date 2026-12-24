-- Loot Fleet 2.10.2 · error reports from the web game.
-- The game sends what broke (error text, source, build, browser type). No account id and no IP are stored.
-- One row per distinct error per day with a counter, capped per day, kept 30 days. Safe to re-run.

create table if not exists public.client_err_v2 (
  day      date        not null default (now() at time zone 'utc')::date,
  sig      text        not null,
  v        text        not null default '',
  plat     text        not null default '',
  msg      text        not null,
  src      text        not null default '',
  ln       int         not null default 0,
  col      int         not null default 0,
  stack    text        not null default '',
  ua       text        not null default '',
  n        int         not null default 1,
  first_at timestamptz not null default now(),
  last_at  timestamptz not null default now(),
  primary key (day, sig)
);
alter table public.client_err_v2 enable row level security;   -- no policies: only the function below writes, nobody reads through the API
revoke all on public.client_err_v2 from anon, authenticated;

create or replace function public.client_err_add_v2(
  p_v text, p_plat text, p_msg text, p_src text, p_ln int, p_col int, p_stack text, p_ua text
) returns void
language plpgsql security definer set search_path = '' as $$
declare
  d date := (now() at time zone 'utc')::date;
  s text; c int;
begin
  if p_msg is null or length(btrim(p_msg)) = 0 then return; end if;
  p_v := left(coalesce(p_v, ''), 16);        p_plat := left(coalesce(p_plat, ''), 16);
  p_msg := left(p_msg, 300);                 p_src := left(coalesce(p_src, ''), 200);
  p_stack := left(coalesce(p_stack, ''), 1500); p_ua := left(coalesce(p_ua, ''), 220);
  p_ln := greatest(0, least(coalesce(p_ln, 0), 9999999)); p_col := greatest(0, least(coalesce(p_col, 0), 9999999));
  s := md5(p_v || '|' || p_plat || '|' || p_msg || '|' || p_src || '|' || p_ln::text);
  update public.client_err_v2 set n = least(n + 1, 2000000000), last_at = now() where day = d and sig = s;
  if found then return; end if;
  select count(*) into c from public.client_err_v2 where day = d;
  if c >= 400 then return; end if;                                   -- at most 400 distinct errors a day
  insert into public.client_err_v2 (day, sig, v, plat, msg, src, ln, col, stack, ua)
  values (d, s, p_v, p_plat, p_msg, p_src, p_ln, p_col, p_stack, p_ua)
  on conflict (day, sig) do update set n = least(public.client_err_v2.n + 1, 2000000000), last_at = now();
  if random() < 0.02 then delete from public.client_err_v2 where day < d - 30; end if;
exception when others then null;                                      -- a report must never raise
end $$;

revoke all on function public.client_err_add_v2(text, text, text, text, int, int, text, text) from public;
grant execute on function public.client_err_add_v2(text, text, text, text, int, int, text, text) to anon, authenticated;
