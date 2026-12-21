# Loot Fleet 1.5: deploy with GitHub and Vercel

This folder is the whole of lootfleet.com for v2: the marketing site **and** the
game. It is a static site, so there is no build step. Deploying it to the
lootfleet.com Vercel project replaces the v1 site; old v1 URLs redirect to their
v2 equivalents.
Accounts use the **same Supabase project as the original Loot Fleet**
(`emldvvlaanyivpmxyylr`), so every existing player can log straight in with
Google, Apple or email. v2 keeps its saves and leaderboard in **new tables**
(`saves_v2`, `lb_v2`), so the original game's data is never touched.

## What's in the folder

| File | What it does |
|---|---|
| `index.html` | Landing page (the new lootfleet.com home) |
| `game.html` | The game, including the login screen. `game.html#signup` and `game.html#login` open the matching login tab |
| `guides.html`, `support.html` | Player guide and support/FAQ |
| `privacy.html`, `terms.html` | Legal, updated for v2 and the Pro subscription. **Have these reviewed before launch** |
| `site.css`, `fonts/`, `img/` | Site styles, self-hosted Chakra Petch font (SIL OFL) and screenshots |
| `sw.js` | Removes v1's offline cache from returning visitors' browsers. Keep it for a few months |
| `robots.txt`, `sitemap.xml` | Search engines |
| `config.live.js` | Supabase URL and public (anon) key, Pro checkout link, site URL for invite links. Players start as guests and are prompted to create an account; leave the Supabase strings empty only for an offline test build |
| `vendor/` | three.js 0.160 and supabase-js 2.45.4, self-hosted so the game doesn't depend on outside CDNs (licences included) |
| `404.html` | Not-found page (Vercel serves it automatically) |
| `logo.webp`, `icon-192.png`, `icon-512.png`, `manifest.json` | Branding and install icon |
| `vercel.json` | Clean URLs, redirects for old v1 pages, security and cache headers |
| `supabase/lootfleet-v2.sql` | Saves and leaderboard. Run once in Supabase |
| `supabase/pro-v2.sql` | Pro entitlement table. Run once in Supabase |
| `supabase/referrals-v2.sql` | Bring-a-friend referrals. Run once in Supabase |
| `supabase/territory-v2.sql` | Live galaxy turf war (shared ownership, claim/release functions, Realtime). Run once in Supabase |
| `ships/` | The 21 ship models (GLB). Keep them next to `game.html` |
| `supabase/functions/stripe-webhook-v2/index.ts` | Stripe → Pro webhook (Edge Function) |

## 1. Supabase (5 min)

1. Open the Loot Fleet project at **supabase.com** → **SQL Editor** → **New query**.
2. Paste all of `supabase/lootfleet-v2.sql` → **Run**. It's safe to run again.
   Then do the same, in this order, with `supabase/pro-v2.sql`, `supabase/referrals-v2.sql`
   and `supabase/territory-v2.sql`.
3. **Authentication → URL Configuration → Redirect URLs** → add your v2 address,
   for example:
   * `https://lootfleet.com/game` (the game's address with clean URLs on)
   * `https://lootfleet-v2.vercel.app/game` (your Vercel preview domain)
   Keep the existing lootfleet.com entries. If v2 replaces the live site, set
   **Site URL** to `https://lootfleet.com/game`.

Google and Apple are already switched on from the original setup, and their
redirect goes to the Supabase callback, so nothing changes on Google's side.
**Apple only:** if v2 lives on a new domain, add that domain to your Services
ID → *Sign In with Apple* → **Domains and Subdomains** (see OAUTH-SETUP.md,
Part 2 Step 2).

## 2. GitHub (5 min)

```bash
cd lootfleet-v2
git init
git add .
git commit -m "Loot Fleet v2 build 2.0.0"
git branch -M main
git remote add origin https://github.com/YOUR-ACCOUNT/lootfleet-v2.git
git push -u origin main
```

Or on github.com: **New repository** → **uploading an existing file** → drag
in everything from this folder → **Commit**.

## 3. Vercel (3 min)

1. **vercel.com → Add New → Project** → import the `lootfleet-v2` repo.
2. **Framework Preset:** `Other`. Leave Build Command and Output Directory empty.
3. **Deploy.**
4. Optional: **Settings → Domains** → add `v2.lootfleet.com` (or `lootfleet.com`
   when v2 replaces the original). Add whatever domain you use to the Supabase
   Redirect URLs from step 1.

Every push to `main` redeploys automatically.

## 4. Test it

* Open the site → **Log in** with an existing Loot Fleet account → you land in
  the hangar. Pilot tab shows your email and **Cloud saved**.
* Play a run, then open the site on another device and log in → same fleet.
* Open the game in a private window: you land straight in the training flight. Play, then tap **Save** in the top bar →
  create an account → the guest progress moves into the new account.

## How saves work

* Every change saves to the device instantly, then syncs to `saves_v2` about
  2.5 seconds later, and again when the tab is hidden or closed.
* Writes are compare-and-set: if two devices play at once, the one with less
  progress picks up the other's save instead of erasing it.
* Guests save on their device only. The first time a guest signs into an
  account with no v2 save, their guest progress moves into the account.

## If a sign-in button doesn't work

The login screen prints the reason under the buttons.

| Message | Fix |
|---|---|
| "That sign-in option isn't switched on yet" | Provider toggle is off in Supabase → Authentication → Providers |
| "rejected the return address" / bounces back to login | Add the site to Supabase → URL Configuration → Redirect URLs |
| `invalid_client` on Apple's page | Add the new domain to the Apple Services ID |
| Buttons do nothing, a note says you're in preview | `config.live.js` is empty, or you're viewing the Claude preview (sign-in only works on your own domain) |

## 5. Loot Fleet Pro (Stripe, about 15 min)

Pro works like the original game: Stripe checkout, a webhook writes `pro_until`
to Supabase, and the game reads it. The browser can never grant Pro to itself.

1. **SQL:** run `supabase/pro-v2.sql` in the SQL Editor.
2. **Stripe product:** Products → add **Loot Fleet Pro**, recurring monthly
   ($19.99, or reuse the original Pro price). Create a **Payment Link** for it.
   After payment → redirect to your v2 URL.
3. **Edge Function:** Supabase → Edge Functions → deploy `stripe-webhook-v2`
   from `supabase/functions/stripe-webhook-v2/index.ts`. Turn **Verify JWT off**.
   Add secrets `STRIPE_SECRET_KEY` and `STRIPE_WEBHOOK_SECRET`.
4. **Stripe webhook:** Developers → Webhooks → add endpoint
   `https://emldvvlaanyivpmxyylr.supabase.co/functions/v1/stripe-webhook-v2` with events
   `checkout.session.completed`, `invoice.paid`, `customer.subscription.updated`,
   `customer.subscription.deleted`. Copy its signing secret into `STRIPE_WEBHOOK_SECRET`.
5. **Config:** paste the Payment Link into `proLink` in `config.live.js`, and your
   customer-portal login link into `proPortal`. Push. Vercel redeploys.

The game adds `client_reference_id` (the player's account id) and their email
to the link, so the webhook knows who paid. After checkout opens, the game checks
for Pro every 10 seconds for 5 minutes, and again whenever the tab regains focus.
Cancelled subscriptions simply run to the end of the paid month (plus one day of grace).
Guests must sign in before they can subscribe.

**iOS/Android apps:** Apple and Google require their own in-app purchase for
digital subscriptions. The web checkout above is for the browser game. The
original's `iap-validate` flow can write the same `pro_v2` table when the
native apps ship.

## Season clock

Tour of Duty seasons are 8 weeks long and begin Monday 7 Dec 2026 (UTC). Season 2
starts on its own 1 Feb 2027 with fresh boards and ladder. The season clock reads the
device time, the same as daily missions, so a player who changes their clock can
shift their own daily resets. Moving this to server time is a follow-up.


## Launch-day checks (1.0)

* **Accounts are required to play.** New visitors land on Create account; returning players on lootfleet.com/game#login.
  Old guest progress on a device moves into the account the first time that person signs up there.
* **Email confirmation:** in Supabase → Authentication → Providers → Email, decide on "Confirm email".
  On: email sign-ups must click a link before playing (slower start). Off: they're in instantly.
  Google and Apple sign-ups are instant either way.
* **Analytics:** in Vercel → your project → Analytics → **Enable Web Analytics**. Page views work on every plan;
  the in-game funnel events (`training_done`, `first_ship`, `planet_conquered`, `idle_start`, `pro_checkout`,
  `cta_click`) need a plan with custom events. Nothing is sent until it's enabled.
* **Run all three SQL files** in `supabase/` (saves, Pro, referrals) and deploy the Stripe webhook.
* **Test on real phones** (an iPhone and an Android) before announcing: sign up, training flight, ship pick, one sector, Idle.
* The game reports its version as **1.0.0**. The `LF-ALLSHIPS` redeem code only works in previews and on localhost.

## 1.1–1.2: fleet, arsenal and balance
- Ship models live in `ships/*.glb` (meshopt-compressed glTF, about 2.5 MB total). The game loads the player's ship and the three starters first, then the rest in the background; a simple stand-in shows until each model arrives.
- `vendor/three/examples/jsm/loaders/GLTFLoader.js` and `vendor/three/examples/jsm/libs/meshopt_decoder.module.js` are required. Keep them with the other vendor files.
- `vercel.json` caches `/ships/` for 7 days. If you replace a model, rename it or wait out the cache.
- Saves from 1.0 migrate on load (Kestrel → Razor, Aegis → Bastion and so on), keeping upgrades. Old leaderboard rows show the new ship name.
- Vesper is a free hero ship, unlocked by conquering The Core on Tier 1.
- 1.2 adds 10 weapons (unlocked by pilot level), weapon masteries, fighters that fetch loot and a smoother planet 4–5 difficulty curve. No new files or database changes.

## 1.3: live galaxy turf war
- **Run `supabase/territory-v2.sql` in the SQL Editor** (after the other SQL files). It creates the shared ownership table, the `claim_tile_v2` / `release_tile_v2` functions and adds the table to Realtime.
- Until that SQL has run, the game falls back to a local galaxy: the Galaxy tab shows "LOCAL MAP" and everything still works on the device.
- The map is now 468 systems in 12 rings. Rings 9–12 (Deep Rim) open after The Core at pilot levels 14, 18, 22 and 26.
- Capture shield 6 hours (server-enforced), 10-minute regroup after a failed siege (client), server cap 70 systems per pilot.
- First live session on a save publishes the systems that player already held, with a 1-hour shield. After that, the server is the truth: a system another pilot claims is removed from the loser's save.
- Trust: combat runs in the browser, so a determined cheater could call `claim_tile_v2` without fighting. Fine for a social map; verify wins on a server before territory carries real stakes.

## 1.4: open campaign galaxy
- 18 worlds in four regions around a black hole (the Singularity). Conquering a world opens every hyperlane out of it; the Singularity opens after 3 of the 5 Inner Reach worlds. Conquering it unlocks the next Campaign Tier (no cap).
- Existing saves keep their progress: the eight original worlds keep their ids, and the old route still connects.
- Galaxy territory rings now follow how many campaign Outposts you've cleared; the Deep Rim needs 10 conquered worlds. No server changes.

## 1.5: play first, save later
- "Play free now" goes straight into the training flight as a guest; no login screen. `game.html#login` / `#signup` still open the sign-in sheet for returning players.
- Guests are nagged to create an account but never blocked: save sheet after the first ship, the first world conquered, 5 runs, pilot level 6, then every 6 runs (max once per 15 minutes); a "Not saved · Save" pill in the header; a "Save my fleet" card on results; sign-up prompts on the live galaxy and Pro. Guest progress moves into the new account.
- Analytics: `save_prompt` (with the reason) and `signup_from_prompt` measure the funnel.
- Economy: ship prices ×5 with +6% compounding per rank. Loot: 10 tiers gated by world threat and Campaign Tier. Tabs renamed: Loadout → Loot, Command → Missions.
