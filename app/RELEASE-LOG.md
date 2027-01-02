# App release log

Written by the once-a-morning app release. The newest entries go at the top. "Game" is the web build (version.json / LF_BUILD) that each app build packages.

## Android (com.lootfleet.app)

| Date | App version | Game | Track / status | Notes |
|---|---|---|---|---|
| 2027-01-02 | 2.0.14 (code 2021) | 2.29.6 | production, sent for Google review (Jan 2, 09:17 CT) | Run 53315917015 (internal track, draft). 2.0.13 was live (published Jan 1) and nothing was in review, so it was promoted by hand in Play Console from library bundle 2021: release "2021 (2.0.14)", full rollout, release notes from What's New below. One warning, the usual one: no deobfuscation file. Managed publishing is off, so it goes live when Google approves it. |
| 2027-01-01 | 2.0.13 (code 2020) | 2.27.0 | LIVE in production (published Jan 1; sent for review 13:25 CT) | Promoted by hand in Play Console from library bundle 2020: release "2020 (2.0.13)", full rollout, release notes from What's New below. Two warnings: the usual missing deobfuscation file, and a larger download (the game pictures now ship inside the app). Managed publishing is off, so it goes live when Google approves it. Earlier state of this row: | Run 53161787712, started by hand from a chat after the scheduled run lost access to the repo. Supersedes 2.0.12 (never promoted). 2.0.10 is live in production (published Dec 30), so nothing is in review: promote library bundle 2020 to production in Play Console (full rollout, release notes from What's New below) and send for review. |
| 2026-12-31 | 2.0.12 (code 2019) | 2.22.0 | internal, draft (uploaded) | Run 52988625176. Production promotion pending: no Chrome in this run. Supersedes 2.0.11 (never promoted). If 2.0.10's review is done, promote library bundle 2019 to production in Play Console (full rollout, release notes from app/play-listing/whatsnew/whatsnew-en-US) and send for review. |
| 2026-12-30 | 2.0.11 (code 2018) | 2.21.4 | internal, draft (uploaded) | Run 52778324087. Production promotion pending: no Chrome in this run. 2.0.10 was sent for Google review early Dec 30; once that review is done, promote library bundle 2018 to production in Play Console (full rollout, release notes from app/play-listing/whatsnew/whatsnew-en-US) and send for review. |
| 2026-12-29 | 2.0.10 (code 2017) | 2.21.3 | production, sent for Google review (Dec 30, early morning CT) | Run 52549995948. Promoted by hand from library bundle 2017, full rollout. |
| 2026-12-28 | 2.0.9 (code 2016) | 2.21.0 | LIVE in production (approved Dec 28) | Run 52323595862. 2.0.8 is live. Promoted by hand in Play Console from library bundle 2016: full rollout, release notes from app/play-listing/whatsnew/whatsnew-en-US. |
| 2026-12-27 | 2.0.8 (code 2015) | 2.19.6 | production, sent for Google review (Dec 27, evening CT) | Run 52128457810. Promoted by hand in Play Console from library bundle 2015: full rollout, release notes from app/play-listing/whatsnew/whatsnew-en-US. |
| 2026-12-26 | 2.0.7 (code 2014) | 2.19.5 | production, LIVE: approved and released by Google by 12:03 CT (sent for review 11:50 CT) | Run 51966564551. Adds the store rating sheet and links into the app. Promoted by hand in Play Console: new production release from library bundle 2014, two-line release notes (app/play-listing/whatsnew/whatsnew-en-US), full rollout. Sent in one submission with the new Data safety form; Play was still running its quick checks when it was sent. One warning, as on every build: no deobfuscation file. |
| 2026-12-25 (evening) | 2.0.6 (code 2011) | 2.19.3 | production, LIVE: released by Google on Dec 25 at 23:48 CT (sent for review 23:41 CT) | Built on Sina's "Launch everything" order. The workflow's production upload was refused again ("The caller does not have permission"), so the bundle went to the internal track as a draft and was promoted by hand in Play Console: new production release from the library bundle, release name "2011 (2.0.6)", full rollout, release notes as in app/play-listing/whatsnew/whatsnew-en-US. Google's quick checks passed, the review took a few minutes, and with managed publishing off the release went out by itself: Play Console shows "Available on Google Play", 178 countries. One warning on the release, the usual one: no deobfuscation file. Code 2010 (game 2.19.1) was an earlier build the same evening and was not used. |
| 2026-12-25 | 2.0.5 (code 2007) | 2.15.0 | production, sent for Google review (10:28 CT) | 2.0.3 was live, so 2.0.5 was promoted by hand in Play Console: new production release from the library bundle 2007, release notes from What's New below, full rollout, sent for review. Managed publishing is off, so it goes live when Google approves it. Supersedes 2.0.4 (never promoted). The internal track still shows 2.0.5 as a paused draft; that does not matter. |
| 2026-12-24 | 2.0.4 (code 2006) | 2.6.2 | internal (uploaded) | Production promotion pending: no Chrome in this run. In Play Console, promote to production (full rollout) once 2.0.3's review is done, and send for review. |
| 2026-12-23 | 2.0.3 (code 2005) | 2.0.2 | production, sent for Google review | Promoted from internal to production by hand in Play Console and sent for review (full rollout). |
| 2026-12-23 (earlier) | 2.0.3 (code 2005) | 2.0.2 | internal, draft | Production upload refused: "The caller does not have permission". The Play service account needs release access to production, or the app needs its first production release set up in Play Console. The internal release is a draft, so it has to be rolled out in Play Console. |
| 2026-12-21 | 2.0.0 (code 2002) | 1.7.x | AAB artifact only | Built before the Play upload was set up. Not uploaded. |

## iOS (App Store, app id 6785651473)

| Date | App version | Game | Status | Notes |
|---|---|---|---|---|
| 2027-01-02 | 2.0.14 (build 2030) | 2.29.6 | uploaded, not submitted (App Store Connect is still signed out in Sina's Chrome, seen Jan 2 09:18 CT) | Run 53315919354 on macos-15-intel, upload succeeded. Supersedes 2.0.13 (build 2029, never submitted). Nothing is in review: once Sina signs in, rename the prepared 2.0.10 page to 2.0.14 (or create 2.0.14), attach build 2030, What's New below, release automatically, finish the iPad preview, then Add for Review. |
| 2027-01-01 | 2.0.13 (build 2029) | 2.27.0 | uploaded, not submitted (App Store Connect is signed out in Sina's Chrome, seen Jan 1 13:26 CT) | Run 53161789827 on macos-15-intel, upload succeeded (same notice 90725 about the iOS 27 SDK). Supersedes 2.0.12 (build 2028, never submitted). Nothing is in review: rename the prepared 2.0.10 page to 2.0.13 (or create 2.0.13), attach this build, What's New below, release automatically, finish the iPad preview, then Add for Review. |
| 2026-12-31 | 2.0.12 (build 2028) | 2.22.0 | uploaded, not submitted | Run 52988627832 on macos-15-intel, upload succeeded (same notice 90725 about the iOS 27 SDK). Submission pending: no browser in this run. Supersedes 2.0.11 (build 2027, never submitted). Nothing is in review, so once Sina signs in to App Store Connect: rename the prepared 2.0.10 page to 2.0.12 (or create 2.0.12), attach build 2028, What's New below, release automatically, finish the iPad preview, then Add for Review. |
| 2026-12-30 | 2.0.11 (build 2027) | 2.21.4 | uploaded, not submitted | Run 52778328243 on macos-15-intel, upload succeeded (same notice 90725 about the iOS 27 SDK). Submission pending: no browser in this run. Nothing is in review (2.0.10 was never submitted), so once Sina signs in to App Store Connect, the prepared 2.0.10 page can be renamed to 2.0.11 with build 2027 attached (or create 2.0.11), What's New below, release automatically, then Add for Review. |
| 2026-12-29 | 2.0.10 (build 2026) | 2.21.3 | version page prepared, NOT submitted: App Store Connect signed out before the iPad preview went in | Run 52460165370. Build 2026 attached, What's New written, iPhone app preview (sizzle reel) uploaded as the first tile. Left to do once Sina signs in: add zz-sizzle-ipad.mp4 (reel-media branch) as the iPad 13" preview, set both poster frames to about 2 s, then Add for Review. Do not build another 2.0.10. |
| 2026-12-28 | 2.0.9 (build 2025) | 2.21.0 | LIVE (Ready for Distribution, Dec 28 evening CT) | Run 52323599842 on macos-15-intel, upload succeeded (same Apple notice 90725 about the iOS 27 SDK from April 2027). Review notes updated: the app opens straight into a training flight. 2.0.8 is live. |
| 2026-12-27 | 2.0.8 (build 2024) | 2.19.6 | Waiting for Review (submitted Dec 27 17:24 CT) | Run 52128460126. Version 2.0.8 created in App Store Connect, build 2024 attached, What's New from the Play notes, automatic release to all users. New versions open pre-filled with the previous What's New: clear it before typing. |
| 2026-12-26 | 2.0.7 (build 2023) | 2.19.5 | uploaded, not submitted | Run 51966566657 on macos-15-intel, upload succeeded. One Apple notice (90725): from April 2027 uploads need the iOS 27 SDK (Xcode 27). Submission pending: no browser in this run, and 2.0.6 (build 2021) was last seen Waiting for Review. Once 2.0.6 is through review, create version 2.0.7 in App Store Connect, attach build 2023, What's New below, release automatically. |
| 2026-12-25 (evening) | 2.0.6 (build 2021) | 2.19.3 | LIVE on the App Store (seen on the public page Dec 27: version 2.0.6, new name, 13+; submitted Dec 25 23:46 CT) | Built on macos-15-intel. Build 2021 attached to version 2.0.6 and submitted in one submission with the three Black Market in-app purchases (bm_nightshade, bm_hemlock, bm_basilisk): "4 Items Submitted". The submission carries the new name "Loot Fleet: Space Shooter RPG", the subtitle, the categories (Action, Role Playing), the 13+ age rating and both new screenshot sets. Release is automatic after approval. Build 2020 (game 2.19.1) was an earlier upload the same evening and was not used. |
| 2026-12-25 | 2.0.5 (build 2018) | 2.15.0 | uploaded, not submitted | Built on macos-15-intel. Supersedes 2.0.4 (build 2017, never submitted). Submission pending: no browser in this run. In App Store Connect, create version 2.0.5 (or rename the 2.0.4 draft if one exists), attach build 2018, What's New below, release automatically. |
| 2026-12-24 | 2.0.4 (build 2017) | 2.6.2 | uploaded, not submitted | Built on macos-15-intel. 2.0.3 is live, so nothing is in review: 2.0.4 is ready to submit in App Store Connect (create version 2.0.4, attach build 2017, What's New below, release automatically). Not submitted because this run had no browser. |
| 2026-12-23 | 2.0.3 (build 2016) | 2.1.2 | LIVE on the App Store (released 2026-12-23 21:49 UTC) | Built on macos-15-intel (Apple-silicon runners had no capacity; ios-release.yml now takes a `runner` input). 2.0.1 was approved (Ready for Distribution). Submitted by hand in App Store Connect. Next iOS version is 2.0.4; while 2.0.3 is in review, upload only. |
| 2026-12-23 (earlier) | 2.0.3 | 2.0.2 | not built | Four runs failed with "job was not acquired" because no macOS (macos-26) runner was free. This includes the one retry. The next run should use 2.0.3. |
| 2026-12-22 | 2.0.2 | 1.7.9 | uploaded, not submitted | |
| 2026-12-22 | 2.0.1 | — | Waiting for Review | |

## Store work, state on 2026-12-26 at 12:10 CT

Sina's go-ahead for the items below: "Do everything you suggest" (chat, 2026-12-26 08:23 CT).

Done on 2026-12-26:

- Google Play listing: LIVE (sent 06:25 CT, approved within minutes). Seven changes: app name, short description, full description, feature graphic, phone screenshots, 7-inch and 10-inch tablet screenshots. AI asset declaration: "Don't label assets" (Sina's decision). Category Adventure to Action (approved) and five tags (see app/play-listing/listing.md).
- Google Play update card (promotional content event 4830354762302123247): submitted 08:55 CT with "Don't label assets". Shown as Not started; runs 2026-12-30 13:11 UTC to 2027-01-27, 177 countries. No video on it: an event locks once submitted and the trailer was not on YouTube.
- Google Play Loot Coins packs: the purchase options lc25, lc50, lc75 and lc100 were deactivated (09:00 CT). The four products (lc_25, lc_50, lc_75, lc_100) still exist with 0 active purchase options and can be reactivated. The current game never offers them.
- Google Play Data safety: new form saved and sent for review 11:50 CT, with app 2.0.7; both were approved and published within about ten minutes (Play Console notice "App update published", production track shows 2014 as the latest release). Answers are in app/play-listing/listing.md. Account deletion link: https://lootfleet.com/delete-account (new page).
- Server: delete-account-v2 (version 7) now also removes the pilot's rows in the tables that have no foreign key to the account (event results, feed entries, leaderboard snapshots, mail, Pro history, titan orders, siege log). iap-android-debug-grant (version 11) is a stub that answers 410; it grants nothing. The self-test Google token was cleared from Sina's Pro record (Pro unchanged).
- Google Play content rating: new questionnaire submitted 12:04 CT and sent for review. Sina's decision in chat at 12:02 CT, after seeing both sets of ratings: keep Loot Fleet Pro's +50% part drop chance ("Keep it as is"), so the question about random items and drop boosts is answered Yes. Ratings shown on the summary: Brazil 18+, Australia Mature (Chance-Based In-Game Purchases), Germany USK 12 (Increased Incentives to Buy), ESRB Everyone 10+ (Fantasy Violence), PEGI 7, Korea All ages (Violence, Random Box), Taiwan PG 12, Indonesia 13+, Saudi Arabia 7, rest of world 7+; "Users Interact" and "In-Game Purchases (Includes Random Items)" everywhere. If the Pro drop boost is ever removed, a new questionnaire with No gives Brazil 14+, Australia PG, Germany USK 6. All answers are in app/play-listing/listing.md.

Done on 2026-12-27:

- App Store privacy label published. All four Loot Coins packs removed from sale. Nightshade promo image saved, not submitted.
- Mail: lootfleet.com MX points to the existing Microsoft 365 mailbox game@lootfleet.com; support@ and privacy@ are aliases of it. Test message sent 2026-12-28 15:55 CT: no bounce, so Microsoft 365 accepts it; that test was invisible because Gmail hides copies of your own mail. Second test the same evening from another address arrived: support@ forwards to the owner inbox and works. Google Play trader status declared by Sina 2026-12-28. The website's outgoing mail records were not touched.
- Facebook: Meta app "Loot Fleet Poster" created for posting reels by API, edge function fb-post deployed, waiting for two secrets. reel_5 posted by hand.

Waiting on Sina:

- Google Play public contact email: NOT changed. support@lootfleet.com and privacy@lootfleet.com cannot receive mail: lootfleet.com has no MX records (checked 2026-12-26). The site, the game, the Terms and both store listings give those addresses.
- Deleting the fake Nightshade row on the sinatest account (bm_own_v2, ref test-not-a-real-purchase-token): Supabase asks the owner to confirm deletes and the question timed out unanswered.
- App Store: 2.0.6 is live, so 2.0.8 (build 2024) can be submitted. App Store Connect on Sina's PC has been signed out since the night of Dec 25, so that submission, the App Privacy label, the age rating answers (they predate chat), taking the Loot Coins packs off sale, the promoted-purchase images and the previews all wait for his sign-in.
- Trailers: both files were delivered to Sina; the YouTube upload (needed for the Play listing video) and the App Store preview upload are his, because the files are larger than the 3.8 MB the browser tool can upload.
- App Store Connect shows two notices for China mainland distribution, both due by Jan 31, 2027: a security assessment and an AI-generated content (AIGC) services declaration.
- Play target audience (18 and over only today, set Jun 30), the trader status declaration (due Feb 2027) and the Korea rating number in App Store Connect.

## What's New (2027-01-02, app 2.0.14 / game 2.29.6)

- New crew bay: your pilot, ship and copilot side by side in live 3D
- Ship pictures in chat, rankings, the galaxy map, sieges and the Arena
- Titans now live in the Shipyard, so the Fleet menu is simpler
- Faster loading that recovers from a slow connection by itself
- Safer saves, small fixes and polish

## What's New (2027-01-01, app 2.0.13 / game 2.27.0)

- New: pilots. Open Pilot Boxes, claim a free box every day, and trade up spares
- Every ship and Titan rebuilt: bigger, more detailed, with neon trim
- Your whole fighter wing now joins boss fights
- New frontier: Outer Reach and Deep Void, plus tougher rich zones
- Simpler menus, shorter pop-ups and faster ship loading

## What's New (2026-12-31, app 2.0.12 / game 2.22.0)

- Your fleet now has a place on the galaxy map, right where it last fought
- Warping far from your fleet costs more, so a solid home zone pays off
- Systems that touch your zone are free to cross
- Move your fleet to any system you hold
- Small fixes and polish

## What's New (2026-12-30, app 2.0.11 / game 2.21.4)

- A Capitol City siege won in just seconds now counts as a win
- Quick wins also count in galaxy captures and Titan Breach
- Small fixes and polish

## What's New (2026-12-29, Android 2.0.10 / game 2.21.3)

- Clearer account deletion: Pro pilots are reminded that deleting the account does not cancel the subscription
- Stability improvements
- Small fixes and polish

## What's New (2026-12-28, app 2.0.9 / game 2.21.0)

- Capitol City: a new three-stage city siege
- The Titan Forge and the Imperion super titan, plus lower Pro Titan prices
- Redesigned citadels and a clearer galaxy map
- A What's New screen that explains new features
- Safer saves and copilot fixes

## What's New (2026-12-27, app 2.0.8 / game 2.19.6)

- The rating prompt now appears a little sooner, only back in the hangar after a win, and at most once a month
- Clearer steps for deleting your account
- Small fixes and polish

## What's New (2026-12-26, app 2.0.7 / game 2.19.5)

Google Play (as submitted; the text in app/play-listing/whatsnew/whatsnew-en-US):

- Links can open a page of the game directly, like the Black Market
- After a win, you can now rate Loot Fleet without leaving the game

## What's New (2026-12-25 evening, app 2.0.6 / game 2.19.3)

Google Play (the text in app/play-listing/whatsnew/whatsnew-en-US):

- The Black Market is open: three venom warships with drone wings of 5, 10 and 20
- Ten defensive systems join the upgrade cards
- Cryo Pulse now freezes ships solid
- Fighters are twice the size and trail a braid of light
- Fighter wings take cryo, incendiary and shock rounds
- Auto battle follows the build order you set
- Clearer flight screen and level-up cards on phones
- Fairer galaxy sieges on citadel systems

App Store (saved on the 2.0.6 version page; iOS is coming from game 2.1.2, so its list is longer): see app/appstore-listing/listing.md.

## What's New (2026-12-25, app 2.0.5 / game 2.15.0)

- Copilot: from pilot level 50 a second ship flies beside you
- Rebuilt enemy warships, explosions and weapon effects
- New HUD, results screen and level-up cards with before and after numbers
- Redesigned Fleet tab and easier phone menus with tabs in thumb reach
- Fairer galaxy sieges, a guided first flight and lots of fixes

## What's New (2026-12-24, app 2.0.4 / game 2.6.2)

- New low-orbit zones with layered scenery, asteroid belts and orbital stations
- Titan class ships and the daily Titan Breach event
- Fleet Mail to keep in touch with your fleet
- Nanocores, plus daily, weekly and monthly missions
- Idle earnings now pay out continuously

## What's New (2026-12-23 draft)

- New Pilot Academy: train weapon specialists for big damage boosts
- Fresh planet backdrops, Dreadnoughts and tougher enemies
- Attack alerts when your systems are under fire
- New Settings screen, Sell All for loot, and smarter Auto battle
- Smoother mobile menus and a compact phone HUD
