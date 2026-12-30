-- CAPITOL CITY (2.20.0): one city per pilot, four states, a 48-hour window to win it back, the Titan Forge and the Imperion.
-- Everything that has a clock or that another pilot can take lives here, never in the save. Credits are still kept in the save, so a
-- price is checked against the last saved balance and the game takes it off after the call succeeds (as with the Pro Titans).
-- States: building (24 h, cannot be attacked) > standing > occupied (48 h, only the owner can attack) > destroyed (or back to standing).
create table if not exists public.cap_city_v2(
  owner_id uuid primary key references auth.users(id) on delete cascade,
  owner_name text not null default 'Pilot', tile_id text not null, sys_name text not null default '',
  state text not null check (state in ('building','standing','occupied','destroyed')),
  founded_at timestamptz not null default now(), ready_at timestamptz not null, up_at timestamptz,
  holder_id uuid references auth.users(id) on delete set null, holder_name text, taken_at timestamptz, deadline timestamptz, warned int not null default 99,
  shield_until timestamptz not null default now(), siege_until timestamptz, siege_by text,
  bounty_paid boolean not null default false, parts int not null default 0, rebuilt int not null default 0, updated_at timestamptz not null default now());
create unique index if not exists cap_city_v2_tile on public.cap_city_v2(tile_id) where state<>'destroyed';
create index if not exists cap_city_v2_holder on public.cap_city_v2(holder_id);
create table if not exists public.cap_forge_v2(
  user_id uuid primary key references auth.users(id) on delete cascade, comps jsonb not null default '{}'::jsonb, launched_at timestamptz, updated_at timestamptz not null default now());
create table if not exists public.cap_job_v2(
  id bigint generated always as identity primary key, user_id uuid not null references auth.users(id) on delete cascade,
  comp text not null, started_at timestamptz not null default now(), ready_at timestamptz not null);
create index if not exists cap_job_v2_user on public.cap_job_v2(user_id);
create table if not exists public.cap_assault_v2(
  id uuid primary key default gen_random_uuid(), attacker uuid not null references auth.users(id) on delete cascade,
  city uuid not null references auth.users(id) on delete cascade, retake boolean not null default false,
  at timestamptz not null default now(), done_at timestamptz, won boolean, stage int);
create index if not exists cap_assault_v2_att on public.cap_assault_v2(attacker,at desc);
create index if not exists cap_assault_v2_city on public.cap_assault_v2(city);
alter table public.cap_city_v2 enable row level security;
alter table public.cap_forge_v2 enable row level security;
alter table public.cap_job_v2 enable row level security;
alter table public.cap_assault_v2 enable row level security;
drop policy if exists cap_city_read on public.cap_city_v2;
create policy cap_city_read on public.cap_city_v2 for select to authenticated using (true); -- cities are public, like the systems on the map
revoke all on public.cap_city_v2, public.cap_forge_v2, public.cap_job_v2, public.cap_assault_v2 from anon, authenticated;
grant select on public.cap_city_v2 to authenticated;

create or replace function public.cap_comps_v2() returns text[] language sql immutable set search_path='' as
$$ select array['keel','drive','core','plate','hangar','lens','bridge','aegis','crown','seal'] $$;
create or replace function public.cap_near_v2(a text,b text) returns boolean language sql immutable set search_path='' as
$$ select greatest(abs(split_part(a,',',1)::int-split_part(b,',',1)::int),abs(split_part(a,',',2)::int-split_part(b,',',2)::int),
  abs(split_part(a,',',1)::int+split_part(a,',',2)::int-split_part(b,',',1)::int-split_part(b,',',2)::int))=1 $$;
create or replace function public.cap_cr_v2(u uuid) returns numeric language sql stable security definer set search_path='' as
$$ select case when jsonb_typeof(data->'cr')='number' then (data->>'cr')::numeric else 0 end from public.saves_v2 where user_id=u $$;
create or replace function public.cap_ev_v2(k text,u uuid,n text,d jsonb) returns void language sql security definer set search_path='' as
$$ insert into public.feed_v2_events(kind,user_id,name,data) values(k,u,n,d) $$;

-- finished forge work moves into the pilot's stock; nothing finishes while the city is not standing
create or replace function public.cap_collect_v2(u uuid) returns void language plpgsql security definer set search_path='' as $$
declare c public.cap_city_v2; j record; f jsonb; n0 int; n1 int; k text;
begin
  select * into c from public.cap_city_v2 where owner_id=u for update;
  if not found or c.state<>'standing' then return; end if;
  insert into public.cap_forge_v2(user_id) values(u) on conflict do nothing;
  select comps into f from public.cap_forge_v2 where user_id=u for update;
  select coalesce(sum(value::int),0) into n0 from jsonb_each_text(f);
  n1:=n0;
  for j in delete from public.cap_job_v2 where user_id=u and ready_at<=now() returning comp loop
    f:=jsonb_set(f,array[j.comp],to_jsonb(least(25,coalesce((f->>j.comp)::int,0)+1))); n1:=n1+1;
  end loop;
  if n1=n0 then return; end if;
  update public.cap_forge_v2 set comps=f, updated_at=now() where user_id=u;
  update public.cap_city_v2 set parts=n1, updated_at=now() where owner_id=u;
  if n1/25>n0/25 then
    perform public.cap_ev_v2('cap_parts',u,c.owner_name,jsonb_build_object('parts',(n1/25)*25,'tile',c.tile_id,'sys',c.sys_name));
  end if;
  if not exists(select 1 from public.cap_job_v2 where user_id=u) then
    perform public.mail_send_v2(u,'titan','⚒ The Titan Forge is idle','Every line in your Capitol has finished. You hold '||n1||' of 250 Imperion components. Open the Forge to start the next set.',null);
  end if;
end $$;

create or replace function public.cap_state_v2() returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid:=auth.uid(); f public.cap_forge_v2;
begin
  if u is null then return null; end if;
  if exists(select 1 from public.cap_job_v2 where user_id=u and ready_at<=now()) then perform public.cap_collect_v2(u); end if;
  select * into f from public.cap_forge_v2 where user_id=u;
  return jsonb_build_object('now',now(),
    'cities',coalesce((select jsonb_agg(to_jsonb(c)-'bounty_paid'-'warned'-'updated_at') from public.cap_city_v2 c where c.state<>'destroyed' or c.owner_id=u),'[]'::jsonb),
    'comps',coalesce(f.comps,'{}'::jsonb),'ship',f.launched_at,
    'jobs',coalesce((select jsonb_agg(jsonb_build_object('id',id,'comp',comp,'at',started_at,'ready',ready_at) order by ready_at) from public.cap_job_v2 where user_id=u),'[]'::jsonb),
    'tries',coalesce((select jsonb_object_agg(city,t) from (select city,max(at+case when retake then interval '1 hour' else interval '4 hours' end) t from public.cap_assault_v2 where attacker=u and at>now()-interval '4 hours' group by city) x),'{}'::jsonb),
    'breakers',coalesce((select jsonb_object_agg(attacker,n) from (select attacker,count(distinct city) n from public.cap_assault_v2 where won and not retake group by attacker) y),'{}'::jsonb));
end $$;

create or replace function public.cap_found_v2(p_tile text,p_name text,p_sys text) returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid:=auth.uid(); t public.territory_v2; c public.cap_city_v2; nm text:=left(coalesce(nullif(btrim(p_name),''),'Pilot'),24); sy text:=left(regexp_replace(coalesce(p_sys,''),'[^A-Za-z ]','','g'),24);
begin
  if u is null then raise exception 'Sign in to found a Capitol City.'; end if;
  if p_tile=any(array['-11,3','-8,-2','-7,1','-5,0','-1,-2','-1,-1','2,-9','2,6','3,-4','6,-1','12,-7']) then raise exception 'A natural citadel has no room for a Capitol.'; end if;
  select * into t from public.territory_v2 where tile_id=p_tile for update;
  if not found or t.owner_id<>u then raise exception 'You do not hold this system.'; end if;
  if t.citadel_lv<5 then raise exception 'Raise the citadel here to rank 5 first.'; end if;
  select * into c from public.cap_city_v2 where owner_id=u for update;
  if found and c.state<>'destroyed' then raise exception 'You already have a Capitol City.'; end if;
  if coalesce(public.cap_cr_v2(u),0)<25000000 then raise exception 'A Capitol costs 25M credits.'; end if;
  insert into public.cap_city_v2(owner_id,owner_name,tile_id,sys_name,state,founded_at,ready_at) values(u,nm,p_tile,sy,'building',now(),now()+interval '24 hours')
  on conflict(owner_id) do update set owner_name=excluded.owner_name,tile_id=excluded.tile_id,sys_name=excluded.sys_name,state='building',founded_at=now(),ready_at=excluded.ready_at,up_at=null,
    holder_id=null,holder_name=null,taken_at=null,deadline=null,warned=99,shield_until=now(),siege_until=null,siege_by=null,bounty_paid=false,rebuilt=public.cap_city_v2.rebuilt+1,updated_at=now();
  insert into public.cap_forge_v2(user_id) values(u) on conflict do nothing;
  perform public.cap_ev_v2('cap_found',u,nm,jsonb_build_object('tile',p_tile,'sys',sy,'ready',now()+interval '24 hours'));
  return public.cap_state_v2();
end $$;

create or replace function public.cap_assault_begin_v2(p_tile text,p_name text) returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid:=auth.uid(); c public.cap_city_v2; t public.territory_v2; nm text:=left(coalesce(nullif(btrim(p_name),''),'Pilot'),24); re boolean; nx timestamptz; aid uuid;
begin
  if u is null then raise exception 'Sign in to lay siege.'; end if;
  select * into c from public.cap_city_v2 where tile_id=p_tile and state<>'destroyed' for update;
  if not found then raise exception 'There is no Capitol here any more.'; end if;
  if c.state='building' then raise exception 'This Capitol is still being built. It cannot be attacked.'; end if;
  re:=c.state='occupied';
  if re and c.owner_id<>u then raise exception 'Only % can fight for this city now.',c.owner_name; end if;
  if not re then
    if c.owner_id=u then raise exception 'This is your own city.'; end if;
    if c.shield_until>now() then raise exception 'The city shield is still up.'; end if;
    if not exists(select 1 from public.territory_v2 n where n.owner_id=u and public.cap_near_v2(n.tile_id,p_tile)) then raise exception 'You must hold a neighboring system to attack a Capitol.'; end if;
  end if;
  if re and c.deadline<=now() then raise exception 'The 48 hours are over.'; end if;
  select max(at)+case when re then interval '1 hour' else interval '4 hours' end into nx from public.cap_assault_v2 where attacker=u and city=c.owner_id and retake=re;
  if nx>now() then raise exception 'Your fleet is regrouping. Try again in % minutes.',ceil(extract(epoch from nx-now())/60)::int; end if;
  select * into t from public.territory_v2 where tile_id=p_tile;
  insert into public.cap_assault_v2(attacker,city,retake) values(u,c.owner_id,re) returning id into aid;
  update public.cap_city_v2 set siege_until=now()+interval '12 minutes',siege_by=nm,updated_at=now() where owner_id=c.owner_id;
  perform public.cap_ev_v2('cap_assault',u,nm,jsonb_build_object('tile',p_tile,'sys',c.sys_name,'owner',c.owner_name,'holder',c.holder_name,'retake',re));
  if not re then perform public.mail_send_v2(c.owner_id,'war','🚨 Your Capitol is under siege',nm||' is storming your Capitol City in '||c.sys_name||' right now. Your garrison and a copy of your flagship are fighting back.',null);
  elsif c.holder_id is not null then perform public.mail_send_v2(c.holder_id,'war','🚨 '||c.owner_name||' is coming for the Capitol',c.owner_name||' is fighting to win back the city you occupy in '||c.sys_name||'.',null); end if;
  return jsonb_build_object('id',aid,'retake',re,'def',jsonb_build_object('name',t.owner_name,'power',t.power,'ship',t.ship,'build',t.build));
end $$;

create or replace function public.cap_assault_end_v2(p_id uuid,p_win boolean,p_stage int,p_name text,p_power int,p_ship text,p_build jsonb) returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid:=auth.uid(); a public.cap_assault_v2; c public.cap_city_v2; nm text:=left(coalesce(nullif(btrim(p_name),''),'Pilot'),24); v_won boolean; b jsonb;
begin
  select * into a from public.cap_assault_v2 where id=p_id and attacker=u for update;
  if u is null or not found then raise exception 'Unknown assault.'; end if;
  if a.done_at is not null then return jsonb_build_object('ok',false,'why','done'); end if;
  select * into c from public.cap_city_v2 where owner_id=a.city for update;
  -- a strong ship really can win in 12 seconds, so the floor only stops instant claims (the game waits for it); a stale siege no longer counts
  v_won:=coalesce(p_win,false) and now()-a.at between interval '5 seconds' and interval '60 minutes';
  update public.cap_assault_v2 set done_at=now(),won=v_won,stage=greatest(1,least(3,coalesce(p_stage,1))) where id=p_id;
  if not found then return jsonb_build_object('ok',false); end if;
  if c.state='destroyed' or (a.retake and c.state<>'occupied') or (not a.retake and (c.state<>'standing' or c.shield_until>now())) then update public.cap_assault_v2 set won=false where id=p_id; return jsonb_build_object('ok',false,'why','changed'); end if;
  if not exists(select 1 from public.cap_assault_v2 where city=a.city and done_at is null and at>now()-interval '12 minutes') then update public.cap_city_v2 set siege_until=null,siege_by=null where owner_id=a.city; end if;
  if not v_won then
    perform public.cap_ev_v2('cap_repelled',u,nm,jsonb_build_object('tile',c.tile_id,'sys',c.sys_name,'owner',c.owner_name,'holder',c.holder_name,'retake',a.retake,'stage',greatest(1,least(3,coalesce(p_stage,1)))));
    if not a.retake then perform public.mail_send_v2(c.owner_id,'war','🛡 Your Capitol held',nm||' stormed your Capitol City and was thrown back at stage '||greatest(1,least(3,coalesce(p_stage,1)))||' of 3.',null); end if;
    return jsonb_build_object('ok',true,'won',false);
  end if;
  b:=case when jsonb_typeof(p_build)='object' and octet_length(p_build::text)<=2000 then p_build end;
  perform set_config('lf.cap','1',true); -- the ordinary "system taken" post, mail and push stay quiet: the city has its own
  insert into public.territory_v2(tile_id,owner_id,owner_name,cooldown_until,citadel_lv,power,ship,build,captured_at,updated_at)
    values(c.tile_id,u,nm,now()+interval '24 hours',5,greatest(0,least(coalesce(p_power,0),10000000)),left(coalesce(p_ship,'razor'),24),b,now(),now())
  on conflict(tile_id) do update set owner_id=excluded.owner_id,owner_name=excluded.owner_name,cooldown_until=excluded.cooldown_until,citadel_lv=5,power=excluded.power,ship=excluded.ship,build=excluded.build,captured_at=now(),updated_at=now();
  perform set_config('lf.cap','0',true);
  if a.retake then
    update public.cap_job_v2 set ready_at=ready_at+(now()-c.taken_at) where user_id=c.owner_id; -- the Forge stood still while the city was held
    update public.cap_city_v2 set state='standing',up_at=now(),holder_id=null,holder_name=null,taken_at=null,deadline=null,warned=99,shield_until=now()+interval '24 hours',siege_until=null,siege_by=null,updated_at=now() where owner_id=c.owner_id;
    perform public.cap_ev_v2('cap_retaken',u,nm,jsonb_build_object('tile',c.tile_id,'sys',c.sys_name,'owner',c.owner_name,'holder',c.holder_name,'ship',p_ship));
    if c.holder_id is not null then perform public.mail_send_v2(c.holder_id,'war','⚔ '||c.owner_name||' won the Capitol back',c.owner_name||' broke your occupation of the city in '||c.sys_name||'. It is shielded for 24 hours.',null); end if;
    return jsonb_build_object('ok',true,'won',true,'retake',true);
  end if;
  perform public.cap_collect_v2(c.owner_id);
  update public.cap_city_v2 set state='occupied',holder_id=u,holder_name=nm,taken_at=now(),deadline=now()+interval '48 hours',warned=48,siege_until=null,siege_by=null,bounty_paid=true,updated_at=now() where owner_id=c.owner_id;
  perform public.cap_ev_v2('cap_taken',u,nm,jsonb_build_object('tile',c.tile_id,'sys',c.sys_name,'owner',c.owner_name,'ship',p_ship,'deadline',now()+interval '48 hours'));
  perform public.mail_send_v2(c.owner_id,'war','🔥 Your Capitol has fallen',nm||' captured your Capitol City in '||c.sys_name||'. You have 48 hours to win it back, or the city and every super titan component in it are gone for good. Income and the Forge are stopped until then.',null);
  if not c.bounty_paid then -- once per founding, and far below the 25M price, so a second account cannot farm it
    perform public.mail_send_v2(u,'reward','🏆 City Breaker','You stormed '||c.owner_name||'''s Capitol City. Here is the 5M bounty, and the City Breaker title is yours.','{"cr":5000000}'::jsonb);
  end if;
  return jsonb_build_object('ok',true,'won',true,'bounty',not c.bounty_paid);
end $$;

create or replace function public.cap_forge_start_v2(p_comp text) returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid:=auth.uid(); c public.cap_city_v2; f public.cap_forge_v2; n int;
begin
  if u is null then raise exception 'Sign in first.'; end if;
  if not p_comp=any(public.cap_comps_v2()) then raise exception 'Unknown component.'; end if;
  perform public.cap_collect_v2(u);
  select * into c from public.cap_city_v2 where owner_id=u for update;
  if not found or c.state<>'standing' then raise exception 'The Forge only runs while your Capitol stands.'; end if;
  select * into f from public.cap_forge_v2 where user_id=u for update;
  if f.launched_at is not null then raise exception 'Your Imperion has already launched.'; end if;
  if (select count(*) from public.cap_job_v2 where user_id=u)>=5 then raise exception 'All five forge lines are busy.'; end if;
  select coalesce((f.comps->>p_comp)::int,0)+count(*) into n from public.cap_job_v2 where user_id=u and comp=p_comp;
  if n>=25 then raise exception 'That set is complete.'; end if;
  if coalesce(public.cap_cr_v2(u),0)<30000000 then raise exception 'A component costs 30M credits.'; end if;
  insert into public.cap_job_v2(user_id,comp,ready_at) values(u,p_comp,now()+interval '24 hours');
  return public.cap_state_v2();
end $$;

create or replace function public.cap_launch_v2(p_name text) returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid:=auth.uid(); c public.cap_city_v2; f public.cap_forge_v2; k text;
begin
  if u is null then raise exception 'Sign in first.'; end if;
  perform public.cap_collect_v2(u);
  select * into c from public.cap_city_v2 where owner_id=u for update;
  if not found or c.state<>'standing' then raise exception 'The Imperion launches from a standing Capitol.'; end if;
  select * into f from public.cap_forge_v2 where user_id=u for update;
  if f.launched_at is not null then raise exception 'Your Imperion has already launched.'; end if;
  foreach k in array public.cap_comps_v2() loop if coalesce((f.comps->>k)::int,0)<25 then raise exception 'The ship is not finished: it needs 25 of all ten components.'; end if; end loop;
  if coalesce(public.cap_cr_v2(u),0)<2475000000 then raise exception 'The launch costs 2.475B credits.'; end if;
  update public.cap_forge_v2 set launched_at=now(),updated_at=now() where user_id=u;
  perform public.cap_ev_v2('cap_launch',u,c.owner_name,jsonb_build_object('tile',c.tile_id,'sys',c.sys_name,'ship','imperion','nth',(select count(*) from public.cap_forge_v2 where launched_at is not null)));
  return public.cap_state_v2();
end $$;

-- every minute: finish cities, count the 48 hours down, destroy what was not won back, collect forge work
create or replace function public.cap_tick_v2() returns void language plpgsql security definer set search_path='' as $$
declare c public.cap_city_v2; h int; m int; r record;
begin
  for c in update public.cap_city_v2 set state='standing',up_at=ready_at,updated_at=now() where state='building' and ready_at<=now() returning * loop
    perform public.cap_ev_v2('cap_ready',c.owner_id,c.owner_name,jsonb_build_object('tile',c.tile_id,'sys',c.sys_name));
    perform public.mail_send_v2(c.owner_id,'titan','🏛 Your Capitol City stands','The city in '||c.sys_name||' is finished. It pays 100 times the income, and the Titan Forge is open. Rivals who hold a neighboring system can now attack it.',null);
  end loop;
  -- the occupier's account is gone: the city goes back to its owner
  for c in update public.cap_city_v2 set state='standing',up_at=now(),holder_name=null,taken_at=null,deadline=null,warned=99,shield_until=now()+interval '24 hours',updated_at=now() where state='occupied' and holder_id is null returning * loop
    insert into public.territory_v2(tile_id,owner_id,owner_name,cooldown_until,citadel_lv,captured_at,updated_at) values(c.tile_id,c.owner_id,c.owner_name,now()+interval '24 hours',5,now(),now()) on conflict do nothing;
  end loop;
  for c in select * from public.cap_city_v2 where state='occupied' for update loop
    if c.deadline<=now() then
      delete from public.cap_job_v2 where user_id=c.owner_id; -- losing a city is total: every component goes with it, unless the ship has already launched
      update public.cap_forge_v2 set comps='{}'::jsonb,updated_at=now() where user_id=c.owner_id and launched_at is null;
      update public.cap_city_v2 set state='destroyed',parts=0,siege_until=null,siege_by=null,updated_at=now() where owner_id=c.owner_id;
      perform public.cap_ev_v2('cap_destroyed',c.owner_id,c.owner_name,jsonb_build_object('tile',c.tile_id,'sys',c.sys_name,'holder',c.holder_name,'lost',case when exists(select 1 from public.cap_forge_v2 where user_id=c.owner_id and launched_at is not null) then 0 else c.parts end));
      perform public.mail_send_v2(c.owner_id,'war','💥 Your Capitol was destroyed','The 48 hours ran out and '||coalesce(c.holder_name,'the attacker')||' burned the city in '||c.sys_name||'. The city is gone, and so is every Imperion component that had not been launched. To rise again you start over with a new Capitol.',null);
      if c.holder_id is not null then perform public.mail_send_v2(c.holder_id,'war','💥 The city is ash','You held '||c.owner_name||'''s Capitol for 48 hours. The city is gone and the system is yours.',null); end if;
    else
      h:=ceil(extract(epoch from c.deadline-now())/3600)::int; m:=case when h<=1 then 1 when h<=6 then 6 when h<=12 then 12 when h<=24 then 24 else 48 end;
      if m<c.warned then
        update public.cap_city_v2 set warned=m where owner_id=c.owner_id;
        perform public.cap_ev_v2('cap_timer',c.owner_id,c.owner_name,jsonb_build_object('tile',c.tile_id,'sys',c.sys_name,'holder',c.holder_name,'left',m,'deadline',c.deadline));
        perform public.mail_send_v2(c.owner_id,'war','⏳ '||m||' hour'||case when m=1 then '' else 's' end||' to save your Capitol',coalesce(c.holder_name,'A rival')||' still holds your city in '||c.sys_name||'. If the clock runs out you lose the city and every super titan component in it.',null);
      end if;
    end if;
  end loop;
  for r in select distinct j.user_id from public.cap_job_v2 j join public.cap_city_v2 c2 on c2.owner_id=j.user_id and c2.state='standing' where j.ready_at<=now() loop perform public.cap_collect_v2(r.user_id); end loop;
end $$;

-- the ring around a city: tell its owner when a neighboring system of theirs falls to another pilot
create or replace function public.cap_on_territory_v2() returns trigger language plpgsql security definer set search_path='' as $$
declare c public.cap_city_v2;
begin
  begin
    if old.owner_id is distinct from new.owner_id and coalesce(current_setting('lf.cap',true),'')<>'1' then
      select * into c from public.cap_city_v2 where owner_id=old.owner_id and state='standing' and public.cap_near_v2(tile_id,new.tile_id);
      if found then
        perform public.mail_send_v2(c.owner_id,'war','⚠ The ring around your Capitol is broken',new.owner_name||' now holds a system next to your Capitol City in '||c.sys_name||'. From there they can lay siege to it.',null);
        perform public.cap_ev_v2('cap_ring',new.owner_id,new.owner_name,jsonb_build_object('tile',new.tile_id,'sys',c.sys_name,'owner',c.owner_name));
      end if;
    end if;
  exception when others then null; end;
  return new;
end $$;
drop trigger if exists cap_territory on public.territory_v2;
create trigger cap_territory after update of owner_id on public.territory_v2 for each row execute function public.cap_on_territory_v2();

revoke all on function public.cap_cr_v2(uuid),public.cap_ev_v2(text,uuid,text,jsonb),public.cap_collect_v2(uuid),public.cap_tick_v2(),public.cap_on_territory_v2() from public,anon,authenticated;
revoke all on function public.cap_state_v2(),public.cap_found_v2(text,text,text),public.cap_assault_begin_v2(text,text),public.cap_assault_end_v2(uuid,boolean,int,text,int,text,jsonb),public.cap_forge_start_v2(text),public.cap_launch_v2(text) from public,anon;
grant execute on function public.cap_state_v2(),public.cap_found_v2(text,text,text),public.cap_assault_begin_v2(text,text),public.cap_assault_end_v2(uuid,boolean,int,text,int,text,jsonb),public.cap_forge_start_v2(text),public.cap_launch_v2(text) to authenticated;

-- a city can only change hands through its own siege: the ordinary claim and release calls refuse its system (older app builds included)
do $do$
declare d text; n text;
begin
  select pg_get_functiondef(p.oid) into d from pg_proc p join pg_namespace s on s.oid=p.pronamespace where s.nspname='public' and p.proname='claim_tile_v2' and pg_get_function_identity_arguments(p.oid) not like '%p_build%';
  if position('capitol' in d)=0 then
    n:=replace(d,'  if existed and r.cooldown_until > now() then','  if exists (select 1 from public.cap_city_v2 k where k.tile_id = p_tile and k.state <> ''destroyed'') then
    return jsonb_build_object(''ok'', false, ''why'', ''capitol'', ''owner_name'', r.owner_name);
  end if;

  if existed and r.cooldown_until > now() then');
    if n=d then raise exception 'claim_tile_v2: anchor not found'; end if; execute n;
  end if;
  select pg_get_functiondef('public.release_tile_v2(text)'::regprocedure) into d;
  if position('capitol' in d)=0 then
    n:=replace(d,'  delete from public.territory_v2','  if exists (select 1 from public.cap_city_v2 k where k.tile_id = p_tile and k.state <> ''destroyed'') then return jsonb_build_object(''ok'', false, ''why'', ''capitol''); end if;
  delete from public.territory_v2');
    if n=d then raise exception 'release_tile_v2: anchor not found'; end if; execute n;
  end if;
  select pg_get_functiondef('public.feed_v2_on_territory()'::regprocedure) into d;
  if position('lf.cap' in d)=0 then
    n:=replace(d,'  select count(*) into held','  if coalesce(current_setting(''lf.cap'', true), '''') = ''1'' then return new; end if;
  select count(*) into held');
    if n=d then raise exception 'feed_v2_on_territory: anchor not found'; end if; execute n;
  end if;
  select pg_get_functiondef('public._chat_feed_meta_v2(text,jsonb)'::regprocedure) into d;
  if position('cap_' in d)=0 then
    n:=replace(d,'  elsif p_kind in (''titan_order''','  elsif left(p_kind, 4) = ''cap_'' then return d;
  elsif p_kind in (''titan_order''');
    if n=d then raise exception '_chat_feed_meta_v2: anchor not found'; end if; execute n;
  end if;
end $do$;
do $do$ begin
  if not exists(select 1 from pg_publication_tables where pubname='supabase_realtime' and tablename='cap_city_v2') then alter publication supabase_realtime add table public.cap_city_v2; end if;
end $do$;
select cron.schedule('cap-tick-v2','* * * * *','select public.cap_tick_v2()');
