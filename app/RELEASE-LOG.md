# App release log

Written by the once-a-morning app release. The newest entries go at the top. "Game" is the web build (version.json / LF_BUILD) that each app build packages.

## Android (com.lootfleet.app)

| Date | App version | Game | Track / status | Notes |
|---|---|---|---|---|
| 2026-12-25 (evening) | 2.0.6 (code 2011) | 2.19.3 | internal, draft | Built on Sina's "Launch everything" order. Supersedes code 2010 (game 2.19.1, also an internal draft). The workflow first tried the production track with a full rollout and Google refused it again ("The caller does not have permission"), so the bundle is a draft on the internal track with its release notes (app/play-listing/whatsnew/whatsnew-en-US). Still to do in Play Console: promote code 2011 to production (full rollout) and send for review. Not done because Chrome on Sina's PC was not reachable this evening. |
| 2026-12-25 | 2.0.5 (code 2007) | 2.15.0 | production, sent for Google review (10:28 CT) | 2.0.3 was live, so 2.0.5 was promoted by hand in Play Console: new production release from the library bundle 2007, release notes from What's New below, full rollout, sent for review. Managed publishing is off, so it goes live when Google approves it. Supersedes 2.0.4 (never promoted). The internal track still shows 2.0.5 as a paused draft; that does not matter. |
| 2026-12-24 | 2.0.4 (code 2006) | 2.6.2 | internal (uploaded) | Production promotion pending: no Chrome in this run. In Play Console, promote to production (full rollout) once 2.0.3's review is done, and send for review. |
| 2026-12-23 | 2.0.3 (code 2005) | 2.0.2 | production, sent for Google review | Promoted from internal to production by hand in Play Console and sent for review (full rollout). |
| 2026-12-23 (earlier) | 2.0.3 (code 2005) | 2.0.2 | internal, draft | Production upload refused: "The caller does not have permission". The Play service account needs release access to production, or the app needs its first production release set up in Play Console. The internal release is a draft, so it has to be rolled out in Play Console. |
| 2026-12-21 | 2.0.0 (code 2002) | 1.7.x | AAB artifact only | Built before the Play upload was set up. Not uploaded. |

## iOS (App Store, app id 6785651473)

| Date | App version | Game | Status | Notes |
|---|---|---|---|---|
| 2026-12-25 (evening) | 2.0.6 (build 2021) | 2.19.3 | uploaded, not submitted | Built on macos-15-intel. Supersedes build 2020 (game 2.19.1, uploaded the same evening). Version 2.0.6 already exists in App Store Connect with its text, name "Loot Fleet: Space Shooter RPG", subtitle, categories, 13+ age rating and both screenshot sets. Still to do there: attach build 2021 to 2.0.6, press Add for Review on the three Black Market in-app purchases (bm_nightshade, bm_hemlock, bm_basilisk; their review notes and screenshots are saved), then submit the version. Not done because Chrome on Sina's PC was not reachable this evening. |
| 2026-12-25 | 2.0.5 (build 2018) | 2.15.0 | uploaded, not submitted | Built on macos-15-intel. Supersedes 2.0.4 (build 2017, never submitted). Submission pending: no browser in this run. In App Store Connect, create version 2.0.5 (or rename the 2.0.4 draft if one exists), attach build 2018, What's New below, release automatically. |
| 2026-12-24 | 2.0.4 (build 2017) | 2.6.2 | uploaded, not submitted | Built on macos-15-intel. 2.0.3 is live, so nothing is in review: 2.0.4 is ready to submit in App Store Connect (create version 2.0.4, attach build 2017, What's New below, release automatically). Not submitted because this run had no browser. |
| 2026-12-23 | 2.0.3 (build 2016) | 2.1.2 | LIVE on the App Store (released 2026-12-23 21:49 UTC) | Built on macos-15-intel (Apple-silicon runners had no capacity; ios-release.yml now takes a `runner` input). 2.0.1 was approved (Ready for Distribution). Submitted by hand in App Store Connect. Next iOS version is 2.0.4; while 2.0.3 is in review, upload only. |
| 2026-12-23 (earlier) | 2.0.3 | 2.0.2 | not built | Four runs failed with "job was not acquired" because no macOS (macos-26) runner was free. This includes the one retry. The next run should use 2.0.3. |
| 2026-12-22 | 2.0.2 | 1.7.9 | uploaded, not submitted | |
| 2026-12-22 | 2.0.1 | — | Waiting for Review | |

## Store work left open on 2026-12-25 (needs a browser signed in to Play Console and App Store Connect)

- Google Play listing: the new name, short and full description, feature graphic and eight 9:16 phone screenshots are saved as a draft. Still to add: the eight tablet screenshots in app/play-listing/tablet/ to both the 7-inch and the 10-inch slots, then send the listing for review.
- Google Play release: promote 2.0.6 (code 2011) from the internal track to production with a full rollout and send for review.
- App Store: attach build 2021 to version 2.0.6, add the three Black Market in-app purchases for review, submit.
- Not for the release run to decide (Sina's calls): a new Play content-rating questionnaire (agreeing to IARC's terms), the Play data safety and target audience forms (last filled Jun 30, before chat and the Black Market), the trader status declaration, and the Korea rating number in App Store Connect.

## What's New (2026-12-25 evening, app 2.0.6 / game 2.19.3)

Google Play (the text in app/play-listing/whatsnew/whatsnew-en-US):

- The Black Market is open: three venom warships with drone wings of 5, 10 and 20
- Ten defensive systems join the upgrade cards
- Cryo Pulse now freezes ships solid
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
