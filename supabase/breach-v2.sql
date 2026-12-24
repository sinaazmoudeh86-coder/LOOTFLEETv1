-- Titan Breach daily rewards (2.6.3): caches scale with turnout.
-- Full value once 10 pilots have damaged the titan that day. Below that, credits and alloy pay n/10
-- and the part is one rarity lower (never below Rare). The game shows the same numbers with brPay()
-- in src/game.src.html, so change both together.
-- The other breach functions (breach_start_v2, breach_submit_v2, breach_board_v2, breach_day_v2) are unchanged
-- and live in the database only. Safe to run again.

create or replace function public.breach_scale_v2(p_rw jsonb, p_n integer)
returns jsonb language sql immutable set search_path to 'public' as $$
  with k as (select least(1::numeric, greatest(coalesce(p_n,0),1)::numeric/10) v)
  select p_rw
    || jsonb_build_object('cr', (round((p_rw->>'cr')::numeric*k.v/1000)*1000)::bigint,
                          'ing', greatest(1, round((p_rw->>'ing')::numeric*k.v))::int)
    || case when p_rw ? 'part' and k.v<1 then jsonb_build_object('part', greatest(2,(p_rw->>'part')::int-1)) else '{}'::jsonb end
  from k
$$;

create or replace function public.breach_reward_v2()
returns integer language plpgsql security definer set search_path to 'public' as $function$
declare d date:=breach_day_v2()-1; r record; n int:=0; total int; top jsonb; note text:='';
  rw jsonb:='[{"cr":3000000,"ing":300,"part":5},{"cr":1800000,"ing":200,"part":4},{"cr":1200000,"ing":150,"part":4},{"cr":800000,"ing":100,"part":3},{"cr":500000,"ing":75,"part":3}]';
begin
  if exists(select 1 from breach_paid_v2 where day=d) then return 0; end if;
  insert into breach_paid_v2(day) values(d);
  select count(*) into total from breach_v2 where day=d and done_at is not null and score>0;
  if total<10 then
    note:=' '||total||case when total=1 then ' pilot' else ' pilots' end||' fought the titan, so caches paid '||(total*10)||'%. They pay in full once 10 pilots join.';
  end if;
  for r in select user_id,score,rank() over(order by score desc) rk from breach_v2 where day=d and done_at is not null and score>0 loop
    if r.rk<=5 then
      perform mail_send_v2(r.user_id,'reward','🏆 Titan Breach · #'||r.rk||' on '||to_char(d,'Mon DD'),
        'You dealt '||to_char(r.score,'FM999,999,999,999')||' damage to the titan and finished #'||r.rk||' in the server. Here is your ranked cache.'||note,
        breach_scale_v2(rw->(r.rk-1)::int,total)||jsonb_build_object('title','Titan Breach #'||r.rk));
    else
      perform mail_send_v2(r.user_id,'reward','Titan Breach · rank #'||r.rk||' on '||to_char(d,'Mon DD'),
        'You dealt '||to_char(r.score,'FM999,999,999,999')||' damage to the titan. Top 5 earn ranked caches; here is your share for joining the fight.'||note,
        breach_scale_v2('{"cr":150000,"ing":20}'::jsonb,total));
    end if;
    n:=n+1;
  end loop;
  select jsonb_agg(jsonb_build_object('name',name,'ship',ship,'score',score) order by score desc) into top from (select * from breach_v2 where day=d and done_at is not null and score>0 order by score desc limit 5) t;
  if n>0 then insert into feed_v2_events(kind,user_id,name,data) values('breach_results',null,null,jsonb_build_object('day',d,'top',top,'n',n)); end if;
  return n;
end $function$;
