// Copies the live web game into www/ for the native app. Source of truth stays the website build at the repo root.
import { cpSync, rmSync, mkdirSync, readFileSync, writeFileSync, existsSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
const app = dirname(dirname(fileURLToPath(import.meta.url))), root = dirname(app), www = join(app, 'www');
rmSync(www, { recursive: true, force: true }); mkdirSync(www, { recursive: true });
for (const p of ['vendor', 'ships', 'fonts', 'config.live.js', 'icon-192.png', 'icon-512.png', 'logo.webp', 'manifest.json', 'img/cap', 'img/dc', 'img/pilots', 'img/em-hero.jpg', 'img/bm-basilisk.jpg', 'img/bm-hemlock.jpg', 'img/bm-nightshade.jpg']) if (existsSync(join(root, p))) cpSync(join(root, p), join(www, p), { recursive: true });
let html = readFileSync(join(root, 'game.html'), 'utf8');
// native shell: no Vercel analytics script (it 404s inside the app)
html = html.replace('<script defer src="/_vercel/insights/script.js"></script>', '');
// app push: CI sets PUSH_IOS / PUSH_ANDROID=1 once the platform is set up (push-capable profile / google-services.json)
const flags = { pushIOS: process.env.PUSH_IOS === '1', pushAndroid: process.env.PUSH_ANDROID === '1' };
if (existsSync(join(www, 'config.live.js'))) writeFileSync(join(www, 'config.live.js'), readFileSync(join(www, 'config.live.js'), 'utf8') + `\nObject.assign(window.LOOTFLEET, ${JSON.stringify(flags)});\n`);
writeFileSync(join(www, 'index.html'), html);
console.log('www ready:', www, flags);
