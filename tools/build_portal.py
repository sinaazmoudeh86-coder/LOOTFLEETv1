# Builds a self-contained portal copy of the game (CrazyGames, itch.io) from game.html.
# Usage: python3 tools/build_portal.py crazygames|itch
# Output: dist/<portal>/ (folder) and dist/lootfleet-<portal>.zip (upload this)
import os, sys, shutil, re, zipfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
portal = (sys.argv[1] if len(sys.argv) > 1 else 'crazygames').lower()
assert portal in ('crazygames', 'itch'), portal
out = os.path.join(ROOT, 'dist', portal)
shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
for d in ('vendor', 'ships', 'fonts'):
    shutil.copytree(os.path.join(ROOT, d), os.path.join(out, d))
for f in ('icon-192.png', 'icon-512.png'):
    shutil.copy(os.path.join(ROOT, f), out)
html = open(os.path.join(ROOT, 'game.html')).read()

# strip site-only pieces: Vercel analytics, GA4, canonical/OG tags, PWA manifest
html = html.replace('<script>window.va=window.va||function(){(window.vaq=window.vaq||[]).push(arguments)};</script>\n', '')
html = html.replace('<script defer src="/_vercel/insights/script.js"></script>\n', '')
html = re.sub(r'<script>window\.dataLayer=.*?</script>\n', '', html, flags=re.S)
html = re.sub(r'<link rel="canonical"[^>]*>\n?', '', html)
html = re.sub(r'<meta property="og:[^>]*>', '', html)
html = re.sub(r'<link rel="manifest"[^>]*>\n?', '', html)
html = html.replace('<script defer src="vendor/supabase/supabase.js"></script>\n', '')
html = re.sub(r'<title>.*?</title>', '<title>Loot Fleet</title>', html, count=1)

# local-only config: no Supabase, no Stripe, legal pages on lootfleet.com (allowed by CrazyGames)
cfg = ("window.LOOTFLEET={supabaseUrl:'',supabaseAnonKey:'',proLink:'',proPortal:'',siteUrl:'',"
       f"portal:'{portal}',privacy:'https://lootfleet.com/privacy',terms:'https://lootfleet.com/terms'}};")
open(os.path.join(out, 'config.live.js'), 'w').write(cfg + '\n')
if portal == 'crazygames':
    html = html.replace('<script defer src="config.live.js"></script>',
                        '<script defer src="https://sdk.crazygames.com/crazygames-sdk-v3.js"></script>\n<script defer src="config.live.js"></script>')
assert 'config.live.js' in html and 'googletagmanager' not in html and '_vercel' not in html
open(os.path.join(out, 'index.html'), 'w').write(html)

z = os.path.join(ROOT, 'dist', f'lootfleet-{portal}.zip')
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
    for base, _, files in os.walk(out):
        for f in files:
            p = os.path.join(base, f); zf.write(p, os.path.relpath(p, out))
print(portal, 'build:', out, '| zip', round(os.path.getsize(z) / 1e6, 2), 'MB')
