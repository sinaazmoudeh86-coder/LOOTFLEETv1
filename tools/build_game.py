# Builds game.html + version.json at the repo root from src/game.src.html
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s=open(os.path.join(ROOT,'src','game.src.html')).read()
rep=[('https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js','./vendor/three/build/three.module.min.js'),
 ('https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/','./vendor/three/examples/jsm/'),
 ('<script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.45.4/dist/umd/supabase.js"></script>','<script src="vendor/supabase/supabase.js"></script>'),
 ('<link rel="preconnect" href="https://fonts.googleapis.com">\n',''),('<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n',''),
 ('<link href="https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@400;600;700&display=swap" rel="stylesheet">',
  '<style>'+''.join(f"@font-face{{font-family:'Chakra Petch';font-style:normal;font-weight:{w};font-display:swap;src:url(fonts/chakra-petch-{w}.woff2) format('woff2')}}" for w in (400,600,700))+'</style>')]
GA="""<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}
gtag('consent','default',{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'granted'});
gtag('consent','default',{analytics_storage:'denied',region:['AT','BE','BG','HR','CY','CZ','DK','EE','FI','FR','DE','GR','HU','IS','IE','IT','LV','LI','LT','LU','MT','NL','NO','PL','PT','RO','SK','SI','ES','SE','GB','CH']});
gtag('js',new Date());gtag('config','G-BJTTZJJNN4',{page_title:'Game'});
if(/(^|\\.)lootfleet\\.com$/.test(location.hostname)){var g=document.createElement('script');g.async=1;g.src='https://www.googletagmanager.com/gtag/js?id=G-BJTTZJJNN4';document.head.appendChild(g)}</script>
"""
rep.append(('<title>Loot Fleet</title>','<title>Play Loot Fleet: Free 3D Space Shooter Game Online</title>\n<meta name="description" content="Play Loot Fleet now: a free neon 3D space shooter game in your browser. No download and no sign-up to start.">\n<link rel="canonical" href="https://lootfleet.com/game">\n<meta property="og:title" content="Play Loot Fleet: Free 3D Space Shooter Game Online"><meta property="og:image" content="https://lootfleet.com/img/og.jpg"><meta property="og:url" content="https://lootfleet.com/game">\n'+GA))
rep.append(('<script type="importmap">','<script>window.va=window.va||function(){(window.vaq=window.vaq||[]).push(arguments)};</script>\n<script defer src="/_vercel/insights/script.js"></script>\n<script type="importmap">'))
for a,b in rep:
    assert a in s, a[:60]
    s=s.replace(a,b)
open(os.path.join(ROOT,'game.html'),'w').write(s)
print('game.html built')
import re,json
v=re.search(r"const LF_BUILD='([^']+)'",s).group(1)
open(os.path.join(ROOT,'version.json'),'w').write(json.dumps({'v':v})+'\n')
print('version.json',v)
