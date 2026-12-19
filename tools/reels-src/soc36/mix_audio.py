# 依 timing 把旁白各句放到輸出時間，墊 lofi（自寫音樂，lofi_v2_synth.py 加長版），輸出 audio.wav
import subprocess, os, sys, json, math
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from timing_soc36 import T, TOTAL, CLIP, TH, HOOK, HOOK_SRC
RAW=os.path.join(HERE,'vo_raw.mp3'); OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/soc36/audio.wav'
MUSIC='/tmp/soc36/bed.wav'
# 加長版音樂：改 nbars
src=open('/mnt/project-files/ig-music/lofi_v2_synth.py').read()
bar=4*60/72; nb=math.ceil((TOTAL+0.5)/bar)
src=src.replace('nbars=5',f'nbars={nb}')
open('/tmp/soc36/bed_synth.py','w').write(src)
subprocess.run([sys.executable,'/tmp/soc36/bed_synth.py',MUSIC],check=True,cwd='/tmp/soc36')
ins=['-i',MUSIC]; fl=[]
for i,((s,e),(a,b)) in enumerate(zip(CLIP,T)):
    ins+=['-ss',str(s),'-t',str(e-s),'-i',RAW]
    fl.append(f'[{i+1}:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.02,afade=t=out:st={e-s-0.04:.3f}:d=0.04,adelay={int(a*1000)}|{int(a*1000)}[v{i}]')
# v3：開頭鉤子句（另一次生成），先把響度對齊原旁白
def lufs(f):
    o=subprocess.run(['ffmpeg','-nostats','-i',f,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    import re; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',o)[-1])
hg=lufs(RAW)-lufs(HOOK_SRC); print('hook gain dB',round(hg,2))
k=len(CLIP)+1; s,e=HOOK; a=TH[0]
ins+=['-ss',str(s),'-t',str(e-s),'-i',HOOK_SRC]
fl.append(f'[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={hg:.2f}dB,afade=t=in:d=0.02,afade=t=out:st={e-s-0.04:.3f}:d=0.04,adelay={int(a*1000)}|{int(a*1000)}[vh]')
n=len(CLIP)
fl.append(''.join(f'[v{i}]' for i in range(n))+f'[vh]amix=inputs={n+1}:normalize=0,volume=1.33[vo]')
fl.append(f'[0:a]aresample=48000,atrim=0:{TOTAL:.3f},volume=0.25,afade=t=in:d=1.0,afade=t=out:st={TOTAL-1.2:.3f}:d=1.2[bg]')
fl.append(f'[vo][bg]amix=inputs=2:normalize=0:duration=longest,atrim=0:{TOTAL:.3f},alimiter=limit=0.95[out]')
subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',';'.join(fl),'-map','[out]','-ar','48000',OUT],check=True)
print('ok',OUT,round(TOTAL,2))
