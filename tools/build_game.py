# Builds game.html + version.json at the repo root from src/game.src.html
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s=open(os.path.join(ROOT,'src','game.src.html')).read()
rep=[('https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js','./vendor/three/build/three.module.min.js'),
 ('https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/','./vendor/three/examples/jsm/'),
 ('<script defer src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.45.4/dist/umd/supabase.js"></script>','<script defer src="vendor/supabase/supabase.js"></script>'),
 ('<link rel="preconnect" href="https://fonts.googleapis.com">\n',''),('<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n',''),
 ('<link href="https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@400;600;700&display=swap" rel="stylesheet">',
  '<style>'+''.join(f"@font-face{{font-family:'Chakra Petch';font-style:normal;font-weight:{w};font-display:swap;src:url(fonts/chakra-petch-{w}.woff2) format('woff2')}}" for w in (400,600,700))+'</style>')]
GA="""<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}
gtag('consent','default',{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'granted'});
gtag('consent','default',{analytics_storage:'denied',region:['AT','BE','BG','HR','CY','CZ','DK','EE','FI','FR','DE','GR','HU','IS','IE','IT','LV','LI','LT','LU','MT','NL','NO','PL','PT','RO','SK','SI','ES','SE','GB','CH']});
gtag('js',new Date());gtag('config','G-BJTTZJJNN4',Object.assign({page_title:'Game'},/^https:.{2}[a-z.]*stripe[.]com/.test(document.referrer)?{ignore_referrer:'true'}:{}));
if(/(^|\\.)lootfleet\\.com$/.test(location.hostname)){var g=document.createElement('script');g.async=1;g.src='https://www.googletagmanager.com/gtag/js?id=G-BJTTZJJNN4';document.head.appendChild(g)}</script>
"""
# Raw HTML for crawlers that don't run JavaScript (most AI search bots): a short, true description of the game and
# links, inside <noscript> so players never see it, plus VideoGame JSON-LD. Not a game change, so no LF_BUILD bump.
GAME_LD='<script type="application/ld+json">'+__import__('json').dumps({'@context':'https://schema.org','@type':['VideoGame','WebApplication'],'name':'Loot Fleet','url':'https://lootfleet.com/game','image':'https://lootfleet.com/img/og.jpg','description':'Play Loot Fleet, a free neon 3D space shooter, in your browser. You steer, your weapons fire on their own, and every level-up offers upgrade cards. No download and no sign-up to start.','genre':['Space shooter','Action roguelite','Survivors-like'],'gamePlatform':['Web browser','PC','Mac','Chromebook','iOS','Android'],'operatingSystem':'Any (web browser)','applicationCategory':'GameApplication','isAccessibleForFree':True,'offers':{'@type':'Offer','price':'0','priceCurrency':'USD'},'publisher':{'@type':'Organization','name':'Loot Fleet','url':'https://lootfleet.com/'}})+'</script>\n'
NOSCRIPT='''<noscript><div style="max-width:640px;margin:40px auto;padding:0 20px;font:16px/1.55 system-ui,sans-serif;color:#efeaff">
<h1>Play Loot Fleet: a free 3D space shooter in your browser</h1>
<p>Loot Fleet is a free neon 3D space shooter. You steer and dodge while your weapons aim and fire on their own, and each level you pick one of three upgrade cards: a new weapon, a mod, a defensive system or a ship system. Bring loot home, buy new ships and push across an 18-world galaxy toward the black hole at its centre.</p>
<p>The game needs JavaScript and WebGL. Turn JavaScript on and reload this page to play. No download and no sign-up are needed to start.</p>
<ul><li>21 hangar ships, from the Razor interceptor to supercarriers</li><li>31 pilots to collect, each with a bonus for your ship</li><li>19 weapons and 10 defensive systems, each with its own upgrade cards</li><li>Campaign, Idle Endless, a five-pilot Arena and a live galaxy turf war</li><li>Plays on PC, Mac, Chromebook, iPhone and Android browsers</li></ul>
<p><a href="/" style="color:#3df0ff">Loot Fleet home</a> · <a href="/guides" style="color:#3df0ff">How to play</a> · <a href="/support" style="color:#3df0ff">Support</a></p>
</div></noscript>
'''
rep.append(('<title>Loot Fleet</title>','<title>Play Loot Fleet: Free 3D Space Shooter Game Online</title>\n<meta name="description" content="Play Loot Fleet now: a free neon 3D space shooter game in your browser. No download and no sign-up to start.">\n<link rel="canonical" href="https://lootfleet.com/game">\n<meta property="og:title" content="Play Loot Fleet: Free 3D Space Shooter Game Online"><meta property="og:image" content="https://lootfleet.com/img/og.jpg"><meta property="og:url" content="https://lootfleet.com/game">\n'+GAME_LD+GA))
rep.append(('<script type="importmap">','<script>window.va=window.va||function(){(window.vaq=window.vaq||[]).push(arguments)};</script>\n<script defer src="/_vercel/insights/script.js"></script>\n<script type="importmap">'))
rep.append(('<canvas id="cv"></canvas>',NOSCRIPT+'<canvas id="cv"></canvas>'))
for a,b in rep:
    assert a in s, a[:60]
    s=s.replace(a,b)
open(os.path.join(ROOT,'game.html'),'w').write(s)
print('game.html built')
import re,json
v=re.search(r"const LF_BUILD='([^']+)'",s).group(1)
open(os.path.join(ROOT,'version.json'),'w').write(json.dumps({'v':v})+'\n')
print('version.json',v)
