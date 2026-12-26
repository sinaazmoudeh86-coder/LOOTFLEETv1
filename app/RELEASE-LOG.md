# App release log

Written by the once-a-morning app release. The newest entries go at the top. "Game" is the web build (version.json / LF_BUILD) that each app build packages.

## Android (com.lootfleet.app)

| Date | App version | Game | Track / status | Notes |
|---|---|---|---|---|
| 2026-12-26 | 2.0.7 (code 2014) | 2.19.5 | internal, draft (uploaded) | Run 51966564551. Adds the store rating sheet and links into the app. Production promotion pending: no Chrome in this run. In Play Console, promote the 2014 (2.0.7) bundle to production (full rollout; notes in app/play-listing/whatsnew/whatsnew-en-US) and send for review. 2.0.6 is live, so nothing blocks it. |
| 2026-12-25 (evening) | 2.0.6 (code 2011) | 2.19.3 | production, LIVE: released by Google on Dec 25 at 23:48 CT (sent for review 23:41 CT) | Built on Sina's "Launch everything" order. The workflow's production upload was refused again ("The caller does not have permission"), so the bundle went to the internal track as a draft and was promoted by hand in Play Console: new production release from the library bundle, release name "2011 (2.0.6)", full rollout, release notes as in app/play-listing/whatsnew/whatsnew-en-US. Google's quick checks passed, the review took a few minutes, and with managed publishing off the release went out by itself: Play Console shows "Available on Google Play", 178 countries. One warning on the release, the usual one: no deobfuscation file. Code 2010 (game 2.19.1) was an earlier build the same evening and was not used. |
| 2026-12-25 | 2.0.5 (code 2007) | 2.15.0 | production, sent for Google review (10:28 CT) | 2.0.3 was live, so 2.0.5 was promoted by hand in Play Console: new production release from the library bundle 2007, release notes from What's New below, full rollout, sent for review. Managed publishing is off, so it goes live when Google approves it. Supersedes 2.0.4 (never promoted). The internal track still shows 2.0.5 as a paused draft; that does not matter. |
| 2026-12-24 | 2.0.4 (code 2006) | 2.6.2 | internal (uploaded) | Production promotion pending: no Chrome in this run. In Play Console, promote to production (full rollout) once 2.0.3's review is done, and send for review. |
| 2026-12-23 | 2.0.3 (code 2005) | 2.0.2 | production, sent for Google review | Promoted from internal to production by hand in Play Console and sent for review (full rollout). |
| 2026-12-23 (earlier) | 2.0.3 (code 2005) | 2.0.2 | internal, draft | Production upload refused: "The caller does not have permission". The Play service account needs release access to production, or the app needs its first production release set up in Play Console. The internal release is a draft, so it has to be rolled out in Play Console. |
| 2026-12-21 | 2.0.0 (code 2002) | 1.7.x | AAB artifact only | Built before the Play upload was set up. Not uploaded. |

## iOS (App Store, app id 6785651473)

| Date | App version | Game | Status | Notes |
|---|---|---|---|---|
| 2026-12-26 | 2.0.7 (build 2023) | 2.19.5 | uploaded, not submitted | Run 51966566657 on macos-15-intel, upload succeeded. One Apple notice (90725): from April 2027 uploads need the iOS 27 SDK (Xcode 27). Submission pending: no browser in this run, and 2.0.6 (build 2021) was last seen Waiting for Review. Once 2.0.6 is through review, create version 2.0.7 in App Store Connect, attach build 2023, What's New below, release automatically. |
| 2026-12-25 (evening) | 2.0.6 (build 2021) | 2.19.3 | submitted to App Review (23:46 CT) | Built on macos-15-intel. Build 2021 attached to version 2.0.6 and submitted in one submission with the three Black Market in-app purchases (bm_nightshade, bm_hemlock, bm_basilisk): "4 Items Submitted". The submission carries the new name "Loot Fleet: Space Shooter RPG", the subtitle, the categories (Action, Role Playing), the 13+ age rating and both new screenshot sets. Release is automatic after approval. Build 2020 (game 2.19.1) was an earlier upload the same evening and was not used. |
| 2026-12-25 | 2.0.5 (build 2018) | 2.15.0 | uploaded, not submitted | Built on macos-15-intel. Supersedes 2.0.4 (build 2017, never submitted). Submission pending: no browser in this run. In App Store Connect, create version 2.0.5 (or rename the 2.0.4 draft if one exists), attach build 2018, What's New below, release automatically. |
| 2026-12-24 | 2.0.4 (build 2017) | 2.6.2 | uploaded, not submitted | Built on macos-15-intel. 2.0.3 is live, so nothing is in review: 2.0.4 is ready to submit in App Store Connect (create version 2.0.4, attach build 2017, What's New below, release automatically). Not submitted because this run had no browser. |
| 2026-12-23 | 2.0.3 (build 2016) | 2.1.2 | LIVE on the App Store (released 2026-12-23 21:49 UTC) | Built on macos-15-intel (Apple-silicon runners had no capacity; ios-release.yml now takes a `runner` input). 2.0.1 was approved (Ready for Distribution). Submitted by hand in App Store Connect. Next iOS version is 2.0.4; while 2.0.3 is in review, upload only. |
| 2026-12-23 (earlier) | 2.0.3 | 2.0.2 | not built | Four runs failed with "job was not acquired" because no macOS (macos-26) runner was free. This includes the one retry. The next run should use 2.0.3. |
| 2026-12-22 | 2.0.2 | 1.7.9 | uploaded, not submitted | |
| 2026-12-22 | 2.0.1 | — | Waiting for Review | |

## Store work left open on 2026-12-25

- Google Play listing: LIVE since 2026-12-26 (sent 06:25 CT, approved within minutes). Seven changes: app name, short description, full description, feature graphic, phone screenshots, 7-inch and 10-inch tablet screenshots. The "AI asset declaration" on the editor's Review step is set to "Don't label assets"; that was Sina's decision, given in chat that morning. The same day the category went from Adventure to Action (approved) and five tags were set (see app/play-listing/listing.md).
- App 2.0.7 (game 2.19.5) was built and uploaded on 2026-12-26: Android code 2014 on the internal track as a draft, iOS build 2023 in App Store Connect. Both still need the store step in a browser (see the tables). An App Store in-app event needs this build, because the event must link to the Market page.
- App Store: 2.0.6 (build 2021) was still Waiting for Review when last seen (Dec 25, 23:50 CT). The App Store Connect session on Sina's PC expired overnight, so its status was not read on Dec 26; Apple emails him when the review is complete.
- App Store Connect shows two notices for China mainland distribution, both due by Jan 31, 2027: a security assessment and an AI-generated content (AIGC) services declaration. Sina's to decide.
- Still Sina's calls from before: a new Play content-rating questionnaire (agreeing to IARC's terms), the Play data safety and target audience forms (last filled Jun 30, before chat and the Black Market), the trader status declaration, and the Korea rating number in App Store Connect.

## What's New (2026-12-26, app 2.0.7 / game 2.19.5)

- Links can now take you straight to a page in the game, like the Black Market
- Enjoying Loot Fleet? Now and then, after a win, you can rate it without leaving the game
- The in-game guide links straight to the Market
- Clearer privacy policy and account deletion steps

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
