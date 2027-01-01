# one small file with a light version of every ship, loaded first so that no ship is ever shown as a placeholder
import json,struct,io,subprocess,os,sys
from PIL import Image
O='/home/claude/gfx/ships/out/';K="razor wisp viper mantis talon specter shard reaper onyx tempest revenant sabre bastion warlock hive slipstream nemesis eclipse sovereign leviathan vesper x_aurelion x_nyxara x_omnarch nightshade x_hemlock x_basilisk".split()
def small(src,dst,px=224):
    b=open(src,'rb').read();jl=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+jl]);B=b[20+jl+8:]
    views=[B[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']] for v in J['bufferViews']]
    for im in J.get('images',[]):
        i=Image.open(io.BytesIO(views[im['bufferView']])).convert('RGB').resize((px,px),Image.LANCZOS);q=io.BytesIO();i.save(q,'WEBP',quality=72,method=6);views[im['bufferView']]=q.getvalue()
    out=b''
    for v,d in zip(J['bufferViews'],views):
        out+=b'\0'*(-len(out)%4);v['byteOffset']=len(out);v['byteLength']=len(d);out+=d
    out+=b'\0'*(-len(out)%4);J['buffers'][0]['byteLength']=len(out);j=json.dumps(J,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
    open(dst,'wb').write(struct.pack('<4sII',b'glTF',2,12+8+len(j)+8+len(out))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(out),b'BIN\0')+out)
idx=[];blob=b''
for k in K:
    small(O+k+'.raw.glb','/tmp/lo.raw.glb');subprocess.run(['npx','--yes','gltfpack','-i','/tmp/lo.raw.glb','-o','/tmp/lo.glb','-cc','-kn','-km','-si','0.16','-sa','-se','0.06','-vp','12','-vt','10'],check=True,stdout=subprocess.DEVNULL)
    d=open('/tmp/lo.glb','rb').read();idx.append([('x_' if k=='nightshade' else '')+k,len(d)]);blob+=d+b'\0'*(-len(d)%4);print(k,len(d)//1024,end=' ')
h=json.dumps(idx).encode();h+=b' '*(-len(h)%4)
open('/home/claude/lootfleetv1/ships/lo.bin','wb').write(struct.pack('<I',len(h))+h+blob);print('\ntotal KB',(len(blob)+len(h))//1024)
