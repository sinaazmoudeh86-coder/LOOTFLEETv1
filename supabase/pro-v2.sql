-- Loot Fleet v2 · Pro entitlement. Run once in Supabase > SQL Editor.
-- Only the stripe-webhook-v2 Edge Function (service role) writes this table.
-- Players can read their own row; nobody can write it from the browser.
create table if not exists public.pro_v2 (
  user_id         uuid primary key references auth.users(id) on delete cascade,
  pro_until       timestamptz not null,
  stripe_customer text,
  stripe_sub      text unique,
  updated_at      timestamptz not null default now()
);
alter table public.pro_v2 enable row level security;
drop policy if exists "pro_v2 read own" on public.pro_v2;
create policy "pro_v2 read own" on public.pro_v2 for select using (auth.uid() = user_id);
-- No insert/update/delete policies on purpose: the service role bypasses RLS.
