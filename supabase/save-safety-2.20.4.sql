-- 2.20.4 save safety. NOT APPLIED YET: waiting for Sina's go-ahead (migration name save_safety_2_20_4)
-- saves_hist_v2: earlier copies of every pilot's save, so a bad save can always be undone.
--   A copy is kept at most every 30 minutes, and always when a save would lower the pilot's level.
--   Kept: everything for 3 days, then one a day for 30 days. Deleting an account removes its copies.
-- save2_push: refuses a save whose level AND overall progress are below the stored one (levels never go down in the game).
--   It answers as a conflict with the stored save, so every client, including older app builds, loads the good save again.
-- Restore: select save_restore_v2('<user id>', <saves_hist_v2.id>);   (server side only)
create table if not exists public.saves_hist_v2(
  id bigint generated always as identity primary key,
  user_id uuid not null references auth.users(id) on delete cascade,
  at timestamptz not null default now(), saved_at timestamptz, rev bigint, lvl int, why text not null default 'timer', data jsonb not null);
create index if not exists saves_hist_v2_user_at on public.saves_hist_v2(user_id, at desc);
alter table public.saves_hist_v2 enable row level security;
revoke all on public.saves_hist_v2 from anon, authenticated;

create or replace function public.save_num_v2(d jsonb, k text) returns numeric language sql immutable set search_path='' as
$$ select case when jsonb_typeof(d->k)='number' then (d->>k)::numeric else 0 end $$;
create or replace function public.save_weight_v2(d jsonb) returns numeric language sql immutable set search_path='' as
$$ select greatest(1,public.save_num_v2(d,'lvl'))*1000000+public.save_num_v2(d,'xp')+public.save_num_v2(coalesce(d->'st','{}'::jsonb),'runs')*50+public.save_num_v2(d,'cr')*0.01 $$;

create or replace function public.saves_hist_keep_v2() returns trigger language plpgsql security definer set search_path='' as $$
declare drop_ boolean;
begin
  if tg_op='DELETE' then delete from public.saves_hist_v2 where user_id=old.user_id; return old; end if;
  if old.data is null or old.data='{}'::jsonb or old.data=new.data then return new; end if;
  drop_ := public.save_num_v2(new.data,'lvl') < public.save_num_v2(old.data,'lvl');
  if drop_ or not exists(select 1 from public.saves_hist_v2 where user_id=old.user_id and at>now()-interval '30 minutes') then
    insert into public.saves_hist_v2(user_id,saved_at,rev,lvl,why,data)
    values(old.user_id,old.updated_at,old.rev,public.save_num_v2(old.data,'lvl')::int,case when drop_ then 'level drop' else 'timer' end,old.data);
  end if;
  return new;
end $$;
drop trigger if exists saves_hist_keep on public.saves_v2;
create trigger saves_hist_keep after update of data or delete on public.saves_v2 for each row execute function public.saves_hist_keep_v2();

create or replace function public.saves_hist_prune_v2() returns void language sql security definer set search_path='' as $$
  delete from public.saves_hist_v2 h where h.at<now()-interval '30 days' or (h.at<now()-interval '3 days' and h.why='timer'
    and exists(select 1 from public.saves_hist_v2 n where n.user_id=h.user_id and n.why='timer' and n.at::date=h.at::date and n.id>h.id)) $$;

create or replace function public.save_restore_v2(p_user uuid,p_hist bigint) returns jsonb language plpgsql security definer set search_path='' as $$
declare h public.saves_hist_v2; r bigint;
begin
  select * into h from public.saves_hist_v2 where id=p_hist and user_id=p_user;
  if not found then raise exception 'no such copy for this pilot'; end if;
  insert into public.saves_hist_v2(user_id,saved_at,rev,lvl,why,data) select user_id,updated_at,rev,public.save_num_v2(data,'lvl')::int,'before restore',data from public.saves_v2 where user_id=p_user;
  update public.saves_v2 set data=h.data, rev=rev+1, updated_at=now() where user_id=p_user returning rev into r;
  return jsonb_build_object('ok',true,'rev',r,'lvl',h.lvl);
end $$;
revoke all on function public.save_restore_v2(uuid,bigint), public.saves_hist_prune_v2(), public.saves_hist_keep_v2() from public, anon, authenticated;

create or replace function public.save2_push(p_rev bigint, p_data jsonb, p_sid text default null) returns jsonb language plpgsql set search_path to 'public' as $function$
declare cur public.saves_v2; s public.session_v2;
begin
  if auth.uid() is null then return jsonb_build_object('ok', false, 'error', 'not signed in'); end if;
  if pg_column_size(p_data) > 600000 then return jsonb_build_object('ok', false, 'error', 'save too large'); end if;
  -- one active copy per pilot: a copy that has been replaced may not write
  if p_sid is not null then
    select * into s from public.session_v2 where user_id = auth.uid();
    if found and s.sid <> p_sid then return jsonb_build_object('ok', false, 'session', true, 'dev', s.dev); end if;
  end if;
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
  -- progress never goes backwards: hand the stored save back instead of overwriting it with a lesser one
  if public.save_num_v2(p_data,'lvl') < public.save_num_v2(cur.data,'lvl') and public.save_weight_v2(p_data) < public.save_weight_v2(cur.data) then
    return jsonb_build_object('ok', false, 'conflict', true, 'regress', true, 'rev', cur.rev, 'data', cur.data);
  end if;
  update public.saves_v2 set data = p_data, rev = cur.rev + 1, updated_at = now() where user_id = auth.uid();
  return jsonb_build_object('ok', true, 'rev', cur.rev + 1);
end $function$;

select cron.schedule('saves-hist-prune-v2','23 9 * * *','select public.saves_hist_prune_v2()');
-- first copy of everyone, now
insert into public.saves_hist_v2(user_id,saved_at,rev,lvl,why,data)
  select user_id,updated_at,rev,public.save_num_v2(data,'lvl')::int,'first copy',data from public.saves_v2 where data<>'{}'::jsonb;
