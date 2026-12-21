# 旁白（vo_raw.mp3 → atempo 1.1）依 timing 擺放，墊自寫 lofi_v2，輸出 audio.wav
import subprocess, os, sys, math
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from timing_v3 import T, TOTAL, CLIP
WK=sys.argv[2] if len(sys.argv)>2 else '/tmp/soc14'; os.makedirs(WK,exist_ok=True)
OUT=sys.argv[1] if len(sys.argv)>1 else os.path.join(WK,'audio.wav')
FAST=os.path.join(WK,'vo3_fast.wav')
# vo2_comp.flac：已加速 1.1 倍的合成旁白（第一句前半用重錄的「新的家」版本，其餘為 vo2_raw.mp3 加速版）
subprocess.run(['ffmpeg','-v','error','-y','-i',os.path.join(HERE,'vo3_comp.flac'),'-ar','48000',FAST],check=True)
MUSIC=os.path.join(WK,'bed.wav')
src=open('/mnt/project-files/ig-music/lofi_v2_synth.py').read()
bar=4*60/72; nb=math.ceil((TOTAL+0.5)/bar)
src=src.replace('nbars=5',f'nbars={nb}')
open(os.path.join(WK,'bed_synth.py'),'w').write(src)
subprocess.run([sys.executable,os.path.join(WK,'bed_synth.py'),MUSIC],check=True,cwd=WK)
ins=['-i',MUSIC]; fl=[]
for i,((s,e),(a,b)) in enumerate(zip(CLIP,T)):
    ins+=['-ss',str(s),'-t',str(e-s),'-i',FAST]
    fl.append(f'[{i+1}:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.02,afade=t=out:st={e-s-0.04:.3f}:d=0.04,adelay={int(a*1000)}|{int(a*1000)}[v{i}]')
n=len(CLIP)
fl.append(''.join(f'[v{i}]' for i in range(n))+f'amix=inputs={n}:normalize=0,volume=1.33[vo]')
fl.append(f'[0:a]aresample=48000,atrim=0:{TOTAL:.3f},volume=0.25,afade=t=in:d=0.6,afade=t=out:st={TOTAL-1.0:.3f}:d=1.0[bg]')
fl.append(f'[vo][bg]amix=inputs=2:normalize=0:duration=longest,atrim=0:{TOTAL:.3f},alimiter=limit=0.95[out]')
subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',';'.join(fl),'-map','[out]','-ar','48000',OUT],check=True)
print('ok',OUT,round(TOTAL,2))
