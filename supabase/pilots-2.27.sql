-- Pilots (2.27): boxes, trade-ins and the one active pilot. The server rolls everything; the game only shows it.
-- own: {"orik:0":3, ...} = pilot id : rarity (0 Common .. 9 Cosmic) -> copies. spent: credits the server has sold boxes for; the game takes
-- the same amount off the save (S.plSp), so a game closed at the wrong moment pays at the next start, exactly like the Capitol.
create table if not exists public.pilots_v2(
  user_id uuid primary key references auth.users(id) on delete cascade,
  own jsonb not null default '{}'::jsonb, active text, spent numeric not null default 0, boxes bigint not null default 0, trades bigint not null default 0,
  day_at date, wk text, wk_at timestamptz, lv5 boolean not null default false, updated_at timestamptz not null default now());
alter table public.pilots_v2 enable row level security;
revoke all on public.pilots_v2 from anon, authenticated;

create or replace function public.pl_ids_v2() returns text[] language sql immutable set search_path to '' as $$
 select array['orik','karo','sable','juno','gaskin','ovid','mira','vex','crane','roxa','pip','wren','lyss','ashe','sylle','nyx','corvin','kolt','sera','brann','dax','iven','sy','zaria','noor','vespa','thane','harrow','xarn','rhen','kessia'] $$;

create or replace function public.pl_state_v2() returns jsonb language plpgsql stable security definer set search_path to '' as $$
declare u uuid:=auth.uid(); r public.pilots_v2; d date:=(now() at time zone 'utc')::date;
begin
  if u is null then raise exception 'Sign in to collect pilots.'; end if;
  select * into r from public.pilots_v2 where user_id=u;
  return jsonb_build_object('own',coalesce(r.own,'{}'::jsonb),'active',r.active,'spent',coalesce(r.spent,0),'boxes',coalesce(r.boxes,0),
    'day',r.day_at is distinct from d,'next',(d+1)::timestamp at time zone 'utc','wk',r.wk,'lv5',coalesce(r.lv5,false),'now',now());
end $$;

-- one roll: the rarest table is checked first
create or replace function public.pl_rar_v2() returns int language plpgsql volatile set search_path to '' as $$
declare x float8:=random(); p float8[]:=array[1e-8,2e-7,4e-6,0.0003,0.0022,0.012,0.045,0.125,0.27]; i int;
begin
  for i in 1..9 loop if x<p[i] then return 10-i; end if; x:=x-p[i]; end loop;
  return 0;
end $$;

create or replace function public.pl_give_v2(u uuid,o jsonb,rr int,how text) returns text language plpgsql volatile security definer set search_path to '' as $$
declare ids text[]:=public.pl_ids_v2(); k text;
begin
  k:=ids[1+floor(random()*array_length(ids,1))::int]||':'||rr;
  if rr>=6 then begin insert into public.feed_v2_events(kind,user_id,name,data) values('pilot',u,public.feed_v2_name(u),jsonb_build_object('id',split_part(k,':',1),'r',rr,'how',how)); exception when others then null; end; end if;
  return k;
end $$;

create or replace function public.pl_open_v2(p_src text,p_n int default 1) returns jsonb language plpgsql volatile security definer set search_path to '' as $$
declare u uuid:=auth.uid(); r public.pilots_v2; s jsonb; cost numeric:=0; n int:=1; d date:=(now() at time zone 'utc')::date; o jsonb; k text; got text[]:='{}'; w text; i int;
begin
  if u is null then raise exception 'Sign in to open a Pilot Box.'; end if;
  insert into public.pilots_v2(user_id) values(u) on conflict do nothing;
  select * into r from public.pilots_v2 where user_id=u for update;
  select data into s from public.saves_v2 where user_id=u;
  if p_src='day' then
    if r.day_at is not distinct from d then raise exception 'Today''s free box is already open. Come back tomorrow.'; end if;
    update public.pilots_v2 set day_at=d where user_id=u;
  elsif p_src='wk' then
    w:=s->'mis'->>'wk';
    if w is null or w !~ '^w\d{4}-\d\d-\d\d$' or substr(w,2)::date not between d-8 and d+1 or jsonb_typeof(s->'mis'->'weekly')<>'array' or jsonb_array_length(s->'mis'->'weekly')<3
       or exists(select 1 from jsonb_array_elements(s->'mis'->'weekly') m where coalesce(m->>'claimed','0') in ('0','false','')) then raise exception 'Finish and claim all weekly missions first.'; end if;
    if r.wk=w or r.wk_at>now()-interval '4 days' then raise exception 'This week''s box is already open.'; end if;
    update public.pilots_v2 set wk=w,wk_at=now() where user_id=u;
  elsif p_src='lv5' then
    if r.lv5 then raise exception 'You already opened your welcome box.'; end if;
    if public.save_num_v2(coalesce(s,'{}'::jsonb),'lvl')<5 then raise exception 'Reach pilot level 5 first.'; end if;
    update public.pilots_v2 set lv5=true where user_id=u;
  elsif p_src='paid' then
    if p_n not in (1,10,100) then raise exception 'Open 1, 10 or 100 boxes.'; end if;
    n:=p_n;cost:=n*1000000::numeric;
    if coalesce(public.cap_cr_v2(u),0)-greatest(0,r.spent-public.save_num_v2(coalesce(s,'{}'::jsonb),'plSp'))<cost then raise exception 'You need % credits.',to_char(cost,'FM999,999,999'); end if;
  else raise exception 'Unknown box.'; end if;
  o:=r.own;
  for i in 1..n loop k:=public.pl_give_v2(u,o,public.pl_rar_v2(),'box');got:=got||k;o:=jsonb_set(o,array[k],to_jsonb(coalesce((o->>k)::int,0)+1)); end loop;
  update public.pilots_v2 set own=o,spent=spent+cost,boxes=boxes+n,active=coalesce(active,got[1]),updated_at=now() where user_id=u;
  return public.pl_state_v2()||jsonb_build_object('got',to_jsonb(got));
end $$;

-- trade-ins. Spent first: pilots you also hold at a higher rarity, then duplicates, then single cards. One copy of the active card always stays.
create or replace function public.pl_trade_v2(p_r int,p_times int default 1) returns jsonb language plpgsql volatile security definer set search_path to '' as $$
declare u uuid:=auth.uid(); r public.pilots_v2; t int[]:=array[10,10,10,10,15,25,50,100,250]; need int; o jsonb; nk text; got text[]:='{}'; c record; take int; have int; i int;
begin
  if u is null then raise exception 'Sign in to trade pilots.'; end if;
  if p_r is null or p_r<0 or p_r>8 or p_times is null or p_times<1 or p_times>1000 then raise exception 'That trade is not possible.'; end if;
  select * into r from public.pilots_v2 where user_id=u for update;
  if not found then raise exception 'You have no pilots yet.'; end if;
  need:=t[p_r+1]*p_times;o:=r.own;
  select coalesce(sum(v.n-(case when v.k=r.active then 1 else 0 end)),0) into have from (select e.key k,(e.value)::text::int n from jsonb_each(o) e where split_part(e.key,':',2)=p_r::text) v;
  if have<need then raise exception 'You need % spare pilots of this rarity. You have %.',need,have; end if;
  for c in with v as (select e.key k,split_part(e.key,':',1) id,(e.value)::text::int-(case when e.key=r.active then 1 else 0 end) n,(e.key is not distinct from r.active) act from jsonb_each(o) e where split_part(e.key,':',2)=p_r::text),
      q as (select v.*,exists(select 1 from jsonb_object_keys(o) h where split_part(h,':',1)=v.id and split_part(h,':',2)::int>p_r) up from v where v.n>0)
      -- two slices per card: what is surely spare, and the last copy
      select k,(case when up or act then n else n-1 end) n,(case when up then 0 else 1 end) ord from q where (case when up or act then n else n-1 end)>0
      union all select k,1,2 from q where not (up or act)
      order by ord,n desc,k loop
    exit when need=0;take:=least(need,c.n);need:=need-take;
    o:=case when (o->>c.k)::int-take<=0 then o-c.k else jsonb_set(o,array[c.k],to_jsonb((o->>c.k)::int-take)) end;
  end loop;
  if need>0 then raise exception 'That trade is not possible.'; end if;
  for i in 1..p_times loop nk:=public.pl_give_v2(u,o,p_r+1,'trade');got:=got||nk;o:=jsonb_set(o,array[nk],to_jsonb(coalesce((o->>nk)::int,0)+1)); end loop;
  update public.pilots_v2 set own=o,trades=trades+p_times,updated_at=now() where user_id=u;
  return public.pl_state_v2()||jsonb_build_object('got',to_jsonb(got));
end $$;

create or replace function public.pl_set_v2(p_key text) returns jsonb language plpgsql volatile security definer set search_path to '' as $$
declare u uuid:=auth.uid();
begin
  if u is null then raise exception 'Sign in to choose a pilot.'; end if;
  if p_key is not null and not exists(select 1 from public.pilots_v2 where user_id=u and own ? p_key) then raise exception 'You do not have this pilot.'; end if;
  update public.pilots_v2 set active=p_key,updated_at=now() where user_id=u;
  return public.pl_state_v2();
end $$;

revoke all on function public.pl_ids_v2(),public.pl_rar_v2(),public.pl_give_v2(uuid,jsonb,int,text),public.pl_state_v2(),public.pl_open_v2(text,int),public.pl_trade_v2(int,int),public.pl_set_v2(text) from public,anon,authenticated;
grant execute on function public.pl_state_v2(),public.pl_open_v2(text,int),public.pl_trade_v2(int,int),public.pl_set_v2(text) to authenticated;

-- a Relic or better shows in game chat
do $do$ declare d text; a text:=$q$  elsif left(p_kind, 4) = 'cap_'$q$; begin
  select pg_get_functiondef('public._chat_feed_meta_v2(text,jsonb)'::regprocedure) into d;
  if position('''pilot''' in d)=0 then if position(a in d)=0 then raise exception 'anchor'; end if;
    d:=replace(d,a,$q$  elsif p_kind = 'pilot' then return jsonb_build_object('id', d->>'id', 'r', d->'r', 'how', d->>'how');
$q$||a);execute d;end if; end $do$;

-- 2.28: who flies with whom, for the faces in chat, rankings, the galaxy and sieges
create or replace function public.pl_faces_v2() returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_object_agg(user_id, active), '{}'::jsonb)
  from (select user_id, active from public.pilots_v2 where active is not null order by user_id limit 5000) s
$$;
revoke all on function public.pl_faces_v2() from public;
grant execute on function public.pl_faces_v2() to anon, authenticated, service_role;

-- 2.29: pl_crews_v2() -> {user id: [active pilot, ship, copilot]}, players seen in the last 30 days (applied as pilots_229_crews)
