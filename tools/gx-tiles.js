const fs=require('fs'),s=fs.readFileSync(__dirname+'/../src/game.src.html','utf8').split('\n');
const g=re=>s.find(l=>re.test(l));
let c=[ 'const MAPS=Array(20).fill({name:"x"});',g(/^const GX=\{/),g(/^const ringOf=/),g(/^const HDIR=/),g(/^function m32/),g(/^const hs=/),g(/^const SYL1=/),g(/^const TTYPE=/),g(/^const TRAR=/),g(/^const ZN=/).split(';')[0]+';',g(/^const zOf=/)].join('\n');
c+='\n'+(g(/^const tid=/)||'const tid=(q,r)=>q+","+r;')+'\nconst TILES=[],TBY={};\n';
const i=s.findIndex(l=>/^\(function\(\)\{for\(let q=-GX\.R/.test(l));c+=s.slice(i,i+3).join('\n')+'\n'+g(/^const baseRate=/)+'\nreturn {TILES,baseRate,zOf}';
const {TILES,baseRate,zOf}=new Function(c)();
const rows=TILES.map(t=>[t.id,t.n,zOf(t.n),t.name,t.type,t.rar,baseRate(t),baseRate(t)*(t.type==='cit'?1:6)]);
fs.writeFileSync(__dirname+'/../supabase/gx-tiles.json',JSON.stringify(rows));
for(const z of[0,1,2]){const r=rows.filter(x=>x[2]===z);console.log(z,r.length,'max',Math.max(...r.map(x=>x[7])),'avg',Math.round(r.reduce((a,x)=>a+x[7],0)/r.length),'maxnoncit',Math.max(...r.filter(x=>x[4]!=='cit').map(x=>x[7])))}
console.log(rows.find(x=>x[0]==='-5,-3'),rows.find(x=>x[0]==='-9,3'),rows.filter(x=>x[4]==='cit').map(x=>x[0]).join(' '),rows.filter(x=>x[2]&&x[4]!=='cit').sort((a,b)=>b[7]-a[7]).slice(0,4));
