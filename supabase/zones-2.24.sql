-- Loot Fleet 2.24: the Outer Reach (rings 13-14, pays x4), the Deep Void (ring 15, x12) and open books on every Capitol.
-- gx_tile_v2 is the map as the game draws it (same names, types and rates), so the server can say what a system is worth.
create table if not exists public.gx_tile_v2(tile_id text primary key, ring int not null, zone int not null, name text not null, type text not null, rar int not null, rate int not null, max_rate int not null);
alter table public.gx_tile_v2 enable row level security;
-- the same formula the game uses to lay out the map (TILES in src/game.src.html); checked row by row against it
do $gen$
declare M constant numeric:=4294967296; q int; r int; n int; a bigint; v numeric[]; i int; t bigint; ty text; ra int; nm text; k int; rt numeric; ho bigint; best jsonb:='{}'; sd int;
  s1 text[]:=array['Kor','Vex','Ul','Tor','Sel','Nyx','Ar','Zeph','Bal','Ism','Cal','Dra','Eos','Fen','Hal','Ith','Mor','Qua','Rho','Tal','Ves','Yr'];
  s2 text[]:=array['ara','ion','is','ux','eth','orn','ia','os','une','ax','el','ar','oth']; ro text[]:=array['I','II','III','IV','V','VI','VII'];
begin
  for q in -15..15 loop for r in -15..15 loop
    n:=greatest(abs(q),abs(r),abs(q+r)); if n<1 or n>15 then continue; end if;
    v:='{}';
    foreach sd in array array[1,77] loop
      a:=mod((q+1000)*73856093::numeric,M)::bigint # mod((r+1000)*19349663::numeric,M)::bigint # mod((sd+7)*83492791::numeric,M)::bigint;
      for i in 1..(case sd when 1 then 5 else 1 end) loop
        a:=mod(a+1831565813,4294967296);
        t:=mod((a#(a>>15))::numeric*(a|1),M)::bigint;
        t:=mod(t+mod((t#(t>>7))::numeric*(t|61),M)::bigint,4294967296)#t;
        v:=v||((t#(t>>14))/M);
      end loop;
    end loop;
    ty:=case when v[1]<.45 then 'field' when v[1]<.86 then 'combat' else 'boss' end; ra:=case when v[2]<.69 then 0 when v[2]<.94 then 1 else 2 end;
    nm:=s1[1+floor(v[3]*22)::int]||s2[1+floor(v[4]*13)::int]||' '||ro[1+floor(v[5]*7)::int];
    insert into public.gx_tile_v2 values(q||','||r,n,case when n<=12 then 0 when n<=14 then 1 else 2 end,nm,ty,ra,0,0) on conflict(tile_id) do update set ring=excluded.ring,zone=excluded.zone,name=excluded.name,type=excluded.type,rar=excluded.rar;
    if n>=2 and (not best?n::text or (best->n::text->>0)::numeric>v[6]) then best:=jsonb_set(best,array[n::text],jsonb_build_array(v[6],q||','||r)); end if;
  end loop; end loop;
  update public.gx_tile_v2 g set type='cit',name=split_part(name,' ',1)||' Citadel' where exists(select 1 from jsonb_each(best) b where b.value->>1=g.tile_id);
  update public.gx_tile_v2 set rate=round((20+15*ring)*(array[1,4,12])[zone+1]*(array[1,1.6,2.2])[rar+1]*(case type when 'field' then 1 when 'combat' then .5 when 'boss' then 1.5 else 12 end));
  update public.gx_tile_v2 set max_rate=rate*(case type when 'cit' then 1 else 6 end);
end $gen$;
-- when each pilot first qualified for a zone, and when they were last told that they no longer do
create table if not exists public.gx_zone_v2(user_id uuid primary key references auth.users(id) on delete cascade, outer_at timestamptz, deep_at timestamptz, low_at timestamptz);
alter table public.gx_zone_v2 enable row level security;
-- rival pings are limited per pilot and kind
create table if not exists public.gx_ping_v2(user_id uuid references auth.users(id) on delete cascade, kind text, at timestamptz not null default now(), primary key(user_id,kind));
alter table public.gx_ping_v2 enable row level security;
alter table public.mail_v2 add column if not exists img text, add column if not exists go text;
alter table public.cap_city_v2 add column if not exists open_said timestamptz;
alter table public.cap_job_v2 add column if not exists said boolean not null default false;

create or replace function public.gx_ring_v2(p text) returns int language sql immutable set search_path='' as
$$ select greatest(abs(split_part(p,',',1)::int),abs(split_part(p,',',2)::int),abs(split_part(p,',',1)::int+split_part(p,',',2)::int)) $$;
create or replace function public.gx_count_v2(u uuid, out c_in int, out c_out int, out c_deep int) language sql stable security definer set search_path='' as
$$ select count(*) filter(where r<=12)::int,count(*) filter(where r in(13,14))::int,count(*) filter(where r>=15)::int from (select public.gx_ring_v2(tile_id) r from public.territory_v2 where owner_id=u) x $$;
create or replace function public.mail_pic_v2(p_user uuid,p_kind text,p_title text,p_body text,p_img text,p_go text,p_push boolean default true) returns void language sql security definer set search_path='' as
$$ insert into public.mail_v2(user_id,kind,title,body,img,go,pushed_at) values(p_user,p_kind,p_title,p_body,p_img,p_go,case when p_push then null else now() end) $$;
create or replace function public.gx_num_v2(n numeric) returns text language sql immutable set search_path='' as
$$ select case when n>=1e9 then trim(trailing '.' from trim(trailing '0' from to_char(n/1e9,'FM999990.99')))||'B' when n>=1e6 then trim(trailing '.' from trim(trailing '0' from to_char(n/1e6,'FM999990.9')))||'M' else to_char(n,'FM999,999,990') end $$;

-- rival alerts go to Fleet Mail at any hour, but only buzz a phone between 9am and 10pm where the pilot is
create or replace function public.gx_awake_v2(u uuid) returns boolean language sql stable security definer set search_path='' as
$$ select extract(hour from (now() at time zone 'UTC')+make_interval(mins=>coalesce((select max(tz_off) from public.push_subs_v2 where user_id=u),-360)))::int between 9 and 21 $$;
revoke all on function public.gx_awake_v2(uuid) from public,anon,authenticated;

-- ---------------------------------------------------------------- claiming: the zone rules
do $do$
declare d text;
begin
  d:=pg_get_functiondef('public.claim_tile_v2(text,text,integer,text,integer,integer)'::regprocedure);
  if position('gx_count_v2' in d)=0 then
    d:=replace(d,'ring > 12','ring > 15');
    d:=replace(d,$a$coalesce((data->'gx'->'own'->p_tile->>'cit')::numeric::int,0)$a$,$b$coalesce((data->'gx'->'own'->p_tile->>'cit')::numeric::int,(data->'gx'->'ownZ'->p_tile->>'cit')::numeric::int,0)$b$);
    d:=replace(d,$a$return jsonb_build_object('ok', false, 'why', 'cap'); end if;$a$,$b$return jsonb_build_object('ok', false, 'why', 'cap'); end if;
  if ring > 12 then
    select * into zc from public.gx_count_v2(uid);
    if zc.c_in < 20 or (ring > 14 and zc.c_out < 10) then return jsonb_build_object('ok', false, 'why', 'zone', 'inner', zc.c_in, 'outer', zc.c_out, 'owner_name', r.owner_name); end if;
    if not exists (select 1 from public.territory_v2 n where n.owner_id = uid and public.cap_near_v2(n.tile_id, p_tile)) then return jsonb_build_object('ok', false, 'why', 'touch', 'owner_name', r.owner_name); end if;
  end if;$b$);
    d:=replace(d,'v_city boolean;','v_city boolean; zc record;');
    execute d;
  end if;
  d:=pg_get_functiondef('public.cap_found_v2(text,text,text)'::regprocedure);
  if position('gx_ring_v2' in d)=0 then
    d:=replace(d,'  select * into t from public.territory_v2 where tile_id=p_tile for update;','  if public.gx_ring_v2(p_tile)>12 then raise exception ''A Capitol can only stand in the inner 12 rings.''; end if;
  select * into t from public.territory_v2 where tile_id=p_tile for update;');
    execute d;
  end if;
end $do$;

-- ---------------------------------------------------------------- capture events carry what the system is worth
create or replace function public.gx_enrich_v2() returns trigger language plpgsql security definer set search_path='' as $$
declare t public.gx_tile_v2; c record;
begin
  begin
    if new.kind='capture' then
      select * into t from public.gx_tile_v2 where tile_id=new.data->>'tile';
      if found then
        new.data:=new.data||jsonb_build_object('sysn',t.name,'ring',t.ring,'zone',t.zone,'rate',t.rate,'max',t.max_rate);
        if t.zone>0 then select * into c from public.gx_count_v2(new.user_id); new.data:=new.data||jsonb_build_object('zin',c.c_in,'zout',c.c_out,'zdeep',c.c_deep); end if;
      end if;
    end if;
  exception when others then null; end;
  return new;
end $$;

create or replace trigger a_gx_enrich before insert on public.feed_v2_events for each row execute function public.gx_enrich_v2();

-- a pilot reaches a zone for the first time, or falls below what it asks for
create or replace function public.gx_zone_tick_v2(u uuid,n text) returns void language plpgsql security definer set search_path='' as $$
declare c record; z public.gx_zone_v2; w numeric; mx1 int; mx2 int;
begin
  if u is null then return; end if;
  select * into c from public.gx_count_v2(u);
  insert into public.gx_zone_v2(user_id) values(u) on conflict do nothing;
  select * into z from public.gx_zone_v2 where user_id=u for update;
  select max(max_rate) filter(where zone=1),max(max_rate) filter(where zone=2) into mx1,mx2 from public.gx_tile_v2;
  if c.c_in>=20 and z.outer_at is null then
    update public.gx_zone_v2 set outer_at=now() where user_id=u;
    perform public.cap_ev_v2('zone_open',u,n,jsonb_build_object('zone',1,'inner',c.c_in,'max',mx1));
    perform public.mail_pic_v2(u,'reward','🟠 The Outer Reach is open to you: ×4 credits','You hold '||c.c_in||' systems in the inner rings. Rings 13 and 14 pay four times the rate, up to '||public.gx_num_v2(mx1)||' credits an hour from a single system. Attack from any system of yours that touches ring 13. Take 10 there and the Deep Void opens, where one system pays up to '||public.gx_num_v2(mx2)||' an hour.','img/dc/zone-outer.jpg','gal');
  end if;
  if c.c_in>=20 and c.c_out>=10 and z.deep_at is null then
    update public.gx_zone_v2 set deep_at=now() where user_id=u;
    perform public.cap_ev_v2('zone_open',u,n,jsonb_build_object('zone',2,'inner',c.c_in,'outer',c.c_out,'max',mx2));
    perform public.mail_pic_v2(u,'reward','🟣 The Deep Void is open to you: ×12 credits','Ring 15 is the richest ground in the galaxy. One system there pays up to '||public.gx_num_v2(mx2)||' credits an hour with a full citadel. Attack from any system of yours that touches it, and keep 20 inner and 10 outer systems so it goes on paying.','img/dc/zone-deep.jpg','gal');
  end if;
  if c.c_out+c.c_deep>0 and (c.c_in<20 or (c.c_deep>0 and c.c_out<10)) then
    if z.low_at is null then
      select sum(t.rate*(case when t.type='cit' then 1 else 1+k.citadel_lv end)) into w from public.territory_v2 k join public.gx_tile_v2 t using(tile_id) where k.owner_id=u and (t.zone=2 or (t.zone=1 and c.c_in<20));
      update public.gx_zone_v2 set low_at=now() where user_id=u;
      perform public.mail_pic_v2(u,'war','⏳ '||public.gx_num_v2(coalesce(w,0))||' credits an hour are about to stop','You now hold '||c.c_in||' inner and '||c.c_out||' Outer Reach systems. The rich zones need 20 inner'||case when c.c_deep>0 then ' and 10 outer' else '' end||'. You have 24 hours to get back there before that income stops. The systems stay yours.',case when c.c_deep>0 then 'img/dc/zone-deep.jpg' else 'img/dc/zone-outer.jpg' end,'gal');
    end if;
  elsif z.low_at is not null then update public.gx_zone_v2 set low_at=null where user_id=u;
  end if;
end $$;

create or replace function public.mail_on_feed_v2() returns trigger language plpgsql security definer set search_path='public' as $function$
declare tile text:=new.data->>'tile'; pid uuid; zn int:=coalesce((new.data->>'zone')::int,0); znm text; pic text; mx text; r record;
begin
  if new.kind<>'capture' then return new; end if;
  begin pid:=(new.data->>'prev_id')::uuid; exception when others then pid:=null; end;
  if pid=new.user_id then pid:=null; end if;
  if zn>0 then
    znm:=case zn when 2 then 'Deep Void' else 'Outer Reach' end; pic:=case zn when 2 then 'img/dc/zone-deep.jpg' else 'img/dc/zone-outer.jpg' end; mx:=gx_num_v2((new.data->>'max')::numeric);
    if pid is not null then
      perform mail_pic_v2(pid,'war','💥 You lost '||(new.data->>'sysn')||' in the '||znm,coalesce(new.name,'A pilot')||' broke your guardian and took a system worth up to '||mx||' credits an hour. For the next 24 hours you can win it back at the local price, as soon as its shield drops.',pic,tile,false);
    end if;
    perform mail_pic_v2(new.user_id,'war','💎 '||(new.data->>'sysn')||' is yours: up to '||mx||'/h','You took '||case when zn=2 then 'a ' else 'an ' end||znm||' system'||case when pid is not null then ' from '||coalesce(new.data->>'prev_name','a rival') else '' end||'. It pays '||gx_num_v2((new.data->>'rate')::numeric)||' credits an hour now and '||mx||' with a full citadel. It is shielded for 6 hours, then rivals can come for it.',pic,tile,false);
    -- other pilots who can fly there hear about it, at most once in 20 hours each
    for r in select distinct t.owner_id from territory_v2 t join gx_zone_v2 z on z.user_id=t.owner_id where t.owner_id<>new.user_id and t.owner_id is distinct from pid and (case when zn=2 then z.deep_at else z.outer_at end) is not null
      and not exists(select 1 from gx_ping_v2 p where p.user_id=t.owner_id and p.kind='zone' and p.at>now()-interval '20 hours') loop
      insert into gx_ping_v2(user_id,kind) values(r.owner_id,'zone') on conflict(user_id,kind) do update set at=now();
      perform mail_pic_v2(r.owner_id,'war','💰 '||coalesce(new.name,'A pilot')||' just took '||mx||' credits an hour','They claimed '||(new.data->>'sysn')||' in the '||znm||' (ring '||(new.data->>'ring')||'). Its shield drops in 6 hours. Take it from them, or claim the ground around it before they do.',pic,tile,gx_awake_v2(r.owner_id));
    end loop;
  elsif pid is not null then
    perform mail_send_v2(pid,'war','⚔ System '||tile||' was taken',
      coalesce(new.name,'A pilot')||' broke your guardian and captured System '||tile||' flying a '||coalesce(new.data->>'ship','ship')||' (power '||coalesce(new.data->>'power','?')||'). Retake it from the Galaxy map before they dig in.',null);
    perform mail_send_v2(new.user_id,'war','🏴 You captured System '||tile,
      'You beat '||coalesce(new.data->>'prev_name','the defender')||'''s guardian and took System '||tile||'. It is shielded for a few hours, then anyone can strike back.',null);
  end if;
  perform gx_zone_tick_v2(new.user_id,new.name);
  if pid is not null then perform gx_zone_tick_v2(pid,new.data->>'prev_name'); end if;
  return new;
exception when others then return new; -- mail must never block a capture
end $function$;

-- ---------------------------------------------------------------- Capitols: open books
-- what a Capitol is doing, for everyone: used by the game's city sheet, chat, Discord, mail and push
create or replace function public.cap_info_v2(o uuid) returns jsonb language sql stable security definer set search_path='' as $$
  select jsonb_build_object('tile',c.tile_id,'sys',c.sys_name,'ring',public.gx_ring_v2(c.tile_id),'owner',c.owner_name,'parts',c.parts,'comps',coalesce(f.comps,'{}'::jsonb),
    'running',(select count(*) from public.cap_job_v2 j where j.user_id=o),
    'lines',coalesce((select jsonb_agg(jsonb_build_object('comp',comp,'n',n,'ready',r) order by r) from (select comp,count(*) n,max(ready_at) r from public.cap_job_v2 where user_id=o group by comp) x),'[]'::jsonb),
    'next',(select min(ready_at) from public.cap_job_v2 where user_id=o),
    'stake',(c.parts+(select count(*) from public.cap_job_v2 j where j.user_id=o))*30000000::numeric,
    'open',c.state='standing' and c.shield_until<=now(),'shield',case when c.shield_until>now() then c.shield_until end,
    'nb_own',(select count(*) from public.territory_v2 t where t.owner_id=o and public.cap_near_v2(t.tile_id,c.tile_id)),
    'nb_foe',coalesce((select jsonb_agg(distinct t.owner_name) from public.territory_v2 t where t.owner_id<>o and public.cap_near_v2(t.tile_id,c.tile_id)),'[]'::jsonb))
  from public.cap_city_v2 c left join public.cap_forge_v2 f on f.user_id=c.owner_id where c.owner_id=o $$;

-- tell rival pilots where to strike: at most one Capitol ping per pilot in 20 hours
create or replace function public.cap_ping_v2(o uuid,p_title text,p_lead text) returns void language plpgsql security definer set search_path='' as $$
declare r record; i jsonb:=public.cap_info_v2(o);
begin
  for r in select t.owner_id,bool_or(public.cap_near_v2(t.tile_id,i->>'tile')) nx from public.territory_v2 t where t.owner_id<>o
    and not exists(select 1 from public.gx_ping_v2 p where p.user_id=t.owner_id and p.kind='cap' and p.at>now()-interval '20 hours') group by t.owner_id loop
    insert into public.gx_ping_v2(user_id,kind) values(r.owner_id,'cap') on conflict(user_id,kind) do update set at=now();
    perform public.mail_pic_v2(r.owner_id,'war',p_title,p_lead||' '||case when r.nx then 'You hold a system right next to it, so you can attack now.' else 'Take one of the six systems around '||(i->>'sys')||' (ring '||(i->>'ring')||') and you can lay siege.' end||' If the city falls and is not won back in 48 hours, every part inside is gone.','img/dc/cap-siege.jpg',i->>'tile',public.gx_awake_v2(r.owner_id));
  end loop;
end $$;

create or replace function public.cap_watch_v2() returns void language plpgsql security definer set search_path='' as $$
declare c record; i jsonb; mk jsonb; n int;
begin
  for c in select * from public.cap_city_v2 where state='standing' loop
    -- forge starts are gathered for a minute, so filling five lines is one message
    select jsonb_object_agg(comp,k),sum(k)::int into mk,n from (select comp,count(*) k from public.cap_job_v2 where user_id=c.owner_id and not said group by comp) x;
    if n>0 and not exists(select 1 from public.cap_job_v2 where user_id=c.owner_id and not said and started_at>now()-interval '50 seconds') then
      update public.cap_job_v2 set said=true where user_id=c.owner_id and not said;
      i:=public.cap_info_v2(c.owner_id)||jsonb_build_object('made',mk,'n',n);
      perform public.cap_ev_v2('cap_forge',c.owner_id,c.owner_name,i);
      if (i->>'open')::boolean then perform public.cap_ping_v2(c.owner_id,'🎯 Attack '||c.owner_name||'''s Capitol: a super titan is being built','They are forging '||n||' more part'||case when n=1 then '' else 's' end||' in '||c.sys_name||' and have '||c.parts||' of 250. The city has no shield right now, with '||public.gx_num_v2((i->>'stake')::numeric)||' credits of parts at stake.'); end if;
    end if;
    -- the moment a city can be attacked
    if c.shield_until<=now() and c.open_said is distinct from c.shield_until then
      update public.cap_city_v2 set open_said=shield_until where owner_id=c.owner_id;
      i:=public.cap_info_v2(c.owner_id);
      if c.shield_until>coalesce(c.up_at,c.ready_at) then perform public.cap_ev_v2('cap_open',c.owner_id,c.owner_name,i); end if;
      perform public.cap_ping_v2(c.owner_id,'🎯 '||c.owner_name||'''s Capitol can be attacked','The city in '||c.sys_name||' has no shield'||case when c.parts>0 then ' and holds '||c.parts||' of 250 super titan parts' else '' end||'. The first pilot to break it gets 5M credits.');
    end if;
  end loop;
end $$;

do $do$
declare d text;
begin
  d:=pg_get_functiondef('public.cap_tick_v2()'::regprocedure);
  if position('cap_watch_v2' in d)=0 then d:=replace(d,'perform public.cap_collect_v2(r.user_id); end loop;','perform public.cap_collect_v2(r.user_id); end loop;
  begin perform public.cap_watch_v2(); exception when others then raise warning ''cap_watch %'',sqlerrm; end;'); execute d; end if;
  -- every finished set is news, not only each 25th part
  d:=pg_get_functiondef('public.cap_collect_v2(uuid)'::regprocedure);
  if position('cap_info_v2' in d)=0 then
    d:=replace(d,'n1:=n1+1;','n1:=n1+1; g:=jsonb_set(g,array[j.comp],to_jsonb(coalesce((g->>j.comp)::int,0)+1));');
    d:=replace(d,'f jsonb;','f jsonb; g jsonb:=''{}''::jsonb;');
    d:=replace(d,'if n1/25>n0/25 then','if n1>n0 then');
    d:=replace(d,$a$jsonb_build_object('parts',(n1/25)*25,'tile',c.tile_id,'sys',c.sys_name)$a$,$b$public.cap_info_v2(u)||jsonb_build_object('made',g,'n',n1-n0,'mile',n1/25>n0/25)$b$);
    execute d;
  end if;
  d:=pg_get_functiondef('public.cap_state_v2()'::regprocedure);
  if position('jobs_pub' in d)=0 then
    d:=replace(d,$a$to_jsonb(c)-'bounty_paid'-'warned'-'updated_at'$a$,$b$to_jsonb(c)-'bounty_paid'-'warned'-'updated_at'-'open_said'||/*jobs_pub*/jsonb_build_object('comps',coalesce(cf.comps,'{}'::jsonb),'ship',cf.launched_at,'jobs',coalesce((select jsonb_agg(jsonb_build_object('comp',comp,'at',started_at,'ready',ready_at) order by ready_at) from public.cap_job_v2 cj where cj.user_id=c.owner_id),'[]'::jsonb))$b$);
    d:=replace(d,'from public.cap_city_v2 c where','from public.cap_city_v2 c left join public.cap_forge_v2 cf on cf.user_id=c.owner_id where');
    execute d;
  end if;
  d:=pg_get_functiondef('public._chat_feed_meta_v2(text,jsonb)'::regprocedure);
  if position('zone' in d)=0 then
    d:=replace(d,$a$h := coalesce((d->>'held')::int, 0);$a$,$b$h := coalesce((d->>'held')::int, 0);
    if coalesce((d->>'zone')::int,0) > 0 then return jsonb_build_object('tile', d->>'tile', 'held', h, 'ship', d->>'ship', 'prev', left(d->>'prev_name', 24), 'steal', (d->>'prev_id') is not null, 'zone', d->'zone', 'sysn', d->>'sysn', 'max', d->'max', 'ring', d->'ring'); end if;$b$);
    d:=replace(d,$a$left(p_kind, 4) = 'cap_' then$a$,$b$left(p_kind, 4) = 'cap_' or left(p_kind, 5) = 'zone_' then$b$);
    execute d;
  end if;
end $do$;
update public.cap_city_v2 set open_said=shield_until where state='standing' and shield_until<=now() and open_said is null;

revoke all on function public.gx_count_v2(uuid),public.mail_pic_v2(uuid,text,text,text,text,text,boolean),public.gx_zone_tick_v2(uuid,text),public.cap_info_v2(uuid),public.cap_ping_v2(uuid,text,text),public.cap_watch_v2(),public.gx_enrich_v2(),public.mail_on_feed_v2() from public,anon,authenticated;

-- 2.24.1: the rich zones have 30 slots per pilot, apart from the 70 of the inner rings
do $do$ declare d text; begin d:=pg_get_functiondef('public.claim_tile_v2(text,text,integer,text,integer,integer)'::regprocedure);
  if position('zc.c_out + zc.c_deep >= 30' in d)=0 then d:=replace(d,'  if held >= 70 then return','  select * into zc from public.gx_count_v2(uid);
  if (ring <= 12 and zc.c_in >= 70) or (ring > 12 and zc.c_out + zc.c_deep >= 30) then return'); execute d; end if; end $do$;
