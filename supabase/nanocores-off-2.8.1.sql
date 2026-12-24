-- 2.8.1 · Nanocores (and their Prism Ingot currency) are switched off in the game for now.
-- Server side of that switch. Player saves are not touched: every core and ingot stays in the save.
--   1. The Fleet Mail welcome cache pays credits (it used to pay 100 ingots "to open your first Nano crate").
--   2. Titan Breach ranked caches no longer include ingots.
--   3. Welcome mails that are still unclaimed get the new text and reward.
-- To bring the system back: set NANO=true in src/game.src.html and in the attack-alert-v2 / discord-feed-v2
-- edge functions, then restore the two "ing" rewards below (welcome: {"ing":100}; breach: 300/200/150/100/75, and 20 for rank 6+).

create or replace function public.mail_list_v2()
 returns setof mail_v2
 language plpgsql
 security definer
 set search_path to 'public'
as $function$
declare u uuid:=auth.uid();
begin
  if u is null then return; end if;
  if not exists(select 1 from mail_v2 where user_id=u) then
    insert into mail_v2(user_id,kind,title,body,reward) values(u,'system','Welcome to Fleet Mail',
      'Rewards from events, Titan Breach rankings and galaxy battle reports arrive here. Here is a starter cache of credits for your first ship upgrades.',
      '{"cr":2500}'::jsonb);
  end if;
  return query select * from mail_v2 where user_id=u and expires_at>now() order by created_at desc limit 80;
end $function$;

create or replace function public.breach_reward_v2()
 returns integer
 language plpgsql
 security definer
 set search_path to 'public'
as $function$
declare d date:=breach_day_v2()-1; r record; n int:=0; top jsonb;
  rw jsonb:='[{"cr":3000000,"part":5},{"cr":1800000,"part":4},{"cr":1200000,"part":4},{"cr":800000,"part":3},{"cr":500000,"part":3}]';
begin
  if exists(select 1 from breach_paid_v2 where day=d) then return 0; end if;
  insert into breach_paid_v2(day) values(d);
  for r in select user_id,score,rank() over(order by score desc) rk from breach_v2 where day=d and done_at is not null and score>0 loop
    if r.rk<=5 then
      perform mail_send_v2(r.user_id,'reward','🏆 Titan Breach · #'||r.rk||' on '||to_char(d,'Mon DD'),
        'You dealt '||to_char(r.score,'FM999,999,999,999')||' damage to the titan and finished #'||r.rk||' in the server. Here is your ranked cache.',
        (rw->(r.rk-1)::int)||jsonb_build_object('title','Titan Breach #'||r.rk));
    else
      perform mail_send_v2(r.user_id,'reward','Titan Breach · rank #'||r.rk||' on '||to_char(d,'Mon DD'),
        'You dealt '||to_char(r.score,'FM999,999,999,999')||' damage to the titan. Top 5 earn ranked caches; here is your share for joining the fight.',
        '{"cr":150000}'::jsonb);
    end if;
    n:=n+1;
  end loop;
  select jsonb_agg(jsonb_build_object('name',name,'ship',ship,'score',score) order by score desc) into top from (select * from breach_v2 where day=d and done_at is not null and score>0 order by score desc limit 5) t;
  if n>0 then insert into feed_v2_events(kind,user_id,name,data) values('breach_results',null,null,jsonb_build_object('day',d,'top',top,'n',n)); end if;
  return n;
end $function$;

update public.mail_v2
   set body='Rewards from events, Titan Breach rankings and galaxy battle reports arrive here. Here is a starter cache of credits for your first ship upgrades.',
       reward='{"cr":2500}'::jsonb
 where title='Welcome to Fleet Mail' and claimed_at is null and reward ? 'ing';
