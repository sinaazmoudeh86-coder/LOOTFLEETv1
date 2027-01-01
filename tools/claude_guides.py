# Data for the "Build games with Claude" guide series on lootfleet.com (rendered by tools/site_build.py).
# Every example is a real Loot Fleet release: version, date and what shipped come from the git history
# (commit messages "x.y.z: ..."). The "ask" column is the request in plain words, reconstructed from that
# release note; say so on the pages. Keep claims true, and never mention features that are only a concept.

HUB = dict(
 slug='build-games-with-claude', name='Build games with Claude',
 title='How to Build a Game with Claude: Guides From a Shipped 3D Game',
 desc="Guides to building a video game with Claude, with real examples from Loot Fleet: core loop, balance, phones and app stores, accounts, saves and prompts.",
 h1='How to build a video game with <em>Claude</em>',
 lead="Loot Fleet is a free 3D space shooter built by a developer who can't code, with Claude writing the code. These guides show how, with real requests and what shipped in each release, so you can do the same with your own game.",
)

GUIDES = [
dict(
 slug='claude-survivors-like-guide', name='Core loop', short='Make the core loop fun',
 title='Make a Survivors-Like Game With Claude: Core Loop Guide · Loot Fleet',
 desc='How to build the core loop of a survivors-like with Claude: auto-fire, upgrade cards, waves and bosses, with real examples from Loot Fleet releases.',
 h1='Make a survivors-like with Claude: the <em>core loop</em>',
 lead='The core loop is the 30 seconds a player repeats hundreds of times. In Loot Fleet it is: steer, the guns fire on their own, grab crystals, pick 1 of 3 upgrade cards. Here is how that loop was built with Claude, one request at a time.',
 secs=[
  ('Start with one playable sentence','Your first request should describe the whole loop in one breath: "A top-down space shooter in the browser where I only steer, the weapons aim and fire on their own, enemies come in growing waves, and every level I pick one of three upgrades." Ask for a single HTML file you can open by double-clicking. Play it before you ask for anything else.'),
  ('Add depth in layers, not all at once','Loot Fleet grew in layers: first weapons and cards, then mods for each weapon, then a mastery card that transforms a weapon at level 5, then ten defensive systems that follow the same card rules. Each layer was one request. Because the new layer reused the rules of the old one ("they follow the weapon rules: the level-up roll offers them as cards, a card fits one in a free weapon slot, cards level it 1 to 5"), Claude could add it without breaking what worked.'),
  ('Describe feel, not code','You do not need to know how a game engine works. Say what felt wrong and what you want instead. "In the training flight the guns shoot at things I can\'t see" became release 2.11.2: "the guns pick what the pilot can see". "Bosses take forever and autopilot ignores them" became part of 2.7.0: "autopilot engages bosses".'),
  ('Make the first five minutes a separate project','New players decide in minutes. Loot Fleet spent several releases only on the first flight: a gentler first tier, a training flight that never stalls, no stacked pop-ups, and the damage meter shown later. Ask Claude to "play it as a first-time player and list every moment that could confuse them", then fix them one by one.'),
 ],
 examples=[
  ('2.16.0','2026-12-25','Add defensive systems that work like weapons','Ten defensive systems that the level-up roll offers as cards, each levelling 1 to 5 with two mods, unlocking from pilot level 7 to 30'),
  ('2.12.0','2026-12-24','Let me choose what to build first in Idle mode','Idle Endless asks which weapons to build first'),
  ('2.13.0','2026-12-24','Give high-level pilots a second ship in battle','Copilot: from pilot level 50 a second owned ship flies beside you in every mode'),
  ('1.8.7','2026-12-22','Make Auto battle pick sensible upgrades','Auto picks build-aware upgrades (ship traits, specialty, synergies), a smarter recommended card and an auto reroll on weak hands'),
  ('2.7.0','2026-12-24','New players quit in the first minutes; fix the opening','A gentle Tier 1 ramp, a softer training flight, autopilot engages bosses, no stacked sign-up and pop-ups, the DPS meter shown later, a tutorial that never stalls'),
  ('2.11.2','2026-12-24','The training flight shoots at things off screen','In the training flight the guns pick what the pilot can see'),
 ],
 faqs=[
  ('Can Claude make a whole survivors-like game?','Yes, one request at a time. Loot Fleet\'s loop, 19 weapons, upgrade cards, bosses, ships and modes were all written by Claude. What it needs from you is a clear description of the loop and honest feedback after you play each change.'),
  ('What should my first prompt be?','One sentence that describes the whole loop, plus "as a single HTML file I can open in my browser". Play that version before you ask for more.'),
  ('How do I keep the game from breaking as it grows?','Change one thing per request, give every change a version number and a one-line note, and keep a short file that explains the game\'s rules for Claude to read at the start of each task.'),
 ]),
dict(
 slug='claude-game-balance-guide', name='Balance', short='Balance with numbers',
 title='Game Balance With Claude: Fix Numbers That Break It · Loot Fleet',
 desc='How to balance a video game with Claude: prices, upgrade curves, damage and rewards, with real Loot Fleet examples of balance bugs and the fixes that shipped.',
 h1='Balance your game with Claude: <em>numbers that hold up</em>',
 lead='Code that runs can still be a broken game. The most useful thing Claude did for Loot Fleet\'s balance was turn "this feels too strong" into a formula you can read, change and test. These are real examples.',
 secs=[
  ('Ask for the formula, not just a new number','"Upgrades are too cheap" invites a guess. "Show me the upgrade cost formula, then make the top ships cost about 6 million per level" gives you something to judge. Release 1.8.9 shipped exactly that: a cost curve written out in the release note (500 x 1.6 to the power of the level, times the ship\'s rank factor) that anyone can check.'),
  ('Look for things that multiply','The worst bugs are numbers that multiply each other. In Loot Fleet the Prism Shard weapon split every bolt, and each split mod multiplied the count again: fully modded it did about 40 times the damage of any other weapon. The code was fine; the design was not. Release 2.10.1 gave each bolt a shared shard budget, so it lands between two other weapons. Release 2.24.2 fixed the same pattern for splash radius from loot parts: they now add up with diminishing returns, so four parts no longer make blasts 15 times bigger.'),
  ('Change economies in big, reversible steps','Small nudges are hard to feel. Loot Fleet\'s economy moved in large, clearly labelled steps ("ship prices x10, idle credit gain halved") and each step was a version you could roll back. Claude also updated the price table in the player guide in the same release, so the guide never went out of date.'),
  ('Let the player\'s complaint be the test case','Write the complaint as the acceptance test: "a held citadel siege is impossible" became release 2.13.2, which gave galaxy sieges their own tier scale (x6.5 instead of the campaign\'s x250). Then play that exact situation again.'),
 ],
 examples=[
  ('2.10.1','2026-12-24','One weapon is far stronger than everything else','Prism Shard bolts share a shard budget instead of multiplying; fully modded it lands between flak and missiles'),
  ('2.24.2','2026-12-31','Stacking loot parts makes explosions huge','Splash radius from parts adds up with diminishing returns (four parts no longer make blasts 15x)'),
  ('1.8.9','2026-12-22','Ship upgrades are too cheap at the top','A steeper upgrade cost curve, about 6M credits per level for the top ships'),
  ('1.7.4','2026-12-22','Players buy every ship too fast','Ship prices x10, idle credit gain halved, guide price table updated'),
  ('2.13.2','2026-12-25','Galaxy sieges are impossible at high tiers','Sieges get their own tier scale: a held citadel went from x250 damage to x6.5'),
  ('2.22.1','2026-12-31','Lifetime missions pay out far too much','Lifetime mission payouts cut by up to 99%'),
 ],
 faqs=[
  ('Can Claude balance my game for me?','It can find and explain the numbers, write formulas and spot things that multiply out of control. Whether it feels right is still your call: play each change.'),
  ('How do I find balance bugs?','Ask Claude to list every place where two bonuses multiply, and show a live damage meter in the game so you can see which weapon carries a build. Loot Fleet has one, and it is how the 40x weapon was spotted.'),
  ('Should I change many numbers at once?','No. Change one system per release with a version number, so you know which change made it better or worse.'),
 ]),
dict(
 slug='claude-mobile-game-guide', name='Phones and app stores', short='Ship to phones and app stores',
 title='Ship a Browser Game to Phones and App Stores With Claude · Loot Fleet',
 desc='How to make a web game run well on phones and ship it to the App Store and Google Play with Claude and Capacitor, with real fixes from Loot Fleet.',
 h1='From browser to <em>iPhone and Android</em> with Claude',
 lead='Loot Fleet is one web game that also runs as an iPhone app and an Android app. Claude made it work on small screens, wrapped it for the stores and set up builds that run on their own every morning. Here is what that took.',
 secs=[
  ('Fix the phone problems you can see','Test on a real phone and describe what you see, as exactly as you can. "The screen flickers and stalls on iPhone" led Claude to turn off a graphics feature (MSAA) and cap the resolution on phones in release 1.7.1. "The level badge covers the settings gear on a small phone" became 2.15.1, fitted to a 390-pixel-wide screen.'),
  ('Put controls where thumbs are','Release 2.15.0 moved the menu tab bar to the bottom of the sheet, within thumb reach, and made the sheet drag by its handle only so swiping across tabs stopped moving it. Release 2.17.0 made level-up cards compact so every card and the Reroll button fit on one phone screen. Ask Claude to "check every screen at 390 pixels wide and list anything cut off or out of thumb reach".'),
  ('Wrap the same game for the stores','Instead of building a second game, Claude wrapped the web game with Capacitor. Release notes for the iPhone app list what the stores need beyond the game itself: native sign-in, in-app account deletion and a build that uploads to App Store Connect from GitHub Actions. The Android app is built and uploaded to Google Play the same way.'),
  ('Automate the boring release','Loot Fleet\'s web version updates minutes after each change. The phone apps get one batched update each morning: an AI agent builds both apps from the latest web game, writes the "What\'s new" text and sends them to the stores. App review is slow, so one good release a day beats ten rejected ones.'),
 ],
 examples=[
  ('1.7.1','2026-12-22','The game flickers and stalls on iPhone','Phones and tablets skip MSAA and cap resolution'),
  ('2.15.0','2026-12-25','Menus are hard to use one-handed','The tab bar moves to the bottom of the sheet in thumb reach; the sheet drags by its handle only'),
  ('2.17.0','2026-12-25','Level-up cards don\'t fit on a phone screen','Compact cards: every card, Reroll and the tray fit on one screen'),
  ('2.15.1','2026-12-25','The top bar cuts off a number on small phones','The phone top bar never cuts anything off, checked at 390 px wide'),
  ('2.19.4','2026-12-26','Ask happy players for a store rating','The apps ask for a rating back in the hangar after a win, never in a first flight or over another pop-up, rarely'),
  ('2.19.5','2026-12-26','Links should open the right page in the app','Deep links into the game on the web and in the phone apps'),
 ],
 faqs=[
  ('Can Claude turn my browser game into an app?','Yes. Loot Fleet\'s iPhone and Android apps wrap the same web game with Capacitor, and Claude set up the native sign-in, account deletion and store builds. You still need your own Apple and Google developer accounts.'),
  ('Do I need a Mac to ship an iPhone app?','Loot Fleet\'s iPhone app is built on GitHub Actions\' Mac machines, so the developer never builds it on his own computer.'),
  ('Why not build a native game instead?','One web game means one codebase: every fix reaches the browser, iPhone and Android at once, and the web version can be tested the same day without app review.'),
 ]),
dict(
 slug='claude-game-backend-guide', name='Accounts and online features', short='Add accounts, saves and online play',
 title='Add Accounts, Saves and Leaderboards to a Game With Claude · Loot Fleet',
 desc='How to add sign-in, cloud saves, leaderboards, chat and push alerts to a web game with Claude and Supabase, with real examples and the bugs we hit in Loot Fleet.',
 h1='Accounts, saves and <em>online play</em> with Claude',
 lead='A single-player game can live in one file. Accounts, cloud saves, a shared galaxy map, ranked matches and chat need a server. Loot Fleet uses Supabase, a managed backend, so nobody runs a server by hand. Here is how Claude built the online side, and what went wrong.',
 secs=[
  ('Use a managed backend','Supabase gives a database, sign-in with Google, Apple or email, and small server functions, with nothing to install or patch. Claude writes the tables, the security rules and the functions; you paste a migration into the dashboard or let an agent run it.'),
  ('Protect saves before anything else','The scariest bug in Loot Fleet\'s history: a page refresh could replace a pilot\'s save with a blank level 1 save. Release 2.20.4 fixed it. Before that, 2.13.3 made sure only one copy of the game can be active per pilot, so two tabs or two devices cannot overwrite each other. Ask Claude early: "list every way a player could lose progress, and guard each one."'),
  ('Never trust the game client','Anything the game reports, a cheater can fake. Release 2.20.3 added exploit hardening: the server\'s clock instead of the player\'s, a ledger of what was spent, and clear refusals when a claim does not add up. Redeem codes (2.21.2) are checked on the server too.'),
  ('Add social features once people play','Loot Fleet added them in order of need: a leaderboard, then ranked Arena matches with ratings (2.0.4), attack alerts with browser push when someone takes your system (1.8.3), a daily email report (2.1.0) and one global chat channel in the hangar (2.10.0).'),
 ],
 examples=[
  ('2.20.4','2026-12-28','A refresh wiped my save','Fix: a page refresh could replace a pilot\'s save with a blank level 1 save'),
  ('2.13.3','2026-12-25','Two tabs overwrite each other\'s progress','One active copy per pilot: the other copy pauses, stops saving and offers Play here'),
  ('2.20.3','2026-12-27','Players could cheat the timers','Server clock, a spend ledger and clearer claim refusals'),
  ('2.0.4','2026-12-23','Add ranked matches','Arena ranks from Bronze up with a performance rating, badges and pilot profiles'),
  ('1.8.3','2026-12-22','Tell players when their territory is attacked','Under Attack sheet, live loss detection and browser push notifications'),
  ('2.10.0','2026-12-24','Let pilots talk to each other','Fleet chat: one global channel in the hangar with the galaxy event feed'),
 ],
 faqs=[
  ('What backend does Loot Fleet use?','Supabase for the database, sign-in, saves, the galaxy map, payments records and server functions; Vercel hosts the website.'),
  ('Can Claude write the server code too?','Yes: database tables, security rules and server functions, including the ones that check claims so players cannot cheat.'),
  ('What is the most important thing to get right?','Saves. Ask Claude to list every way a player could lose progress before you add anything else online.'),
 ]),
dict(
 slug='claude-game-prompts', name='Prompts that worked', short='Prompts that worked',
 title='Claude Prompts for Game Dev: Real Requests and Results · Loot Fleet',
 desc='Real game-development requests and what Claude shipped for Loot Fleet: features, fixes, balance and polish, plus the rules for writing a request that works.',
 h1='Game-dev prompts for Claude: <em>real requests, real results</em>',
 lead='The best prompts for building a game are short, concrete and about one thing. These are real Loot Fleet releases. Each row shows the request in plain words and what shipped, so you can copy the pattern.',
 secs=[
  ('Six rules for a request that works','<ol><li><b>One change per request.</b> Smaller changes fail less and are easy to undo.</li><li><b>Say what you saw, then what you want.</b> "The badge covers the gear on my phone; nothing should be cut off at 390 px."</li><li><b>Give numbers when you have them.</b> "About 6M credits per level for the top ships."</li><li><b>Name the player.</b> "As a first-time player…" or "for a Pro pilot…" changes the answer.</li><li><b>Ask for the note.</b> Every Loot Fleet change ships with a version number and a one-line note, which is also what players read in the "What\'s new" pop-up.</li><li><b>Play it before the next request.</b> Your judgement is the test.</li></ol>'),
  ('Give Claude a rulebook','Keep a short file in the project that says what the game is, how to build it and what must never change. Loot Fleet\'s says, for example, that every player-visible update ships with a "What\'s new" pop-up with one slide per feature. Claude reads it at the start of every task, so you don\'t repeat yourself.'),
 ],
 examples=[
  ('1.7.6','2026-12-22','Let Pro pilots turn on auto battle','Auto battle toggle for Campaign and Galaxy: autopilot, auto skill, auto upgrades; steer to take over'),
  ('1.9.6','2026-12-23','Battles shouldn\'t pause when I switch tabs','Battles keep running in background tabs; an in-run Overdrive toggle next to AUTO'),
  ('2.8.0','2026-12-24','Make the whole UI feel more polished','HUD 2.0, a rewards-first results screen, clearer level-up cards and pause menu'),
  ('2.9.0','2026-12-24','Enemy ships look flat','Enemy warships rebuilt with armour, faction colours and burning engines; bosses get a staged death'),
  ('2.20.1','2026-12-27','Tell players what changed in each update','A "What\'s new" pop-up with feature explainers and infographics'),
  ('2.21.1','2026-12-28','The first hangar is overwhelming','Quieter first hangar: the season at level 4, extra shops later, one Play button on the home page'),
  ('2.23.0','2026-12-31','Menus have too much text','Explanations behind info buttons, shorter lists, folding sections'),
  ('2.25.0','2026-12-31','Ships should look more detailed','Every ship rebuilt in Blender with baked metal skins and new pictures'),
 ],
 faqs=[
  ('Are these the exact prompts?','They are the requests in plain words, reconstructed from each release\'s note. The version numbers, dates and results are exactly as shipped.'),
  ('How long should a prompt be?','One to three sentences is usually enough for one change. Longer is fine when you give numbers or describe a player\'s situation.'),
  ('What if Claude gets it wrong?','Say what is still wrong after playing it, as concretely as the first time. Most Loot Fleet features took two or three rounds.'),
 ]),
]
