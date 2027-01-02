#!/usr/bin/env python3
"""Builds the Loot Fleet marketing site from shared parts. Run: python3 build.py"""
import os, html, re as _re, json as _json
TOOLS = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('LF_OUT') or os.path.dirname(TOOLS)  # repo root = the deployed site
SITE = 'https://lootfleet.com'
UPDATED = 'December 24, 2026'

ICONS = {
 'play':'<path d="M7 4.5v15l12-7.5z" fill="currentColor" stroke="none"/>',
 'user':'<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4.4 3.6-7 8-7s8 2.6 8 7"/>',
 'check':'<path d="M4 12.5 9.5 18 20 6.5"/>',
 'bolt':'<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>',
 'hex':'<path d="M12 2.8 19.8 7.4v9.2L12 21.2l-7.8-4.6V7.4z"/><path d="M12 8.2 15.3 10.1v3.8L12 15.8l-3.3-1.9v-3.8z"/>',
 'arena':'<path d="M4 4l9.5 9.5M20 4l-9.5 9.5"/><path d="M7.5 15.5l-3 3M16.5 15.5l3 3M6 14l4 4M18 14l-4 4"/>',
 'ship':'<path d="M21 12 4 5l3 7-3 7z"/><path d="M7 12h6"/>',
 'star':'<path d="M12 3l2.6 5.6 6.1.7-4.5 4.2 1.2 6L12 16.6 6.6 19.5l1.2-6L3.3 9.3l6.1-.7z"/>',
 'chev':'<path d="M6 15l6-6 6 6"/><path d="M6 20l6-6 6 6" opacity=".5"/>',
 'crate':'<path d="M3 7.5 12 3l9 4.5v9L12 21l-9-4.5z"/><path d="M3 7.5 12 12l9-4.5M12 12v9"/>',
 'cred':'<path d="M12 2.5 21 12l-9 9.5L3 12z"/><path d="M12 7.5 16.5 12 12 16.5 7.5 12z"/>',
 'phone':'<rect x="6.5" y="2.5" width="11" height="19" rx="2.5"/><path d="M10.5 18.5h3"/>',
 'cloud':'<path d="M7 18.5h10.5a4 4 0 0 0 .4-8 6 6 0 0 0-11.6 1.6A3.3 3.3 0 0 0 7 18.5z"/>',
 'shield':'<path d="M12 2.8 19.5 6v6c0 4.6-3.2 8.1-7.5 9.4C7.7 20.1 4.5 16.6 4.5 12V6z"/>',
 'boss':'<path d="M12 2.5 20.2 7.2v9.6L12 21.5l-8.2-4.7V7.2z"/><path d="M12 7.5 16 12l-4 4.5L8 12z"/>',
 'clock':'<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
 'speed':'<path d="M3 12h10M5 7h9M5 17h9"/><path d="M15 6l6 6-6 6"/>',
 'gift':'<rect x="3.5" y="9" width="17" height="11.5" rx="1.5"/><path d="M2.5 9h19M12 9v11.5M12 9c-1.5-4-6-4-6-1.5S10 9 12 9c2 0 6 0 6-1.5S13.5 5 12 9z"/>',
 'grid':'<path d="M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z"/>',
 'menu':'<path d="M4 7h16M4 12h16M4 17h16"/>',
 'mail':'<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3.5 6 8.5 7 8.5-7"/>',
 'book':'<path d="M4 4.5h6a2 2 0 0 1 2 2V20a2 2 0 0 0-2-2H4zM20 4.5h-6a2 2 0 0 0-2 2V20a2 2 0 0 1 2-2h6z"/>',
}
def I(k): return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[k]}</svg>'

# ---- signing up from the site (Dec 2026) ----
# Google and Apple open the same sign-in address the game's own buttons open (Supabase authorize, back to /game), so a visitor is one tap
# from an account without loading the game first. Email goes to the game's sign-up sheet. The click is remembered for half an hour so the
# game can report which page a new account came from (signup_from_site).
SB_AUTH = 'https://emldvvlaanyivpmxyylr.supabase.co/auth/v1/authorize?provider={p}&amp;redirect_to=https%3A%2F%2Flootfleet.com%2Fgame'
G_ICO = '<svg viewBox="0 0 48 48" aria-hidden="true"><path fill="#FFC107" d="M43.6 20.5H42V20H24v8h11.3C33.7 32.7 29.2 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 12.9 4 4 12.9 4 24s8.9 20 20 20 20-8.9 20-20c0-1.3-.1-2.4-.4-3.5z"/><path fill="#FF3D00" d="m6.3 14.7 6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z"/><path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.4-5.2l-6.2-5.2C29.2 35.1 26.7 36 24 36c-5.2 0-9.6-3.3-11.3-8l-6.5 5C9.5 39.6 16.2 44 24 44z"/><path fill="#1976D2" d="M43.6 20.5H42V20H24v8h11.3c-.8 2.2-2.2 4.2-4.1 5.6l6.2 5.2C37 39.2 44 34 44 24c0-1.3-.1-2.4-.4-3.5z"/></svg>'
A_ICO = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor" stroke="none"><path d="M16.37 12.6c-.03-2.6 2.12-3.85 2.22-3.91-1.21-1.77-3.09-2.01-3.76-2.04-1.6-.16-3.12.94-3.93.94-.81 0-2.06-.92-3.39-.9-1.74.03-3.35 1.01-4.25 2.57-1.81 3.14-.46 7.79 1.3 10.34.86 1.25 1.89 2.65 3.23 2.6 1.3-.05 1.79-.84 3.36-.84 1.57 0 2.01.84 3.38.81 1.4-.03 2.28-1.27 3.13-2.52.99-1.45 1.4-2.85 1.42-2.92-.03-.01-2.72-1.05-2.71-4.13zM13.8 4.96c.71-.86 1.19-2.06 1.06-3.26-1.03.04-2.27.69-3.01 1.55-.66.76-1.24 1.98-1.08 3.15 1.14.09 2.31-.58 3.03-1.44z"/></svg>'
def su_row(where, label='Or start with a free account'):
    return (f'<div class="su"><span class="suL">{label}</span><div class="suB">'
            f'<a class="sub" href="{SB_AUTH.format(p="google")}" data-cta="{where}-google" data-su="{where}" rel="nofollow noopener" aria-label="Sign up with Google">{G_ICO}Google</a>'
            f'<a class="sub" href="{SB_AUTH.format(p="apple")}" data-cta="{where}-apple" data-su="{where}" rel="nofollow noopener" aria-label="Sign up with Apple">{A_ICO}Apple</a>'
            f'<a class="sub" href="game.html#signup" data-cta="{where}-email" data-su="{where}" aria-label="Sign up with email">{I("mail")}Email</a></div>'
            f'<small class="suT">Signing up means you accept the <a href="terms.html">Terms</a> and <a href="privacy.html">Privacy Policy</a>.</small></div>')
def _ship_names():
    try:
        src = open(os.path.join(TOOLS, '..', 'src', 'game.src.html'), encoding='utf-8').read()
        return dict(_re.findall(r"SDEF\('([a-z0-9]+)','[a-z0-9]+',\{name:'([^']+)'", src))
    except Exception:
        return {}
# Who is looking at the page? A pilot signed in on this device, a guest with a fleet saved in this browser, or someone new.
# Runs before the first paint (right after the hero on the homepage) and again in the footer script on every page.
WHO_JS = r"""function lfWho(){try{var L=localStorage,u=0,s=null,t=JSON.parse(L.getItem('sb-emldvvlaanyivpmxyylr-auth-token')||'null'),id=t&&t.user&&t.user.id;
if(id){u=1;try{s=JSON.parse(L.getItem('lootfleet2::u_'+id)||'null')}catch(_){}}
else if(L.getItem('lf2-guest')==='1'){var g=JSON.parse(L.getItem('photonSwarm2')||'null');if(g&&((g.st&&g.st.runs>0)||g.lvl>1))s=g}
if(!u&&!s)return null;document.documentElement.classList.add(u?'is-user':'is-guest');return{u:u,s:s}}catch(_){return null}}"""
def wb_js():
    names = _json.dumps(_ship_names(), separators=(',', ':'))
    imgs = _json.dumps(sorted(k for k in _ship_names() if os.path.exists(os.path.join(OUT, 'img', f'ship-{k}.webp'))), separators=(',', ':'))
    play = I('play')
    return WHO_JS + r"""
(function(){var w=lfWho(),el=document.getElementById('wb');if(!w||!el)return;try{
var s=w.s||{},NM=""" + names + r""",IM=""" + imgs + r""",esc=function(x){return String(x).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})},
num=function(n){n=+n||0;return n>=1e9?(n/1e9).toFixed(1)+'B':n>=1e6?(n/1e6).toFixed(1)+'M':n>=1e4?(n/1e3).toFixed(1)+'k':Math.round(n).toLocaleString('en-US')},
k=typeof s.ship==='string'?s.ship:'',nm=NM[k],ships=s.fleet&&typeof s.fleet==='object'?Object.keys(s.fleet).length:0,st=[];
if(s.lvl>0)st.push('Pilot level '+Math.floor(s.lvl));if(s.cr>0)st.push(num(s.cr)+' credits');if(ships>1)st.push(ships+' ships');
var cs=w.u&&typeof s.callsign==='string'&&s.callsign.trim()?s.callsign.trim().slice(0,24):'pilot',img=IM.indexOf(k)>=0?'img/ship-'+k+'.webp':'logo.webp';
el.innerHTML='<div class="wbC"><img class="wbI'+(IM.indexOf(k)>=0?'':' lg')+'" src="'+img+'" alt="" width="104" height="72"><div class="wbT"><span class="kick"><i></i>Welcome back, '+esc(cs)+'</span><b class="wbN">'+(nm?'Your '+esc(nm)+' is ready to launch':'Your fleet is ready to launch')+'</b>'+(st.length?'<span class="wbS">'+st.join(' · ')+'</span>':'')+'<span class="wbW">'+(w.u?'Saved to your account':'Saved in this browser only')+'</span></div></div>'
+'<div class="acts"><a class="btn pri lg" href="/game" data-cta="wb-continue">""" + play + r"""'+(w.u?'Continue your fleet':'Continue flying')+'</a>'+(w.u?'':'<a class="btn gold lg" href="/game#signup" data-cta="wb-save" data-su="wb">Save my fleet free</a>')+'</div>';
var r=document.getElementById('wbSu');if(r&&!w.u)r.hidden=false}catch(_){}})();"""
FOOT_WHO_JS = WHO_JS + r"""
(function(){try{var w=lfWho();if(w)document.querySelectorAll('[data-pt]').forEach(function(e){e.textContent='Continue'});
if(/[#&](access_token|error_description)=/.test(location.hash)&&!/^\/game/.test(location.pathname))location.replace('/game'+location.hash)}catch(_){}})();"""

NAV = [('index.html#features','Features','features'),('index.html#galaxy','Galaxy','galaxy'),('index.html#arena','Arena','arena'),('index.html#ships','Ships','ships'),('index.html#pro','Pro','pro'),('guides.html','Guide','guide'),('support.html','Support','support')]

def head(title, desc, path, extra=''):
    url = SITE + '/' + ('' if path=='index.html' else path.replace('.html',''))
    return f'''<!DOCTYPE html>
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#05030d">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="icon" type="image/png" sizes="192x192" href="icon-192.png">
<link rel="apple-touch-icon" href="icon-192.png">
{'<link rel="preload" href="img/hero-poster.webp?v=5" as="image" fetchpriority="high">' if path=='index.html' else ''}
<link rel="preload" href="fonts/chakra-petch-700.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/chakra-petch-400.woff2" as="font" type="font/woff2" crossorigin>
<meta property="og:type" content="website"><meta property="og:site_name" content="Loot Fleet">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/img/og.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{html.escape(title)}"><meta name="twitter:description" content="{html.escape(desc)}"><meta name="twitter:image" content="{SITE}/img/og.jpg">
<link rel="stylesheet" href="site.css">
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}
gtag('consent','default',{{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'granted'}});
gtag('consent','default',{{analytics_storage:'denied',region:['AT','BE','BG','HR','CY','CZ','DK','EE','FI','FR','DE','GR','HU','IS','IE','IT','LV','LI','LT','LU','MT','NL','NO','PL','PT','RO','SK','SI','ES','SE','GB','CH']}});
gtag('js',new Date());gtag('config','G-BJTTZJJNN4',Object.assign({{}},/^https:.{{2}}[a-z.]*stripe[.]com/.test(document.referrer)?{{ignore_referrer:'true'}}:{{}}));
if(/(^|\\.)lootfleet\\.com$/.test(location.hostname)){{var g=document.createElement('script');g.async=1;g.src='https://www.googletagmanager.com/gtag/js?id=G-BJTTZJJNN4';document.head.appendChild(g)}}</script>
<script>window.va=window.va||function(){{(window.vaq=window.vaq||[]).push(arguments)}};</script>
<script defer src="/_vercel/insights/script.js"></script>
{extra}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="bg" aria-hidden="true"></div>
'''

def nav(active):
    links = ''.join(f'<a href="{h}"{" aria-current=\"page\"" if k==active else ""}>{n}</a>' for h,n,k in NAV)
    return f'''<header class="nav"><div class="wrap">
 <a class="logo" href="index.html" aria-label="Loot Fleet home"><img src="img/logo-68.webp" alt="" width="34" height="34">LOOT <b>FLEET</b></a>
 <nav class="links" id="links" aria-label="Main">{links}</nav>
 <div class="cta"><a class="btn ghost" href="game.html#login">Log in</a><a class="btn pri" href="game.html" data-cta="nav">{I('play')}<span data-pt>Play free</span></a></div>
 <button class="burger" id="burger" aria-label="Menu" aria-expanded="false" aria-controls="links">{I('menu')}</button>
</div></header>
'''


# ---- "Register now" ship offer (2027-01-01). A real, per-visitor deadline: the card appears once, counts down two minutes, and a sign-up
# started before it ends is marked in localStorage (lf2-offer) so the game adds the ship to the new account (see enterUser in game.src.html).
# When the time runs out the offer is gone on that device for 30 days. It is a corner card, never a full-screen pop-up. Signed-in pilots never see it.
OFFER_SHIP = 'viper'
OFFER_JS = r"""
(()=>{try{if(!document.querySelector('[data-offer]')||document.documentElement.classList.contains('is-user'))return;
const L=localStorage,K='lf2-offer-end',D=120000,now=()=>Date.now();let end=+L.getItem(K)||0,box=null,tm=0,on=0;
if(L.getItem('lf2-offer'))return;if(end&&now()>=end){if(now()-end<2592e6)return;end=0}
const ev=n=>{try{gtag('event',n,{ship:'__SHIP__'})}catch(_){}};
const fmt=ms=>{const t=Math.max(0,Math.ceil(ms/1000));return Math.floor(t/60)+':'+String(t%60).padStart(2,'0')};
document.addEventListener('click',e=>{const a=e.target.closest('a[data-su]');if(a&&on&&now()<end)try{L.setItem('lf2-offer','__SHIP__|'+now())}catch(_){}},true);
const tick=()=>{const left=end-now(),c=box&&box.querySelector('[data-oc]');if(left<=0){clearInterval(tm);on=0;if(box){box.querySelector('[data-ob]').innerHTML='<b style="display:block">The offer has ended.</b><span>You can still play free and buy the __NAME__ with credits you earn.</span>';const oa=box.querySelector('a');if(oa)oa.remove();setTimeout(()=>{box&&box.remove();box=null},6000)}ev('offer_expired');return}if(c)c.textContent=fmt(left)};
const show=()=>{if(on||box)return;if(!end){end=now()+D;try{L.setItem(K,String(end))}catch(_){return}}if(now()>=end)return;on=1;
box=document.createElement('aside');box.setAttribute('aria-label','Sign-up offer');box.id='offer';
box.style.cssText='position:fixed;z-index:70;right:16px;bottom:16px;width:min(360px,calc(100vw - 24px));background:#120c28;border:1px solid rgba(255,201,74,.55);border-radius:16px;box-shadow:0 14px 40px rgba(0,0,0,.65);padding:14px;color:#e8e6ff;font-size:14.5px;line-height:1.45';
if(matchMedia('(max-width:760px)').matches){box.style.right='12px';box.style.bottom='calc(max(12px,env(safe-area-inset-bottom)) + 74px)'}
box.innerHTML='<button type="button" data-ox aria-label="Close offer" style="position:absolute;top:6px;right:8px;background:none;border:0;color:#a39bcc;font-size:22px;line-height:1;cursor:pointer;padding:6px">×</button>'
+'<div style="display:flex;gap:12px;align-items:center"><img src="/img/ship-__SHIP__.webp" alt="The __NAME__, a Loot Fleet __CLS__" width="96" height="66" style="width:96px;height:auto;flex:none">'
+'<div data-ob><b style="display:block;font-size:16px;color:#ffc94a">Free ship: the __NAME__</b><span>Create your free account in the next <b data-oc style="color:#fff;font-variant-numeric:tabular-nums">2:00</b> and the __NAME__ __CLS__ is added to your hangar. It normally costs __COST__ credits at pilot level __RANK__.</span></div></div>'
+'<a class="btn gold" href="/game#signup" data-su="offer" data-cta="offer-claim" style="display:flex;justify-content:center;margin-top:12px">Create account and claim</a>';
document.body.appendChild(box);box.querySelector('[data-ox]').onclick=()=>{box.remove();box=null;ev('offer_close')};tick();tm=setInterval(tick,250);ev('offer_show')};
setTimeout(show,7000);addEventListener('scroll',function f(){if(scrollY>innerHeight*.5){removeEventListener('scroll',f);show()}},{passive:true});
}catch(_){}})();
"""
_OFFER_V = {'__SHIP__':OFFER_SHIP,'__NAME__':'Viper','__CLS__':'corvette','__COST__':'79,500','__RANK__':'3'}  # checked against SHIPS below
OFFER_JS_FILLED = OFFER_JS
for _k,_v in _OFFER_V.items(): OFFER_JS_FILLED = OFFER_JS_FILLED.replace(_k,_v)
FOOT = f'''<footer><div class="wrap">
 <div><a class="logo" href="index.html"><img src="img/logo-68.webp" alt="" width="34" height="34" loading="lazy">LOOT <b>FLEET</b></a><p style="margin-top:10px;max-width:320px">A free neon space shooter you play in your browser. Build a fleet and take the galaxy.</p></div>
 <nav aria-label="Footer"><a href="game.html">Play free</a><a href="game.html#signup">Create account</a><a href="guides.html">Player guide</a><a href="space-shooter-game.html">Space shooter game</a><a href="spaceship-games.html">Spaceship game</a><a href="spaceship-upgrade-game.html">Spaceship upgrade game</a><a href="space-rpg-game.html">Space RPG game</a><a href="auto-shooter-game.html">Auto shooter game</a><a href="mobile-space-shooter.html">Mobile space shooter</a><a href="top-down-space-shooter.html">Top-down space shooter</a><a href="space-survivors.html">Survivors-like</a><a href="idle-space-game.html">Idle space game</a><a href="galaxy-conquest-game.html">Galaxy conquest</a><a href="games-like-vampire-survivors.html">Games like Vampire Survivors</a><a href="bullet-heaven-games.html">Bullet heaven</a><a href="roguelite-games.html">Roguelite</a><a href="shoot-em-up-games.html">Shoot 'em up</a><a href="space-battle-game.html">Space battle game</a><a href="free-space-games.html">Free space games</a><a href="browser-games-no-download.html">No-download browser game</a><a href="chromebook-games.html">Chromebook game</a><a href="3d-browser-game.html">3D browser game</a><a href="pc-games.html">PC game</a><a href="https://www.facebook.com/lootfleet" target="_blank" rel="noopener" data-cta="fb-footer">Facebook</a><a href="support.html">Support</a><a href="press.html">Press kit</a><a href="ai-game-development.html">Made with AI</a><a href="build-games-with-claude.html">Build games with Claude</a><a href="index.html#pro">Loot Fleet Pro</a><a href="privacy.html">Privacy</a><a href="terms.html">Terms</a><a href="mailto:support@lootfleet.com">support@lootfleet.com</a></nav>
 <p style="width:100%;color:var(--dim2)">© 2026 Loot Fleet · lootfleet.com</p>
</div></footer>
<div class="sticky" id="sticky"><a class="btn ghost" href="game.html#login">Log in</a><a class="btn pri" href="game.html" data-cta="sticky">{I('play')}<span data-pt>Play free</span></a></div>
<script>
document.documentElement.classList.remove('no-js');
document.addEventListener('click',e=>{{const a=e.target.closest('[data-cta]');if(a)try{{va('event',{{name:'cta_click',where:a.dataset.cta}});gtag('event','cta_click',{{where:a.dataset.cta,link_url:(a.getAttribute('href')||'').split('?')[0]}})}}catch(_){{}}
const su=e.target.closest('a[data-su]');if(su)try{{localStorage.setItem('lf2-su-src',su.dataset.su+'|'+Date.now())}}catch(_){{}}}});
{FOOT_WHO_JS}
{OFFER_JS_FILLED}
(()=>{{try{{const r=new URLSearchParams(location.search).get('ref');if(r&&/^[0-9a-f-]{{36}}$/i.test(r))localStorage.setItem('lfRef',r)}}catch(_){{}}}})();
(()=>{{const b=document.getElementById('burger'),l=document.getElementById('links');if(b)b.onclick=()=>{{const o=l.classList.toggle('open');b.setAttribute('aria-expanded',o)}};
l&&l.addEventListener('click',e=>{{if(e.target.closest('a')){{l.classList.remove('open');b&&b.setAttribute('aria-expanded',false)}}}});
const st=document.getElementById('sticky'),hero=document.querySelector('[data-hero]');
const upd=()=>{{const y=hero?hero.getBoundingClientRect().bottom:300;st.classList.toggle('on',y<0||(!hero&&scrollY>300))}};addEventListener('scroll',upd,{{passive:true}});upd();
if('IntersectionObserver'in window){{const io=new IntersectionObserver(es=>es.forEach(e=>{{if(e.isIntersecting){{e.target.classList.add('in');io.unobserve(e.target)}}}}),{{rootMargin:'0px 0px -8% 0px'}});document.querySelectorAll('.rv').forEach(el=>io.observe(el))}}else document.querySelectorAll('.rv').forEach(el=>el.classList.add('in'));
const v=document.getElementById('hvid'),vt=document.getElementById('vtog');if(v){{let off=0;try{{off=localStorage.getItem('lf_hv')==='0'}}catch(_){{}}const sd=navigator.connection&&(navigator.connection.saveData||/2g/.test(navigator.connection.effectiveType||''));const go=()=>{{if(!off&&v.paused){{v.muted=true;v.play().catch(()=>{{}})}}}};if(!sd&&!off){{const st=()=>{{v.preload='auto';go()}};document.readyState==='complete'?st():addEventListener('load',st);['pointerdown','touchstart','keydown'].forEach(e=>addEventListener(e,ev=>{{if(!vt.contains(ev.target))go()}},{{once:true,passive:true}}));document.addEventListener('visibilitychange',()=>{{if(!document.hidden)go()}})}}const sync=()=>{{vt.textContent=v.paused?'▶':'❚❚';vt.setAttribute('aria-label',(v.paused?'Play':'Pause')+' background video')}};vt.onclick=()=>{{off=!v.paused;try{{localStorage.setItem('lf_hv',off?'0':'1')}}catch(_){{}}off?v.pause():v.play().catch(()=>{{}});sync()}};v.addEventListener('play',sync);v.addEventListener('pause',sync);sync()}}
const more=document.getElementById('shipMore');if(more)more.onclick=()=>{{const g=document.getElementById('shipGrid');const lim=g.classList.toggle('lim');more.textContent=lim?'Show all 21 ships':'Show fewer'}};
}})();
</script>
</body></html>
'''

def clean_links(h):
    """Vercel serves /guides and redirects /guides.html, so internal links must point at the canonical clean URL."""
    def fix(m):
        name, frag = m.group(1), m.group(2) or ''
        return f'href="/{"" if name=="index" else name}{frag}"'
    return _re.sub(r'href="/?([a-z0-9-]+)\.html(#[^"]*)?"', fix, h)

def _small(img,w=800):
    from PIL import Image as _Im
    src=os.path.join(OUT,'img',img);im=_Im.open(src)
    if im.size[0]<=w+100: return None
    out=img[:-5]+f'-{w}.webp';dst=os.path.join(OUT,'img',out)
    if not os.path.exists(dst) or os.path.getmtime(dst)<os.path.getmtime(src):
        im.convert('RGB').resize((w,round(im.size[1]*w/im.size[0])),_Im.LANCZOS).save(dst,'WEBP',quality=80,method=6)
    return out
def fig_srcset(h):
    """In-article screenshots (<figure><img src="img/shot-*.webp">) get an 800w copy for phones and 1x screens."""
    def f(m):
        img=m.group(1); out=_small(img)
        return m.group(0) if not out else f'<figure><img src="img/{img}" srcset="img/{out} 800w, img/{img} {_PILsize(img)}w" sizes="(max-width: 900px) 100vw, 760px"'
    return _re.sub(r'<figure><img src="img/(shot-[a-z0-9-]+\.webp)"(?![^>]*srcset)', f, h)
def _PILdim(rel):
    from PIL import Image as _Im
    return _Im.open(os.path.join(OUT,rel)).size
def _PILsize(img):
    from PIL import Image as _Im
    return _Im.open(os.path.join(OUT,'img',img)).size[0]

def page(path, title, desc, active, body, extra='', offer=False):
    with open(os.path.join(OUT, path), 'w') as f:
        f.write(clean_links(head(title, desc, path, extra) + nav(active) + '<main id="main"' + (' data-offer' if offer else '') + '>' + fig_srcset(body) + '</main>' + FOOT))

def crumbs(name):
    """Visible breadcrumb trail; matches the BreadcrumbList JSON-LD on the same page."""
    return f'<nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Loot Fleet</a><span aria-hidden="true">/</span><span aria-current="page">{name}</span></nav>'

# ------------------------------------------------------------------ data
SHIPS = [  # key, name, class, rank, cost, color, signature
 ('razor','Razor','Interceptor',1,0,'#3dd8ff','Wingtip blasters · +6% crit'),
 ('wisp','Wisp','Interceptor',2,35000,'#ff3d5e','Twin rapid cannons'),
 ('viper','Viper','Corvette',3,79500,'#8a6bff','Seeker missile racks'),
 ('mantis','Mantis','Corvette',4,134800,'#3dff9e','Fastest hull · +12% crit'),
 ('talon','Talon','Frigate',5,190600,'#d84dff','Cluster pod raider'),
 ('specter','Specter','Frigate',6,252500,'#4d7bff','Twin rapid cannons · pierce'),
 ('shard','Shard','Destroyer',7,347900,'#ff5a3d','Ricochet star brawler'),
 ('reaper','Reaper','Destroyer',8,461000,'#a65cff','Spinal arc lance'),
 ('onyx','Onyx','Cruiser',9,563900,'#3d9cff','Shield tank · siphon'),
 ('tempest','Tempest','Cruiser',10,717200,'#ff3d6a','Broadsides · mortars'),
 ('revenant','Revenant','Battlecruiser',12,1013700,'#6a5cff','Missile grid'),
 ('sabre','Sabre','Battlecruiser',13,1208800,'#3dffc4','Arc lance · +10% crit'),
 ('bastion','Bastion','Battleship',14,1423700,'#ff4a4a','Turret wall · shock ring'),
 ('warlock','Warlock','Battleship',16,1911600,'#a35cff','Broadsides · siphon field'),
 ('hive','Hive','Carrier',17,2186300,'#3dd8ff','Wing of 6 fighters'),
 ('slipstream','Slipstream','Carrier',18,2487000,'#ff8a3d','7 fast fighters'),
 ('nemesis','Nemesis','Dreadnought',20,3115500,'#d84dff','Siege torpedoes'),
 ('eclipse','Eclipse','Dreadnought',22,3810500,'#ff5a4a','Torpedoes · broadsides'),
 ('sovereign','Sovereign','Supercarrier',26,5385500,'#7a7aff','Swarm of 12 fighters'),
 ('leviathan','Leviathan','Supercarrier',30,7421300,'#c46bff','Torpedoes · fighters · broadsides'),
 ('vesper','Vesper','Hero ship',0,0,'#c9a6ff','Unlocked by conquering the Singularity'),
]
_os=[x for x in SHIPS if x[0]==OFFER_SHIP][0]
assert (_os[1],_os[2].lower(),f'{_os[4]:,}',str(_os[3]))==(_OFFER_V['__NAME__'],_OFFER_V['__CLS__'],_OFFER_V['__COST__'],_OFFER_V['__RANK__']), 'offer card text is out of step with SHIPS'
def credits(n): return 'Starter ship' if n==0 else f'{n:,} credits'

# ------------------------------------------------------------------ index
ship_cards = ''.join(f'<article class="ship" style="--c:{c}"><img src="img/ship-{k}.webp" alt="{n}, {cl.lower()}" width="480" height="331" loading="lazy"><div><b>{n}</b><span>{cl} · {('Conquer the Singularity' if r==0 else f'Rank {r}')}</span></div></article>' for k,n,cl,r,cost,c,sig in SHIPS)

# ------------------------------------------------------------------ facebook carousel
# Cards come from tools/reel/log.json (every reel the reel routine posts). A post with "url" links straight to it and
# "thumb" (img/fb/*.webp, written by tools/reel/compose.py) is its picture; older entries link to the Page's reels tab
# over a game screenshot. On load, the page also asks the fb-feed edge function for the Page's live posts and, if it
# has any, puts them in front (dedupe by URL). With no token set it returns nothing and these cards stay.
FB_PAGE = 'https://www.facebook.com/lootfleet'
VID_FEED = 'https://emldvvlaanyivpmxyylr.supabase.co/functions/v1/videos-v2'
_FB_FALLBACK = ['shot-combat.webp','shot-boss.webp','shot-arena.webp','shot-galaxy.webp','shot-dps.webp','shot-hangar.webp']
# The homepage video carousel. Cards are built here from tools/reel/log.json (so the page works without JavaScript and search engines
# see the videos); the page then asks videos-v2 for the newest list, so a video posted on Facebook or YouTube shows within minutes.
# A label is the first rule that matches the title, or the log's own "label".
VID_RULES = [('AI built|can.t code','Made with AI'),('wingman|copilot|two ships','Copilots'),('pilot box|new pilot','Pilots'),('fighters?\\b','Fighter wing'),('offline|idle|asleep','Idle farming'),('claim|hold it|galaxy|territor','Galaxy conquest'),('carrier|ships?\\b.*(unlock|class)|titan','21 ships'),
 ('boss|shows up|end of every|warm-up','Boss fights'),('tier|one shot','Loot tiers'),('lightning|arc','Chain lightning'),('freeze|cryo','Cryo build'),('feeds|siphon','Siphon build'),('splash|build|upgrade','Build crafting'),('guns|weapon|stack','19 weapons'),('fire button|you only steer|you steer|autopilot','Auto-aim'),('browser|free','Free in browser'),('orbit|dogfight|swarm|sky','Swarm combat')]
def vid_label(t, own=None):
    if own: return own
    import re as _r
    for rx,l in VID_RULES:
        if _r.search(rx, t, _r.I): return l
    return 'Gameplay'
def vid_list():
    try: posts = _json.load(open(os.path.join(TOOLS,'reel','log.json'))).get('posts', [])
    except Exception: posts = []
    out = []
    for p in posts[::-1]:
        th, yt = p.get('thumb'), (p.get('youtube') or '').rstrip('/').split('/')[-1]
        if not p.get('hook') or not (p.get('url') or yt) or not (th and os.path.exists(os.path.join(OUT, th))): continue
        out.append({'t':p['hook'],'l':vid_label(p['hook'],p.get('label')),'img':th,'fb':p.get('url') or '','yt':yt,'at':p.get('at') or p.get('date')})
    return out[:16]
def vid_cards():
    return ''.join(f'<li class="vc" data-fb="{html.escape(v["fb"])}" data-yt="{v["yt"]}" data-at="{v["at"]}"><a href="{html.escape("https://www.youtube.com/shorts/"+v["yt"] if v["yt"] else v["fb"])}" target="_blank" rel="noopener" data-cta="vid-card"><img src="{v["img"]}" alt="" width="540" height="960" loading="lazy" decoding="async" draggable="false"><span class="vl">{html.escape(v["l"])}</span><span class="vp">{I("play")}</span><b>{html.escape(v["t"])}</b></a></li>' for v in vid_list())
def vid_ld():
    return [{"@type":"VideoObject","name":v['t'],"description":f"{v['t']} {v['l']} in Loot Fleet, a free 3D space shooter that runs in the browser.","thumbnailUrl":"https://lootfleet.com/"+v['img'],"uploadDate":v['at'],"embedUrl":"https://www.youtube.com/embed/"+v['yt'],"url":"https://www.youtube.com/shorts/"+v['yt']} for v in vid_list() if v['yt'] and 'T' in (v['at'] or '')][:10]
FB_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M13.5 21v-7.5h2.6l.4-3h-3V8.6c0-.9.3-1.5 1.6-1.5h1.6V4.4c-.3 0-1.2-.1-2.3-.1-2.3 0-3.9 1.4-3.9 4V10.5H8v3h2.5V21h3z"/></svg>'
YT_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M22.5 7.2a2.8 2.8 0 0 0-2-2C18.8 4.8 12 4.8 12 4.8s-6.800 0-8.500.4a2.800 2.800 0 0 0-2 2C1 8.900 1 12 1 12s0 3.100.5 4.800a2.800 2.800 0 0 0 2 2c1.700.4 8.500.4 8.500.4s6.800 0 8.500-.4a2.800 2.800 0 0 0 2-2C23 15.100 23 12 23 12s0-3.100-.5-4.800zM9.800 15.300V8.700l5.700 3.300z"/></svg>'
SOCIAL = f"""<section id="social" class="vids" aria-label="Loot Fleet videos"><div class="wrap vh"><h2>See it <em>in action</em></h2><div class="va"><a class="vs f" href="{FB_PAGE}" target="_blank" rel="noopener" data-cta="fb-follow" aria-label="Loot Fleet on Facebook">{FB_ICON}<span>Facebook</span></a><a class="vs y" href="https://www.youtube.com/channel/UCIgPL813PPPPZBeBJgFLAXg/shorts" target="_blank" rel="noopener" data-cta="yt-follow" aria-label="Loot Fleet on YouTube">{YT_ICON}<span>YouTube</span></a><button class="vs" id="vPause" aria-label="Pause the video strip">❚❚</button></div></div>
<div class="vw" id="vw" data-feed="{VID_FEED}"><ul class="vt" id="vt">{vid_cards()}</ul></div>
<dialog class="vd" id="vd" aria-label="Video"><button class="vx" id="vx" aria-label="Close">✕</button><div class="vf" id="vf"></div><div class="vb"><b id="vn"></b><a class="btn pri lg" href="game.html" data-cta="vid-play">{I('play')}Play free now</a><div class="vo" id="vo"></div></div></dialog></section>
""" + r"""<script>
(()=>{const w=document.getElementById('vw'),t=document.getElementById('vt');if(!w||!t)return;const RULES="""+_json.dumps(VID_RULES)+r""",rm=matchMedia('(prefers-reduced-motion: reduce)').matches,touch=matchMedia('(hover: none)').matches,Q=(s,e=document)=>e.querySelector(s);
const lab=x=>{for(const[r,l]of RULES)if(new RegExp(r,'i').test(x))return l;return'Gameplay'},safe=u=>/^https:\/\//.test(u||'')?u:'';
let set=[...t.children],W=0,x=0,v=0,hover=false,off=false,vis=false,last=0,down=null,moved=false,play=null,tm=0;
const fresh=()=>{const now=Date.now();for(const c of set)c.classList.toggle('new',now-Date.parse(c.dataset.at)<36e5*26)};
// one set of cards, repeated until it covers the screen twice over, slides to the right and wraps
function lay(){stop();t.replaceChildren(...set);fresh();W=t.scrollWidth;if(!W||!set.length)return;const n=Math.ceil(innerWidth/W)+1;for(let i=0;i<n;i++)for(const c of set){const k=c.cloneNode(true);k.setAttribute('aria-hidden','true');Q('a',k).tabIndex=-1;t.append(k)}draw()}
const draw=()=>{x=((x%W)+W)%W;t.style.transform='translate3d('+(x-W)+'px,0,0)'};
function tick(n){if(!vis)return;const d=Math.min(.05,(n-last)/1000||0);last=n;const go=!off&&!hover&&!down&&!document.hidden&&!Q('#vd').open?(rm?15:38):0;v+=(go-v)*Math.min(1,d*5);if(Math.abs(v)>.2&&W){x+=v*d;draw()}requestAnimationFrame(tick)}
// rest on a card: the strip stops and that video plays, muted
function stop(){clearTimeout(tm);if(play){play.card.classList.remove('on');play.el.remove();play=null}}
const ytEl=(id,snd)=>{const f=document.createElement('iframe');f.src='https://www.youtube-nocookie.com/embed/'+id+'?autoplay=1&playsinline=1&rel=0&loop=1&playlist='+id+(snd?'&controls=1':'&mute=1&controls=0&disablekb=1');f.allow='autoplay; encrypted-media; picture-in-picture; fullscreen';f.allowFullscreen=true;f.title='Loot Fleet video';return f};
function start(c){if(play&&play.card===c)return;stop();tm=setTimeout(()=>{const y=c.dataset.yt,m=safe(c.dataset.mp4),a=Q('a',c);const use=el=>{play={card:c,el};a.insertBefore(el,Q('.vl',a));const on=()=>c.classList.add('on');el.addEventListener(el.tagName==='VIDEO'?'playing':'load',on,{once:true})};
 if(m){const e=document.createElement('video');e.muted=true;e.loop=true;e.playsInline=true;e.autoplay=true;e.src=m;e.onerror=()=>{if(play&&play.el===e){e.remove();play=null;if(y)use(ytEl(y))}};use(e);e.play().catch(()=>{})}else if(y)use(ytEl(y))},160)}
t.addEventListener('pointerover',e=>{if(e.pointerType!=='mouse'||down)return;const c=e.target.closest('.vc');if(c)start(c)});
w.addEventListener('pointerenter',e=>{if(e.pointerType==='mouse')hover=true});w.addEventListener('pointerleave',()=>{hover=false;stop()});
t.addEventListener('focusin',e=>{const c=e.target.closest('.vc');if(!c||!e.target.matches(':focus-visible'))return;hover=true;w.scrollLeft=0;x=W-(c.offsetLeft-(innerWidth-c.offsetWidth)/2);draw();start(c)});t.addEventListener('focusout',()=>{hover=false;stop()});
// drag or swipe
w.addEventListener('pointerdown',e=>{if(e.button)return;down={x:e.clientX,o:x,l:e.clientX,t:performance.now()};moved=false});
addEventListener('pointermove',e=>{if(!down)return;const d=e.clientX-down.x;if(!moved&&Math.abs(d)>7){moved=true;stop()}if(moved){const n=performance.now();v=(e.clientX-down.l)/Math.max(8,n-down.t)*1000;down.l=e.clientX;down.t=n;x=down.o+d;draw()}});
for(const n of['pointerup','pointercancel'])addEventListener(n,()=>{if(!down)return;down=null;v=Math.max(-1800,Math.min(1800,v))});
// a tap opens the video with sound
const D=Q('#vd'),F=Q('#vf');function open(c){stop();const y=c.dataset.yt,m=safe(c.dataset.mp4),fb=safe(c.dataset.fb);F.replaceChildren();if(y)F.append(ytEl(y,1));else if(m){const e=document.createElement('video');e.controls=true;e.autoplay=true;e.playsInline=true;e.loop=true;e.src=m;F.append(e)}else return false;
 Q('#vn').textContent=Q('b',c).textContent;const o=Q('#vo');o.replaceChildren();for(const[u,n,k]of[[fb,'Facebook','f'],[y&&'https://www.youtube.com/shorts/'+y,'YouTube','y']])if(u){const a=document.createElement('a');a.href=u;a.target='_blank';a.rel='noopener';a.className='vs '+k;a.textContent='Like it on '+n;a.dataset.cta='vid-'+n.toLowerCase();o.append(a)}
 D.showModal();try{(window.gtag||function(){})('event','video_open',{title:Q('#vn').textContent})}catch(_){}return true}
const shut=()=>{D.close()};D.addEventListener('close',()=>F.replaceChildren());Q('#vx').onclick=shut;D.addEventListener('click',e=>{if(e.target===D)shut()});
t.addEventListener('click',e=>{const c=e.target.closest('.vc');if(!c)return;if(moved||e.ctrlKey||e.metaKey||e.shiftKey){if(moved)e.preventDefault();return}if(D.showModal&&open(c))e.preventDefault()});
const pb=Q('#vPause'),pl=()=>{pb.textContent=off?'▶':'❚❚';pb.setAttribute('aria-label',off?'Play the video strip':'Pause the video strip')};pb.onclick=()=>{off=!off;pl()};pl();
// the newest videos, straight from both channels
const ytId=u=>u||'';let at=0;function pull(){if(Date.now()-at<3e5)return;at=Date.now();fetch(w.dataset.feed).then(r=>r.ok?r.json():null).then(d=>{const L=d&&Array.isArray(d.videos)?d.videos:[];if(!L.length)return;let ch=false;
 for(const p of L){const fb=safe(p.fb),y=/^[\w-]{11}$/.test(p.yt||'')?p.yt:'',id=(fb.match(/reel\/(\d+)/)||[])[1];let c=set.find(k=>y&&k.dataset.yt===y||id&&k.dataset.fb.includes(id));
  if(c){if(p.mp4)c.dataset.mp4=p.mp4;if(!c.dataset.yt&&y)c.dataset.yt=y;if(!c.dataset.fb&&fb)c.dataset.fb=fb;ch=true;continue}
  if(!safe(p.img)||!p.title||!y&&!p.mp4)continue;c=document.createElement('li');c.className='vc';Object.assign(c.dataset,{fb,yt:y,at:p.at,mp4:p.mp4||''});const a=document.createElement('a');a.href=y?'https://www.youtube.com/shorts/'+y:fb;a.target='_blank';a.rel='noopener';a.dataset.cta='vid-card-live';const im=new Image();im.src=p.img;im.alt='';im.draggable=false;im.referrerPolicy='no-referrer';const l=document.createElement('span');l.className='vl';l.textContent=lab(p.title);const g=Q('.vp').cloneNode(true),b=document.createElement('b');b.textContent=p.title;a.append(im,l,g,b);c.append(a);set.push(c);ch=true}
 if(ch){set.sort((a,b)=>Date.parse(b.dataset.at)-Date.parse(a.dataset.at));set=set.slice(0,22);if(!play)lay()}}).catch(()=>{})}
// sliding right brings cards in from the left, so the newest start in view
addEventListener('resize',()=>{clearTimeout(w._r);w._r=setTimeout(lay,150)});lay();new IntersectionObserver(es=>{const o=es[es.length-1].isIntersecting;if(o&&!vis){vis=true;last=performance.now();requestAnimationFrame(tick);pull()}else if(!o){vis=false;stop()}},{rootMargin:'200px 0px'}).observe(w);
setInterval(()=>{if(vis&&!document.hidden)pull()},3e5)})();
</script>
"""

INDEX = f'''
<section class="hero hv" data-hero>
 <video class="hvid" id="hvid" muted loop playsinline preload="none" poster="img/hero-poster.webp?v=5" aria-label="Loot Fleet gameplay: combat with the damage meter, an arena level-up, a boss fight and the galaxy map"><source src="media/gameplay-720.mp4?v=4" type="video/mp4" media="(max-width: 760px)"><source src="media/gameplay.mp4?v=4" type="video/mp4"></video>
 <div class="hshade" aria-hidden="true"></div>
 <div class="wrap hcontent">
  <span class="kick"><i></i>Play online · No download · Also on iPhone and Android</span>
  <h1><span style="display:block;font-size:.34em;letter-spacing:.1em;text-transform:uppercase;color:var(--cy);margin-bottom:.45em">Free 3D space shooter game</span>Build a fleet.<br><em>Take the galaxy.</em></h1>
  <p class="lead">Loot Fleet is a free neon 3D space shooter you play right in your browser. Level up in the middle of a fight, loot rare parts, claim territory that pays you every hour, and take on four rival pilots in the Arena.</p>
  <div class="wb" id="wb"></div><div id="wbSu" hidden>{su_row('wb','Or save it in one tap')}</div>
  <div class="hdef"><div class="acts"><a class="btn pri lg" href="game.html" data-cta="hero">{I('play')}Play free now</a></div></div>
  <p class="micro"><span class="nv1">Your first flight needs no sign-up: tap Play and you're flying in seconds. </span><span class="nv2">Have an account already? <a href="game.html#login" data-cta="hero-login" style="color:var(--cy)">Log in</a>. </span>Also on the <a href="https://apps.apple.com/app/lootfleet-idle-space-rpg/id6785651473" data-cta="appstore" rel="noopener" style="color:var(--cy)">App Store</a> and <a href="https://play.google.com/store/apps/details?id=com.lootfleet.app" data-cta="googleplay" rel="noopener" style="color:var(--cy)">Google Play</a>.</p>
  <div class="chips"><span>{I('check')}Free to play</span><span>{I('phone')}Phone, tablet or desktop</span><span>{I('check')}No sign-up to start</span><span>{I('cloud')}Free account saves your fleet</span></div>
 </div>
 <button class="vtog" id="vtog" aria-label="Pause background video">❚❚</button>
</section>
<script>{wb_js()}</script>
{SOCIAL}<div class="wrap" style="margin-top:28px"><div class="ret rv"><p><b>Played the original Loot Fleet?</b> Your Google, Apple or email login still works. The new game starts a fresh fleet, and your original save stays untouched.</p><a class="btn gold" href="game.html#login">Log in</a></div></div>

<section id="features"><div class="wrap center">
 <span class="kick">What's inside</span>
 <h2>A whole space war in <em>one tab</em></h2>
 <p class="lead">Real 3D combat, a territory war, an arena and seasons. All free, all in your browser.</p>
 <div class="cards" style="text-align:left">
  <article class="card rv" style="--c:#3df0ff"><span class="ic">{I('bolt')}</span><h3>A campaign across the stars</h3><p>Start on the outer rim of a 3D galaxy and fight your way in any direction, world by world, toward the black hole at its heart. Every world fields tougher enemies and adds new weapon cards to a deck of 19 weapons and 10 defensive systems, each with its own upgrade cards.</p></article>
  <article class="card rv" style="--c:#ff7af5"><span class="ic">{I('hex')}</span><h3>Live galaxy turf war</h3><p>720 systems on one shared map. Take territory from real pilots and AI factions, hold it behind shields, and earn credits every hour.</p></article>
  <article class="card rv" style="--c:#ffe95a"><span class="ic">{I('arena')}</span><h3>Five-pilot Arena</h3><p>Four minutes, free-for-all. Level up off the swarm and take down rival pilots for the top score.</p></article>
  <article class="card rv" style="--c:#7dff6a"><span class="ic">{I('ship')}</span><h3>21 ships</h3><p>From a nimble interceptor to a station-sized supercarrier, plus a hero ship for pilots who conquer the Singularity. Bigger hulls carry more weapon slots and a specialty weapon.</p></article>
  <article class="card rv" style="--c:#ffc94a"><span class="ic">{I('chev')}</span><h3>Tour of Duty seasons</h3><p>An 8-week season track with 50 levels. Daily orders and weekly operations fill it, with a season paint and legendary parts as rewards.</p></article>
  <article class="card rv" style="--c:#b46bff"><span class="ic">{I('crate')}</span><h3>Loot</h3><p>Parts drop in ten tiers, from Common to Cosmic, and the best only drop deep in the galaxy on high Campaign Tiers. Equip the best ones, salvage the rest, and claim daily missions and supply drops.</p></article>
 </div>
</div></section>
<section id="how"><div class="wrap">
 <div class="feat">
  <div class="txt rv">
   <span class="kick">How it plays</span>
   <h2>Every run is a <em>new build</em></h2>
   <p class="lead">Short sorties, big decisions. Each run you shape your ship as you go, then bring the loot home to make the next run stronger.</p>
   <div class="steps" style="grid-template-columns:1fr;margin-top:26px">
    <div class="step"><h3>Fly into a planet</h3><p>Pick a world on the neon star chart and warp in. You steer and dodge; your weapons aim and fire on their own.</p></div>
    <div class="step"><h3>Level up mid-fight</h3><p>Grab XP crystals and choose 1 of 3 cards each level: a new weapon, a mod for one you own, or a ship system.</p></div>
    <div class="step"><h3>Conquer and grow</h3><p>Clear all three sectors to conquer the planet and add new weapon cards to your deck. Spend credits on upgrades and new ships.</p></div>
   </div>
  </div>
  <div class="rv"><div class="shot"><img src="img/shot-levelup.webp" alt="Level-up screen offering three upgrade cards" width="1000" height="660" loading="lazy"></div>
   <div class="shot" style="margin-top:16px"><img src="img/shot-boss.webp" alt="A sector boss dreadnought facing the player's battleship" width="1200" height="800" loading="lazy"></div></div>
 </div>
</div></section>

<section id="dps"><div class="wrap">
 <div class="feat flip">
  <div class="txt rv" style="--c:#ff3d8b">
   <span class="kick" style="color:var(--mg)">Damage meter</span>
   <h2>See what's <em>carrying</em> your run</h2>
   <p class="lead">A live DPS meter tracks every weapon and skill while you fight, so you know which upgrade to pick next.</p>
   <ul class="list">
    <li><span><b>Live DPS and peak,</b> with a sparkline of the last 40 seconds.</span></li>
    <li><span><b>Split by source:</b> each weapon and skill gets its own bar and share of total damage.</span></li>
    <li><span><b>Full report after every run</b> shows where your damage came from.</span></li>
    <li><span><b>Your call:</b> keep it open, shrink it to one number, or hide it with <span class="kbd">T</span>.</span></li>
   </ul>
  </div>
  <div class="rv dpsvis"><div class="shot"><img src="img/shot-dps.webp" alt="Live damage meter showing DPS by weapon during combat" width="1280" height="720" loading="lazy"></div>
   <div class="shot dpsrep"><img src="img/shot-dps-report.webp" alt="End-of-run damage report" width="780" height="378" loading="lazy"></div></div>
 </div>
</div></section>

<section id="galaxy"><div class="wrap">
 <div class="feat flip">
  <div class="txt rv" style="--c:#3df0ff">
   <span class="kick">Galaxy</span>
   <h2>Own space. <em>Get paid</em> every hour.</h2>
   <p class="lead">Every signed-in pilot fights over the same 3D hex galaxy, live. Your systems glow cyan, enemy pilots' systems burn red, and six AI factions hold the rest.</p>
   <ul class="list">
    <li><span><b>Opens with the campaign.</b> Rings 1–8 are the campaign planets' orbits. The four Deep Rim rings open for veterans who have conquered 10 worlds.</span></li>
    <li><span><b>Attack real pilots.</b> Their systems are guarded by a copy of their flagship, so they don't need to be online. Win, and the system changes hands for everyone at once.</span></li>
    <li><span><b>Shields and cooldowns.</b> A captured system is shielded for 6 hours. Lose a siege and you regroup for 10 minutes before trying that system again.</span></li>
    <li><span><b>Claim systems with a short siege.</b> Warp in, survive, destroy the garrison, and the system is yours.</span></li>
    <li><span><b>Build citadels up to rank 5.</b> Each rank multiplies the system's output and makes it harder for other pilots to siege.</span></li>
    <li><span><b>Found a Capitol City.</b> It pays 100× and forges a super titan, and the whole server can come for it.</span></li>
    <li><span><b>Hold touching systems</b> for Cluster, Compact and Dominion block bonuses.</span></li>
    <li><span><b>Your systems stay yours.</b> AI factions fight each other for open space, but only another pilot can take a system you hold, and only after its 6-hour shield drops.</span></li>
    <li><span><b>Earn while you're away.</b> Territory pays credits even when you're offline.</span></li>
   </ul>
   <div class="stat"><div><b>720</b><span>SYSTEMS</span></div><div><b>15</b><span>RINGS</span></div><div><b>LIVE</b><span>SHARED MAP</span></div></div>
  </div>
  <div class="rv"><div class="shot"><img src="img/shot-galaxy-map.webp" alt="The 3D neon galaxy map with owned systems, citadels and income streams" width="1110" height="820" loading="lazy"></div></div>
 </div>
</div></section>

<section id="arena"><div class="wrap">
 <div class="feat">
  <div class="txt rv" style="--c:#ffe95a">
   <span class="kick" style="color:var(--gd)">Arena</span>
   <h2>Five pilots. Four minutes. <em>One winner.</em></h2>
   <p class="lead">Warp into one sector with four rival pilots and the regular swarm. Everyone levels up, and everyone is a target.</p>
   <ul class="list">
    <li><span><b>Score is simple:</b> 10 points per level, 30 per pilot you take down.</span></li>
    <li><span><b>The match never pauses.</b> Upgrade cards slide in while you keep flying.</span></li>
    <li><span><b>Rivals match your ship.</b> Opponents are tuned to the power of the ship you bring.</span></li>
    <li><span><b>Climb the rating.</b> Placement pays credits and moves your arena rating.</span></li>
   </ul>
  </div>
  <div class="rv"><div class="shot"><img src="img/shot-arena.webp" alt="Arena match with five pilots, a live scoreboard and upgrade cards" width="1600" height="900" loading="lazy"></div></div>
 </div>
</div></section>

<section id="ships"><div class="wrap center">
 <span class="kick">Shipyard</span>
 <h2>21 ships, from <em>interceptor to supercarrier</em></h2>
 <p class="lead">New hulls unlock as your pilot rank climbs, and you buy them with credits you earn in play. Bigger ships bring more weapon slots and a specialty weapon of their own.</p>
 <div class="ships lim" id="shipGrid" style="text-align:left">{ship_cards}</div>
 <button class="btn ghost" id="shipMore" style="margin-top:20px">Show all 21 ships</button>
</div></section>

<section id="tour"><div class="wrap">
 <div class="feat flip">
  <div class="txt rv" style="--c:#ffc94a">
   <span class="kick" style="color:var(--gd)">Tour of Duty</span>
   <h2>A new season <em>every 8 weeks</em></h2>
   <p class="lead">Every order you complete in Missions fills a 50-level season track. Play most days and you'll finish it.</p>
   <ul class="list">
    <li><span><b>Free Enlisted track</b> for everyone: credits and parts on every level.</span></li>
    <li><span><b>Commissioned track</b> unlocks with credits you earn in game.</span></li>
    <li><span><b>Admiralty track</b> comes with Loot Fleet Pro.</span></li>
    <li><span><b>Level 25 season paint, level 50 legendary parts,</b> and bonus caches past 50.</span></li>
   </ul>
  </div>
  <div class="rv" style="display:flex;justify-content:center"><div class="shot" style="max-width:420px"><img src="img/shot-tour.webp" alt="Tour of Duty season panel with daily missions" width="480" height="820" loading="lazy"></div></div>
 </div>
</div></section>

<section id="pro"><div class="wrap pro">
 <div class="rv">
  <span class="kick" style="color:var(--gd)">Loot Fleet Pro</span>
  <h2>Go further, <em>faster</em></h2>
  <p class="lead">Loot Fleet is free to play from start to finish. Pro is an optional monthly subscription for players who want faster progress and a bigger empire.</p>
  <div class="note" style="margin-top:22px;max-width:520px"><p><b>Fair by design.</b> Pro never changes ship stats, so Arena fights stay even.</p></div>
  <div style="margin-top:22px;display:flex;gap:12px;flex-wrap:wrap"><a class="btn pri lg" href="game.html" data-cta="pro">{I('play')}Start free</a><a class="btn ghost lg" href="guides.html#pro">What's included</a></div>
 </div>
 <div class="price rv">
  <div class="hd"><b>★ PRO</b><span>$19.99 <small>/ month</small></span></div>
  <div class="perk">{I('bolt')}<span><b>2× pilot XP</b> from every run, siege and match</span></div>
  <div class="perk">{I('cred')}<span><b>1.5× credits</b> from runs, sieges and the Arena</span></div>
  <div class="perk">{I('crate')}<span><b>+50% part drops</b> on every wreck</span></div>
  <div class="perk">{I('speed')}<span><b>Fast forward:</b> optional 1.5× battle speed in sectors</span></div>
  <div class="perk">{I('hex')}<span><b>+10 galaxy systems</b> and 24 hours of offline income</span></div>
  <div class="perk">{I('chev')}<span><b>Admiralty track</b> on the Tour of Duty, +1 reroll per run, 2× supply drops</span></div>
  <p class="fine">Subscribe from inside the game after signing in. Renews monthly until you cancel. Cancel anytime.</p>
 </div>
</div></section>

<section id="glance"><div class="wrap">
 <div class="center"><span class="kick">At a glance</span><h2>Loot Fleet in one table</h2></div>
 <div class="tblw" style="max-width:820px;margin:22px auto 0"><table class="tbl"><tbody>
  <tr><th scope="row">What it is</th><td>A free 3D space shooter in the survivors-like (bullet heaven) style, with a campaign, loot and a shared galaxy map</td></tr>
  <tr><th scope="row">Price</th><td>Free to play. Loot Fleet Pro is an optional $19.99/month subscription that speeds up progress; it never changes ship stats</td></tr>
  <tr><th scope="row">Where to play</th><td>Any modern browser on PC, Mac, <a href="chromebook-games.html">Chromebook</a>, iPhone, iPad and Android, with <a href="browser-games-no-download.html">no download</a> (see <a href="mobile-space-shooter.html">playing on a phone</a>); also iPhone, iPad and Android apps</td></tr>
  <tr><th scope="row">Account</th><td>Not needed to start. A free account (Google, Apple or email) saves your fleet to the cloud</td></tr>
  <tr><th scope="row">How it plays</th><td>You steer and dodge; your weapons aim and fire on their own. Each level you pick 1 of 3 upgrade cards</td></tr>
  <tr><th scope="row">Content</th><td>18 campaign worlds, 21 hangar ships, 19 weapons, 10 defensive systems, 31 pilots to collect, loot in 10 tiers, Campaign Tiers with no cap</td></tr>
  <tr><th scope="row">Play it as</th><td>A <a href="space-shooter-game.html">space shooter</a>, a <a href="shoot-em-up-games.html">shoot 'em up</a>, an <a href="auto-shooter-game.html">auto shooter</a>, a <a href="bullet-heaven-games.html">bullet heaven</a> or <a href="space-survivors.html">survivors-like</a> game, a <a href="roguelite-games.html">roguelite</a>, a <a href="space-rpg-game.html">space RPG</a>, a <a href="spaceship-games.html">spaceship collector</a>, a <a href="space-battle-game.html">space battle game</a>, an <a href="idle-space-game.html">idle space game</a> or a <a href="galaxy-conquest-game.html">galaxy conquest game</a></td></tr>
  <tr><th scope="row">Modes</th><td>Campaign, Idle Endless, a live 720-system galaxy turf war, a five-pilot Arena, 8-week Tour of Duty seasons</td></tr>
 </tbody></table></div>
</div></section>

<section id="account"><div class="wrap">
 <div class="center"><span class="kick">Free account</span><h2>Keep the fleet <em>you build</em></h2><p class="lead">Your first flight is open to everyone. After it, a free account keeps you flying and makes the fleet yours for good.</p></div>
 <div class="acg">
  <article class="acc rv"><div class="aci">{I('cloud')}</div><h3>Saved to the cloud</h3><p>Your ships, parts and credits are stored with your account, so clearing your browser never costs you a fleet.</p></article>
  <article class="acc rv"><div class="aci">{I('phone')}</div><h3>One fleet, every device</h3><p>Sign in on a phone, tablet or desktop, or in the iPhone and Android apps, and carry on where you stopped.</p></article>
  <article class="acc rv"><div class="aci">{I('star')}</div><h3>Your name on the board</h3><p>Your callsign, fleet power and Arena rating go on the pilot rankings.</p></article>
  <article class="acc rv"><div class="aci">{I('hex')}</div><h3>The live galaxy and fleet chat</h3><p>Take star systems from real pilots on the shared map, and talk to them in fleet chat.</p></article>
 </div>
 <div class="acb rv">{su_row('account','Create yours in one tap')}<p class="micro" style="margin-top:10px">Flown already? Your progress on this device moves into the new account.</p></div>
</div></section>

<section id="faq"><div class="wrap">
 <div class="center"><span class="kick">FAQ</span><h2>Quick answers</h2></div>
 <div class="faq">
  <details><summary>Is Loot Fleet free?</summary><p>Yes. Every sector, all 21 hangar ships, the galaxy and the Arena are free to play. Loot Fleet Pro is an optional subscription that speeds up progress; it never changes ship stats, so Arena fights stay even.</p></details>
  <details><summary>Do I need to download anything?</summary><p>No. Loot Fleet runs in any modern browser on desktop, tablet or phone. You can also add it to your home screen from the browser menu.</p></details>
  <details><summary>Can I play on my phone?</summary><p>Yes. Drag anywhere to steer, tap the round button for your skill, and pinch to zoom. Upgrade cards and menus are built for touch.</p></details>
  <details><summary>Is there an iPhone or Android app?</summary><p>Yes, both: <a href="https://apps.apple.com/app/lootfleet-idle-space-rpg/id6785651473" rel="noopener" data-cta="appstore-faq" style="color:var(--cy)">Loot Fleet on the App Store</a> for iPhone and iPad, and <a href="https://play.google.com/store/apps/details?id=com.lootfleet.app" rel="noopener" data-cta="googleplay-faq" style="color:var(--cy)">Loot Fleet on Google Play</a> for Android. Your account and progress carry over between the apps and the browser.</p></details>
  <details><summary>Does it work on a Chromebook or school laptop?</summary><p>Yes. Loot Fleet runs in Chrome on any Chromebook, with no download or install. It needs a reasonably modern device with graphics acceleration on.</p></details>
  <details><summary>What kind of game is Loot Fleet?</summary><p>A top-down 3D space shooter in the survivors-like (bullet heaven) style: you steer, your weapons fire on their own, and every level-up offers upgrade cards. On top of that sits a campaign of 18 worlds, loot in ten tiers, 21 ships, an idle auto-farm and a galaxy conquest map.</p></details>
  <details><summary>Do I need an account?</summary><p>Not for your first flight: tap Play and you're in the air. To keep playing in the browser after that, create a free account with Google, Apple or email. It takes a few seconds, everything you earned comes with you, and your fleet follows you to every device. In the iPhone and Android apps the account is optional.</p></details>
  <details><summary>I played the original Loot Fleet. What happens to my account?</summary><p>Your existing login still works. The new game starts a fresh fleet; your original progress is stored separately and isn't changed.</p></details>
  <details><summary>Is there PvP?</summary><p>The Arena is a five-pilot free-for-all. Empty seats are filled by AI pilots tuned to your ship's power. The galaxy is a live shared map: you take systems from other real pilots by beating a copy of their flagship, and six AI factions fight each other for open space but never take systems you hold.</p></details>
  <details><summary>How do I cancel Pro?</summary><p>Open Pilot, then Account, then Manage subscription in the game, or email <a href="mailto:support@lootfleet.com" style="color:var(--cy)">support@lootfleet.com</a>. Pro stays active until the end of the month you paid for.</p></details>
 </div>
</div></section>

<section style="padding-top:20px"><div class="wrap"><div class="final rv">
 <span class="kick">Ready for launch</span>
 <h2>Your fleet is <em>waiting</em></h2>
 <p class="lead" style="margin:0 auto">Tap Play and you're in a 2-minute training flight within seconds. No sign-up needed for the first flight.</p>
 <div class="acts"><a class="btn pri lg" href="game.html" data-cta="final">{I('play')}<span data-pt>Play free now</span></a><a class="btn ghost lg" href="game.html#login" data-cta="final-login">{I('user')}Log in</a></div>
 {su_row('final')}
</div></div></section>
'''
LD = '''<script type="application/ld+json">{"@context":"https://schema.org","@graph":[{"@type":"WebSite","name":"Loot Fleet","url":"https://lootfleet.com/"},{"@type":"Organization","name":"Loot Fleet","url":"https://lootfleet.com/","logo":"https://lootfleet.com/icon-512.png","email":"support@lootfleet.com","sameAs":["https://www.facebook.com/lootfleet","https://lootfleet.itch.io/"]},{"@type":["VideoGame","WebApplication"],"name":"Loot Fleet","url":"https://lootfleet.com/","image":"https://lootfleet.com/img/og.jpg","description":"Free neon 3D space shooter game in the browser. Level up mid-fight, loot rare parts in ten tiers, fly 21 spaceships, conquer a live 720-system galaxy and battle in a five-pilot arena.","genre":["Space shooter","Action RPG","Action roguelite","Survivors-like","Idle"],"gamePlatform":["Web browser","PC","Mac","Chromebook","iOS","Android"],"operatingSystem":"Any (web browser)","applicationCategory":"GameApplication","playMode":["SinglePlayer","MultiPlayer"],"isAccessibleForFree":true,"offers":{"@type":"Offer","price":"0","priceCurrency":"USD"},"sameAs":["https://apps.apple.com/app/lootfleet-idle-space-rpg/id6785651473","https://play.google.com/store/apps/details?id=com.lootfleet.app","https://lootfleet.itch.io/loot-fleet","https://www.facebook.com/lootfleet"]},{"@type":"VideoObject","name":"Loot Fleet gameplay","description":"Gameplay of the free 3D space shooter Loot Fleet: combat with the damage meter, a level-up, a boss fight and the galaxy map.","thumbnailUrl":"https://lootfleet.com/img/hero-poster.jpg","contentUrl":"https://lootfleet.com/media/gameplay.mp4","uploadDate":"2026-12-15","duration":"PT30S"},{"@type":"FAQPage","mainEntity":[{"@type":"Question","name":"Is Loot Fleet free?","acceptedAnswer":{"@type":"Answer","text":"Yes. Every sector, all 21 hangar ships, the galaxy and the Arena are free to play. Loot Fleet Pro is an optional subscription that speeds up progress; it never changes ship stats, so Arena fights stay even."}},{"@type":"Question","name":"Do I need to download anything?","acceptedAnswer":{"@type":"Answer","text":"No. Loot Fleet runs in any modern browser on desktop, tablet or phone."}},{"@type":"Question","name":"Can I play on my phone?","acceptedAnswer":{"@type":"Answer","text":"Yes. Drag anywhere to steer, tap the round button for your skill, and pinch to zoom."}},{"@type":"Question","name":"Is there an iPhone or Android app?","acceptedAnswer":{"@type":"Answer","text":"Yes, both: Loot Fleet is on the App Store for iPhone and iPad, and on Google Play for Android. Your account and progress carry over between the apps and the browser."}},{"@type":"Question","name":"Does it work on a Chromebook or school laptop?","acceptedAnswer":{"@type":"Answer","text":"Yes. Loot Fleet runs in Chrome on any Chromebook, with no download or install."}},{"@type":"Question","name":"What kind of game is Loot Fleet?","acceptedAnswer":{"@type":"Answer","text":"A top-down 3D space shooter in the survivors-like (bullet heaven) style: you steer, your weapons fire on their own, and every level-up offers upgrade cards. It adds an 18-world campaign, ten loot tiers, 21 ships, an idle auto-farm and a galaxy conquest map."}},{"@type":"Question","name":"Do I need an account?","acceptedAnswer":{"@type":"Answer","text":"Not for your first flight: tap Play and you are in the air. To keep playing in the browser after that, create a free account with Google, Apple or email. It takes a few seconds and everything you earned comes with you. In the iPhone and Android apps the account is optional."}}]}]}</script>'''
page('index.html','Loot Fleet: Free 3D Space Shooter Game, Play Online (No Download)',
 'Play Loot Fleet free: a neon 3D space shooter in your browser. Level up mid-fight, loot rare parts and fly 21 ships. No download; also on iPhone and Android.',
 '', INDEX, LD.replace('"@graph":[','"@graph":['+''.join(_json.dumps(x)+',' for x in vid_ld()),1), offer=True)

# ------------------------------------------------------------------ guide
ship_rows = ''.join(f'<tr><td><b style="color:{c}">{n}</b></td><td class="m">{cl}</td><td class="m">{r}</td><td class="m">{credits(cost)}</td><td class="m">{sig}</td></tr>' for k,n,cl,r,cost,c,sig in SHIPS)
GUIDE = f'''<div class="wrap doc">
<nav class="toc" aria-label="On this page"><a href="#start">Getting started</a><a href="#newpilot">New pilot help</a><a href="#combat">Combat</a><a href="#weapons">Weapons and cards</a><a href="#defense">Defensive systems</a><a href="#builds">Build ideas</a><a href="#sectors">Campaign</a><a href="#ships">Ships</a><a href="#copilot">Copilot</a><a href="#pilots">Pilots</a><a href="#loadout">Loot and loadout</a><a href="#galaxy">Galaxy</a><a href="#arena">Arena</a><a href="#tour">Missions and Tour</a><a href="#capitol">Capitol City</a><a href="#breach">Titan Breach</a><a href="#chat">Fleet chat</a><a href="#pro">Loot Fleet Pro</a><a href="#controls">Controls</a></nav>
<article class="prose">
{crumbs("Player guide")}<span class="kick">Player guide</span>
<h1>How to play Loot Fleet</h1>
<p>Everything you need for your first week, from the first sortie to running a galaxy empire. New players get a 2-minute training flight with step-by-step coaching, and the hangar always shows a <b>Flight Plan</b> card with your best next moves.</p>

<h2 id="start">Getting started</h2>
<ol><li><a href="game.html">Open the game</a> and you're straight into a training flight, no sign-up needed. When it ends you choose your first ship and create a free account with Google, Apple or email to keep flying. Everything you earned moves into it. (In the iPhone and Android apps the account is optional.) Already have an account? Use <a href="game.html#login">Log in</a>.</li>
<li>Fly the training flight. You'll learn to steer, collect XP, pick upgrades, use your skill and beat a boss.</li>
<li>Choose your first ship: Razor (precision), Wisp (rapid fire) or Viper (tough, with missiles). It's yours to keep.</li>
<li>In the hangar, follow the Flight Plan: claim your Starter Path reward, upgrade your ship and clear the next sector.</li></ol>

<h2 id="newpilot">Help for new pilots</h2>
<ul><li><b>Starter Path:</b> seven daily rewards at the top of the Missions tab, one per day: credits, a rare part, the Pathfinder paint, an epic part and a legendary part on day 7.</li>
<li><b>Recommended cards:</b> on level-up, the card that helps most right now is marked, with a short reason, for example which of your weapons deals most of your damage.</li>
<li><b>Second chance:</b> new pilots get three free revives in campaign sectors (one per run). You come back with half hull and full shields.</li>
<li><b>Flight assist:</b> lose the same first-tier sector twice and the next attempt has slightly weaker enemies. It's shown on the HUD and switches off once you clear it.</li>
<li><b>Run recap:</b> after a loss you see what went wrong and one best next step, like equipping a better part or buying an upgrade, with a button that does it.</li>
<li><b>Ghost race:</b> clear a sector and your best run becomes a ghost ship. Replays show whether you're ahead or behind it.</li>
<li><b>Upgrade arrows:</b> green arrows mark better parts and the best-value ship upgrade, and the Loot and Fleet tabs light up when one is waiting.</li>
<li><b>Bring a friend:</b> share your invite link from the Pilot tab. When a friend signs up with it and finishes training, you both get the Ally paint and +20% credits for 3 days. Needs a free account.</li></ul>

<h2 id="combat">Combat</h2>
<p>You steer; your weapons aim and fire on their own. Destroyed enemies drop green XP crystals, so keep moving through them. Each sector's boss arrives on a timer. Destroy it to clear the sector.</p>
<ul><li><b>Shields, then hull.</b> Blue shields absorb damage first and refill after about 3 seconds without being hit. Pink is hull.</li>
<li><b>Skill.</b> Your active skill (EMP Burst to start) recharges. New skills unlock on first clears of certain sectors.</li>
<li><b>Read the warnings.</b> Red lines mean a lancer is about to charge. Purple circles are mortar strikes. Glowing boss circles and beams fire a moment later, so step out.</li>
<li><b>Elites</b> have gold rings. They hit harder and often drop parts.</li>
<li><b>Friend or foe.</b> Your copilot flies inside a white ring. Brutes, tanks and gunships carry a thin red ring, so their cool colours are never mistaken for one of your ships.</li>
<li><b>Status marks.</b> Stars circling a ship mean it is stunned and cannot move or shoot. Flames mean it is burning. A frost shell means cryo rounds have slowed it. A bright ice shell means a Cryo Pulse has frozen it solid: it cannot move, shoot or ram until it thaws.</li>
<li><b>Swarms</b> close in as a ring. Break out through the thinnest side.</li></ul>
<figure><img src="img/shot-combat.webp" alt="Combat on a neon grid" loading="lazy" width="1600" height="900"></figure>

<h2 id="weapons">Weapons and level-up cards</h2>
<p>Every level, pick one of three cards. While a weapon slot is free, your first pick of a run always includes a new weapon. Reroll if nothing fits.</p>
<ul><li><b>New weapon:</b> fills an empty weapon slot. There are 19 weapons, from seeker missiles and arc lasers to rail lances, napalm trails, storm blades and void vortices.</li>
<li><b>Weapon level:</b> picking a weapon you own makes it stronger, up to level 5.</li>
<li><b>Weapon mods:</b> once you own a weapon, its own upgrade cards join the deck: every weapon has 2 or 3 mods, each up to 3 ranks (4 for your ship's specialty).</li>
<li><b>Mastery:</b> each of the 10 newer weapons has one mastery card, offered once the weapon reaches level 5. It changes how the weapon works for the rest of the run, for example slugs that detonate or mines that hunt.</li>
<li><b>Mods:</b> weapon-specific upgrades, such as more missiles per volley or more laser jumps.</li>
<li><b>Ship systems:</b> fire rate, shields, crits, speed and more.</li></ul>
<p>Each ship has a <b>specialty weapon</b> (marked with a star) that gains extra power from its Fleet upgrades. Once your slots are full, new weapons stop appearing and you'll see mods for the weapons you own instead.</p>
<h3 id="defense">Defensive systems</h3>
<p>From pilot level 7 the same cards also offer ten defensive systems. They follow the weapon rules: a card fits one in a free weapon slot, later cards level it up to 5, and each has two mods of its own. They protect your ship instead of shooting, so the trade is firepower for staying power. The first card of a run is always a gun, and guns keep their place: a 2- or 3-slot hull can carry one defensive system, a 6-slot hull four.</p>
<ul><li><b>Reactive Armor</b> (pilot level 7): every hit hurts 12% to 28% less, and each hit hardens the armor a little more for a few seconds.</li>
<li><b>Repair Bots</b> (9): weld back 1.5% to 3.1% of your hull every second, twice as fast below 40%.</li>
<li><b>Hardlight Barrier</b> (11): a wall of hex panels in front of your shields, worth 15% to 35% of your hull and shields. When it breaks it throws enemies back, then rebuilds 8 seconds later. A gold strip on your shield bar shows its charge.</li>
<li><b>Point Defense</b> (13): a laser turret that shoots incoming enemy fire down, about 1 to 3 shots a second.</li>
<li><b>Thorn Mantle</b> (15): every hit you take throws a ring of spikes back at everything close.</li>
<li><b>Bulwark Plates</b> (17): 2 to 4 armor plates circle your ship, block the shots they meet, and shove and slow the small ships they touch. A plate breaks after 3 to 7 hits and reforms in 6 seconds.</li>
<li><b>Mirror Veil</b> (20): 16% to 40% of the shots about to hit you are thrown back at the nearest enemy.</li>
<li><b>Inertia Field</b> (23): enemy shots inside the field lose 49% to 77% of their speed, and enemies 14% to 30%.</li>
<li><b>Flicker Drive</b> (26): 11% to 27% of hits pass straight through you.</li>
<li><b>Phoenix Protocol</b> (30): a hit that would destroy you triggers a rebirth instead: 25% to 45% hull, full shields and a firestorm around you. It recharges in 135 to 75 seconds.</li></ul>

<h2 id="builds">Build ideas</h2>
<p>There is no single best build: the cards are random, and your ship's specialty weapon (the star) gains extra power from its Fleet upgrades, so start with that and build around it. These combinations work because of how the weapons behave. Unlock levels are pilot levels.</p>
<ul><li><b>Gather and blast.</b> Void Vortex (18) drags enemies together for 2 seconds, then implodes. Mortar Battery lobs shells into the thickest packs, and Cluster Rack and Seeker Pods hit with splash damage, so a pulled-in clump takes all of it. Its mastery, Twin singularity, opens two vortices every cast.</li>
<li><b>Freeze and shatter.</b> Cryo Pulse (8) freezes ships around you. Its Shatter mod makes frozen or slowed enemies take 12% more damage from everything per rank, and its mastery, Absolute zero, doubles the pulse's damage to them. Add Rail Lance (3), whose slugs pierce every enemy in a line, to hit frozen ships that cannot dodge.</li>
<li><b>Close-quarters brawler.</b> Storm Blades (12), Flak Burst (4), Halo Orbs and Siphon Field all hit what is near you, and the Siphon feeds your shields as it drains. From pilot level 7, Reactive Armor or Thorn Mantle (15) lets you stay in the middle of the swarm. Flak's mastery, Dragon's breath, sets enemies on fire.</li>
<li><b>Kite and burn.</b> Napalm Trail (16) leaves burning fuel that chasing enemies fly through, and Plasma Mines (6) drop behind you. Keep moving in wide loops and let the swarm follow. Napalm's mastery, Firestorm, makes enemies in the fire take 25% more damage from every weapon; Shock Ring shoves back anything that catches up.</li>
<li><b>Carrier wing.</b> On a carrier (Hive, Slipstream, Sovereign or Leviathan), fighter-wing cards add squadrons, damage, cryo rounds that slow and incendiary rounds that burn. The fighters hunt on their own, so you can fly defensively.</li></ul>
<p>To make the autopilot follow a build, set a weapon priority before an Idle Endless round, or a Build order for Auto battle (Pro) under Settings, Game. Rerolls help you steer toward the cards you want.</p>

<h2 id="sectors">Campaign: planets and sectors</h2>
<p>Campaign, the first tab under Command, is a 3D galaxy of 18 worlds in four regions: the Outer Rim, the Mid Expanse, the Inner Reach and, at the centre, the Singularity, a black hole. You start on Neon Verge at the rim. Hyperlanes join neighbouring worlds, and conquering a world opens every lane out of it, so you can push in any direction. Worlds get harder the closer they are to the centre; each one shows its threat level from 1 to 9.</p>
<ul><li><b>Three sectors per planet:</b> Outpost (survive 1:30, then destroy the Outpost Warden), Stronghold (2:30 against heavier waves, then the Commander) and the Planet core (3:30, then the planet boss). Clear them in order.</li>
<li><b>Conquer a world</b> to open the hyperlanes to its neighbours. Some worlds also add a weapon card, an active skill or a perk.</li>
<li><b>The Singularity</b> opens once you have conquered three of the five Inner Reach worlds. Its gravity drags you toward the event horizon at the centre of the arena, and touching it tears your hull.</li>
<li><b>Enemies scale</b> with a world's threat level. Lancers join from threat 2 and brutes from threat 3. Rim worlds are tuned for big, satisfying swarms: lots of enemies that go down fast and hit softer. From threat 5, elites carry shields that soak most damage, and from threat 7 they also move faster.</li>
<li><b>Campaign Tiers, no cap.</b> Conquer the Singularity and the next tier opens: the whole galaxy again, much harder. Tier 2 doubles enemy hull and damage, and every tier after that is five times the one before, while rewards grow about 1.5× a tier. Pick any unlocked tier at the top of the Campaign panel.</li></ul>
<h3>Your card deck</h3>
<p>You start with Seeker Pods, Arc Coil and Halo Orbs (plus your ship's own starting weapon). Each conquered planet adds a weapon: Ricochet Star, Sentry Drop, Cluster Rack, Mortar Battery, Siphon Field and Shock Ring. Pilot levels add ten more: Rail Lance (level 3), Flak Burst (4), Needle Swarm (5), Plasma Mines (6), Cryo Pulse (8), Prism Shard (10), Storm Blades (12), Ion Beam (14), Napalm Trail (16) and Void Vortex (18). The ten defensive systems join the deck between pilot levels 7 and 30. Clearing a planet's Stronghold adds an advanced ship-system card such as Split barrel or Targeting AI. Conquering Void Spire gives you one more reroll every run, and conquering The Core adds a weapon slot to every ship.</p>
<p><b>Cryo Pulse</b> sends out a ring of ice every few seconds, about five carrier lengths across at level 1 and wider with each level. Every ship it reaches is frozen solid for 1.2 seconds at level 1, up to 2 seconds at level 5, and then thaws at half speed. Dreadnoughts and elites thaw in half the time, bosses are slowed instead of frozen, and a ship cannot be frozen again until 2.5 seconds after it thaws. In the Arena the pulse is smaller and only slows.</p>
<h3>Idle Endless</h3>
<p>Tap <b>Idle</b> next to Launch and pick a difficulty tier (one per planet you've conquered). Your ship flies itself, picks its own level-up cards and fights waves that reset every 4 minutes. Touch or steer at any time to take over; the autopilot resumes after a couple of seconds.</p>
<ul><li><b>Weapon priority:</b> before the round starts you choose which weapons it builds first. Tap them in order: the ship fits them as slots open and spends its upgrades on them first. The order is remembered per ship, and with no order the ship picks for itself.</li>
<li><b>Build order for Auto battle:</b> Auto battle (Pro) follows the same per-ship order in Campaign and Galaxy fights. Set it under <b>Settings</b>, <b>Game</b>, <b>Build order</b>, or with the Build order button in the pause menu; weapons and defensive systems can both be ranked. In a battle the cards are dealt as usual, so Auto takes a ranked weapon when it comes up. If a free slot has waited four level-ups for one that was not offered, Auto fits the best card on offer instead.</li>
<li><b>Rewards:</b> mostly credits, plus some pilot XP and at most one part (up to rare) per 15 minutes. Idle pays about a fifth of what flying yourself pays, and nothing counts toward the campaign, orders or the Tour.</li>
<li><b>Deaths:</b> you respawn after 1 second, then 2, 4, 8 and so on, up to 5 minutes. Every 5 minutes you survive knocks the timer back down a step.</li>
<li><b>Limits:</b> rewards halve after an hour and stop at three hours. If you switch tabs, the time away pays half the idle rate, up to two hours.</li>
<li><b>Collect &amp; leave</b> banks everything. If you close the tab, your last saved bank is collected the next time you open the game.</li></ul>

<h2 id="ships">Ships</h2>
<p>Ships unlock with your pilot rank and are bought with credits. The Fleet tab has four pages: <b>Ships</b> (the ships you own, with Fly this and the selected ship's upgrades), <b>Pilots</b> (your <a href="#pilots">pilot collection</a> and Pilot Boxes), <b>Shipyard</b> (ships you can buy now, then the ones that unlock later, with the Titans as its last section) and <b>Market</b> (the <a href="#blackmarket">Black Market</a>, on the website and in app version 2.0.6 and later). Upgrade hull, shields, weapons, fire rate, engines, reactor and the ship's specialty on the Ships page. Upgrades belong to each ship. Carriers launch four-wing strike fighters. Each one trails a braid of light in its carrier's colour, so the wing is easy to pick out in a crowded fight. Two fighters in three fly out and circle their targets from gun range, the rest hold station around your ship and fire from there, and the wing spreads over targets instead of piling onto one. Level-up cards add fighters and damage, or load cryo rounds (slow), incendiary rounds (burn) and shock rounds (stun). A fighter tows dropped parts home from wherever they fall, and idle fighters fetch crystals near you. In the Arena the wing keeps its short leash, short guns and plain rounds, so matches stay even.</p>
<div class="tblw"><table class="tbl"><thead><tr><th>Ship</th><th>Class</th><th>Rank</th><th>Cost</th><th>Signature</th></tr></thead><tbody>{ship_rows}</tbody></table></div>
<h3 id="blackmarket">Black Market</h3>
<p>The fourth page of the Fleet tab, <b>Market</b>, sells three ships that credits cannot buy. Each is a one-time purchase with no subscription: in US dollars on the website, and at the price your App Store or Google Play account shows in the phone apps (app version 2.0.6 and later). On the website you need a free account to buy one, because the ship is tied to your pilot account and then flies on every device you sign in on. In the apps you can also buy as a guest: the ship stays on that device through your store account and is tied to your pilot account the next time you sign in. Tap a ship on the page to see it in the hangar. <a href="game.html?tab=market">Open the Market in the game</a>.</p>
<div class="tblw"><table class="tbl"><thead><tr><th>Ship</th><th>Price</th><th>Fights at</th><th>Fighters</th><th>Signature</th></tr></thead><tbody>
<tr><td><b style="color:#39ff14">Nightshade</b></td><td class="m">$7</td><td class="m">Carrier level</td><td class="m">5</td><td class="m">Venom · drones fire 40% faster</td></tr>
<tr><td><b style="color:#5cff1f">Hemlock</b></td><td class="m">$40</td><td class="m">Supercarrier level</td><td class="m">10</td><td class="m">Venom · Corrosion · drones fire 20% faster</td></tr>
<tr><td><b style="color:#39ff14">Basilisk</b></td><td class="m">$189</td><td class="m">Titan level</td><td class="m">20</td><td class="m">Venom · Corrosion · Toxic Miasma aura · Plague Bloom</td></tr></tbody></table></div>
<ul><li><b>Venom.</b> Every hit from the ship's cannon, its broadside turrets and its fighters leaves poison worth 25% of that hit. The poison works over a few seconds, shows as a green haze with bubbles on the target, and has its own row in the damage report. When a poisoned ship dies, 80% of the poison it still carried jumps to up to three ships close by, and a shot that kills outright passes its venom on the same way.</li>
<li><b>Corrosion</b> (Hemlock and Basilisk). A poisoned ship takes 12% more damage from everything you fire.</li>
<li><b>Venom drones.</b> The fighter wing of a Black Market ship: black, with a green haze under each one. Nightshade's five fire 40% faster than a carrier's fighters and Hemlock's ten fire 20% faster, so a small wing shoots as often as a large one. They take the same level-up cards as any fighter wing.</li>
<li><b>Basilisk.</b> It flies by Titan rules, so it cannot enter the Arena, but it needs no Pro, no credits and no build time. Its aura, Toxic Miasma, damages, poisons and slows by a quarter everything inside it. Its Titan skill, Plague Bloom, hits, poisons and slows every enemy on screen, on a 24 second cooldown.</li>
<li><b>How strong they are.</b> Each ship fights at the level of the best ship you can earn in its class: Nightshade with the Slipstream, Hemlock with the Sovereign, Basilisk between the Aurelion and the Nyxara. Upgrades are bought with credits as usual and cost what they cost on those ships.</li>
<li><b>If a ship you bought is missing.</b> Sign in to the account you paid with, open Fleet, then Market, and tap <b>Restore purchases</b> at the bottom of the page. In the phone apps the same button also asks the App Store or Google Play for ships bought with your store account.</li></ul>
<h3 id="copilot">Copilot (pilot level 50)</h3>
<p>From pilot level 50, one of your other ships can fly beside you as your copilot. Open the Fleet tab: on the Ships page, tap any ship you own and press <b>Make copilot</b>, or tap <b>Add copilot</b> in the row of ships. It then joins every flight: campaign sectors, galaxy sieges, the Arena, Titan Breach, Endless and Idle Endless. Your hangar shows both ships. In flight the copilot carries a white ring, with a COPILOT tag over it for the first few seconds.</p>
<ul><li><b>Its own guns, at 20%.</b> The copilot fires its auto cannon, its fitted weapon, its specialty weapon and any built-in fighters, torpedoes or broadsides. Each hit does 20% of what that ship would do if you flew it yourself. It has its own row in the damage report.</li>
<li><b>It levels with you.</b> For every two levels you gain in a flight, your copilot gains an upgrade of its own: first its weapons, up to level 5, then its mods. They are the same upgrades you would pick for that ship.</li>
<li><b>Wing bonus.</b> The copilot's specialty weapon deals +10% damage on both ships, plus 1% for every Specialty upgrade level on the copilot's hull (up to +20%). A missile ship as copilot also boosts Seeker Pods on your own ship, so pairs that share a weapon get the most from it.</li>
<li><b>Upgrades count.</b> Weapon systems, Fire control, Flight deck and Specialty upgrades on the copilot's hull raise what it brings. Its hull, shields and engines only matter when you fly that ship yourself.</li>
<li><b>Any ship you own.</b> Every ship you have unlocked can be your copilot, Titans and Black Market ships included (a Black Market ship keeps its Venom). A Titan copilot keeps a small version of its aura; its Titan skill stays with the ship you fly.</li>
<li><b>It cannot be shot down.</b> Enemies ignore the copilot.</li>
<li><b>Swapping seats.</b> Choose "Fly this" on your copilot's ship and the two swap.</li>
<li><b>Buying a ship from level 50.</b> A new ship joins your fleet without replacing the one you fly. Its card offers Fly this and Make copilot side by side.</li></ul>
<p>Arena rivals are tuned to your whole wing, so a copilot does not make a match one-sided. When you capture a galaxy system, your copilot's firepower is part of the defender you leave behind.</p>

<h2 id="pilots">Pilots</h2>
<p>Pilots are 31 characters you collect. You fly with one <b>active pilot</b> at a time, and your ship gets that pilot's bonus in every mode, the Arena included. They live on the <b>Pilots</b> page of the Fleet tab. Pilots are saved to your account, so you need to be signed in.</p>
<ul><li><b>Pilot Boxes.</b> Every box holds one pilot. You get one free box every day, another when you have claimed all of the week's missions, and a welcome box at pilot level 5. More boxes cost 1 million credits each.</li>
<li><b>Three kinds of bonus.</b> Eight pilots raise one thing on any ship: damage, hull, crit chance, fire rate, armor, speed, hull repair or credits. Seventeen are specialists in one weapon, or in the fighter wing, and add damage to it. Six are specialists in a ship class, from small ships up to Titans, and add damage and hull on those ships. The Pilots page tells you when your active pilot has no effect on the ship you are flying.</li>
<li><b>Ten rarities.</b> Every pilot comes in the same ten rarities as loot, Common to Cosmic, and the same pilot is stronger at each one. A damage pilot gives +2% at Common and +30% at Cosmic, a weapon specialist goes from +6% to +90% damage with that weapon, and a ship-class specialist from +4% to +60% damage and hull.</li>
<li><b>The odds.</b> A box is Common a little more than half the time (54.55%), Uncommon 27%, Rare 12.5%, Epic 4.5% and Legendary 1.2%; Cosmic is 1 in 100 million. All 31 pilots are equally likely at every rarity, the odds are the same for everyone, and the full list is behind the info button on the Pilot Box.</li>
<li><b>Trade in spares.</b> Trade spare pilots of one rarity for one random pilot of the next. It takes 10 spares up to Legendary, then 15 for a Mythic, 25 for a Relic, 50 for an Exotic, 100 for an Ascendant and 250 for a Cosmic. Your active pilot is never traded.</li>
<li><b>Your pilot is your face.</b> Other players see your active pilot's portrait in chat, the rankings, your profile, the Arena line-up and podium, and over your systems on the galaxy map.</li>
<li><b>The crew bay.</b> The Pilot tab opens on your crew: your active pilot, the ship you fly and your copilot, side by side. Both ships are shown in live 3D, and you can drag to turn them. Open another player's profile from the rankings to see their crew the same way.</li></ul>

<h2 id="loadout">Loot and loadout</h2>
<p>Parts drop in ten tiers: Common, Uncommon, Rare, Epic, Legendary, Mythic, Relic, Exotic, Ascendant and Cosmic. Each tier needs a deep enough world: Rare from threat 2, Epic from threat 3, Legendary from threat 5, Mythic from threat 7, then Relic on Tier 2, Exotic on Tier 3, Ascendant on Tier 4 and Cosmic only on Tier 6 near the galaxy's centre. Past Legendary each tier is roughly five times rarer than the last, and the Loot tab shows the whole ladder with your odds. Equip parts in the Loot tab. Green arrows mark parts that beat what you have on, and <b>Auto-equip</b> picks your best set in one tap. Salvage spare parts for credits.</p>

<h2 id="galaxy">Galaxy</h2>
<p>The Galaxy tab unlocks when you clear the Outpost on Neon Verge. It's one shared 3D hex map of 720 systems in 15 rings around the Home Citadel, and every signed-in pilot plays on it live. Ring <i>N</i> of rings 1–8 opens when you have cleared <i>N</i> campaign Outposts, and its natural citadel can be claimed once you have conquered <i>N</i> worlds. Rings 9–12 are the Deep Rim: they open after you conquer 10 worlds, at pilot levels 14, 18, 22 and 26. Past them lie the rich zones: the Outer Reach (rings 13 and 14) pays ×4 and opens when you hold 20 systems in the inner 12 rings, and the Deep Void (ring 15) pays ×12 and also needs 10 systems in the Outer Reach. There you can only attack a system that touches one of yours. The rich zones have 30 system slots of their own, on top of your normal limit. You can hold 8 systems, plus 3 for every world you conquer and 6 more once the Deep Rim opens (up to 60, plus 10 with Pro).</p>
<ul><li><b>Who owns what:</b> your systems glow cyan with a light column, other pilots' systems burn red with a pulsing beacon, and AI factions keep their own colors. A dome marks any system that is still shielded.</li>
<li><b>Claim:</b> tap a system and warp in. You pay a warp fee in credits that depends on how far your fleet has to travel, survive, and destroy the garrison. The system is yours for everyone to see, with a 6-hour capture shield nobody can attack through, its old owner included.</li>
<li><b>Your fleet's place:</b> your fleet sits where it last fought. A system next to it costs the local warp fee, and every jump after the first multiplies that by 1.6: about ×4 at 4 jumps, ×27 at 8 and ×176 at 12. Systems of yours that touch are free to cross, so distance counts from the nearest edge of the zone your fleet is in. You can move the fleet to another zone you own at the same rate per jump.</li>
<li><b>Fair prices:</b> lose a far siege and your fleet holds there, so the next try costs only the local fee. If a pilot takes a system from you, you can win it back at the local fee for 24 hours from anywhere, and your fleet stays where it was. If you hold no systems you always pay the local fee.</li>
<li><b>First foothold:</b> on the shared map the inner rings fill up. If you hold no systems and every system in the rings you have opened is taken, the nearest ring with a free system opens to you until you claim one, at your own ring's warp fee and with enemies from the campaign world you have reached.</li>
<li><b>Attack a pilot:</b> their system's sheet shows who holds it, their flagship and power. You fight a copy of that flagship, so they don't need to be online. If two pilots win at the same moment, the first claim to reach the server counts.</li>
<li><b>Siege tier:</b> every system's sheet shows its siege tier and the power it recommends. An unclaimed system in rings 1–8 is Tier 1. Add one tier if a pilot or faction holds it, one for a boss system, three for a natural citadel and one for each Deep Rim ring. Enemies hit twice as hard at Tier 2 and gain another 1.5× of their base damage with each tier after that (×6.5 on a held natural citadel), and more of them arrive. A held system keeps the guardian it had unclaimed, however weak its owner is.</li>
<li><b>Regroup cooldown:</b> lose a siege and you can't warp to that same system for 10 minutes.</li>
<li><b>Income:</b> each system pays credits every hour, even while you're offline (up to 12 hours, or 24 with Pro). Rare systems, boss systems and natural citadels pay more.</li>
<li><b>Citadels:</b> build one on a system you own and rank it up to 5. Each rank multiplies output and makes the system harder for other pilots to siege.</li>
<li><b>Blocks:</b> 4 or more touching systems form a Cluster, 10 a Compact and 20 a Dominion, each adding a flat bonus to every system in it.</li>
<li><b>Losing a system:</b> if a pilot takes one of yours, a war report lands in your Fleet Mail and the capture shows in fleet chat. You can strike back when its shield drops.</li>
<li><b>Holding systems:</b> AI factions expand and fight each other, but they never take your systems. Only another pilot can, by winning a siege after the 6-hour capture shield drops.</li>
<li><b>Sealed regions:</b> a system with every neighbor held by one owner can't be attacked. Break in through a border system first.</li></ul>
<figure><img src="img/shot-galaxy.webp" alt="Galaxy view with the system panel" loading="lazy" width="1600" height="900"></figure>

<h2 id="arena">Arena</h2>
<p>The Arena unlocks at pilot level 3. It's a four-minute free-for-all with five pilots in one sector. Everyone levels up from the swarm, and anyone can shoot anyone. Score is <b>10 × level + 30 × pilot kills</b>. Downed pilots respawn in a few seconds, and the killer takes the points.</p>
<ul><li>The match never pauses: upgrade cards appear at the bottom while you fly. Press 1, 2 or 3 or tap a card.</li>
<li>Empty seats are filled by AI pilots tuned to the power of the ship you bring.</li>
<li>Placement pays credits and moves your arena rating. Top-3 finishes count toward Arena missions.</li></ul>

<h2 id="tour">Missions and Tour of Duty</h2>
<p>The Missions tab holds the season, your missions and the daily supply drop.</p>
<ul><li><b>Four sets:</b> five daily missions, five weekly, six monthly, and lifetime milestones that never reset. Each pays credits and pilot XP; weekly and monthly missions also add a part. Tap <b>Go</b> on any mission to jump straight to the campaign, galaxy or arena.</li>
<li><b>Sweep bonus:</b> finish every mission in a set and claim an extra payout of credits and a part. The monthly sweep is the biggest.</li>
<li><b>Lifetime milestones:</b> long-haul totals such as enemies destroyed, bosses defeated and sectors cleared. Each has five steps that pay more as they go, and the last two add a part.</li>
<li><b>Daily supply:</b> collect once a day for credits and 20 Tour XP. Keep the streak going; every third day adds a rare part.</li>
<li><b>Tour of Duty:</b> seasons last 8 weeks and have 50 levels on a horizontal reward rail. Claiming a daily mission adds 50 Tour XP, a weekly 150 and a monthly 300.</li>
<li><b>Tracks:</b> Enlisted (free), Commissioned (20,000 credits per season) and Admiralty (included with Pro). Tracks stack, so you claim every track you own on each level. Level 25 unlocks the season ship paint on paid tracks, level 50 pays legendary parts, and every 250 XP past 50 is a bonus cache.</li></ul>

<h2 id="capitol">Capitol City and the Imperion</h2>
<p>A <b>Capitol City</b> is the seat of your empire. Each pilot can have one, on any normal system whose citadel is rank 5. It costs 25 million credits and takes 24 hours to build. Nobody can attack it during those 24 hours.</p>
<ul><li><b>Income:</b> while the city stands, its system pays 100 times its normal rate. Outer rings pay far more, but rivals are closer.</li>
<li><b>Who can attack:</b> only a pilot who holds one of the six systems around the city. Hold the whole ring yourself and a rival has to break it first.</li>
<li><b>The siege:</b> three stages. Destroy six bastions, crack the dome before the bastions are rebuilt, then beat the Capitol Guardian and a copy of the owner's flagship. Each attacker gets one try every 4 hours.</li>
<li><b>48 hours:</b> if your city falls, its income and its Forge stop, and you have 48 hours to win it back. You don't need a neighboring system to try, and you can try once an hour. A city you win back is shielded for 24 hours. If it changes hands again within a week the shield is shorter: 6 hours, or 1 hour if the same pilot took it.</li>
<li><b>If time runs out:</b> the city is gone for good, together with every super titan component you had not yet launched. You start over.</li>
<li><b>City Breaker:</b> the first pilot to capture a city earns a 5 million credit bounty and the City Breaker mark beside their name in fleet chat.</li>
<li><b>Titan Forge:</b> a standing Capitol runs five forge lines. There are ten components and the ship needs 25 of each. A component costs 30 million credits and takes 24 hours.</li>
<li><b>Imperion:</b> with all 250 components, launch the super titan for 2.475 billion credits. It is about twice the size and twice the power of a Basilisk, with 40 fighters, the Judgment lance, six orbiting guns, an aura that slows and weakens enemies, and one return from death per run. The full price, city included, is 10 billion credits. It is never sold for money, needs no Pro, and stays yours even if your city later falls.</li></ul>
<h2 id="breach">Titan Breach and Fleet Mail</h2>
<p>The Event tab in Command runs one server-wide event a day. You need a free account to enter.</p>
<ul><li><b>The run:</b> hold the breach through 19 waves. On wave 20, Vorath, the Breach Titan, tears through, and everything you hit it for in the next 3 minutes is your score.</li>
<li><b>Frenzy:</b> every 60 seconds the titan doubles its damage, so the last minute is the dangerous one.</li>
<li><b>One attempt a day,</b> flown in your active ship. The ranking shows the day's best scores and resets daily.</li>
<li><b>Rewards:</b> the top five pilots each day receive a cache of credits and a high-tier part, delivered by Fleet Mail.</li>
<li><b>Fleet Mail:</b> the envelope button at the top of the hangar, once you're signed in. Event rewards, galaxy war reports and system notices arrive there, and messages are kept for 30 days.</li></ul>

<h2 id="chat">Fleet chat</h2>
<p>The hangar has one live channel for every pilot. It carries the galaxy feed (conquests, system captures, rare drops, Titan Breach results) and whatever pilots have to say to each other.</p>
<ul><li><b>Where:</b> on a computer it sits beside the menu; on a phone, tap the round chat button above the menu.</li>
<li><b>Who can post:</b> anyone can read. To post you need a free account and pilot level 3.</li>
<li><b>Rules:</b> be respectful, and keep links and personal details out of it. Messages are filtered and moderated, and they clear after 14 days.</li>
<li><b>Report or block:</b> tap <b>⋯</b> on any message to report it or to block its pilot. Blocked pilots can be unblocked from the gear button in the chat.</li></ul>

<h2 id="pro">Loot Fleet Pro</h2>
<p>An optional subscription at $19.99 a month, bought inside the game after you sign in. Pro gives:</p>
<ul><li>2× pilot XP and 1.5× credits from runs, sieges and the Arena</li><li>+50% part drop chance</li><li>Fast forward: an optional 1.5× battle speed in sectors</li><li>+10 galaxy systems and 24 hours of offline income</li><li>+1 upgrade reroll per run and 2× daily supply credits</li><li>The Admiralty Tour of Duty track</li><li>Auto battle in Campaign and Galaxy fights, and a second Pilot Academy training bay</li><li>Titan-class ships, which can be ordered after several months of Pro and are kept out of the Arena</li></ul>
<p>Pro never changes ship stats, so Arena fights stay fair. It renews monthly until you cancel, and stays active until the end of the paid month.</p>

<h2 id="controls">Controls</h2>
<div class="tblw"><table class="tbl"><thead><tr><th>Action</th><th>Desktop</th><th>Touch</th></tr></thead><tbody>
<tr><td>Steer</td><td class="m"><span class="kbd">WASD</span> or arrow keys, or drag</td><td class="m">Drag anywhere</td></tr>
<tr><td>Skill</td><td class="m"><span class="kbd">Space</span></td><td class="m">Round button, bottom right</td></tr>
<tr><td>Pick upgrade</td><td class="m"><span class="kbd">1</span> <span class="kbd">2</span> <span class="kbd">3</span>, <span class="kbd">R</span> to reroll</td><td class="m">Tap a card</td></tr>
<tr><td>See your build</td><td class="m">Click the weapon tray</td><td class="m">Tap the weapon tray</td></tr>
<tr><td>Zoom</td><td class="m"><span class="kbd">+</span> <span class="kbd">−</span> <span class="kbd">0</span> or mouse wheel</td><td class="m">Pinch, or the + and − buttons</td></tr>
<tr><td>Damage meter</td><td class="m"><span class="kbd">T</span></td><td class="m">Meter button</td></tr>
<tr><td>Pause / menu</td><td class="m"><span class="kbd">Esc</span> or <span class="kbd">P</span></td><td class="m">Pause button (the Arena never pauses)</td></tr>
</tbody></table></div>
<p><b>Game controller:</b> a gamepad connected to your computer works in flight. The left stick steers, the bottom face button (A on an Xbox pad, Cross on a PlayStation pad) fires your ship skill and Start pauses. Upgrade cards and the menus still need the keyboard, mouse or touchscreen.</p>
<div class="final" style="margin-top:46px;padding:40px 22px"><h2 style="margin-top:0">Ready to fly?</h2><div class="acts" style="margin-top:16px"><a class="btn pri lg" href="game.html">{I('play')}Play free</a></div></div>
</article></div>'''
_GUIDE_TITLE='How to Play Loot Fleet: Builds, Ships, Weapons and Arena Guide'
_GUIDE_DESC='How to play Loot Fleet: combat, weapons, build ideas, all 21 ships, loot tiers, the galaxy territory war, the Arena, Tour of Duty seasons and Pro.'
_GUIDE_LD={'@context':'https://schema.org','@graph':[
 {'@type':'Article','headline':'How to play Loot Fleet','description':_GUIDE_DESC,'url':SITE+'/guides','mainEntityOfPage':SITE+'/guides','inLanguage':'en','author':{'@type':'Organization','name':'Loot Fleet','url':SITE+'/'},'publisher':{'@type':'Organization','name':'Loot Fleet','url':SITE+'/','logo':{'@type':'ImageObject','url':SITE+'/icon-512.png'}},'about':{'@type':'VideoGame','name':'Loot Fleet','url':SITE+'/'}},
 {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'Loot Fleet','item':SITE+'/'},{'@type':'ListItem','position':2,'name':'Player guide','item':SITE+'/guides'}]}]}
page('guides.html',_GUIDE_TITLE,_GUIDE_DESC,'guide', GUIDE,'<script type="application/ld+json">'+_json.dumps(_GUIDE_LD)+'</script>')

# ------------------------------------------------------------------ support
SUPPORT = f'''<div class="wrap doc">
<nav class="toc" aria-label="On this page"><a href="#account">Account and saves</a><a href="#play">Playing</a><a href="#chat">Fleet chat</a><a href="#pro">Pro and billing</a><a href="#contact">Contact us</a></nav>
<article class="prose">
{crumbs("Support")}<span class="kick">Support</span>
<h1>How can we help?</h1>
<p>Most answers are below. If you're still stuck, <a href="#contact">email us</a> and a real person will reply.</p>

<h2 id="account">Account and saves</h2>
<h3>How do I save my progress?</h3><p>After your first flight you create a free account, and from then on your progress saves to the cloud automatically and loads on any device you sign in on. Your guest progress moves into the new account.</p>
<h3>I played the original Loot Fleet. Where is my fleet?</h3><p>Your login still works, but the new game starts a fresh fleet. Your original progress is kept separately and isn't changed.</p>
<h3>My progress looks out of date on another device.</h3><p>Make sure you're signed in to the same account on both devices, then reload. The Pilot tab shows the sync status.</p>
<h3>A sign-in button doesn't work.</h3><p>Sign-in sends you to Google or Apple and back. Make sure your browser allows cookies for lootfleet.com, or use email sign-in instead. Some private-browsing modes block this.</p>
<h3>How do I delete my account?</h3><p>In the game, open the <b>Pilot</b> tab, tap <b>Settings</b> and choose <b>Delete account</b> under Account. It works the same on the website (<a href="game.html">lootfleet.com/game</a>) and in the iPhone and Android apps. The game asks you to confirm, then erases your sign-in, cloud save, ships, galaxy systems and leaderboard entry straight away. This cannot be undone. The <a href="delete-account.html">account deletion page</a> lists exactly what is deleted and what is kept.</p><p>If you can't sign in, email <a href="mailto:support@lootfleet.com?subject=Delete%20my%20account">support@lootfleet.com</a> from the address on your account and we'll delete your personal data within 30 days.</p>

<h2 id="play">Playing</h2>
<h3>The game is slow or choppy.</h3><p>Close other heavy tabs, make sure hardware acceleration is on in your browser settings, and zoom the camera in a little with the + button. Loot Fleet runs best in an up-to-date Chrome, Edge, Safari or Firefox.</p>
<h3>I want to see the tutorial again.</h3><p>Open Pilot, then Coaching, then Training flight. You can also replay all the one-time tips there.</p>
<h3>Is the Arena against real players?</h3><p>Empty seats are filled by AI pilots tuned to your ship's power.</p>
<p>See the <a href="guides.html">player guide</a> for how every system works.</p>

<h2 id="chat">Fleet chat</h2>
<h3>Who can use fleet chat?</h3><p>Everyone can read it in the hangar. Posting needs a free account and pilot level 3. Chat is in the browser game for now.</p>
<h3>How do I report or block someone?</h3><p>Tap <b>⋯</b> on their message, then <b>Report</b> or <b>Block pilot</b>. A reported message is hidden for you straight away and reviewed by a moderator. You can unblock pilots from the gear button in the chat. For anything urgent, email <a href="mailto:support@lootfleet.com?subject=Chat%20report">support@lootfleet.com</a>.</p>
<h3>Why was my message not sent?</h3><p>The chat removes links and blocks contact details, personal questions, hate and scams, and it has a short wait between messages. Rephrase and send again.</p>
<h3>Can I remove what I said?</h3><p>Yes. Open the gear button in the chat and choose <b>Erase</b>. Messages also clear on their own after 14 days.</p>

<h2 id="pro">Pro and billing</h2>
<h3>How do I subscribe?</h3><p>Sign in, then tap <b>Go Pro</b> at the top of the hangar. Checkout opens in a new tab, and Pro switches on within a minute of payment.</p>
<h3>I paid but Pro isn't active.</h3><p>Return to the game tab and reload, making sure you're signed in to the same account you paid with. If it still isn't active after a few minutes, email <a href="mailto:support@lootfleet.com?subject=Missing%20Pro">support@lootfleet.com</a> with your receipt.</p>
<h3>How do I cancel?</h3><p>Open Pilot, then Account, then Manage subscription. Pro stays active until the end of the month you've paid for.</p>
<h3>I bought a Black Market ship and it isn't in my fleet.</h3><p>Make sure you're signed in to the account you paid with, then open Fleet, Market and tap <b>Restore purchases</b> at the bottom of the page. In the phone apps that button also restores ships bought through the App Store or Google Play. If it still isn't there after a few minutes, email <a href="mailto:support@lootfleet.com?subject=Black%20Market%20purchase">support@lootfleet.com</a> with your receipt.</p>
<h3>Is a Black Market ship a subscription?</h3><p>No. It is a single payment for one ship, and nothing renews.</p>
<h3>Can I get a refund?</h3><p>See section 6 of our <a href="terms.html#refunds">Terms</a>, or email <a href="mailto:support@lootfleet.com?subject=Billing">support@lootfleet.com</a> and we'll take a look.</p>

<h2 id="contact">Contact us</h2>
<div class="cards" style="margin-top:16px">
 <a class="card" style="--c:#3df0ff;text-decoration:none" href="mailto:support@lootfleet.com?subject=Help"><span class="ic">{I('mail')}</span><h3>General help</h3><p>support@lootfleet.com</p></a>
 <a class="card" style="--c:#ff3d8b;text-decoration:none" href="mailto:support@lootfleet.com?subject=Bug%20report"><span class="ic">{I('bolt')}</span><h3>Report a bug</h3><p>Tell us your device, browser and what happened.</p></a>
 <a class="card" style="--c:#ffc94a;text-decoration:none" href="mailto:support@lootfleet.com?subject=Billing"><span class="ic">{I('star')}</span><h3>Billing</h3><p>Pro, receipts and refunds.</p></a>
</div>
</article></div>'''
_SUP_DESC='Get help with Loot Fleet: accounts and saves, sign-in, performance, Loot Fleet Pro and billing, and how to contact us.'
def _faq_from(htm):
    # every <h3> question before the Contact section, answered by the text up to the next heading
    htm=htm.split('id="contact"')[0]
    out=[]
    for q,a in _re.findall(r'<h3>(.*?)</h3>(.*?)(?=<h[23][ >]|</article>|$)',htm,_re.S):
        a=html.unescape(_re.sub(r'\s+',' ',_re.sub(r'<[^>]+>',' ',a))).strip()
        a=_re.sub(r' ([,.;:!?])',r'\1',a)
        q=html.unescape(_re.sub(r'<[^>]+>','',q)).strip()
        if a: out.append((q,a))
    return out
_SUP_LD={'@context':'https://schema.org','@graph':[
 {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'Loot Fleet','item':SITE+'/'},{'@type':'ListItem','position':2,'name':'Support','item':SITE+'/support'}]},
 {'@type':'FAQPage','mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}} for q,a in _faq_from(SUPPORT)]}]}
page('support.html','Loot Fleet Support: Saves, Sign-in, Pro and Billing Help',_SUP_DESC,
 'support', SUPPORT,'<script type="application/ld+json">'+_json.dumps(_SUP_LD)+'</script>')

# ------------------------------------------------------------------ delete account
# Google Play's data safety form links to this page. It must name the app, show the steps
# prominently and say what is deleted and what is kept. Keep it in step with delete-account-v2.
DELETE = f'''<div class="wrap doc">
<nav class="toc" aria-label="On this page"><a href="#steps">How to delete</a><a href="#deleted">What is deleted</a><a href="#kept">What is kept</a><a href="#subs">Subscriptions</a></nav>
<article class="prose">
{crumbs("Delete your account")}<span class="kick">Account</span>
<h1>Delete your Loot Fleet account</h1>
<p>Loot Fleet (on Google Play as Loot Fleet: Space Shooter RPG) lets you delete your account and its data yourself, from inside the game. It takes about a minute and nobody has to approve it.</p>

<h2 id="steps">How to delete your account</h2>
<ol><li>Open Loot Fleet in the app, or on the web at <a href="game.html">lootfleet.com/game</a>, and sign in to the account you want to delete.</li>
<li>Open the <b>Pilot</b> tab and tap <b>Settings</b>.</li>
<li>Under <b>Account</b>, tap <b>Delete account</b>.</li>
<li>Confirm, then type <b>DELETE</b> when the game asks.</li></ol>
<p>The account is deleted straight away and cannot be restored.</p>
<p>Lost your password? On the sign-in screen choose email sign-in, tap <b>Forgot password?</b> and follow the link we email you. If you signed up with Google or Apple, sign in the same way.</p>

<h2 id="deleted">What is deleted</h2>
<ul><li>Your sign-in: email address, name and, for Google sign-in, the address of your profile picture</li>
<li>Your cloud save: pilot, ships, parts, credits and progress</li>
<li>Your galaxy systems, leaderboard and arena entries, and event results</li>
<li>Your chat messages, in-game mail and feed entries</li>
<li>Alert tokens for your browser or phone, and your email settings</li>
<li>Your Loot Fleet Pro status and Black Market ship ownership on our servers</li></ul>

<h2 id="kept">What is kept</h2>
<ul><li>Payment records held by Stripe, Apple or Google Play, and any purchase records we must keep for tax and accounting. These are kept for as long as the law requires.</li>
<li>Reports other pilots filed about chat messages, with the reported message and callsign. These are kept for moderation.</li>
<li>Error reports. These are never linked to an account and are deleted after 30 days.</li>
<li>Posts already made on our public Discord server that mention your callsign.</li></ul>

<h2 id="subs">Cancel a subscription first</h2>
<p>Deleting your account does not cancel Loot Fleet Pro. Cancel it before you delete: open Loot Fleet Pro in the game (the PRO badge) and choose <b>Manage subscription</b>, or cancel it in your Apple or Google Play subscriptions.</p>
<p>More about your data is in the <a href="privacy.html">privacy policy</a>.</p>
</article></div>'''
_DEL_DESC='How to delete your Loot Fleet account from inside the game, on the web or in the apps: the steps, what is deleted straight away and what is kept.'
_DEL_LD={'@context':'https://schema.org','@graph':[
 {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'Loot Fleet','item':SITE+'/'},{'@type':'ListItem','position':2,'name':'Delete your account','item':SITE+'/delete-account'}]}]}
page('delete-account.html','Delete Your Loot Fleet Account and Data',_DEL_DESC,
 'support', DELETE,'<script type="application/ld+json">'+_json.dumps(_DEL_LD)+'</script>')
print('built')

# ------------------------------------------------------------------ legal (carried over from v1, updated for v2 and Pro)
import re
def legal(src, out, title, desc, intro, subs, insert_after=None, insert_html='', extra_secs=(), updated=None):
    s = open(os.path.join(TOOLS, 'oldsite', src)).read()
    secs = re.findall(r'<section id="([a-z]+)"[^>]*>(.*?)</section>', s, re.S)
    toc, body = [], []
    for sid, b in secs:
        m = re.search(r'<h2>(?:<span class="num">(\d+)</span>)?(.*?)</h2>', b, re.S)
        if m:
            label = re.sub(r'<[^>]+>', '', m.group(2)).strip()
            num = m.group(1)
            toc.append(f'<a href="#{sid}">{(num+". ") if num else ""}{label}</a>')
            b = b.replace(m.group(0), f'<h2 id="{sid}">{(num+". ") if num else ""}{m.group(2).strip()}</h2>')
        b = re.sub(r'class="callout[^"]*"', 'class="note"', b).replace('class="contact-card"', 'class="note"')
        b = re.sub(r'\s*style="[^"]*"', '', b).replace('class="em"', '').replace('class="upper"', '').replace('class="inl" ', '')
        for a, c in subs: b = b.replace(a, c)
        body.append(b)
        if insert_after == sid: body.append(insert_html)
        for (aft, eid, elabel, ehtml) in extra_secs:
            if aft == sid: body.append(ehtml)
    if insert_after:
        at=[i for i,(sid,_) in enumerate(secs) if sid==insert_after][0]+1;toc.insert(at, '<a href="#subscriptions">05a. Subscriptions (Pro)</a>')
        if 'id="onetime"' in insert_html: toc.insert(at+1, '<a href="#onetime">05b. One-time purchases</a>')
    for (aft, eid, elabel, ehtml) in extra_secs:
        idx=[i for i,x in enumerate(toc) if f'href="#{aft}"' in x][0]
        toc.insert(idx+1, f'<a href="#{eid}">{elabel}</a>')
    html_ = f'''<div class="wrap doc"><nav class="toc" aria-label="Contents">{''.join(toc)}</nav><article class="prose">
<span class="kick">Legal · Loot Fleet</span><h1>{title}</h1><p class="meta">Last updated: {updated or UPDATED} · Effective: {updated or UPDATED}</p><p>{intro}</p>{''.join(body)}</article></div>'''
    page(out, title + ' · Loot Fleet', desc, '', html_)

COMMON = [('free, browser-based idle space-ARPG','free, browser-based 3D space shooter'),('free browser-based idle space-ARPG','free browser-based 3D space shooter'),
          ('idle space-ARPG','3D space shooter'),('level, current zone, ships','pilot level, sectors cleared, ships'),
          ('kills, territory holdings, and other in-game statistics','kills, galaxy territory, arena results, season progress, and other in-game statistics'),
          ('Run weekly leaderboard heats and territory features','Run leaderboards, the arena and galaxy features')]
PRIV_GAME = '''<h2 id="gamedata">03a. Game features and your data</h2>
<ul><li><b>Saves on your device.</b> A local copy of your save, your personal-best ghost routes and any unsaved Idle Endless rewards are stored in your browser's local storage. They stay on that device unless you create an account.</li>
<li><b>Account saves.</b> With an account, your save is stored with our database provider (Supabase) so it syncs across devices.</li>
<li><b>Invite links.</b> Your invite link contains your account ID. When a friend signs up with it, we record which account invited which, and when, so we can give both of you the reward. We don't share this with anyone.</li>
<li><b>Fleet chat.</b> If you post in the in-game chat, your message is shown to other players together with your callsign, pilot level and ship, and is stored with our database provider (Supabase). Messages are deleted after 14 days. If a message is reported, we keep a copy of it with the report so we can review it. You can erase your own messages at any time from the chat settings, and deleting your account removes them. The pilots you block are stored with your account so the block follows you to other devices. The chat has no private messages. It blocks links and common contact details automatically, and you should not post personal details in it.</li>
<li><b>Analytics.</b> Our website and game use Vercel Web Analytics and Google Analytics to count visits and a few in-game milestones (for example, finishing the training flight, creating an account or conquering a planet). Google Analytics sets first-party cookies to tell visits apart; in the EEA, UK and Switzerland it runs without analytics cookies by default. We do not use advertising cookies, we do not share analytics with advertisers, and you can block analytics with your browser's privacy settings or an extension.</li>
<li><b>Error reports.</b> If the game runs into a technical error in your browser, it sends us the error message, the game version and your browser type so we can fix it. Error reports are not linked to your account and are deleted after 30 days.</li>
<li><b>Signing in with Google or Apple.</b> If you sign in with Google or Apple, that service gives us your email address (Apple lets you hide it behind a relay address) and, if you allow it, the name on that account. Google also gives us the address of your profile picture. We never receive the password for that account.</li>
<li><b>Purchases in the phone apps.</b> In the iPhone and Android apps, Loot Fleet Pro and Black Market ships are billed by Apple or Google Play instead of Stripe. The store sends us a purchase confirmation (the product, the time and the store's transaction reference) so we can deliver what you bought and restore it later. We never receive your card details.</li>
<li><b>Alerts.</b> If you turn on alerts, we store a notification token for your browser or phone with your account, together with the type of device and your time-zone offset. Alerts are delivered through your browser's push service, Apple's push service or Google's Firebase Cloud Messaging. You can turn alerts off at any time in Settings.</li>
<li><b>Email.</b> If you have an account, we send a daily fleet report to your email address through our email delivery provider (Resend). Every report has a one-click unsubscribe link.</li>
<li><b>What other players and the public can see.</b> Leaderboards, the arena, the galaxy map and the chat show your callsign, ship and game stats to other players. Notable events (for example taking a galaxy system, commissioning a capital ship or Titan Breach results) are also posted with your callsign in the game's live feed and on our public Discord server. Your email address is never shown or posted.</li>
<li><b>Deleting your account.</b> You can delete your account yourself at any time: in the game, open Settings and choose Delete account under Account. It works on the website and in the phone apps, takes effect immediately and cannot be undone. The <a href="delete-account.html">account deletion page</a> lists what is deleted and what is kept.</li></ul>'''
legal('privacy.html','privacy.html','Privacy Policy','How Loot Fleet collects, uses and protects your data, including accounts, game saves and Loot Fleet Pro payments.',
 'This policy explains what we collect when you play Loot Fleet, why we collect it, and the choices you have over your data. We keep it plain: no dark patterns, and we never sell your information.',
 COMMON+[('When you buy in-game coins or other items, payment is processed by','When you subscribe to Loot Fleet Pro or make another purchase, payment is processed by'),
         ('We collect basic, privacy-respecting analytics','We may collect basic, privacy-respecting analytics'),
         ('payment processing for in-game purchases','payment processing for subscriptions and purchases'),
         ('available at <strong>lootfleet.com</strong>','available at <strong>lootfleet.com</strong> and as the Loot Fleet apps for iPhone and Android'),
         ('<strong>Stripe</strong>. We receive a record','<strong>Stripe</strong> on the website, or by Apple or Google Play in the phone apps. We receive a record'),
         ('Communicate essential account, security, or service messages','Send you account, security and service messages, and the daily fleet report (you can unsubscribe from the report in one click)'),
         ('<li><strong>Hosting &amp; delivery providers</strong> — to serve the website and game files</li>','<li><strong>Hosting &amp; delivery providers</strong> — to serve the website and game files</li>\n          <li><strong>Apple and Google</strong> — sign-in with your Apple or Google account, purchases made in the phone apps, and delivery of alerts</li>\n          <li><strong>Resend</strong> — delivery of the emails we send you</li>'),
         ('<p>We may also disclose information if required by law','<p>Your callsign and notable game events are also visible to other players and on our public Discord server, as described in section 03a.</p>\n        <p>We may also disclose information if required by law')],
 extra_secs=[('collect','gamedata','03a. Game features and your data',PRIV_GAME)], updated='December 26, 2026')
SUBS = '''<h2 id="subscriptions">05a. Subscriptions (Loot Fleet Pro)</h2>
<p>Loot Fleet Pro is an optional monthly subscription. The price and what Pro includes are shown before you confirm. By subscribing you agree that:</p>
<ul><li>Payment is charged to your payment method when you confirm the purchase.</li>
<li>Your subscription <b>renews automatically each month</b> at the then-current price until you cancel.</li>
<li>You can cancel anytime from the game (Pilot, then Account, then Manage subscription) or by emailing support@lootfleet.com. Cancel at least 24 hours before the end of the current period to avoid being charged for the next one.</li>
<li>When you cancel, Pro stays active until the end of the period you already paid for. We don't give partial refunds for unused time, except where the law requires it.</li>
<li>We may change the price or the benefits of Pro. We'll tell you in advance of any price increase, and it takes effect at your next renewal.</li>
<li>Pro is tied to your Loot Fleet account and needs you to be signed in. Purchases made through an app store are also subject to that store's terms.</li></ul>'''
SUBS += '''
<h2 id="onetime">05b. One-time purchases (Black Market ships)</h2>
<p>The Black Market sells individual ships for a single payment. The price is shown before you confirm (in US dollars on the website, in your store account's currency in the phone apps), the charge is made once, and nothing renews. By buying a ship you agree that:</p>
<ul><li>The ship is a Virtual Item under section 05. It is added to the Loot Fleet account you were signed in to when you paid, and you need to be signed in to that account to fly it. A ship bought in a phone app while you were not signed in stays on that device through your app store account, and is added to your Loot Fleet account the next time you sign in there.</li>
<li>Delivery is immediate: the ship is in your fleet as soon as the payment is confirmed. Section 06 (Refunds) applies.</li>
<li>If a payment is refunded, reversed or disputed, the ship is removed from the account.</li>
<li>We may rebalance a purchased ship as part of balancing the game, as with any other ship.</li>
<li>A ship bought on the website is available wherever you sign in to the same account with an up-to-date version of the game. Purchases made through an app store are billed by that store and are also subject to that store's terms, including its refund rules.</li></ul>'''
legal('terms.html','terms.html','Terms of Service','The agreement between you and Loot Fleet: accounts, the license to play, purchases, Loot Fleet Pro subscriptions, one-time ship purchases, refunds and acceptable use.',
 'These terms are the agreement between you and Loot Fleet. They cover your account, purchases and subscriptions, virtual items, how you may use the game, and the rights of everyone involved. By playing, you accept them.',
 COMMON+[('You may choose to buy in-game coins or other virtual items','You may choose to subscribe to Loot Fleet Pro or buy other virtual items'),
         ('Coins, gear, ships, currencies, and other in-game items','Credits, parts, ships, territory, and other in-game items'),
         ('use bots, scripts, or automation beyond the in-game idle features','use bots, scripts, or automation other than the game\'s own Idle Endless mode, or create extra accounts to collect invite rewards'),
         ('ship classes, gear, zones, and other content','ships, parts, sectors, seasons, and other content')],
 insert_after='purchases', insert_html=SUBS, updated='December 25, 2026')
page('404.html','Lost in space · Loot Fleet','This page drifted out of range.','','''<section class="final" style="padding:120px 22px;text-align:center"><span class="kick">404 · Signal lost</span><h1 style="margin:10px 0">This sector is <em>empty</em></h1><p class="lead" style="margin:0 auto">The page you were looking for drifted out of range.</p><div class="acts" style="margin-top:22px;justify-content:center"><a class="btn pri lg" href="/game" data-cta="404">'''+I('play')+'''Play free now</a><a class="btn ghost lg" href="/">Back to home</a></div></section>''')
# 404 is served at any depth, so make its links root-absolute
_p=os.path.join(OUT,'404.html');_s=open(_p).read()
_s=re.sub(r'(href|src)="(?!https?:|/|#|mailto:|data:)([^"]+)"',r'\1="/\2"',_s);_s=_s.replace("url(fonts/","url(/fonts/").replace('<head>','<head>\n<meta name="robots" content="noindex">',1)
open(_p,'w').write(_s)
print('legal built')

# ------------------------------------------------------------------ SEO landing pages (keyword hubs)
import json as _json
LANDS = [
 ('space-shooter-game','Free space shooter game','Free Space Shooter Game: Play Online in 3D · Loot Fleet',
  'Play a free 3D space shooter game online. No download: fly, dodge and level up mid-fight in your browser on PC, Mac, Chromebook, iPhone or Android.',
  'A free <em>space shooter game</em> you play in your browser',
  'Loot Fleet is a neon 3D space shooter that starts the moment you tap Play. No download, no install and no account needed to start.',
  'shot-combat.webp','Loot Fleet combat: a ship firing into an enemy swarm with the damage meter open',
  [('Shoot first, think fast','You steer and dodge; your weapons aim and fire on their own. That keeps the controls simple on a phone or a trackpad and puts the skill where it counts: where you fly, what you dodge and which upgrades you pick. Steer with WASD or the arrow keys, or drag anywhere on a touchscreen, and fire your ship skill with Space or the round button. Every few seconds the screen fills with enemy fighters, drones and turrets; survive the clock and a boss dreadnought arrives. A sector takes a few minutes, so it fits a coffee break. More on <a href="auto-shooter-game.html">how the auto-firing works</a> and on <a href="top-down-space-shooter.html">the top-down camera and zoom</a>.'),
   ('Level up in the middle of a fight','Grab the XP crystals that wrecks leave behind and the game pauses for a level-up: pick one of three cards. Take a new weapon, a mod for one you already own, or a ship system. There are 19 weapons, from auto cannons and arc lasers to rail guns, homing needles, cryo fields and a vortex that drags enemies together, each one has its own mod cards, and the ten newer ones add a mastery card at level 5. More on the <a href="spaceship-upgrade-game.html">upgrade system</a>.'),
   ('18 worlds, each with its own threat','The campaign is a route across 18 worlds, and each one changes the fight. Neon Verge is the training ground with a balanced swarm. Ember Reach crawls with spitters, Glass Moon sends lancers across its crystal plains, and in Violet Rift brutes shell you from range. Static Field breeds elites twice as often but drops better parts, Crimson Nebula sends thicker, faster swarms, and Frost Shelf has drones skating in on the ice in endless lines. Further out come the Rust Belt scrapyard, the Sunken Forge, the Ion Maelstrom and more, until the last world: the Singularity, a black hole whose gravity drags you toward the event horizon while the final swarm pours out. Every world ends with its own boss.'),
   ('Eight ship skills to earn','Your ship carries one active skill on a cooldown, and you start with EMP Burst, which erases nearby enemy fire. Conquering worlds unlocks seven more: Overdrive (Ember Reach) doubles your fire rate for five seconds, Phase Dash (Glass Moon) blinks you through enemies untouchable, Gravity Well (Violet Rift) drags the swarm in and crushes it, Aegis Shell (Static Field) gives four seconds of total immunity, Orbital Lance (Crimson Nebula) calls six beams onto the strongest targets, Chrono Field (Void Spire) slows enemies and their fire to 30% for five seconds, and Nova Overload (The Core) detonates your reactor in a huge blast. Swap skills in the hangar to suit the world.'),
   ('A real 3D space shooter, not a 2D arcade clone','The battlefield is fully 3D. Ships bank and pitch as they turn, lasers light the bloom, and the camera pulls back when the swarm gets big. It runs on WebGL, so it plays smoothly on a modern laptop and on most phones from the last few years, and the Auto, High and Low graphics settings keep it smooth on older machines. Read <a href="3d-browser-game.html">how the 3D works in a browser</a>, or see how it runs on a <a href="chromebook-games.html">Chromebook</a> or <a href="mobile-space-shooter.html">your phone</a>.'),
   ('Something to shoot for after every run','Runs are short, but progress sticks. Bring loot home to equip better parts, buy new ships from a hangar of 21, and push deeper into the campaign. When the Singularity falls, harder Campaign Tiers unlock with rarer loot. For score chasing there is the Endless gauntlet, where waves scale forever, the daily Titan Breach event and a four-minute, five-pilot Arena. Between fights, claim systems in the shared <a href="galaxy-conquest-game.html">galaxy war</a>.')],
  [('Is this space shooter really free?','Yes. Every world, every mode and all 21 hangar ships are free. Loot Fleet Pro is optional and speeds up progress; it never changes ship stats, so Arena fights stay even.'),
   ('Do I need to download anything?','No. Loot Fleet runs in your browser. You can add it to your home screen if you want it to feel like an app.'),
   ('What are the controls?','On a computer, steer with WASD or the arrow keys and press Space for your ship skill. On a touchscreen, drag anywhere to steer and tap the round button for the skill. Your weapons aim and fire on their own, so there is no fire button.'),
   ('Can I play this space shooter with a controller?','In flight, yes. With a gamepad connected to your computer, the left stick steers, the bottom face button (A on an Xbox pad, Cross on a PlayStation pad) fires your ship skill and Start pauses. Upgrade cards and the menus still need the keyboard, mouse or touchscreen: press 1, 2 or 3 to pick a card.'),
   ('How many levels are there?','The campaign has 18 worlds, each with three sectors that end in a boss fight, finishing at the Singularity black hole. After that, Campaign Tiers replay the galaxy harder with rarer loot, and Endless mode has no end at all.'),
   ('Can I play this space shooter on my phone?','Yes. Drag anywhere to steer and tap the round button for your skill. Menus and upgrade cards are built for touch.')]),
 ('spaceship-games','Spaceship game','Spaceship Game Online: Fly and Upgrade 21 Ships · Loot Fleet',
  'A free spaceship game in your browser. Start in a nimble interceptor, unlock 21 ships up to a station-sized supercarrier, and upgrade every one. No download.',
  'A <em>spaceship game</em> with 21 ships to fly',
  'Start in a light interceptor and work your way up to carriers, dreadnoughts and a hero ship you can only earn at the black hole.',
  'shot-hangar.webp','The Loot Fleet hangar showing a ship and its upgrades',
  [('Ships that change how you play','Small hulls are fast and fragile. Big hulls are slow, but they carry more weapon slots and a specialty weapon of their own. Carriers launch fighter wings that hunt far ahead of the ship on their own and tow loot home for you, which changes how a <a href="space-battle-game.html">space battle</a> plays. Every ship can be upgraded, so a favourite never goes to waste. <a href="spaceship-upgrade-game.html">See every way to upgrade a ship</a>.'),
   ('From interceptor to supercarrier','The hangar holds 21 ships, from interceptors and corvettes through destroyers, cruisers and battleships to carriers. You buy most of them with credits you earn in battle; ship prices climb steeply toward the end of the list, so the biggest hulls are a real goal. The Vesper hero ship is only unlocked by conquering the Singularity at the centre of the galaxy.'),
   ('Outfit your ship with loot','Wrecks drop parts in ten tiers, from Common up to Cosmic. The rarest tiers only drop deep in the galaxy on higher Campaign Tiers. Equip the best with one tap, or tune each slot yourself and salvage the rest.'),
   ('Take your fleet into the galaxy','Your flagship is also your calling card. Claim a system on the live galaxy map and other pilots who attack it fight a copy of your ship, scaled to its power.')],
  [('How many ships are in Loot Fleet?','21: twenty hulls from the starter Razor to the Leviathan supercarrier, plus the Vesper hero ship.'),
   ('Do I have to pay for ships?','No. Twenty hangar ships are bought with in-game credits you earn by playing, and the Vesper hero ship is earned by conquering the Singularity. The titan class is separate: titans can only be ordered by long-time Loot Fleet Pro subscribers, and they are kept out of the Arena.'),
   ('Can I play this spaceship game online with other players?','Yes. The galaxy territory war is shared with real pilots, and the Arena is a five-pilot free-for-all where AI pilots fill empty seats.')]),
 ('idle-space-game','Idle space game','Idle Space Game with Real 3D Combat · Loot Fleet',
  'An idle space game that is also a real 3D shooter. Let Idle Endless fight for you, earn credits from galaxy territory while away, and come back stronger.',
  'An <em>idle space game</em> that still feels like a shooter',
  'Play hands-on when you have time and let the fleet keep earning when you do not. Loot Fleet mixes real 3D combat with idle progress, free in your browser.',
  'shot-dps-report.webp','The Loot Fleet damage report showing which weapons did the most damage',
  [('Idle Endless: your ship flies itself','Tap Idle next to Launch in the hangar and your ship heads into a wave that never ends. It roams, fights, picks its own upgrade cards and banks what it earns every few seconds, so you can stop at any time and keep everything. It pays mostly in credits, about a fifth of what you would earn flying yourself: idle is for the times you step away, not a replacement for playing. The fights are the same real 3D battles as the rest of the <a href="space-shooter-game.html">space shooter</a>, so it is fun to leave running on a second screen.'),
   ('Pick a tier and a build','Before you start, choose a tier. The first world and every world you have conquered, at each campaign tier, is on the list with the power it calls for, coloured green, amber or red against your current ship, and an estimate of the credits it pays per minute. Higher tiers pay more but kill faster, so the sweet spot is the highest green one. Next, set a weapon priority: tap weapons in the order you want, and the ship fits them as slots open and spends its upgrade cards on them first. Auto battle in Loot Fleet Pro follows the same build order in Campaign and Galaxy fights.'),
   ('How the idle loop works','The rules are on screen before you launch. A new wave arrives every 4 minutes. When the ship goes down it respawns after 1 second, then 2, 4, 8 and so on up to 5 minutes, and surviving 5 minutes knocks the timer back down. Rewards halve after an hour and stop at 3 hours, and parts are capped at one rare every 15 minutes, so a short session pays best. Switch to another tab and the time away still pays half the idle rate, for up to 2 hours. There is a keep-screen-awake switch for phones and tablets. If an update ships while it is running, the game reloads and Idle Endless starts again by itself.'),
   ('Territory that pays you every hour','The other half of the idle side is the live <a href="galaxy-conquest-game.html">galaxy war</a>: 720 systems on one shared map. Every system you hold pays credits every hour, online or offline, for up to 12 hours while you are away, and the income lands in your credits on its own. The Home Citadel sheet shows your income per hour, how many systems you hold and what they have earned all-time. Spend it on upgrades and new ships, then come back to take more ground.'),
   ('Upgrades that finish while you are gone','Some progress runs on real time. In the Pilot Academy you specialise in a weapon system: each rank boosts that weapon\'s damage for good, but you pay up front and the course takes real time to finish, one course at a time. The daily supply drop and finished missions wait in the hangar until you claim them. Come back after a break and there is usually something to collect and something to spend it on.')],
  [('Is Loot Fleet an idle game or a shooter?','Both, but it is an action space shooter first. Idle Endless and hourly galaxy income are there for the times you cannot play hands-on; the campaign, the Endless gauntlet, sieges and the Arena are all played by hand.'),
   ('Does it earn while I am offline?','Yes. Galaxy systems you hold keep earning credits for up to 12 hours while you are away, 24 hours with Loot Fleet Pro. Idle Endless banks as it goes, so closing the game keeps what it has earned so far; switching to another tab keeps paying half the idle rate for up to 2 hours.'),
   ('How much does Idle Endless earn?','About a fifth of the credits you would earn flying the same tier yourself, with less loot. Rewards halve after an hour and stop at 3 hours, so playing by hand is always the faster way to progress.'),
   ('Can I play it idle on my phone?','Yes. It runs in your phone\'s browser with no download, and on the iPhone and Android apps with the same account. Turn on keep screen awake in the idle setup so the phone does not lock while the ship farms. More on the <a href="mobile-space-shooter.html">mobile version</a>.'),
   ('Is it free?','Yes. Idle Endless and the galaxy are free for everyone. Loot Fleet Pro is optional: it adds auto battle in Campaign and Galaxy fights, 24 hours of offline income instead of 12, and room for 10 more galaxy systems.')]),
 ('space-survivors','Survivors-like space game','Survivors-Like Space Game in 3D: Free in Your Browser · Loot Fleet',
  'Like Vampire Survivors, but in space and in 3D. Auto-firing weapons, level-up cards, huge swarms and boss fights, free in your browser with no download.',
  'A <em>survivors-like</em> space game in full 3D',
  'If you love games like Vampire Survivors, Brotato or Soulstone Survivors, this is that loop in space: dodge the swarm, stack weapons and watch the screen melt.',
  'shot-levelup.webp','The Loot Fleet level-up screen with three upgrade cards',
  [('The survivors loop, in space','Your weapons fire on their own, as in any <a href="auto-shooter-game.html">auto shooter</a>. You move, dodge and sweep up the XP crystals that wrecks leave behind, and every level the fight pauses for a choice of three cards. Builds snowball fast: a homing needle swarm, a wall of plasma mines, a cryo pulse that slows the horde for your rail lance. A sector takes a few minutes, so a run fits in a coffee break, and the swarm thickens the deeper you push toward the galactic core.'),
   ('Four kinds of level-up card','Every card is one of four things. A <strong>weapon</strong> card adds a new gun to an empty slot or levels one you carry, up to level 5. A <strong>mod</strong> card changes how a weapon you own behaves; each weapon has its own mods, and each mod stacks three times. A <strong>mastery</strong> card appears once a weapon reaches level 5 and transforms it for the rest of the run: Rail Lance slugs detonate on every enemy they pass through, Flak Burst pellets set enemies on fire. Ten weapons have a mastery, and you get one per weapon per run. A <strong>ship system</strong> card upgrades the hull itself: Overclock for damage, Cyclic rate for fire rate, Tractor beam for crystal pickup range, Vampiric matrix to refill shields from the damage you deal, Nanofoam for hull repair and more. If the deck ever runs dry, you get a Field repair card instead.'),
   ('Slots, specialties and rerolls','Your ship decides how wide your build can get. Small hulls carry three weapon slots and the biggest carry seven, and once the slots are full, new weapons stop showing up and the deck fills with mods and systems for what you already own. Bigger ships also bring a specialty weapon: its mods are offered more often and stack one level higher. One card can carry a RECOMMENDED tag when it fits your build best, and if all three cards miss, you have one reroll per run (a second once your ship\'s reactor reaches upgrade level 5). Risky systems are part of the deal too: Glass reactor gives +40% damage and takes 30% of your max hull.'),
   ('A deck that grows as you conquer','You start with three weapons in the pool: Seeker Pods, Arc Coil and Halo Orbs. Clearing the second sector of a world adds a ship system to your deck (Split barrel at Neon Verge, Tungsten core at Ember Reach, Targeting AI at Glass Moon, Demolition charges at Violet Rift, Vampiric matrix at Static Field, Feedback loop at Crimson Nebula, Glass reactor at Void Spire), and conquering a world adds a weapon such as Ricochet Star, Sentry Drop or Shock Ring. Ten more weapons open with your pilot level, up to 19 in all, from Storm Blades and Ion Beam to Napalm Trail and Void Vortex. That is the meta game: every run teaches you the deck, and every win makes it bigger.'),
   ('More than a run-and-done survivors game','Between runs you keep what you earned: credits, ship upgrades and loot in ten tiers, a hangar of 21 ships, and an 18-world campaign that ends at the Singularity black hole, with harder Campaign Tiers after it. Endless mode is the pure survivors test with no finish line. In the five-pilot Arena the level-up screen does not pause anything: you pick your cards while the match keeps going. It all runs in 3D in your browser on desktop and phones, with touch controls built for one hand, and no download.')],
  [('Is Loot Fleet like Vampire Survivors?','The core loop is the same family: auto-firing weapons, swarms, XP crystals and a choice of three upgrades every level. Loot Fleet adds 3D space combat, ships with different slot counts, loot and a shared galaxy map. For a side-by-side comparison, see <a href="games-like-vampire-survivors.html">games like Vampire Survivors</a>.'),
   ('How many weapons and upgrades are there?','19 weapons, each with its own mod cards, 10 mastery cards and 16 ship systems. Part of the pool is unlocked by clearing worlds and raising your pilot level, so the deck grows as you play.'),
   ('Do weapons evolve?','At level 5, ten of the weapons offer a mastery card that transforms them for the rest of the run, for example Rail Lance slugs that detonate on every enemy they pierce. Mods change the other weapons\' behaviour level by level.'),
   ('How long is a run?','A sector takes a few minutes, and a world has three sectors. Endless mode runs until your ship goes down.'),
   ('Can I play it on mobile?','Yes. It runs in your phone browser: drag anywhere to steer, and tap a card to pick it. On a computer you can also press 1, 2 or 3.')]),
 ('galaxy-conquest-game','Galaxy conquest game','Galaxy Conquest Game: Live Space Territory War · Loot Fleet',
  'Conquer a live galaxy of 720 systems shared with real pilots and AI factions. Win sieges, hold territory and earn credits every hour. Free in your browser.',
  'A <em>galaxy conquest game</em> on one shared, live map',
  'One galaxy, 720 systems, real pilots and six AI factions. Every system you take pays you, and every system you hold can be taken.',
  'shot-galaxy-map.webp','The Loot Fleet galaxy map with territory held by pilots and AI factions',
  [('Take systems by force','After your first flight, a free account drops you onto one shared hex map of 720 star systems, with other pilots and six AI factions: the Gilded Syndicate, Void Wardens, Ashen Choir, Iron Covenant, Neon Corsairs and Pale Armada. Pick a system in the rings you have opened, pay the warp fee in credits and launch a siege. Against an AI faction you fight its defenders; against another pilot you fight a copy of their flagship, scaled to their power. Win, and the system is yours. Lose, and your fleet regroups for ten minutes before it can hit the same system again. Your fleet also has a place on the map: it sits where it last fought. A system in reach of it costs the local fee, and each jump beyond that multiplies the fee by 1.6, about four times as much at 4 jumps and 27 times at 8. Systems of yours that touch are free to cross, so a solid home zone pays off, and you can move the fleet to any zone you hold. The local fee climbs the further out a ring sits, and taking a system from a rival costs more than claiming open ground.'),
   ('Not every system is worth the same','Each system has a type and a rarity, and both change what it pays. Resource fields pay the base rate, combat sectors half of it and boss systems one and a half times as much. Uncommon systems pay 1.6 times more and rare ones 2.2 times more. Rings 2 to 12 each hold one natural citadel that pays twelve times the base rate and is much harder for pilots to siege; the ones close to the center only fall once you have conquered as many campaign worlds as their ring number. Outer rings pay more than inner ones, so the map always gives you a reason to push outward.'),
   ('Build an empire, not a scatter of dots','Territory pays more when it is joined up. Hold four touching systems and they form a Cluster that adds income to every one of them; ten make a Compact and twenty a Dominion, each worth more per system. Borders matter in defence too: a system whose neighbours all belong to the same owner is sealed, and an attacker has to break through a border system first. Spend credits to raise a system\'s citadel up to rank 5. Each rank multiplies its output (up to six times at rank 5) and adds 10% siege defence against pilots. A rank 5 citadel on an ordinary system can also host your Capitol City: one per pilot, 25 million credits and 24 hours to found, and it pays a hundred times that system\'s income and opens the Titan Forge.'),
   ('Hold the line','A freshly captured system gets a shield for six hours, so nobody can take it straight back. After that it is open to attack by other pilots, while the AI factions expand into open space and fight each other for ground. You can also let a system go to free a slot, but then you cannot retake it for 24 hours. The number of systems you can hold starts at 8 and grows by 3 with every campaign world you conquer, up to 60 (Pro adds 10 more). Changes of hands show up live on the map and in the war feed, so you can see a front line move.'),
   ('A galaxy that grows with you','The map has 15 rings around the center. The first eight follow your campaign: ring 1 opens when you clear the first sector, the Outpost, of a campaign world, ring 2 when you have cleared the Outposts of two worlds, and so on. Rings 9 to 12 are the Deep Rim, for veterans who have conquered 10 campaign worlds and reached a pilot level that rises ring by ring, from level 14 for ring 9 to level 26 for ring 12. Beyond it are the two richest zones: the Outer Reach pays four times the rate once you hold 20 inner systems, and the Deep Void pays twelve times once you also hold 10 in the Reach. Every system you hold pays credits every hour, online or offline, for up to 12 hours while you are away (24 hours with Pro), and the income lands in your credits on its own. Spend it on new ships, upgrades and stronger citadels, then come back to take more ground. If you like that side of the game, the <a href="idle-space-game.html">idle space game</a> page covers the rest of it.')],
  [('Is the galaxy really shared with other players?','Yes. Ownership is stored on our servers and updates live. Real pilots and AI factions share the same map, and every capture shows up for everyone.'),
   ('Do I need an account to join the galaxy war?','Yes. A free account (Google, Apple or email) puts your systems on the shared map. Your first flight needs no account at all, so you can try the <a href="space-shooter-game.html">space shooter</a> side first.'),
   ('Can someone take my systems while I am offline?','After the six-hour capture shield ends, yes. That is the turf war. Higher citadel ranks, natural citadels and systems sealed inside your borders are much harder to take.'),
   ('How do I fight a siege?','A siege is a real fight in the same 3D combat as the campaign: your ship flies in and its weapons fire on their own while you steer and dodge. Against a pilot you face a copy of their flagship, so a stronger ship and better <a href="spaceship-upgrade-game.html">upgrades</a> win more sieges.'),
   ('How many systems can I hold?','You start with room for 8. Every campaign world you conquer adds 3 more, and reaching the Deep Rim adds 6, up to 60 systems.')]),
 ('games-like-vampire-survivors','Games like Vampire Survivors','Games Like Vampire Survivors: Free 3D Space Game · Loot Fleet',
  'Looking for games like Vampire Survivors? Try Loot Fleet, a free 3D survivors-like in space with auto-firing weapons and level-up cards, in your browser.',
  'Looking for <em>games like Vampire Survivors</em>? Try it in space',
  'Loot Fleet takes the survivors formula you already love (auto-firing weapons, a screen full of enemies, a new upgrade every level) and puts it in a neon 3D space war. It is free and runs in your browser.',
  'shot-levelup.webp','Loot Fleet level-up screen offering three upgrade cards in the middle of a fight',
  [('The loop you know, in a new setting','You steer, your guns fire on their own, and wrecks drop XP crystals. Fill the bar and the fight pauses for a choice of three cards: a new weapon, a level or a mod for one you already carry, or a ship system. A few minutes later your little interceptor is a storm of homing rockets, chain lightning, orbiting blades and mines. If you have played Vampire Survivors or one of the many survivors-likes since, you already know how to play; the <a href="space-survivors.html">survivors-like</a> page covers the card rules in detail.'),
   ('What carries over, and what it is called here','Most of the ideas you know have a Loot Fleet version. <strong>Characters become ships:</strong> 21 hangar ships, each with its own signature weapon and room for 3 to 7 weapons, so a carrier plays nothing like the starting Razor interceptor. <strong>Evolutions become masteries:</strong> ten weapons get a mastery card once they reach level 5, one per run, and it changes how the weapon works. Rail Lance slugs detonate on every enemy they pass through, Void Vortex opens two vortices per cast, and Napalm Trail\'s Firestorm makes enemies in the fire take +25% damage from every weapon. <strong>Passive items become mods and ship systems</strong> that boost one weapon or the whole ship. <strong>Rerolls</strong> are here too: one per run, and a second once your reactor reaches level 5. <strong>Gold between runs becomes credits</strong>, spent on new ships and on each ship\'s own upgrade track.'),
   ('What is different','The biggest change is the setting: a 3D space battle you watch from above, with a camera you can zoom (more on the <a href="top-down-space-shooter.html">top-down view</a>), instead of a 2D field. Runs are shorter too. A campaign sector asks you to survive 1:30, 2:30 or 3:30, then fight a boss dreadnought whose ring of bullets, target circles and beams you have to dodge, so steering matters even though you never aim. Enemies drop loot as well as XP: parts in ten rarity tiers, from Common up to Cosmic, that you keep even when the run goes badly. And every weapon has a real in-game name and role, from Arc Coil chain lightning and Seeker Pods rockets to Halo Orbs, Plasma Mines and the black-hole Void Vortex; the full arsenal is on the <a href="bullet-heaven-games.html">bullet heaven</a> page.'),
   ('More to do between runs','Survivors-likes live or die on the meta game. Loot Fleet sends you home with loot and credits for 21 ships, an 18-world campaign that ends at a black hole, the Endless gauntlet for a high-score chase, a daily Titan Breach event with a leaderboard, a four-minute five-pilot Arena and a shared map of 720 star systems where you hold territory against other players. The systems you hold pay credits every hour, even while you are away, so there is progress waiting when you come back. More on the <a href="galaxy-conquest-game.html">galaxy conquest</a> side.'),
   ('Built for short sessions','A run takes a few minutes, progress saves on its own, and it works with a mouse, a trackpad, a touchscreen or WASD and the arrow keys. No download, no install and no account needed to start: open <a href="game.html">the game</a> and a short training flight begins. Want the controls side of the genre? See the <a href="auto-shooter-game.html">auto shooter</a> page.')],
  [('Is Loot Fleet a Vampire Survivors clone?','No. It shares the survivors-like loop of auto-firing weapons and level-up cards, but it is its own game: a 3D space shooter with ships, loot tiers, a campaign and a shared galaxy map. It is not affiliated with Vampire Survivors or its developer.'),
   ('Does Loot Fleet have weapon evolutions?','Its version is the mastery. Ten of the 19 weapons get a mastery card once they reach level 5, and you can take one per run. Each one changes how the weapon works, such as Cryo Pulse\'s Absolute zero, which slows harder and deals double damage to frozen or slowed enemies.'),
   ('How long is a run?','A campaign sector takes a few minutes: survive the clock (1:30, 2:30 or 3:30), then beat the boss. Endless has no clock and lasts as long as you do.'),
   ('Is it free?','Yes. Every world, every mode and all 21 hangar ships are free. Loot Fleet Pro is optional and speeds up progress; it never changes ship stats, so Arena fights stay even.'),
   ('Can I play it on a phone?','Yes. Drag anywhere to steer. It also works on iPhone, Android, Chromebook, Mac and PC browsers. More on the <a href="mobile-space-shooter.html">mobile space shooter</a> page.')]),
 ('bullet-heaven-games','Bullet heaven game','Bullet Heaven Game Online: Free 3D Space Shooter · Loot Fleet',
  'Play a free bullet heaven game online. In Loot Fleet you fill the screen with fire: auto-aiming weapons, stacking upgrades and boss fights in 3D space.',
  'A free <em>bullet heaven</em> game where the screen is yours',
  'In a bullet hell you dodge the bullets. In a bullet heaven, you are the bullets. Loot Fleet hands you a growing arsenal that fires on its own while you weave through the swarm.',
  'shot-dps.webp','Loot Fleet combat with the live damage meter showing damage per weapon',
  [('From one gun to a storm of fire','Every run starts small: your ship\'s starting loadout and a few seconds of quiet. Destroyed enemies drop XP crystals, and each level-up pauses the fight on three cards. Take a new weapon, level one you carry up to 5, or add a mod or a ship system, and within a few minutes the screen belongs to you: rockets arcing in, lightning jumping from ship to ship, orbs grinding through the swarm. Every weapon aims at the nearest enemy and fires on its own, so your hands stay on the steering. How the cards and slots work is covered on the <a href="space-survivors.html">survivors-like</a> page.'),
   ('19 weapons that fill the screen in different ways','The fun of a bullet heaven is how your fire covers the field, and the arsenal is built around that. <strong>Chain and bounce:</strong> Arc Coil lightning leaps between enemies, and Ricochet Star bounces through a line of them. <strong>Area and artillery:</strong> Seeker Pods fire homing rockets with splash, Cluster Rack shells burst into bomblets, Mortar Battery lobs shells into the thickest packs and Prism Shard bolts split into three shards. <strong>Pierce and beam:</strong> Rail Lance fires a slug that pierces every enemy in its line, and Ion Beam locks twin beams onto targets and slows them. <strong>Close guard:</strong> Halo Orbs circle your ship, Storm Blades sweep a wide circle, Shock Ring shoves the swarm back and Flak Burst shreds anything that gets near. <strong>Zone control:</strong> Sentry Drop turrets, Plasma Mines, Napalm Trail, Cryo Pulse, the shield-feeding Siphon Field, homing Needle Swarm and Void Vortex, which drags enemies together and implodes. Weapons level up to 5, and the ten newer ones get a mastery card that changes how they work.'),
   ('Builds that work together','Weapons stack, and the good builds feed each other. Open a Void Vortex and the pack it pulls together lines up for a Rail Lance slug. Freeze a crowd with Cryo Pulse and let Mortar Battery shells land on it. Lay Plasma Mines and Napalm Trail behind you and steer so the swarm chases you through them. The live damage meter shows DPS, peak and total damage by weapon while you fight, and the damage report at the end of the run breaks down what each weapon did, so you can see which part of the build is carrying it. Ready-made ideas are in the <a href="guides.html#builds">build guide</a>.'),
   ('A swarm worth the firepower','A bullet heaven needs something to shoot at, and the swarm grows the longer you survive: enemy hulls toughen over time and big swarm surges pour in on a timer. Drones rush you, spitters and brutes shell you from range, lancers charge, and tanks soak damage. Gold-ringed elites have seven times the hull and often drop parts and healing; on some worlds they carry a cyan shield that soaks most damage until you focus it down. Worlds change the mix: Static Field breeds elites twice as often, Frost Shelf sends drones in endless lines, and the Singularity drags you toward a black hole while the last swarm pours out.'),
   ('Bosses that push back','Survive the sector clock and a boss dreadnought arrives. It cycles through attacks: a ring of bullets that fires twice, glowing circles that land where you stand, beams across the field and waves of drones. Circles and beams are telegraphed, so you have a moment to step out, and below half hull it attacks faster, fires three beams and calls in spitters too. This is the part of the game that plays like a bullet hell, and it is why steering still matters when your weapons do the shooting.'),
   ('Runs for every length of break','A campaign sector takes a few minutes: survive 1:30, 2:30 or 3:30, then beat its boss. For a longer bullet heaven session, Endless keeps the swarm coming and records your best time. The daily Titan Breach asks you to hold out through 19 waves, then scores everything you hit the Breach Titan for in three minutes, with the top five pilots winning a cache. The loot you pick up comes home in every mode, so a lost run still upgrades the next one. It runs in the browser on PC, Mac, Chromebook, iPhone and Android with no download.')],
  [('What is a bullet heaven game?','A bullet heaven flips a bullet hell around: instead of dodging a screen full of enemy fire, you build up an arsenal until your own attacks fill the screen. Weapons usually fire automatically and you choose upgrades as you level, which is why the genre overlaps with the <a href="auto-shooter-game.html">auto shooter</a>. Vampire Survivors made the genre popular; see <a href="games-like-vampire-survivors.html">games like Vampire Survivors</a> for how Loot Fleet compares.'),
   ('Is Loot Fleet a bullet heaven or a bullet hell?','Mostly a bullet heaven: by mid-run your own fire covers far more of the screen than the enemy\'s. Bosses bring the bullet hell part, with bullet rings, beams and target circles you have to dodge, much like the boss fights in a classic <a href="shoot-em-up-games.html">shoot \'em up</a>.'),
   ('How many weapons are there?','19, from homing rockets and chain lightning to piercing rail slugs, mines and a black-hole vortex. A ship carries 3 to 7 weapons at once, depending on the hull, and each run deals a different mix.'),
   ('Is Loot Fleet free?','Yes. Every world, every mode and all 21 hangar ships are free. Loot Fleet Pro is an optional subscription that speeds up progress; it never changes ship stats, so Arena fights stay even.'),
   ('Do I need an account?','Not for your first flight. After it, a free account (Google, Apple or email) keeps you playing and saves your progress to the cloud.')]),
 ('free-space-games','Free space games','Free Space Games Online: Shoot, Loot and Conquer · Loot Fleet',
  'Free space games online with no download. Loot Fleet mixes a 3D space shooter, ship collecting, loot and a live galaxy war. Play in your browser on any device.',
  'Free <em>space games</em> you can play right now',
  'Loot Fleet packs several space games into one free browser game: an arcade shooter, a ship collector, a loot chase and a galaxy you fight other pilots over. Open it in Chrome, Safari, Edge or Firefox and your first flight starts in seconds, with no download and no account.',
  'shot-galaxy-map.webp','The Loot Fleet 3D galaxy map with owned systems and income streams',
  [('A space shooter you can learn in a minute','Fly into a sector, weave through the swarm and let your weapons do the shooting: every gun aims at the nearest enemy and fires on its own, so you only steer, with WASD, the arrow keys or a finger dragged anywhere on a touchscreen. Each level-up pauses the fight on three cards, a new weapon, a level for one you own, a mod or a ship system, and survive the clock to face a boss dreadnought. A sector takes a few minutes. More on the <a href="space-shooter-game.html">space shooter</a> itself.'),
   ('A hangar of 21 ships to collect','You start in the Razor interceptor and buy your way up through corvettes, frigates, destroyers, cruisers, battleships, carriers that launch their own fighter wings, dreadnoughts with siege torpedoes and two supercarriers. Each hull flies differently and comes with a signature weapon, and each has its own upgrade track for hull, shields, engines, reactor and more. A 22nd hero ship answers only to pilots who conquer the Singularity. See <a href="spaceship-games.html">every ship in the hangar</a>.'),
   ('A loot game with ten rarity tiers','Enemies and bosses drop parts in ten tiers, from Common up to Cosmic. Equip the best in one tap, salvage the rest for credits, and keep everything you picked up even when a run goes badly. Each run also deals a different hand of upgrade cards from 19 weapons and their mods, which makes it a <a href="roguelite-games.html">space roguelite</a> as much as a shooter.'),
   ('A galaxy war against real pilots','After your first flight, a free account puts you on a shared map of 720 star systems with other pilots and six AI factions. Launch a siege on a system in reach of your fleet, or pay more to strike further away: against another pilot you fight a copy of their flagship. A captured system is shielded for six hours, then open to attack, and every system you hold pays credits every hour, even while you are away. More on the <a href="galaxy-conquest-game.html">galaxy conquest</a> side.'),
   ('Space games for short breaks and long nights','Pick the mode that fits the time you have: one campaign sector in a coffee break, the 18-world campaign to a black hole over a weekend, the Endless gauntlet when you want to chase a high score, the daily Titan Breach event, or a four-minute five-pilot Arena match with a live scoreboard. On days you cannot play hands-on, Idle Endless fights on autopilot and your territory keeps earning; that side is covered on the <a href="idle-space-game.html">idle space game</a> page.'),
   ('A plugin-free follow-up to the old Flash space games','If you grew up on space Flash games, the kind you opened in a browser tab and played for one more wave, Loot Fleet is built for the same habit. Flash Player was retired at the end of 2020 and browsers no longer run it, so this game uses what replaced it: HTML5 and WebGL, which are built into every current browser. That means no plugin, no installer and no emulator. It also means real 3D ships and effects instead of flat sprites, and the same game on a phone or a Chromebook as on a PC. Like the freeware space games people used to pass around, the whole game costs nothing: every world, every mode and every hangar ship is free, and the only paid extra is an optional Pro subscription that speeds up progress.')],
  [('Are these space games really free?','Yes. Every world, every mode and all 21 hangar ships are free to play. Loot Fleet Pro is an optional subscription that speeds up progress; it never changes ship stats, so Arena fights stay even.'),
   ('Do I need to download anything?','No. It runs in Chrome, Safari, Edge and Firefox on desktop, Chromebook and mobile, and saves your progress automatically. There are also iPhone and Android apps that use the same account. More on playing <a href="browser-games-no-download.html">with no download</a>.'),
   ('Is Loot Fleet a Flash game?','No. It plays like the space Flash games that used to fill browser game sites, but it is built with HTML5 and WebGL, so it runs in current versions of Chrome, Safari, Edge and Firefox with no Flash Player, plugin or emulator.'),
   ('Is it a freeware space game?','It is free to play in the browser rather than a freeware download: there is nothing to install on a computer, and every world, mode and hangar ship is free. The optional Loot Fleet Pro subscription only speeds up progress and never changes ship stats.'),
   ('Do I need an account?','Not for your first flight. After it, a free account with Google, Apple or email keeps you playing, saves your fleet to the cloud and puts your systems on the shared galaxy map.'),
   ('Can I play on my phone?','Yes. Open it in Safari or Chrome, or use the app; drag anywhere to steer and the weapons fire on their own. See the <a href="mobile-space-shooter.html">mobile space shooter</a> page.'),
   ('Can kids play?','Loot Fleet is cartoon sci-fi combat with ships and robots, with no blood. It has a fleet chat where pilots can talk to each other; posting needs a free account, and accounts are for ages 13 and up.')]),
 ('chromebook-games','Chromebook game','Free Chromebook Game: 3D Space Shooter, No Download · Loot Fleet',
  'A free game for Chromebook that runs in Chrome with no download or install. Loot Fleet is a 3D space shooter that works with a trackpad or touchscreen.',
  'A free <em>Chromebook game</em> that runs in Chrome',
  'Loot Fleet runs straight in the Chrome browser, so it works on Chromebooks with nothing to install. Open the page and you are flying in seconds.',
  'shot-combat.webp','Loot Fleet combat: a ship firing into an enemy swarm',
  [('Nothing to install','Loot Fleet is a <a href="browser-games-no-download.html">browser game with no download</a>: no app store, no installer and no extension, so it needs no storage space on your Chromebook. Open <a href="game.html">the game</a> in Chrome and a short training flight starts right away. It also loads fine on managed Chromebooks that allow normal websites.'),
   ('Three ways to steer on a Chromebook','You only steer; every weapon aims and fires on its own. Drag on the trackpad, drag a finger anywhere on a touchscreen, or use WASD or the arrow keys. The one button to remember is your ship\'s skill, on Space or the round button on screen, and Esc or P pauses. There are no keyboard combos to learn, which is why it works without a mouse. More on <a href="auto-shooter-game.html">how the auto-firing works</a>.'),
   ('Light enough for everyday laptops','The 3D graphics scale to the device. Auto quality keeps the frame rate up on lower-power Chromebooks, and you can switch to Low in the Pilot settings if a big fight feels slow. Closing other busy tabs helps too, because the game shares memory with them.'),
   ('A space game for your Chromebook','Loot Fleet is a space game that suits a Chromebook: short fights, steering that works on a trackpad and nothing to install. Each sector is a few minutes of fighting off a swarm, picking one of three upgrade cards at every level-up, and beating a boss dreadnought at the end. Around that is a full game, closer to a bundle of <a href="free-space-games.html">free space games</a>: 21 ships, 19 weapons, loot in ten tiers, an 18-world campaign, a four-minute Arena and a galaxy map where the systems you hold earn credits while you are away. One sector fits a short break; the campaign fills a weekend.'),
   ('Your progress follows you','After your first flight you make a free account with Google, Apple or email, and your fleet saves to the cloud. Pick it up on another Chromebook, a PC, or the <a href="mobile-space-shooter.html">phone version</a>, with the same ships and credits.')],
  [('Does Loot Fleet work on a school Chromebook?','It works on any Chromebook that can open regular websites. It does not try to get around network filters; if a site is blocked on your network, follow your school or workplace rules.'),
   ('Can I play with just a trackpad?','Yes. You only steer, so dragging on the trackpad is enough. The arrow keys, WASD and touchscreens work as well.'),
   ('Is this Chromebook game free?','Yes. Every world, every mode and all 21 hangar ships are free. Loot Fleet Pro is optional and speeds up progress.'),
   ('Does it need a fast Chromebook?','No. Auto quality adapts to the device, and you can lower graphics in Pilot settings if it feels slow.'),
   ('Should I use the website or the Android app?','Start with the website: it needs no install and always runs the latest version. There is an Android app on Google Play too, and the same account works in both.')]),
 ('browser-games-no-download','Browser game, no download','Free Browser Game, No Download: 3D Space Shooter · Loot Fleet',
  'A free browser game with no download and no sign-up to start. Loot Fleet is a 3D space shooter with loot, 21 ships and a live galaxy war, on any device.',
  'A free <em>browser game</em>, no download needed',
  'Open the page, tap Play and you are in a fight. Loot Fleet runs on WebGL in any modern browser on PC, Mac, Chromebook, iPhone and Android.',
  'shot-boss.webp','A Loot Fleet sector boss dreadnought facing the player battleship',
  [('Click Play and you are flying','There is no installer, no launcher, no plugin and no account to make first. Open <a href="game.html">the game</a>, tap Play and a short training flight starts as a guest pilot, with the controls shown while you fly. You only steer: drag with a mouse, trackpad or finger, or use WASD or the arrow keys, and every weapon aims and fires on its own. More on <a href="auto-shooter-game.html">how the auto-firing works</a>.'),
   ('Real 3D in a browser tab','Loot Fleet draws its neon space battles with WebGL, which every recent version of Chrome, Safari, Edge and Firefox supports on PC, Mac, Chromebook, iPhone and Android. Graphics quality defaults to Auto, which adapts to the device; switch to Low in the Pilot settings for a lower resolution and fewer enemies on screen, or High for full resolution. If a browser has WebGL turned off, the game says so instead of showing a blank page. It runs well on <a href="chromebook-games.html">Chromebooks</a> too, and the <a href="3d-browser-game.html">3D browser game</a> page explains how the 3D is drawn.'),
   ('A full game, not a demo','Behind the quick start is a deep game: 21 ships, 19 weapons and 10 defensive systems with their own upgrade trees, loot in 10 tiers from Common to Cosmic, an 18-world campaign that ends at a black hole, the Endless gauntlet, a daily Titan Breach event, a four-minute five-pilot Arena and a shared <a href="galaxy-conquest-game.html">galaxy map</a> of 720 systems to claim. Every run deals new upgrade cards, which makes it a <a href="roguelite-games.html">roguelite</a> you can open in a tab, and really <a href="free-space-games.html">several free space games in one</a>.'),
   ('Your save, without an install','As a guest, progress saves in your browser on that device, automatically. Make a free account with Google, Apple or email and your fleet saves to the cloud as well, so the same ships, loot and credits load on a laptop, a Chromebook, a phone or the <a href="mobile-space-shooter.html">iPhone and Android apps</a>. If the connection drops, the game keeps a copy and retries the cloud save. Guest progress lives in that one browser, so make an account before you clear site data or switch devices.'),
   ('Updates with no patch to download','Because it is a web game, you are always on the latest version. When an update ships, the game notices, saves and reloads itself after a one-minute countdown, and it never cuts a fight short: it waits until you are back in the hangar. There is nothing to patch and no store update to wait for.')],
  [('Do I need to install anything?','No. Any recent version of Chrome, Safari, Edge or Firefox will run it, on PC, Mac, Chromebook, iPhone or Android.'),
   ('Do I need an account to play?','No. You can play straight away as a guest, and your progress saves on that device. A free account adds cloud saves, so you can switch devices, and the live galaxy map.'),
   ('Will I lose my progress if I close the tab?','No. It saves automatically, and the next time you open the game you carry on where you left off. A free account backs it up to the cloud as well.'),
   ('Is this browser game free?','Yes. Every world, every mode and all 21 hangar ships are free. Loot Fleet Pro is optional and speeds up progress; it never changes ship stats, so Arena fights stay even.'),
   ('Is there an app as well?','Yes. Loot Fleet is also on iPhone and Android, with the same account and progress. The browser version needs no install and always runs the latest build.')]),
 ('roguelite-games','Space roguelite game','Space Roguelite Game: Free 3D Runs in Your Browser · Loot Fleet',
  'A free space roguelite in your browser. Every run builds a new ship from random upgrade cards; loot, credits and ships you earn carry over. No download.',
  'A free <em>space roguelite</em> where every run builds a new ship',
  'Loot Fleet is a free 3D space roguelite. Each run deals you a different hand of upgrade cards, so no two builds play the same, and the loot, credits and ships you earn stay with you when the run ends. It runs in your browser on PC, Mac, Chromebook and phones.',
  'shot-dps-report.webp','Loot Fleet end-of-run damage report by weapon',
  [('Random runs, real choices','Every run starts from your ship\'s base loadout. Destroyed enemies drop XP crystals, and each level-up pauses the fight to offer three cards drawn from 19 weapons, their mods, ship systems and, from pilot level 7, ten defensive systems. Weapons level up to 5, and the ten newer ones get a mastery card that changes how they work. Each run gives you one reroll for a hand you don\'t like (a ship with its reactor upgraded to level 5 gets a second). Commit to rail guns and pierce, or spread out with drones and cluster missiles: the build is yours to steer. Ideas in the <a href="guides.html#builds">build guide</a>.'),
   ('Worlds that change the run','The campaign crosses 18 worlds, from the training lanes of Neon Verge to the black hole at the centre of the galaxy. Each world mixes its own enemies: Ember Reach is crawling with spitters, Violet Rift has brutes that shell you from range, Static Field breeds elites twice as often, and the Singularity drags you toward the event horizon while the last swarm pours out. Every world has three sectors that end in a boss dreadnought.'),
   ('Meta progression that matters','Between runs you spend what you brought home. Equip loot from ten rarity tiers, from Common to Cosmic, upgrade hull, shields, engines and reactor for each ship, and buy new hulls with signature weapons of their own, from the Razor interceptor to supercarriers. Clear the Singularity and Campaign Tier 2 unlocks: tougher enemies, bigger rewards and rarer loot. See <a href="spaceship-upgrade-game.html">every way to upgrade a ship</a>.'),
   ('A lost run still pays','Going down does not wipe the run. Credits and pilot XP are paid for every enemy destroyed and every second survived, and the parts you picked up come home with you; winning adds a bonus on top. Once per run you can take a second chance and revive with half hull and full shields, right where you fell.'),
   ('Read the run, then go again','The end-of-run damage report breaks down damage by weapon, with your average and peak DPS, so you can see what carried you and what to try next time. A sector takes a few minutes, so one run fits a break, or chain them through the campaign.')],
  [('Is Loot Fleet a roguelike or a roguelite?','A roguelite. Each run starts fresh with random upgrade cards, but you keep loot, credits, ship upgrades and ships between runs.'),
   ('What carries over between runs?','Credits, pilot XP, the loot parts you picked up, ship upgrades and the ships you buy are permanent. Level-up cards, weapon levels and mods last for one run.'),
   ('Is this space roguelite free?','Yes. Every world, every mode and all 21 hangar ships are free. Loot Fleet Pro is optional and speeds up progress; it never changes ship stats, so Arena fights stay even.'),
   ('Can I play it on mobile?','Yes. It runs in Safari or Chrome on iPhone and Android, and there are iPhone and Android apps. Drag anywhere to steer; your weapons fire on their own.')]),
 ('shoot-em-up-games','Shoot em up game','Shoot \'em Up Game Online: Free 3D Space Shmup · Loot Fleet',
  'Play a free shoot \'em up game online. Loot Fleet is a 3D space shmup with enemy waves, boss dreadnoughts and stacking weapons. No download, in your browser.',
  'A free <em>shoot \'em up</em> in 3D space',
  'Loot Fleet is a free shoot \'em up you play in your browser: wave after wave of enemy ships, a boss dreadnought at the end of every sector, and a new weapon or mod every time you level up. It is 3D, it runs on PC, Mac, Chromebook and phones, and there is nothing to download.',
  'shot-arena.webp','Loot Fleet Arena match with five pilots and a live scoreboard',
  [('Waves, elites and bosses','Each sector throws fighters, drones and turrets at you, and every world adds its own: spitters in Ember Reach, lancers on Glass Moon, brutes that shell you from range in Violet Rift. From threat level 5, elites carry shields that soak most damage. Survive the clock and a boss dreadnought arrives; glowing circles mark where its beams will land a moment later, so you have time to get clear. Beat it and the next sector opens. More on <a href="space-battle-game.html">how a space battle unfolds</a>, from the first drones to the boss.'),
   ('Dodge first, the guns fire themselves','Classic shmups make you hold the fire button; here every weapon aims at the nearest enemy and shoots on its own. Steer with WASD or the arrow keys, or drag anywhere on a touchscreen, and put all your attention into weaving through the swarm, pulling enemies into a line and sweeping up XP crystals. Your ship\'s skill sits on Space or the round button for the moments that need it. More on <a href="auto-shooter-game.html">how the auto-firing works</a>.'),
   ('Power-ups that stack into a light show','Level up and the game pauses on three cards: a new weapon, a level for one you own, a mod or a ship system. There are 19 weapons, from auto cannons, flak and rail guns to homing needles, cryo pulses and a vortex that drags enemies together, and by the end of a sector the screen is a wall of fire. Your ship keeps the parts it loots, so the next run starts a little stronger.'),
   ('Modes for score chasers','The campaign runs through 18 worlds to a black hole, then starts again on harder Campaign Tiers. The Endless gauntlet has no boss and no end: waves scale forever, so see how long you last. Titan Breach is a daily event: hold out to wave 20, then out-damage everyone on the server against a titan, and the top five win a cache. The Arena is a four-minute, five-pilot free-for-all with a live scoreboard; AI pilots fill the empty seats.'),
   ('Bigger ships, bigger bullets','Start in the Razor interceptor and work up through a hangar of 21 ships: destroyers with arc lances, battleships with broadsides and a shock ring, dreadnoughts with siege torpedoes, and carriers whose fighter wings hunt on their own. Every ship has its own upgrade track. See <a href="spaceship-games.html">all 21 ships</a>.')],
  [('What is a shoot \'em up?','A shoot \'em up, or shmup, is an arcade shooter where you fly a ship through waves of enemies and bosses. Loot Fleet keeps the waves and bosses and adds 3D graphics, level-up cards, loot and auto-firing weapons.'),
   ('Is Loot Fleet a bullet hell?','It is closer to a bullet heaven: the screen fills with your own fire more than the enemy\'s. Enemies and bosses do shoot back, and boss beams are telegraphed so you can dodge them. More on <a href="bullet-heaven-games.html">bullet heaven games</a>.'),
   ('Is this shoot \'em up free?','Yes. Every world, every mode and all 21 hangar ships are free to play. Loot Fleet Pro is optional and speeds up progress; it never changes ship stats, so Arena fights stay even.'),
   ('Does it work on phones?','Yes. It runs in your mobile browser, and there are iPhone and Android apps. Drag anywhere to steer; your weapons fire on their own.')]),
 ('space-battle-game','Space battle game','Space Battle Game: Free 3D Fleet Battles Online · Loot Fleet',
  'Play a free space battle game in 3D. Fight swarms and boss dreadnoughts, launch carrier fighter wings and claim the galaxy. Runs in your browser, no download.',
  'A free <em>space battle game</em> with fleets, carriers and bosses',
  'Every sector in Loot Fleet is a full space battle: waves of fighters and turrets, shielded elites, and a boss dreadnought at the end. Fly it from a browser tab on a laptop, a Chromebook or your phone.',
  'shot-boss.webp','A sector boss dreadnought facing the player\'s battleship',
  [('What a space battle looks like','A sector opens with a few drones and turrets and fills up fast. Each enemy has a job: drones rush you, spitters and brutes shell you from range, lancers charge in straight lines and tanks soak damage while the rest close in. Enemy hulls toughen the longer the fight goes on, and big swarm surges pour in on a timer. Gold-ringed elites carry seven times the hull; from threat level 5 they also wear a cyan shield that soaks most damage until you focus it down, and from threat 7 they move faster. Hold the field for 1:30, 2:30 or 3:30, depending on the sector, and the boss arrives.'),
   ('The boss dreadnought','Every sector ends with a boss dreadnought, and it fights in a cycle: a ring of bullets that fires twice, glowing circles that land where you are standing, beams across the field and waves of drones. Circles and beams are telegraphed, so there is a moment to read the arena and step out. Below half hull it attacks faster, fires three beams at once and calls in spitters, which is where a battle is won or lost. Beat it and the sector is yours, along with the parts it drops.'),
   ('Bring a bigger ship to the fight','You start in the Razor interceptor and buy bigger hulls with credits you earn in battle, 21 in all: destroyers whose shots punch through lines, battleships with broadsides and a shock ring, dreadnoughts with siege torpedoes, and carriers. Carriers change how a battle plays. The Hive launches a wing of 6 fighters, the Slipstream 7 fast ones, the Sovereign supercarrier a swarm of 12, and the Leviathan flagship pairs 8 fighters with torpedoes and broadsides. The wing hunts across the sector on its own, tows dropped parts home and, once the area is clear, collects crystals for you. One fighter in three stays close as an escort, so part of the wing is always in sight. See <a href="spaceship-games.html">every ship in the hangar</a>.'),
   ('Your weapons, your skill, your wingman','You steer; up to seven weapons aim and fire on their own. Each level-up pauses the battle on three cards: a new weapon, a level for one you carry, a mod or a ship system, picked from 19 weapons such as Rail Lance, Arc Coil, Seeker Pods and Void Vortex. On top of that, every ship carries one skill on a cooldown, fired with Space or the round button: EMP Burst wipes nearby enemy fire, and conquering worlds unlocks seven more, including Phase Dash, Gravity Well, Aegis Shell, Orbital Lance and Nova Overload. From pilot level 50 a second ship you own flies escort beside you: it circles your ship, fights on its own, cannot be shot down and lifts the specialty damage of both ships. How the weapons combine is on the <a href="bullet-heaven-games.html">bullet heaven</a> page.'),
   ('Battles against other pilots','The Arena is a ranked four-minute free-for-all for five pilots in one sector, with the normal swarm still coming. Everyone levels up from kills and can shoot anyone; score is 10 per level plus 30 per pilot downed, downed pilots respawn, and the highest score at 0:00 wins. A top-three finish raises your rating through twelve ranks from Bronze to Eternal, rivals scale with your rank, AI pilots fill seats when no live pilots are in range, and the match never pauses, not even with a menu open. On the live galaxy map you can lay siege to a system another pilot holds: beat its guardian and a copy of their ship, which flies with the level and weapons it had when it won the system. More on the <a href="galaxy-conquest-game.html">galaxy war</a>.'),
   ('A campaign to the centre of the galaxy','The campaign is a 3D galaxy of 18 worlds in four regions, three sectors each, ending at the Singularity, where a black hole drags you in while the last swarm pours out. Clear it and harder Campaign Tiers open, with better loot. For a different kind of fight, Endless has no boss and no end, and the daily Titan Breach asks you to hold out through 19 waves, then out-damage the server against a titan for a cache.')],
  [('Is this space battle game free?','Yes. Every world, every mode and all 21 hangar ships are free. Loot Fleet Pro is optional and speeds up progress; it never changes ship stats, so Arena battles stay even.'),
   ('Do I control a whole fleet?','You fly one ship at a time. Carriers bring a fighter wing of 6 to 12 into every battle, from pilot level 50 a second ship flies escort beside you, and your best ship defends the systems you claim on the galaxy map.'),
   ('Can I battle other players?','Yes. The ranked Arena puts five pilots in one sector for four minutes, and on the galaxy map you can attack systems other pilots hold, fighting a copy of their ship. AI pilots fill Arena seats when nobody is in range.'),
   ('How long is a battle?','A campaign sector takes a few minutes: survive 1:30, 2:30 or 3:30, then beat the boss. An Arena match lasts four minutes. Endless lasts as long as you do.'),
   ('Can I play space battles on my phone?','Yes. It runs in your mobile browser, and there are iPhone and Android apps. Drag anywhere to steer and tap the round button for your skill.')]),
 ('spaceship-upgrade-game','Spaceship upgrade game','Spaceship Upgrade Game: Build Your Ship in 3D, Free · Loot Fleet',
  'A free spaceship upgrade game in your browser. Pick weapon and mod cards mid-fight, upgrade hull, shields and engines between runs, and equip loot in ten tiers.',
  'A <em>spaceship upgrade game</em> where every run makes your ship stronger',
  'In Loot Fleet you upgrade on three levels: cards that power up your ship in the middle of a fight, permanent upgrades for each hull you own, and loot parts you equip between runs. It is free and runs in your browser.',
  'shot-levelup.webp','A Loot Fleet level-up screen offering three upgrade cards',
  [('Upgrade mid-fight with level-up cards','Destroyed enemies drop XP crystals. Fill the bar and the game pauses so you can pick one of three cards: a new weapon for an empty slot, a level for a weapon you already have (up to level 5), a mod that changes how one weapon works, or a ship system such as fire rate, shields, crits or speed. There are 19 weapons, and the ten newer ones each have a mastery card at level 5. Nothing fits? Reroll the cards: every run starts with one reroll, and a ship whose Reactor upgrade has reached level 5 gets a second. Ship systems stack too, such as Overclock (+15% all damage, up to 8 times), Plating (+20% max hull and a repair of the same amount), Tractor beam (+35% crystal pickup range) and Split barrel, which gives the main guns one more shot. More on how the cards work on the <a href="space-survivors.html">survivors-like</a> page.'),
   ('Trade firepower for staying power','From pilot level 7 the same cards start offering defensive systems: Reactive Armor, Repair Bots, a Hardlight Barrier, Point Defense lasers that shoot enemy fire down, and six more, up to Phoenix Protocol, which brings you back from a killing blow. Each one takes a weapon slot, levels up to 5 and has two mods, so every build is a choice between more guns and a ship that lasts.'),
   ('Permanent upgrades for every hull','Between runs, spend the credits you earn on the ship itself in the Fleet tab. Each track has ten levels, and every level adds the same step: Hull plating +8% max hull, Shield generator +8% shields and +5% recharge, Weapon systems +7% damage, Fire control +5% attack rate on every weapon, Engines +3% speed, and Reactor −4% skill cooldown plus 0.15 hull repaired per second. Specialty adds 8% damage to the ship\'s signature weapon per level, with an extra at levels 5 and 10, such as one more missile per volley on missile racks or two more laser jumps on an arc laser array. Carriers get a Flight deck track that adds a fighter every two levels.'),
   ('Where to spend your credits','Upgrades belong to each ship, and every level costs about 1.6 times the one before, with bigger hulls costing more per level. That makes the early levels cheap and the last ones a real decision. A green "Best value" arrow marks the upgrade that gives the most for its price, and the "Best upgrade" button at the top of the list buys it in one tap. The fleet power number in the top bar sums up everything you have bought, so you can see a session of upgrades add up.'),
   ('Loot parts in ten tiers','Wrecks drop parts for five slots: Cannon (damage, attack rate, crits or splash), Reactor (skill cooldown, attack rate, repair or shield recharge), Armor (hull, armor or shields), Thruster (speed, pickup range or armor) and a Module that can roll almost any bonus, including extra XP and credits. Each part comes in one of ten tiers: Common, Uncommon, Rare, Epic, Legendary, Mythic, Relic, Exotic, Ascendant and Cosmic. Which tiers can drop depends on how deep you are: each world\'s threat level sets a ceiling and every Campaign Tier raises it further. On Campaign Tier 1 the toughest worlds top out at Mythic, Relic and above need a higher Campaign Tier, and Cosmic only drops on the toughest worlds several tiers up. Green arrows show parts that beat what you have on, Auto-equip puts your best set on in one tap, and one button salvages the weaker commons for credits. How loot, pilot levels and ships add up over weeks of play is on the <a href="space-rpg-game.html">space RPG</a> page.'),
   ('Bigger ships, then a second one','When a hull is maxed out for your budget, buy the next one: 21 hangar ships, from the starter Razor interceptor through destroyers, battleships and dreadnoughts to supercarriers. From pilot level 50 a second ship you own flies beside you as a copilot and gets its own upgrades as you level up in flight.'),
   ('Put a pilot in the seat','The newest upgrade is the pilot. There are 31 to collect, you fly with one active pilot at a time, and your ship gets that pilot\'s bonus in every mode. Eight pilots raise one thing on any ship, such as damage, hull, crit chance or fire rate; seventeen are specialists in one weapon or in the fighter wing; six are specialists in a ship class. Each pilot comes in the same ten rarities as loot, and the same pilot is stronger at each one: a damage pilot gives +2% at Common and +30% at Cosmic, a weapon specialist +6% to +90% damage with that weapon. Pilots come from Pilot Boxes: one free box a day, one for finishing the week\'s missions, and more for 1 million credits each. Spare pilots trade in for a random pilot of the next rarity. Pilots are saved to your account, so sign in first. The full odds are in the <a href="guides.html#pilots">player guide</a>.')],
  [('Is this spaceship upgrade game free?','Yes. All 21 hangar ships, every upgrade and every mode are free, paid for with credits you earn in battle. Loot Fleet Pro is optional and speeds up progress; it never changes ship stats, so Arena fights stay even.'),
   ('Do upgrades carry over between runs?','Level-up cards last for one run, which keeps every run fresh. Ship upgrades, equipped parts, the ships you buy, the pilots you collect and your pilot level are permanent.'),
   ('How many levels does each ship upgrade have?','Ten. Every track (hull, shields, weapon systems, fire control, engines, reactor, specialty and, on carriers, flight deck) goes to level 10, and each level costs about 1.6 times the one before. Upgrades belong to the ship you buy them for.'),
   ('How do I get better loot?','Fly harder content. The tiers a wreck can drop depend on the world\'s threat level and your Campaign Tier, so clearing the Singularity and moving up a Campaign Tier is what opens Relic, Exotic, Ascendant and Cosmic parts. Auto-equip then puts the best ones on.'),
   ('Can I upgrade my ship on a phone?','Yes. Loot Fleet runs in your mobile browser, and there are iPhone and Android apps. Level-up cards, the Fleet tab and the Loot tab are built for touch.')]), ('auto-shooter-game','Auto shooter game','Auto Shooter Game: Free 3D Space Shooter Online · Loot Fleet',
  'A free auto shooter game in your browser. In Loot Fleet your weapons aim and fire on their own: you steer, dodge the swarm and pick upgrades. No download.',
  'An <em>auto shooter game</em> where you steer and the guns do the rest',
  'Loot Fleet is a free 3D auto shooter set in space. Every weapon on your ship finds the nearest enemy and fires by itself, so your job is to move, dodge and choose what to bolt on next.',
  'shot-combat.webp','A Loot Fleet ship whose weapons fire on their own into an enemy swarm',
  [('How an auto shooter plays','There is no aim button and no fire button. Steer with WASD or the arrow keys, or drag anywhere on a touchscreen, and your weapons lock on to the closest targets and shoot as soon as they are ready. That leaves your attention for the part that decides a run: where you fly. Stay out of the swarm, pull enemies into a line for piercing shots and sweep up the XP crystals that wrecks leave behind. The + and − buttons zoom the camera out when you want to see the swarm coming; the <a href="top-down-space-shooter.html">top-down space shooter</a> page covers the camera settings.'),
   ('Your choices are the build','Each time you level up, the game pauses and offers three cards: a new weapon, a level for one you own (up to level 5), a mod or a ship system. Seeker Pods, Arc Coil and Halo Orbs are in the deck from the start, conquering worlds adds six more and pilot levels add ten, so with the auto cannon there are 19 weapons in all, every one of them firing on its own. From pilot level 7 the cards add defensive systems too. How the arsenal combines is up to you. See <a href="spaceship-upgrade-game.html">every way to upgrade a ship</a>.'),
   ('Steer to suit your weapons','Automatic weapons still reward good flying, because each one wants a different line. Plasma Mines drop behind you and Napalm Trail leaves burning fuel in your wake, so flying loops with the swarm chasing you turns your path into a trap. Flak Burst, Halo Orbs and Storm Blades hit what is close, so they pay you for flying into the pack. Rail Lance fires a slug every two seconds that pierces every enemy in its line, so drawing enemies into a column multiplies it. Cryo Pulse freezes the ships around you and Void Vortex drags a pack together for two seconds before it implodes, which sets up Mortar Battery and Cluster Rack shells that land in the thickest packs. Seeker Pods, Needle Swarm, Ion Beam and Arc Coil lightning find their own targets wherever you are.'),
   ('One button when you want it','Each ship has a skill on a cooldown: press Space or tap the round button and it fires. You start with EMP Burst, and conquering worlds unlocks seven more, such as Phase Dash, Gravity Well and Aegis Shell. Carriers add fighter wings that hunt ahead of the ship by themselves and tow loot home. Everything else is automatic, and a damage meter shows which weapons are doing the work (press T to hide it).'),
   ('Short runs, real progress','A sector takes a few minutes and ends with a boss dreadnought that telegraphs its beam attacks, so you have time to get out of the way. The loot you pick up and the credits you earn carry over: equip better parts, upgrade hulls and buy bigger ships from a hangar of 21.'),
   ('When you want it fully hands-off','Idle Endless sends your ship into a wave that never ends; tap Idle next to Launch and it flies on autopilot, picks cards for you and banks credits and loot until you call it back. Loot Fleet Pro adds auto battle, which flies, fires the skill and picks upgrades by itself in Campaign and Galaxy fights. You can rank the weapons and systems both of them build first for each ship. Both are optional: the game is built to be played by hand. More on the <a href="idle-space-game.html">idle side of Loot Fleet</a>.')],
  [('What is an auto shooter game?','An auto shooter is an action game where your weapons aim and fire automatically. You control movement and choose upgrades, so the skill is in positioning and building a strong loadout. Many <a href="bullet-heaven-games.html">bullet heaven</a> and <a href="space-survivors.html">survivors-like</a> games work this way.'),
   ('Is Loot Fleet an auto shooter?','Yes. All 19 weapons fire on their own at nearby enemies. You steer, dodge, collect XP and pick one of three upgrade cards at each level. The only button is your ship\'s skill.'),
   ('Do I need to aim at all?','No. Homing weapons such as Seeker Pods and Needle Swarm chase targets, beams and lightning lock on, and area weapons hit everything around you. What you control is position: where you lead the swarm decides how much of it your weapons hit.'),
   ('Can the game play itself?','Partly, if you want it to. Idle Endless flies your ship on autopilot and banks credits and loot while you are away from the fight, and auto battle, part of Loot Fleet Pro, plays Campaign and Galaxy fights for you. Played by hand, it is a normal auto shooter: you steer and choose the cards.'),
   ('Is it free, and do I need to download it?','It is free and runs in any modern browser on PC, Mac, Chromebook, iPhone and Android, with iPhone and Android apps too. Loot Fleet Pro is optional and speeds up progress; it never changes ship stats, so Arena fights stay even.')]),
 ('mobile-space-shooter','Mobile space shooter','Mobile Space Shooter: Play Free on Your Phone · Loot Fleet',
  'A free mobile space shooter that runs in your phone browser: drag to steer, your guns fire on their own. No download, or get the iPhone and Android apps.',
  'A <em>mobile space shooter</em> built for one thumb',
  'Loot Fleet is a free 3D space shooter you can play on your phone. Open lootfleet.com in Safari or Chrome, tap Play and drag anywhere to steer: your weapons aim and fire by themselves, so one thumb is enough.',
  'shot-levelup.webp','Loot Fleet level-up cards on a phone-sized screen, offering a new weapon, a mod and a ship system',
  [('Controls made for a touchscreen','There is no virtual joystick to find and no fire button. Drag anywhere on the screen and your ship follows your thumb. Every weapon locks on to the nearest enemy and shoots as soon as it is ready. Your ship\'s skill sits on the round button at the bottom right; tap it when it has recharged. Pinch to zoom out and see more of the fight. The game lays itself out for portrait or landscape, so hold the phone however you like.'),
   ('Runs short enough for a bus ride','Each Campaign world has three sectors. The first lasts a minute and a half before its boss, the second two and a half, the planet core three and a half. A run ends with loot, credits and pilot XP that stay with you, so a few minutes on the phone still moves your fleet forward. Level-up cards pause the fight while you choose, so you never pick in a hurry.'),
   ('A real 3D game in the browser','Loot Fleet renders on WebGL in the mobile browser: neon grids, swarms of enemy ships, boss dreadnoughts with telegraphed beams and a damage meter that shows which weapon carried the run. There are 19 weapons, ten loot tiers and a hangar of 21 ships to fly. See <a href="space-shooter-game.html">how the space shooter plays</a>.'),
   ('Settings that suit a phone','Graphics start on Auto, which lowers the load on slower devices by itself; pick Low in Settings for a lower resolution and fewer enemies on screen, or High for full resolution on a newer phone. Sound can be switched off in the same place, so you can play on a train without headphones. Held upright, the screens are laid out for a narrow display: the tabs sit along the bottom edge within reach of your thumb, and every level-up card plus the Reroll button fits on screen without scrolling. Add lootfleet.com to your home screen from the browser\'s share or menu button and the game opens from its own icon, without the browser bar.'),
   ('Browser or app, one fleet','You can play without installing anything, or get <a href="https://apps.apple.com/app/lootfleet-idle-space-rpg/id6785651473" rel="noopener">Loot Fleet on the App Store</a> for iPhone and iPad and <a href="https://play.google.com/store/apps/details?id=com.lootfleet.app" rel="noopener">Loot Fleet on Google Play</a> for Android. Sign in with a free account and your ships, loot and galaxy systems follow you between the phone, the apps and a desktop browser. Guests can play straight away; the account only adds cloud saves and the live galaxy.'),
   ('Progress while the phone is in your pocket','Systems you hold on the galaxy map earn credits every hour, for up to 12 hours while you are away. Idle Endless flies your ship on autopilot and banks credits and loot until you call it back. Both are optional extras on top of a game you play by hand. More on the <a href="idle-space-game.html">idle side of Loot Fleet</a>.'),
   ('Alerts when your systems are under attack','Other pilots can attack the systems you hold while you are away. Signed in, you can turn on alerts in Settings and your phone tells you the moment a pilot takes one of them, so you can fly back and win it again. Alerts work in the iPhone and Android apps and in browsers that support web notifications; you can switch them off at any time. When you idle, tick Keep screen awake in the idle setup so the phone does not lock while your ship farms.')],
  [('Can I play Loot Fleet on my phone without downloading it?','Yes. Open lootfleet.com in Safari, Chrome or another modern mobile browser and tap Play. Nothing is installed, and your first flight needs no account.'),
   ('How do the touch controls work?','Drag anywhere to steer. Your weapons aim and fire on their own. Tap the round button at the bottom right to use your ship\'s skill, and pinch to zoom out.'),
   ('Is there an iPhone or Android app?','Yes. Loot Fleet is on the App Store for iPhone and iPad and on Google Play for Android. A free account carries your progress between the apps and the browser.'),
   ('Will it run on an older phone?','Usually, if the browser supports WebGL, which most phones from the last several years do. The Auto graphics setting lowers the load on slower devices by itself, and Low in Settings drops the resolution and puts fewer enemies on screen.'),
   ('Can I get a notification when someone attacks my systems?','Yes. Sign in with a free account and turn on alerts in Settings. They work in the iPhone and Android apps and in browsers that support web notifications.'),
   ('Is the mobile game free?','Yes. Every sector, all 21 hangar ships, the galaxy and the Arena are free. Loot Fleet Pro is an optional subscription that speeds up progress; it never changes ship stats, so Arena fights stay even.')]),
 ('top-down-space-shooter','Top-down space shooter','Top-Down Space Shooter: Free 3D Game in Your Browser · Loot Fleet',
  'A free top-down space shooter in 3D. Steer from above, dodge swarms and telegraphed boss beams while your guns auto-fire. Browser or phone, no download.',
  'A free <em>top-down space shooter</em> in real 3D',
  'Loot Fleet is a top-down space shooter: the camera follows your ship from above, so you see the swarm closing in from every side and steer through it. The ships, enemies and bosses are 3D models, and it runs in your browser on PC, Mac, Chromebook and phones.',
  'shot-boss.webp','Top-down view of a boss dreadnought firing at the player\'s ship in Loot Fleet',
  [('The view from above','The camera hangs above your ship and follows it around the sector, tilted about 31 degrees off straight down. That keeps the whole fight around you readable like a classic top-down shooter while every hull still shows its shape, turrets and engine glow in 3D. Settings has three camera distances, Close, Normal and Wide, and you can zoom at any moment with the + and − buttons on the right, the mouse wheel, the + and − keys or a pinch on a touchscreen; 0 or a tap on the percentage resets it. Zoom out to see a surge coming, or zoom in to watch your weapons work.'),
   ('Movement is the whole game','You steer with WASD, the arrow keys or a drag anywhere on the screen, and your ship goes exactly where you point it. There is no aiming: every weapon locks on to the nearest enemy and fires as soon as it is ready, so your job from above is position. Circle the edge of a swarm, pull enemies into a line for piercing shots, and slip through the gap before the circle closes. Your ship\'s skill sits on Space or the round button for the moments when moving is not enough. More on <a href="auto-shooter-game.html">how the auto-firing works</a>.'),
   ('Read the field before it reads you','A top-down shooter lives on what you can see, so Loot Fleet marks what matters. Markers at the screen edge point to heavy tank ships outside the view and to Rare or better loot you have not picked up yet. Gold-ringed elites stand out from the swarm, and from threat level 5 they carry a cyan shield. Boss dreadnoughts warn before they hit: glowing circles mark where a strike will land and beams are drawn across the field a moment before they fire, which gives you time to step out from above. Below half hull a boss attacks faster and fires three beams at once.'),
   ('Upgrades you can see from above','Each level-up pauses the fight on three cards: a new weapon, a level for one you carry, a mod or a ship system. There are 19 weapons, from auto cannons and flak to rail guns, homing needles and a vortex that drags enemies together, and up to seven fire at once, so by the end of a sector the view from above is a wall of tracer fire. Loot drops in ten tiers from Common to Cosmic and stays with you after the run. Ideas for combinations are in the <a href="guides.html#builds">build guide</a>.'),
   ('A whole campaign under the camera','The campaign crosses 18 worlds with three sectors each, from the training lanes of Neon Verge to the black hole of the Singularity. Each world brings its own enemies, the third sector of each world is the planet core, and every sector ends in a boss. Between runs you buy bigger hulls, 21 in all, from the Razor interceptor to supercarriers whose fighter wings sweep the field around you. See <a href="space-shooter-game.html">how the space shooter plays</a> and <a href="spaceship-games.html">every ship in the hangar</a>.')],
  [('What is a top-down space shooter?','A shooter where the camera looks down on the play area from above, so you see your ship and the enemies around it on all sides and win by moving well. Many classic arcade <a href="shoot-em-up-games.html">shoot \'em ups</a> used the same overhead view. Loot Fleet is one, rendered in 3D with the camera slightly tilted.'),
   ('Is Loot Fleet 2D or 3D?','3D. Ships, enemies, bosses and worlds are 3D models drawn with WebGL in your browser, viewed from above like a top-down shooter.'),
   ('Can I change the camera?','Yes. Pick Close, Normal or Wide in Settings, and zoom during play with the + and − buttons, the mouse wheel, the + and − keys or a pinch. Press 0 or tap the percentage to reset the zoom.'),
   ('Do I have to aim?','No. Your weapons aim at the nearest enemy and fire on their own. You steer, dodge and choose upgrades, and fire your ship\'s skill with Space or the round button.'),
   ('Is it free, and does it work on a phone?','Yes to both. Every world, every mode and all 21 hangar ships are free; Loot Fleet Pro is optional and never changes ship stats. On a phone, open it in the browser or get the iPhone or Android app, drag to steer and pinch to zoom.')]),
 ('space-rpg-game','Space RPG game','Space RPG Game: Free 3D Action RPG in Your Browser · Loot Fleet',
  'A free space RPG you play in your browser. Level up your pilot, loot parts in ten rarity tiers, upgrade 21 ships and push harder Campaign Tiers. No download.',
  'A free <em>space RPG</em> where the fights are real-time 3D',
  'Loot Fleet is a free action RPG set in space: you fly the fights yourself in real-time 3D, and everything around them works like an RPG. Your pilot levels up, wrecks drop gear in ten rarity tiers, every ship has its own upgrade tracks, and the campaign keeps raising the stakes. It runs in your browser, with iPhone and Android apps too.',
  'shot-hangar.webp','The Loot Fleet hangar, where you pick a ship and upgrade it between fights',
  [('An action RPG, not a menu RPG','There are no turns and no dice. Each fight is a few minutes of real-time 3D combat: you steer, your weapons fire on their own, and every level-up pauses the action on three cards to build your ship for that run. The RPG part is what lasts after the fight. The XP your pilot earns, the parts you equip, the ships you buy and the upgrades you put into them are permanent, so every run, win or lose, moves your account forward. If the in-fight part is what draws you, the <a href="roguelite-games.html">space roguelite</a> page covers how a run plays.'),
   ('Your pilot levels up','Every run, siege and Arena match pays pilot XP, and pilot levels open the game up step by step. Ten of the 19 weapons join your level-up deck as your pilot level rises, from Rail Lance at level 3 to Void Vortex, and from level 7 the deck adds defensive systems such as Reactive Armor, Repair Bots and Point Defense lasers. The four outer rings of the galaxy map open at pilot levels 14 to 26, and at level 50 a second ship you own flies beside you as a copilot.'),
   ('31 pilots to collect','Next to your own level there is a crew to collect: 31 named pilots, each with one bonus. Eight raise one thing on any ship, such as damage, hull, crit chance or fire rate, seventeen specialise in a single weapon, and six in a ship class, from small ships up to Titans. You fly with one active pilot at a time and the bonus applies in every mode. Pilots come out of Pilot Boxes, one free every day and another for finishing the week\'s missions, and each pilot exists in the same ten rarities as loot, stronger at every step: a damage pilot gives +2% at Common and +30% at Cosmic. Spare pilots trade in for a random one of the next rarity, and your active pilot\'s portrait is what other players see in chat, the rankings and the Arena. The <a href="guides.html#pilots">pilots guide</a> has the odds and the trade-in costs.'),
   ('Loot in ten rarity tiers','Wrecks drop parts for five gear slots: Cannon, Reactor, Armor, Thruster and a Module that can roll almost any bonus, including extra XP and credits. Every part comes in one of ten tiers, from Common, Uncommon, Rare and Epic through Legendary, Mythic and Relic up to Exotic, Ascendant and Cosmic, and rolls its own bonuses. Better tiers only drop in harder places: each world\'s threat level sets a ceiling, and each Campaign Tier raises it. Green arrows mark parts that beat what you wear, Auto-equip puts on your best set in one tap, and the weak ones salvage into credits.'),
   ('21 ships, each with its own build','Ships play the part that classes play in other RPGs. The hangar runs from the Razor interceptor through corvettes, destroyers and battleships to carriers that launch fighter wings and supercarriers, and each hull has a signature weapon and room for 3 to 7 weapons. Credits buy the next ship and pay for its upgrade tracks: hull, shields, weapon systems, fire control, engines, reactor and a specialty track for the signature weapon, ten levels each. The <a href="spaceship-upgrade-game.html">spaceship upgrade</a> page has the numbers.'),
   ('Train skills that stay','In the Pilot Academy you specialise in a weapon system. Each rank adds damage to that weapon for good, but you pay for the course up front and it takes real time to finish, one course at a time, so it rewards planning a build over weeks rather than minutes.'),
   ('A campaign that keeps going','The campaign crosses 18 worlds, three sectors each, every one ending in a boss, until the black hole of the Singularity. Clearing it opens Campaign Tier 2: the same galaxy with tougher enemies, bigger rewards and rarer loot, and the tiers keep going. Around it run daily, weekly and monthly missions, an 8-week Tour of Duty season with 50 reward levels, and a live <a href="galaxy-conquest-game.html">galaxy conquest</a> map where the systems you hold pay credits every hour.')],
  [('Is Loot Fleet an RPG?','It is an action RPG. The fights are real-time 3D shooting, and the RPG systems sit around them: pilot levels, gear in ten rarity tiers across five slots, 21 ships with ten-level upgrade tracks, weapon training in the Pilot Academy and a campaign that repeats on harder tiers. There is no dialogue or story quest line.'),
   ('Is this space RPG free?','Yes. All 21 hangar ships, every world and every mode are free, paid for with credits you earn in battle. Loot Fleet Pro is optional and speeds up progress; it never changes ship stats, so Arena fights stay even.'),
   ('What carries over between runs?','Your pilot level, equipped parts, ships, ship upgrades, Pilot Academy ranks and the pilots you have collected are permanent. The level-up cards you pick during a fight last for that run only, so each run builds the ship a little differently.'),
   ('How do I get rarer loot?','Fly harder content. The tiers a wreck can drop depend on the world\'s threat level and your Campaign Tier, so clearing the Singularity and moving up Campaign Tiers is what opens Relic, Exotic, Ascendant and Cosmic parts.'),
   ('Do I need to download it?','No. Loot Fleet runs in any modern browser on PC, Mac, Chromebook and phones. On iPhone and Android there are apps as well, and one account carries your progress across all of them.')]),
 ('3d-browser-game','3D browser game','3D Browser Game: Free WebGL Space Shooter, No Download · Loot Fleet',
  'A free 3D browser game: a WebGL space shooter built with three.js. Real 3D ship models, bloom and a follow camera in a tab. No download, no plugin.',
  'A free <em>3D browser game</em> that runs on WebGL',
  'Loot Fleet is a 3D browser game: a space shooter drawn in real time with WebGL, right in the tab you already have open. There is no download, no plugin and no launcher, and the same 3D game runs on PC, Mac, Chromebook and phones.',
  'shot-boss.webp','A boss dreadnought and the player ship in Loot Fleet, drawn in 3D in the browser',
  [('What makes it a real 3D browser game','Plenty of browser games are flat sprites on a flat field. Loot Fleet builds a full 3D scene every frame: a perspective camera follows your ship from above and behind, tilted so you see depth, and you can set it to Close, Normal or Wide. Ships bank as they turn, distance fog fades the far field, and a bloom effect makes lasers, engines and explosions glow. The <a href="top-down-space-shooter.html">top-down camera</a> page explains the view, and the fight itself is covered on the <a href="space-shooter-game.html">space shooter game</a> page.'),
   ('3D ship models, not sprites','Each of the 21 hangar ships is its own 3D model with its own shape, from the forward-swept Razor interceptor to carriers and the Leviathan flagship, lit by the same lights as the rest of the scene. To get you flying quickly, the game first loads one small pack holding every hull at low detail, then swaps in each full model as it arrives, so a slow connection shows a simpler ship for a moment instead of a loading bar. Ships are not the only 3D part: the <a href="galaxy-conquest-game.html">galaxy map</a> is a 3D star map you can turn and zoom, and enemy swarms, bosses and weapon effects are all drawn in the same scene.'),
   ('Built with WebGL and three.js','WebGL is the part of a browser that lets a web page draw with the graphics chip, and it is built into current versions of Chrome, Safari, Edge and Firefox. Loot Fleet uses it through three.js, an open-source 3D library for the web, rather than a game engine exported to the browser. That keeps the game light: there is no engine runtime to download first and no plugin to allow, which is also why it is a <a href="browser-games-no-download.html">browser game with no download</a>.'),
   ('Graphics that adjust to your device','3D in a browser has to run on everything from a gaming PC to a school laptop, so the Graphics setting has three choices. <strong>Auto</strong>, the default, watches the frame rate while you fly and steps the quality down by itself if the game runs slowly on your device. <strong>High</strong> always draws at full quality. <strong>Low</strong> draws at a lower resolution and puts fewer enemies on screen, which helps older laptops and phones. You can change it at any time in the Pilot settings. More on how it runs on a <a href="chromebook-games.html">Chromebook</a> and on <a href="mobile-space-shooter.html">a phone</a>.'),
   ('Made to live in a browser tab','A tab is a harder home for a game than a console. Phones and busy graphics cards sometimes take the 3D picture away from a page; when that happens the game pauses, saves your progress and carries on by itself when the picture returns, and offers a reload if it does not. New versions arrive the same way a web page does: the game updates itself, with a 60-second countdown that never cuts into a fight.'),
   ('What you need to play','A current browser with WebGL turned on, which is the default everywhere. If the game looks slow on a computer, check that hardware acceleration is switched on in your browser settings, close other heavy tabs and try the Low graphics setting. An account is optional: you can start as a guest and sign in later to keep your progress across devices.'),
   ('A full game behind the graphics','The 3D is there to serve the game. You steer while 19 weapons aim and fire on their own, pick one of three upgrade cards at every level-up, fight a boss at the end of each sector across 18 worlds, and bring loot home to upgrade a hangar of 21 ships. The <a href="guides.html">player guide</a> covers all of it. The game was also built in an unusual way: its developer does not write code and made it with AI, which is told in <a href="ai-game-development.html">how Loot Fleet was made</a>.')],
  [('What is a 3D browser game?','A game that draws a real three-dimensional scene inside a web page, using the WebGL support built into the browser, instead of flat 2D images. You open a link and play; nothing is installed.'),
   ('Is Loot Fleet a WebGL game?','Yes. The whole game is drawn with WebGL through the three.js library. It needs no plugin and runs in current versions of Chrome, Safari, Edge and Firefox.'),
   ('Is it made with Unity or another game engine?','No. It is written directly for the web with three.js, so there is no engine runtime to download before the game starts.'),
   ('Will it run on a laptop without a gaming graphics card?','It is built for that. The Auto graphics setting lowers quality by itself when the frame rate drops, and Low draws at a lower resolution with fewer enemies on screen. How smooth it is still depends on the device.'),
   ('Do I have to download anything to play in 3D?','No. The game runs in the browser tab. On iPhone and Android there are apps as well if you prefer one.'),
   ('Is this 3D browser game free?','Yes. Every world, every mode and all 21 hangar ships are free. Loot Fleet Pro is optional and speeds up progress; it never changes ship stats.')]),
]
LAND_LINKS = [(k,n) for k,n,*_ in LANDS]
# hangar roster (names, classes and blurbs copied from SDEF(...) in src/game.src.html; keep in sync)
ROSTER=[('razor','Razor','Interceptor','Forward-swept interceptor with wingtip blasters. Agile, with a sharp eye for criticals.'),
 ('wisp','Wisp','Interceptor','A needle-thin interceptor built around two rapid cannons. Flown fast and close.'),
 ('viper','Viper','Corvette','Armored corvette with built-in missile racks. Takes a hit and keeps firing.'),
 ('mantis','Mantis','Corvette','Scythe-winged corvette with arc emitters on its blades. The fastest hull in the fleet.'),
 ('talon','Talon','Frigate','Raider frigate with cluster pod racks along both booms.'),
 ('specter','Specter','Frigate','Twin-spine gunship frigate. Rapid cannons that punch through the first target.'),
 ('shard','Shard','Destroyer','Splinter-hulled destroyer that throws ricochet stars into the thick of a swarm.'),
 ('reaper','Reaper','Destroyer','Long destroyer wrapped around a spinal arc lance. Its shots punch through lines of ships.'),
 ('onyx','Onyx','Cruiser','Heavy-shielded cruiser that drains the swarm to keep its own shields up.'),
 ('tempest','Tempest','Cruiser','Gun cruiser with broadside turrets and a mortar bay.'),
 ('revenant','Revenant','Battlecruiser','Battlecruiser carrying a missile grid and twin batteries.'),
 ('sabre','Sabre','Battlecruiser','Blade-prowed battlecruiser with a full-length arc lance.'),
 ('bastion','Bastion','Battleship','Armored battleship. Broadside turrets and a shock ring that clears space around it.'),
 ('warlock','Warlock','Battleship','Hex-plated battleship that drains the swarm through a siphon field while its broadsides fire.'),
 ('hive','Hive','Carrier','Fleet carrier. Its fighter wing of six hunts while you steer.'),
 ('slipstream','Slipstream','Carrier','Fast strike carrier. Seven fighters and the speed to stay ahead of the swarm.'),
 ('nemesis','Nemesis','Dreadnought','Siege dreadnought firing torpedoes with a huge blast radius.'),
 ('eclipse','Eclipse','Dreadnought','Dreadnought with siege torpedoes and full broadsides.'),
 ('sovereign','Sovereign','Supercarrier','Supercarrier. A fighter swarm of twelve blots out the grid.'),
 ('leviathan','Leviathan','Supercarrier','The flagship. Torpedoes, broadsides and eight fighters at once.'),
 ('vesper','Vesper','Hero ship','A porcelain hero ship. It answers only to pilots who conquered the Singularity.')]
def roster_html():
    from PIL import Image as _Im
    cards=''
    for k,n,c,d in ROSTER:
        w,h=_Im.open(os.path.join(OUT,'img',f'ship-{k}.webp')).size
        cards+=f'<li><img src="img/ship-{k}.webp" alt="The {n}, a Loot Fleet {c.lower()}" width="{w}" height="{h}" loading="lazy" decoding="async"><b>{n}</b><small>{c}</small><span>{d}</span></li>'
    return ('<h2 id="ships">All 21 ships in the hangar</h2><p>Here is the full ladder, in the order you unlock it. Each hull has its own weapon slots, '
            'signature systems and upgrade track. The last one is not for sale: the Vesper is the reward for conquering the Singularity.</p>'
            f'<ol class="roster">{cards}</ol>')
def upgrade_layers_html():
    rows=[('Level-up cards','During a run','Weapons, weapon levels, mods, mastery, defensive systems and ship systems','That run only'),
          ('Ship upgrades','Fleet tab, between runs','Hull, shields, damage, fire rate, engines, reactor, specialty, flight deck','Permanent, per ship'),
          ('Loot parts','Loot tab, between runs','Parts in ten tiers, Common to Cosmic','Permanent until you swap them'),
          ('New ships','Shipyard','21 hangar ships, then a copilot from pilot level 50','Permanent'),
          ('Pilots','Pilots page of the Fleet tab','One active pilot: a bonus to a stat, a weapon or a ship class, in ten rarities','Permanent; switch pilots any time')]
    tr=''.join(f'<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td><td>{d}</td></tr>' for a,b,c,d in rows)
    sm=_small('shot-hangar.webp')
    return ('<h2>Every way to upgrade, at a glance</h2><div class="tblw"><table class="tbl"><thead><tr><th>Upgrade</th><th>Where</th><th>What you get</th><th>Lasts</th></tr></thead><tbody>'+tr+'</tbody></table></div>'
            f'<figure><img src="img/{sm}" srcset="img/{sm} 800w, img/shot-hangar.webp 1600w" sizes="(max-width: 900px) 100vw, 760px" alt="The Fleet tab with a ship and its upgrades" width="1600" height="900" loading="lazy" decoding="async"></figure>')
EXTRA={'spaceship-games':roster_html,'spaceship-upgrade-game':upgrade_layers_html}
# smaller copies of big landing-page images for phones (srcset)
def land_html(k, name, h1, lead, img, alt, secs, faqs):
    from PIL import Image as _Im
    _W,_H=_Im.open(os.path.join(OUT,'img',img)).size
    toc = '<nav class="toc" aria-label="More ways to play"><b style="display:block;margin-bottom:8px;color:var(--dim2)">More ways to play</b>' + ''.join(f'<a href="{kk}.html"{" aria-current=\"page\"" if kk==k else ""}>{nn}</a>' for kk,nn in LAND_LINKS) + '<a href="guides.html">Player guide</a><a href="index.html">Loot Fleet home</a></nav>'
    body = ''.join(f'<h2>{t}</h2><p>{p}</p>' for t,p in secs)
    fq = ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in faqs)
    _sm=_small(img); srcset=f' srcset="img/{_sm} 800w, img/{img} {_W}w" sizes="(max-width: 900px) 100vw, 760px"' if _sm else ''
    extra=EXTRA[k]() if k in EXTRA else ''
    cta = f'<div class="acts" style="display:flex;gap:12px;flex-wrap:wrap;margin:22px 0"><a class="btn pri lg" href="game.html" data-cta="land-{k}">{I("play")}Play free now</a><a class="btn ghost lg" href="guides.html">Read the guide</a></div>' + su_row(f'land-{k}')
    return f'''<div class="wrap doc">{toc}<article class="prose">
{crumbs(name)}<span class="kick">{name} · Free · No download</span><h1>{h1}</h1><p class="lead">{lead}</p>{cta}
<div class="shot"><img src="img/{img}"{srcset} alt="{alt}" width="{_W}" height="{_H}" loading="eager" fetchpriority="high"></div>
{body}{extra}{cta}<h2>Questions</h2><div class="faq" style="margin:14px 0 0">{fq}</div></article></div>'''
for k,name,title,desc,h1,lead,img,alt,secs,faqs in LANDS:
    ld = {'@context':'https://schema.org','@graph':[
      {'@type':'WebPage','name':title,'url':f'{SITE}/{k}','description':desc,'isPartOf':{'@type':'WebSite','name':'Loot Fleet','url':SITE+'/'},'about':{'@type':'VideoGame','name':'Loot Fleet','url':SITE+'/'}},
      {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'Loot Fleet','item':SITE+'/'},{'@type':'ListItem','position':2,'name':name,'item':f'{SITE}/{k}'}]},
      {'@type':'FAQPage','mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}} for q,a in faqs]}]}
    page(k+'.html', title, desc, '', land_html(k,name,h1,lead,img,alt,secs,faqs), '<script type="application/ld+json">'+_json.dumps(ld)+'</script>', offer=True)

# ------------------------------------------------------------------ PC / general gaming landing pages (tools/pc_lands.py)
# Hub: /pc-games (linked from the footer) lists the rest; every page in the group links to the others through its side menu.
# These pages ask for the account first: the main button opens sign-up, "Play first" is the second choice.
import sys as _sys0; _sys0.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pc_lands import PC_LANDS
PC_LINKS = [(k,n) for k,n,*_ in PC_LANDS]
def _notag(x): return _re.sub(r'<[^>]+>','',x)
def pc_hub_html():
    items=''.join(f'<li><a href="{k}.html"><b>{n}</b></a>: {_notag(d)}</li>' for k,n,t,d,*_ in PC_LANDS if k!='pc-games')
    return f'<h2>More ways to look at it</h2><p>The same game answers a lot of different searches. Each page below looks at it from one angle.</p><ul>{items}</ul>'
def pc_land_html(k, name, h1, lead, img, alt, secs, faqs):
    from PIL import Image as _Im
    _W,_H=_Im.open(os.path.join(OUT,'img',img)).size
    toc = '<nav class="toc" aria-label="Play on PC"><b style="display:block;margin-bottom:8px;color:var(--dim2)">Play on PC</b>' + ''.join('<a href="%s.html"%s>%s</a>' % (kk, ' aria-current="page"' if kk==k else '', nn) for kk,nn in PC_LINKS) + '<a href="guides.html">Player guide</a><a href="index.html">Loot Fleet home</a></nav>'
    body = ''.join(f'<h2>{t}</h2><p>{p}</p>' for t,p in secs)
    fq = ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in faqs)
    _sm=_small(img); srcset=f' srcset="img/{_sm} 800w, img/{img} {_W}w" sizes="(max-width: 900px) 100vw, 760px"' if _sm else ''
    extra=pc_hub_html() if k=='pc-games' else ''
    def cta(pos): return (f'<div class="acts" style="display:flex;gap:12px;flex-wrap:wrap;margin:22px 0"><a class="btn gold lg" href="game.html#signup" data-cta="pc-{k}-signup-{pos}" data-su="pc-{k}">Create free account</a>'
        f'<a class="btn ghost lg" href="game.html" data-cta="pc-{k}-play-{pos}">{I("play")}Play first, no account</a></div>' + su_row(f'pc-{k}', 'One tap with'))
    crumb = crumbs(name) if k=='pc-games' else f'<nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Loot Fleet</a><span aria-hidden="true">/</span><a href="pc-games.html">PC game</a><span aria-hidden="true">/</span><span aria-current="page">{name}</span></nav>'
    return (f'<div class="wrap doc">{toc}<article class="prose">\n{crumb}<span class="kick">{name} · Free · No download</span><h1>{h1}</h1><p class="lead">{lead}</p>{cta("top")}\n'
            f'<div class="shot"><img src="img/{img}"{srcset} alt="{alt}" width="{_W}" height="{_H}" loading="eager" fetchpriority="high"></div>\n'
            f'{body}{extra}{cta("end")}<h2>Questions</h2><div class="faq" style="margin:14px 0 0">{fq}</div></article></div>')
for k,name,title,desc,h1,lead,img,alt,secs,faqs in PC_LANDS:
    ld = {'@context':'https://schema.org','@graph':[
      {'@type':'WebPage','name':title,'url':f'{SITE}/{k}','description':desc,'isPartOf':{'@type':'WebSite','name':'Loot Fleet','url':SITE+'/'},'about':{'@type':'VideoGame','name':'Loot Fleet','url':SITE+'/'}},
      {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'Loot Fleet','item':SITE+'/'}]+([{'@type':'ListItem','position':2,'name':'PC game','item':f'{SITE}/pc-games'}] if k!='pc-games' else [])+[{'@type':'ListItem','position':(3 if k!='pc-games' else 2),'name':name,'item':f'{SITE}/{k}'}]},
      {'@type':'FAQPage','mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':_notag(a)}} for q,a in faqs]}]}
    page(k+'.html', title, desc, '', pc_land_html(k,name,h1,lead,img,alt,secs,faqs), '<script type="application/ld+json">'+_json.dumps(ld)+'</script>', offer=True)

# ------------------------------------------------------------------ press kit (/press)
# A plain fact sheet for journalists, directories, YouTubers and anyone writing about the game, so they can
# describe and link it correctly. Facts come from the homepage "At a glance" table; keep them in sync.
_PRESS_SHOTS=[('shot-combat.webp','Combat: the ship steers through a swarm while its weapons fire on their own'),
 ('shot-levelup.webp','Level-up: pick 1 of 3 upgrade cards'),('shot-boss.webp','A sector boss fight'),
 ('shot-galaxy-map.webp','The shared 720-system galaxy map'),('shot-hangar.webp','The hangar with 21 ships'),
 ('shot-arena.webp','The five-pilot Arena')]
def _press_shots():
    out=''
    for f,alt in _PRESS_SHOTS:
        sm=_small(f); W=_PILsize(f); H=_PILdim(os.path.join('img',f))[1]
        ss=f' srcset="img/{sm} 800w, img/{f} {W}w" sizes="(max-width: 900px) 100vw, 380px"' if sm else ''
        out+=f'<figure style="margin:0"><a href="img/{f}"><img src="img/{f}"{ss} alt="{alt}" width="{W}" height="{H}" loading="lazy" style="width:100%;height:auto;border-radius:10px"></a><figcaption style="font-size:.9em;color:var(--dim2)">{alt}</figcaption></figure>'
    return f'<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:16px;margin:16px 0">{out}</div>'
_PRESS_SNIP=html.escape('<a href="https://lootfleet.com/">Loot Fleet</a>, a free 3D space shooter you can play in the browser')
PRESS = f'''<div class="wrap doc">
<nav class="toc" aria-label="On this page"><a href="#facts">Fact sheet</a><a href="#about">Description</a><a href="#features">Features</a><a href="#media">Screenshots and video</a><a href="#links">Links</a><a href="#contact">Contact</a></nav>
<article class="prose">
{crumbs("Press kit")}<span class="kick">Press kit</span>
<h1>Loot Fleet press kit</h1>
<p class="lead">Everything you need to write about, list or stream Loot Fleet: the facts, ready-to-use descriptions, screenshots, the gameplay video and the official links. All of it may be used freely in coverage, reviews, videos and game listings.</p>

<h2 id="facts">Fact sheet</h2>
<table><tbody>
<tr><th scope="row">Name</th><td>Loot Fleet</td></tr>
<tr><th scope="row">Developer</th><td>Loot Fleet, an independent one-person studio</td></tr>
<tr><th scope="row">Genre</th><td>3D space shooter in the survivors-like (bullet heaven) style, with a campaign, loot and a shared galaxy map</td></tr>
<tr><th scope="row">Platforms</th><td>Any modern web browser (PC, Mac, Chromebook, phones and tablets), iPhone and iPad (App Store), Android (Google Play)</td></tr>
<tr><th scope="row">Price</th><td>Free to play. Loot Fleet Pro is an optional subscription that speeds up progress; it never changes ship stats</td></tr>
<tr><th scope="row">Account</th><td>Not needed for the first flight in the browser; a free account (Google, Apple or email) keeps progress after that. Optional in the phone apps</td></tr>
<tr><th scope="row">Content</th><td>18 campaign worlds, 21 hangar ships, 19 weapons, 10 defensive systems, 31 pilots to collect, loot in 10 tiers</td></tr>
<tr><th scope="row">Modes</th><td>Campaign, Idle Endless, a live 720-system galaxy turf war, a five-pilot Arena, 8-week Tour of Duty seasons</td></tr>
<tr><th scope="row">Website</th><td><a href="https://lootfleet.com/">lootfleet.com</a></td></tr>
<tr><th scope="row">Press contact</th><td><a href="mailto:support@lootfleet.com">support@lootfleet.com</a></td></tr>
</tbody></table>

<h2 id="about">Description</h2>
<p><b>One line:</b> Loot Fleet is a free neon 3D space shooter you play in the browser: you steer, your weapons fire on their own, and every level-up is a pick between upgrade cards.</p>
<p><b>Short:</b> Loot Fleet is a free 3D space shooter in the survivors-like style. You only steer and dodge; your weapons aim and fire automatically while enemy swarms close in. Each level you pick 1 of 3 upgrade cards, and each sector ends with a boss. Between runs you collect loot in ten tiers, unlock 21 ships and fight for systems on a shared galaxy map. It runs in any modern browser with no download, and on iPhone, iPad and Android.</p>
<p><b>Long:</b> Loot Fleet takes the auto-firing, upgrade-card loop of survivors-like games and puts it in a neon 3D starfield. A sector run is short: survive the swarm, stack weapons, crits, shields and drones into a build, then beat the boss. Around that loop sits a longer game: an 18-world campaign, a hangar of 21 ships that each fly differently (from nimble interceptors to supercarriers with fighter wings), loot in ten tiers, an idle mode that keeps farming while you are away, a live 720-system galaxy where players and their fleets capture and hold systems, a five-pilot Arena and 8-week Tour of Duty seasons. The game is free to play; an optional Pro subscription speeds up progress but never changes ship stats.</p>

<h2 id="features">Key features</h2>
<ul>
<li>Auto-firing combat: you steer, the weapons aim and shoot themselves</li>
<li>Pick 1 of 3 upgrade cards every level and build a different fleet each run</li>
<li>21 hangar ships across classes from Interceptor to Supercarrier, each with its own skill</li>
<li>19 weapons, 10 defensive systems and loot in ten tiers</li>
<li>31 pilots to collect from Pilot Boxes, each with a bonus of its own</li>
<li>18 campaign worlds with bosses, plus Idle Endless for when you are away</li>
<li>A shared 720-system galaxy map and a five-pilot Arena</li>
<li>Plays in the browser with no download; also on iPhone, iPad and Android</li>
</ul>

<h2 id="media">Screenshots and video</h2>
<p>Click a screenshot for the full-size image. You may use these in articles, videos and listings.</p>
{_press_shots()}
<p>Gameplay video (30 seconds, MP4): <a href="media/gameplay.mp4">full size</a> · <a href="media/gameplay-720.mp4">720p</a>. Logo and app icon: <a href="icon-512.png">512 × 512 PNG</a>. Social card: <a href="img/og.jpg">1200 × 630 JPG</a>.</p>

<h2 id="links">Official links</h2>
<ul>
<li>Play in the browser: <a href="https://lootfleet.com/">lootfleet.com</a></li>
<li>iPhone and iPad: <a href="https://apps.apple.com/app/lootfleet-idle-space-rpg/id6785651473" rel="noopener">App Store</a></li>
<li>Android: <a href="https://play.google.com/store/apps/details?id=com.lootfleet.app" rel="noopener">Google Play</a></li>
<li>itch.io: <a href="https://lootfleet.itch.io/loot-fleet" rel="noopener">lootfleet.itch.io/loot-fleet</a></li>
<li>Facebook: <a href="https://www.facebook.com/lootfleet" rel="noopener">facebook.com/lootfleet</a></li>
<li>Player guide: <a href="guides.html">lootfleet.com/guides</a></li>
</ul>
<p>If you link to the game, the homepage is the best place to send readers. A ready-made line you can copy:</p>
<pre style="white-space:pre-wrap;word-break:break-word"><code>{_PRESS_SNIP}</code></pre>

<h2 id="contact">Contact</h2>
<p>For interviews, review access, questions or anything missing from this page, email <a href="mailto:support@lootfleet.com">support@lootfleet.com</a>. A real person reads every message.</p>
</article></div>'''
_PRESS_LD={'@context':'https://schema.org','@graph':[
 {'@type':'WebPage','name':'Loot Fleet Press Kit','url':SITE+'/press','isPartOf':{'@type':'WebSite','name':'Loot Fleet','url':SITE+'/'},'about':{'@type':'VideoGame','name':'Loot Fleet','url':SITE+'/'}},
 {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'Loot Fleet','item':SITE+'/'},{'@type':'ListItem','position':2,'name':'Press kit','item':SITE+'/press'}]}]}
page('press.html','Loot Fleet Press Kit: Fact Sheet, Screenshots and Video',
 'Loot Fleet press kit: fact sheet, ready-to-use descriptions, screenshots, the gameplay video, logo and official links for the free 3D browser space shooter.',
 '', PRESS,'<script type="application/ld+json">'+_json.dumps(_PRESS_LD)+'</script>')

# ------------------------------------------------------------------ AI game development story (/ai-game-development)
# Sina's story: Loot Fleet was made by a developer who can't code, with AI writing the code. Facts come from the
# repo history (first upload 2026-06-08, 600+ commits, 100+ numbered releases in December 2026) and the press kit.
# Keep it true: update the numbers when they change, and never claim more than the repo shows.
_AI_FAQ=[('Can you make a game with AI if you can\'t code?','Yes. Loot Fleet\'s developer has no programming background, and AI wrote all of its code. What you still need is a clear idea, the patience to test every change by playing it, and the judgement to say exactly what feels wrong.'),
 ('Which AI wrote Loot Fleet?','Mostly Claude, first in a chat window with the code pasted into GitHub by hand, and since December 2026 as Claude Code agents that work in the repository directly: they read the project, make the change, test it and push it.'),
 ('What is Loot Fleet built with?','three.js for the 3D graphics, a single HTML source file for the game, Supabase for accounts, saves, the galaxy map and payments, Vercel for hosting, Capacitor to wrap the same web game as iPhone and Android apps, and GitHub Actions to build those apps.'),
 ('How long did it take?','The first files went up on June 8, 2026. By the end of December the game had 18 campaign worlds, 21 ships, 19 weapons, a shared 720-system galaxy map, accounts and apps on the App Store and Google Play.'),
 ('Is the game itself free?','Yes. Loot Fleet is free to play in the browser with no download, and free on iPhone and Android. An optional Pro subscription speeds up progress but never changes ship stats.')]
_AI_AGENTS=[('SEO','Every hour','Reads Search Console and analytics, improves one page at a time and logs what changed'),
 ('Gameplay videos','3 times a day','Records real gameplay, builds a captioned vertical video and posts it to Facebook'),
 ('YouTube Shorts','3 times a day','Puts each new video on the YouTube channel'),
 ('Outreach','Daily','Finds game portals, lists and reviewers and writes one honest pitch to each'),
 ('App release','Every morning','Builds the iPhone and Android apps from the latest web game and sends them to the stores'),
 ('Daily report','Every morning','New players, traffic, the sign-up funnel and revenue, in under 300 words')]
_AI_STEPS=[('Start with one sentence.','"A space shooter where you steer and the guns fire themselves" is enough. Pick a genre you already love playing, so you can judge it.'),
 ('Get a playable version in one sitting.','Ask the AI for a single-file browser game you can open by double-clicking, and play it within the first hour.'),
 ('Change one thing at a time.','"Enemies should come in waves that get bigger every 30 seconds." Play it, then describe the next change. Small requests fail less and are easy to undo.'),
 ('Put it in GitHub early.','Upload the files, even by dragging them into the web page. Every version is saved, so a bad change can be rolled back.'),
 ('Put it online for free.','Connect the repository to a host such as Vercel, and every change becomes a live link you can send to friends.'),
 ('Let the AI work in the repository.','Once the game grows, use a coding agent that reads the whole project, makes the change, tests it and pushes it, instead of copying code out of a chat.'),
 ('Add accounts and saves last.','A managed backend such as Supabase gives sign-in and cloud saves without running a server.'),
 ('Go to phones when the web version is fun.','Wrap the same web game as an app with Capacitor rather than building a second game.'),
 ('Write down the rules.','Keep a short file that says what the game is, what must never change and how to build it. The AI reads it at the start of every task.'),
 ('Judge by playing, not by reading code.','Your job is taste: is it fun, is it clear, is it fair? Say exactly what felt wrong.')]
def _ai_html():
    sm=_small('shot-combat.webp'); W=_PILsize('shot-combat.webp')
    ss=f' srcset="img/{sm} 800w, img/shot-combat.webp {W}w" sizes="(max-width: 900px) 100vw, 760px"' if sm else ''
    agents=''.join(f'<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>' for a,b,c in _AI_AGENTS)
    steps=''.join(f'<li><b>{a}</b> {b}</li>' for a,b in _AI_STEPS)
    fq=''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in _AI_FAQ)
    cta=f'<div class="acts" style="display:flex;gap:12px;flex-wrap:wrap;margin:22px 0"><a class="btn pri lg" href="game.html" data-cta="ai-story">{I("play")}Play what AI built</a><a class="btn ghost lg" href="https://discord.gg/jWDJxVsRrk" target="_blank" rel="noopener" data-cta="ai-discord">Ask on Discord</a></div>'
    return f"""<div class="wrap doc">
<nav class="toc" aria-label="On this page"><a href="#story">The story</a><a href="#loop">How it was built</a><a href="#agents">AI agents</a><a href="#wrong">What went wrong</a><a href="#steps">Make your own</a><a href="#learn">Come learn</a><a href="#faq">Questions</a></nav>
<article class="prose">
{crumbs('Made with AI')}<span class="kick">AI game development · A true story</span><h1>How a developer who can't code made a 3D game with AI</h1>
<p class="lead">Loot Fleet is a free 3D space shooter on the web, iPhone and Android, and its developer has never written a line of code. AI wrote all of it. Here is how it was built, what went wrong, and how you can make your own game the same way.</p>{cta}
<div class="shot"><img src="img/shot-combat.webp"{ss} alt="Loot Fleet combat, built entirely with AI: a ship firing into an enemy swarm" width="{W}" height="{round(W*9/16)}" loading="eager" fetchpriority="high"></div>
<h2 id="story">The story</h2>
<p>Sina works in marketing, not software. In June 2026 he started describing a space shooter to an AI and pasting the code it wrote into GitHub by hand. The first files went up on June 8, with the commit message "Add files via upload". Through the summer his commit messages read "ddds" and "gfg": someone who didn't yet know what a commit message was for.</p>
<p>In December the approach changed. Instead of copying code out of a chat window, AI coding agents started working in the project directly: reading the code, making each change, testing it and putting it live. December alone brought more than 100 numbered releases, from version 1.5 to 2.24, and the project passed 600 commits.</p>
<p>The result is a real game: 18 campaign worlds with bosses, 21 ships from interceptors to supercarriers, 19 weapons, loot in ten tiers, a shared 720-system galaxy map, a five-pilot Arena, accounts, and apps on the App Store and Google Play. See the <a href="press.html">press kit</a> for the full fact sheet.</p>
<h2 id="loop">How it was built: the loop</h2>
<p>Every feature goes around the same loop:</p>
<ol><li><b>Describe it</b> in plain English: what should happen and why it would be fun.</li><li><b>AI writes the code.</b> A coding agent reads the project and makes the change.</li><li><b>Build and check.</b> The agent builds the game, runs it and looks at the result.</li><li><b>Push to GitHub.</b> The website updates within minutes; the phone apps are rebuilt once each morning.</li><li><b>Play it and read the numbers.</b> Playing it, analytics and player reports decide the next change.</li></ol>
<p>Five choices made this work for a non-coder:</p>
<ul><li><b>One file for the game.</b> The whole game lives in a single source file of about 7,400 lines that an AI can read end to end, so there are fewer hidden parts to break.</li>
<li><b>Web first.</b> A browser game needs no app review, so an idea can be tried the same day. The phone apps wrap the same web game with Capacitor: one game to maintain, not three.</li>
<li><b>Managed services, no servers.</b> three.js draws the 3D, Supabase holds accounts, saves, the galaxy and payments, Vercel hosts the site and GitHub Actions builds the apps.</li>
<li><b>Small changes, shipped often.</b> Each request is one change with a version number and a plain-English note, so when something breaks it is clear which change did it.</li>
<li><b>The AI checks its own work.</b> Before shipping, the agent runs the game and looks at screenshots, the way a tester would.</li></ul>
<h2 id="agents">AI agents run the studio too</h2>
<p>The same approach runs the business side. Scheduled AI agents do the jobs a small studio would hire for, each with written instructions, limits and a log.</p>
<div class="tblw"><table class="tbl"><thead><tr><th>Agent</th><th>When</th><th>What it does</th></tr></thead><tbody>{agents}</tbody></table></div>
<p>The rules matter as much as the tasks: the agents never type passwords, pay for anything, accept contracts or spam, and every claim in a video or listing has to be true in the game.</p>
<h2 id="wrong">What went wrong</h2>
<p>AI did not make this effortless. It moved the work from typing code to judging results.</p>
<ul><li><b>Balance bugs only a player notices.</b> One weapon's split bolts multiplied without limit, so fully upgraded it did about 40 times the damage of any other. The code ran fine; playing it showed the problem, and release 2.10.1 capped it.</li>
<li><b>Agents need the right access.</b> For a week the marketing agents ran without a signed-in browser and could only write drafts, until they were moved to the developer's own computer.</li>
<li><b>Platforms have their own rules.</b> One large game portal asked for seven years of web exclusivity, so Loot Fleet isn't there.</li></ul>
<p>The limit that stays: AI can build what you describe, but it can't tell you what is fun. That part is still yours.</p>
<h2 id="steps">Make your own game with AI: 10 steps</h2>
<p>You need a clear idea, a free GitHub account and an AI coding assistant. No programming background.</p>
<ol>{steps}</ol>
<h2 id="learn">Come learn</h2>
<p>Step-by-step guides with real examples: <a href="build-games-with-claude.html">how to build a game with Claude</a>. Play the result at <a href="game.html">lootfleet.com</a>, watch new features in the gameplay videos on <a href="https://www.facebook.com/lootfleet" target="_blank" rel="noopener">Facebook</a>, and bring your questions about building with AI to the <a href="https://discord.gg/jWDJxVsRrk" target="_blank" rel="noopener">Loot Fleet Discord</a>.</p>{cta}
<h2 id="faq">Questions</h2><div class="faq" style="margin:14px 0 0">{fq}</div></article></div>"""
_AI_T='AI Game Development: How a Non-Coder Built a 3D Game · Loot Fleet'
_AI_D='Loot Fleet was made by a developer who can\'t code: AI wrote every line. The workflow, the stack, the mistakes and 10 steps to make your own game with AI.'
_AI_LD={'@context':'https://schema.org','@graph':[
 {'@type':'Article','headline':"How a developer who can't code made a 3D game with AI",'description':_AI_D,'url':SITE+'/ai-game-development','datePublished':'2026-12-31','image':SITE+'/img/shot-combat.webp','author':{'@type':'Person','name':'Sina'},'publisher':{'@type':'Organization','name':'Loot Fleet','url':SITE+'/'},'about':{'@type':'VideoGame','name':'Loot Fleet','url':SITE+'/'}},
 {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'Loot Fleet','item':SITE+'/'},{'@type':'ListItem','position':2,'name':'Made with AI','item':SITE+'/ai-game-development'}]},
 {'@type':'FAQPage','mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}} for q,a in _AI_FAQ]}]}
page('ai-game-development.html',_AI_T,_AI_D,'',_ai_html(),'<script type="application/ld+json">'+_json.dumps(_AI_LD)+'</script>')

# ------------------------------------------------------------------ "Build games with Claude" guide series
# Hub + guides; data (real releases as examples) lives in tools/claude_guides.py.
import sys as _sys; _sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from claude_guides import HUB as _CG_HUB, GUIDES as _CG
_CG_NOTE='<p style="font-size:.9em;color:var(--dim2)">Loot Fleet is an independent game and is not affiliated with Anthropic, the maker of Claude. Examples are real Loot Fleet releases; each request is written in plain words from that release\'s note.</p>'
def _cg_toc(active):
    links=f'<a href="{_CG_HUB["slug"]}.html"{" aria-current=\"page\"" if active==_CG_HUB["slug"] else ""}>All guides</a>'
    links+=''.join(f'<a href="{g["slug"]}.html"{" aria-current=\"page\"" if active==g["slug"] else ""}>{g["name"]}</a>' for g in _CG)
    return f'<nav class="toc" aria-label="Build games with Claude"><b style="display:block;margin-bottom:8px;color:var(--dim2)">Build games with Claude</b>{links}<a href="ai-game-development.html">The Loot Fleet story</a></nav>'
def _cg_cta(k):
    return f'<div class="acts" style="display:flex;gap:12px;flex-wrap:wrap;margin:22px 0"><a class="btn pri lg" href="game.html" data-cta="cg-{k}">{I("play")}Play the game Claude built</a><a class="btn ghost lg" href="https://discord.gg/jWDJxVsRrk" target="_blank" rel="noopener" data-cta="cg-discord-{k}">Ask on Discord</a></div>'
def _cg_ld(slug,title,desc,name,faqs,h1):
    import re as _r
    g=[{'@type':'Article','headline':_r.sub(r'<[^>]+>','',h1),'description':desc,'url':f'{SITE}/{slug}','datePublished':'2026-12-31','author':{'@type':'Person','name':'Sina'},'publisher':{'@type':'Organization','name':'Loot Fleet','url':SITE+'/'},'about':{'@type':'VideoGame','name':'Loot Fleet','url':SITE+'/'}},
       {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'Loot Fleet','item':SITE+'/'}]+([{'@type':'ListItem','position':2,'name':_CG_HUB['name'],'item':f'{SITE}/{_CG_HUB["slug"]}'}] if slug!=_CG_HUB['slug'] else [])+[{'@type':'ListItem','position':(3 if slug!=_CG_HUB['slug'] else 2),'name':name,'item':f'{SITE}/{slug}'}]}]
    if faqs: g.append({'@type':'FAQPage','mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}} for q,a in faqs]})
    return '<script type="application/ld+json">'+_json.dumps({'@context':'https://schema.org','@graph':g})+'</script>'
def _cg_crumbs(name):
    return f'<nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Loot Fleet</a><span aria-hidden="true">/</span><a href="{_CG_HUB["slug"]}.html">{_CG_HUB["name"]}</a><span aria-hidden="true">/</span><span aria-current="page">{name}</span></nav>'
for g in _CG:
    body=''.join(f'<h2>{t}</h2>'+(p if p.startswith('<') else f'<p>{p}</p>') for t,p in g['secs'])
    rows=''.join(f'<tr><td><b>{v}</b><br><small>{d}</small></td><td>{a}</td><td>{r}</td></tr>' for v,d,a,r in g['examples'])
    ex=f'<h2>Real examples from Loot Fleet</h2><div class="tblw"><table class="tbl"><thead><tr><th>Release</th><th>The request</th><th>What shipped</th></tr></thead><tbody>{rows}</tbody></table></div>'
    i=_CG.index(g); nxt=_CG[(i+1)%len(_CG)]
    more=f'<h2>Next guide</h2><p><a href="{nxt["slug"]}.html">{nxt["short"]}</a>, or read <a href="ai-game-development.html">how a developer who can\'t code built Loot Fleet with AI</a>.</p>'
    fq=''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in g['faqs'])
    _cgh=f"""<div class="wrap doc">{_cg_toc(g['slug'])}<article class="prose">
{_cg_crumbs(g['name'])}<span class="kick">Build games with Claude · Guide {i+1} of {len(_CG)}</span><h1>{g['h1']}</h1><p class="lead">{g['lead']}</p>
{body}{ex}{more}{_cg_cta(g['slug'])}<h2>Questions</h2><div class="faq" style="margin:14px 0 0">{fq}</div>{_CG_NOTE}</article></div>"""
    page(g['slug']+'.html', g['title'], g['desc'], '', _cgh, _cg_ld(g['slug'],g['title'],g['desc'],g['name'],g['faqs'],g['h1']))
_cg_cards=''.join(f'<li><a href="{g["slug"]}.html"><b>{g["short"]}</b></a><br>{g["lead"].split(". ")[0]}.</li>' for g in _CG)
_cg_hub_faq=[('Can I build a game with Claude if I can\'t code?','Yes. Loot Fleet\'s developer has no programming background; Claude wrote the game, the website, the server functions and the app builds. You describe what you want, play the result and say what to change.'),
 ('What kind of game can Claude build?','Loot Fleet is a real-time 3D shooter with a campaign, 21 ships, 19 weapons, accounts, a shared galaxy map, ranked matches and iPhone and Android apps. Browser games are the easiest place to start, because you can test every change the same day.'),
 ('What do I need to start?','An idea you can say in one sentence, a free GitHub account, and Claude. Later a host such as Vercel puts the game online, and a backend such as Supabase adds accounts and saves.')]
_cg_hub=f"""<div class="wrap doc">{_cg_toc(_CG_HUB['slug'])}<article class="prose">
{crumbs(_CG_HUB['name'])}<span class="kick">Guides · Made with Claude</span><h1>{_CG_HUB['h1']}</h1><p class="lead">{_CG_HUB['lead']}</p>{_cg_cta('hub')}
<h2>The guides</h2><ol>{_cg_cards}</ol>
<h2>What these guides are based on</h2><p>Loot Fleet went from its first hand-uploaded files in June 2026 to more than 100 numbered releases in December 2026. Every release has a version number and a note that says what changed. The guides take real releases from that history and show the request behind each one, so you see what actually worked, including the bugs.</p>
<h2>The short version</h2><ol><li><b>Describe the whole game in one sentence</b> and ask for a single-file browser version.</li><li><b>Play it</b>, then ask for one change at a time.</li><li><b>Watch the numbers:</b> balance bugs hide where bonuses multiply.</li><li><b>Test on a real phone</b> and fix what you see before you go to the app stores.</li><li><b>Protect saves first</b> when you add accounts and online play.</li></ol>
<p>The full story, including the AI agents that now run Loot Fleet\'s videos, SEO and app releases, is in <a href="ai-game-development.html">how a developer who can\'t code made a 3D game with AI</a>.</p>
<h2>Questions</h2><div class="faq" style="margin:14px 0 0">{''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in _cg_hub_faq)}</div>{_CG_NOTE}</article></div>"""
page(_CG_HUB['slug']+'.html', _CG_HUB['title'], _CG_HUB['desc'], '', _cg_hub, _cg_ld(_CG_HUB['slug'],_CG_HUB['title'],_CG_HUB['desc'],_CG_HUB['name'],_cg_hub_faq,_CG_HUB['h1']))

# sitemap + robots
from datetime import date as _d
_today=_d.today().isoformat()
_urls=[('',1.0,'weekly'),('game',0.9,'weekly'),('guides',0.8,'monthly')]+[(k,0.8,'monthly') for k,_ in LAND_LINKS]+[(k,0.7,'monthly') for k,_ in PC_LINKS]+[('support',0.5,'monthly'),('press',0.4,'monthly'),('ai-game-development',0.6,'monthly'),('build-games-with-claude',0.6,'monthly')]+[(g['slug'],0.5,'monthly') for g in _CG]+[('delete-account',0.3,'yearly'),('privacy',0.3,'yearly'),('terms',0.3,'yearly')]
# lastmod moves only when a page's HTML changes (hashes kept in tools/lastmod.json)
import hashlib as _h
_lmf=os.path.join(os.path.dirname(os.path.abspath(__file__)),'lastmod.json')
try: _lm=_json.load(open(_lmf))
except Exception: _lm={}
def _lastmod(u):
    fp=os.path.join(OUT,(u or 'index')+'.html')
    try: hx=_h.sha256(open(fp,'rb').read()).hexdigest()
    except OSError: return _today
    e=_lm.get(u or '/')
    if not e or e['sha']!=hx: e={'sha':hx,'date':_today}; _lm[u or '/']=e
    return e['date']
_mods={u:_lastmod(u) for u,_,_ in _urls}
open(_lmf,'w').write(_json.dumps(_lm,indent=1,sort_keys=True)+'\n')
open(os.path.join(OUT,'sitemap.xml'),'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{SITE}/{u}</loc><lastmod>{_mods[u]}</lastmod><changefreq>{c}</changefreq><priority>{p}</priority></url>\n' for u,p,c in _urls)+'</urlset>\n')
# Every crawler may read every page. AI search and assistant crawlers are listed by name so the choice is explicit:
# they are how ChatGPT search, Perplexity, Claude and Copilot can open and cite our pages. Training crawlers
# (GPTBot, ClaudeBot, Google-Extended, CCBot) are allowed too: for a free game, being known is the goal.
_AI_BOTS=['OAI-SearchBot','ChatGPT-User','PerplexityBot','Perplexity-User','Claude-SearchBot','Claude-User','bingbot','GPTBot','ClaudeBot','Google-Extended','Applebot-Extended','CCBot']
open(os.path.join(OUT,'robots.txt'),'w').write('# AI search, assistant and training crawlers: welcome\n'+''.join(f'User-agent: {b}\n' for b in _AI_BOTS)+'Allow: /\n\n# every other crawler\nUser-agent: *\nAllow: /\n\n'+f'Sitemap: {SITE}/sitemap.xml\n')
# llms.txt (llmstxt.org): a plain-text map for AI assistants and AI search. Facts come from the homepage's
# "At a glance" table and the landing pages' own titles/descriptions, so it can't drift from the visible pages.
import re as _re, html as _html
def _txt(x): return _re.sub(r'\s*\(see [^)]*\)','',_html.unescape(_re.sub(r'<[^>]+>','',x))).strip()
_home=open(os.path.join(OUT,'index.html'),encoding='utf-8').read()
_gl=_re.search(r'<section id="glance">(.*?)</section>',_home,_re.S)
_rows=_re.findall(r'<th scope="row">(.*?)</th><td>(.*?)</td>',_gl.group(1),_re.S) if _gl else []
_ld={k:(t,d) for k,n,t,d,*_ in LANDS+PC_LANDS}
_llms=('# Loot Fleet\n\n> Loot Fleet is a free 3D space shooter you play in the browser (no download) or in the phone apps. '
  'You steer and dodge while your weapons fire on their own, pick upgrade cards each level, bring loot home and fight for systems on a shared galaxy map.\n\n'
  + ''.join(f'- {_txt(a)}: {_txt(b)}\n' for a,b in _rows) +
  f'\n## Play\n\n- [Play Loot Fleet]({SITE}/game): starts in the browser, first flight needs no account\n'
  f'- [Player guide]({SITE}/guides): controls, weapons, builds, ships, loot, galaxy, Arena\n'
  f'- [Support]({SITE}/support): saves, sign-in, Pro and billing help\n'
  f'- [Press kit]({SITE}/press): fact sheet, descriptions, screenshots, video and official links\n'
  f'- [Made with AI]({SITE}/ai-game-development): how a developer who can\'t code built Loot Fleet with AI, and 10 steps to make your own game\n'
  f'- [Build games with Claude]({SITE}/build-games-with-claude): guides with real Loot Fleet releases: core loop, balance, phones and app stores, accounts and saves, prompts that worked\n\n## What kind of game it is\n\n'
  + ''.join(f'- [{_txt(_ld[k][0]).split(" · ")[0]}]({SITE}/{k}): {_txt(_ld[k][1])}\n' for k,_ in LAND_LINKS+PC_LINKS) +
  f'\n## Optional\n\n- [Privacy policy]({SITE}/privacy)\n- [Terms]({SITE}/terms)\n- Contact: support@lootfleet.com\n')
open(os.path.join(OUT,'llms.txt'),'w',encoding='utf-8').write(_llms)
print('seo pages built', len(LANDS))
