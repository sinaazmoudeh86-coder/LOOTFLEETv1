-- Loot Fleet v2 · Black Market (2.18.0): which pilot owns which bought ship.
-- Applied to the project on 2026-12-25 as migration "bm_own_v2_black_market_ownership".
-- Rows are written only by the payment functions (bm-shop-v2 and stripe-webhook-v2, service role) after a verified payment.
-- A pilot can read their own rows and nothing else; there is no insert, update or delete policy, so the game cannot grant itself a ship.
create table if not exists public.bm_own_v2 (
  user_id uuid not null references auth.users(id) on delete cascade,
  sku text not null,              -- the ship: nightshade, hemlock, basilisk
  src text not null,              -- where the payment was made: stripe (later: apple, google)
  ref text not null,              -- the payment's id there (Stripe payment intent)
  amount integer,                 -- what was paid, in US cents
  at timestamptz not null default now(),
  primary key (user_id, sku)
);
-- one payment can only ever be used by one pilot
create unique index if not exists bm_own_v2_src_ref on public.bm_own_v2 (src, ref);
alter table public.bm_own_v2 enable row level security;
create policy "bm_own_v2 read own" on public.bm_own_v2 for select using ((select auth.uid()) = user_id);
comment on table public.bm_own_v2 is 'Black Market ship ownership per pilot. Rows are inserted by bm-shop-v2 / stripe-webhook-v2 after a verified payment; pilots can only read their own rows.';
