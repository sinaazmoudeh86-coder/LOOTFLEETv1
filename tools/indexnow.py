"""Tell Bing, Yandex and other IndexNow engines which lootfleet.com URLs changed.
Run by .github/workflows/indexnow.yml after a push to main that changes sitemap.xml.
Usage: python3 tools/indexnow.py <old_sitemap.xml or ''> <new_sitemap.xml>
Submits URLs that are new or whose <lastmod> moved; with no old sitemap, submits every URL."""
import json, re, sys, urllib.request
KEY = '864c3f99146c10af0e1f86b24f60bd3d'  # served at https://lootfleet.com/<KEY>.txt
HOST = 'lootfleet.com'
def urls(path):
    try: x = open(path).read()
    except (OSError, TypeError): return {}
    return dict(re.findall(r'<loc>([^<]+)</loc><lastmod>([^<]+)</lastmod>', x))
old, new = urls(sys.argv[1] if len(sys.argv) > 1 else ''), urls(sys.argv[2] if len(sys.argv) > 2 else 'sitemap.xml')
changed = [u for u, d in new.items() if old.get(u) != d]
if not changed: print('IndexNow: nothing changed'); sys.exit(0)
body = json.dumps({'host': HOST, 'key': KEY, 'keyLocation': f'https://{HOST}/{KEY}.txt', 'urlList': changed}).encode()
req = urllib.request.Request('https://api.indexnow.org/indexnow', data=body, headers={'Content-Type': 'application/json; charset=utf-8'})
try:
    r = urllib.request.urlopen(req, timeout=30); print('IndexNow', r.status, len(changed), 'URLs:', *changed, sep='\n  ')
except urllib.error.HTTPError as e:
    print('IndexNow HTTP', e.code, e.read()[:300]); sys.exit(1 if e.code not in (202,) else 0)
