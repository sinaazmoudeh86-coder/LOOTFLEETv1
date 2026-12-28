#!/usr/bin/env python3
"""Copy of a finished reel under 3.7 MB (HEVC) for the YouTube Studio upload tool. usage: small.py IN.mp4 OUT.mp4"""
import subprocess,sys,os,tempfile
i,o=sys.argv[1:3];T=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',i]));br=int((3.45e6*8/T-100e3)/1000)
with tempfile.TemporaryDirectory() as t:
    for p in (1,2):subprocess.run(['ffmpeg','-y','-v','error','-i',i,'-c:v','libx265','-tag:v','hvc1','-preset','medium','-b:v',f'{br}k','-x265-params',f'pass={p}:stats={t}/x.log:log-level=error','-pix_fmt','yuv420p',*(['-an','-f','null','/dev/null'] if p==1 else ['-c:a','aac','-b:a','96k','-movflags','+faststart',o])],check=True)
print(o,os.path.getsize(o))
