# 用 silencedetect 把 vo_raw.mp3 切成 9 句，寫 clips.json；再用 timing 拼出 vo.wav（句間 GAP 秒）
import subprocess, re, json, os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); RAW=sys.argv[1] if len(sys.argv)>1 else os.path.join(HERE,'vo_raw.mp3')
N=9
dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',RAW]))
def sil(db,d):
    o=subprocess.run(['ffmpeg','-i',RAW,'-af',f'silencedetect=noise={db}dB:d={d}','-f','null','-'],capture_output=True,text=True).stderr
    st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',o)]; en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',o)]
    return list(zip(st,en))
best=None
for db in (-40,-38,-35,-32,-45):
    for d in (0.45,0.4,0.35,0.5,0.3,0.55,0.6):
        s=[(a,b) for a,b in sil(db,d) if a>0.05 and b<dur-0.05]
        if len(s)==N-1: best=(db,d,s); break
    if best: break
if not best: sys.exit('切不出 9 句，請手動調整')
db,d,s=best; print('db',db,'d',d)
edges=[0.0]+[x for ab in s for x in ab]+[dur]
lead=sil(db,0.05)
clips=[]
for i in range(N):
    a,b=edges[2*i],edges[2*i+1]
    clips.append([round(max(0,a-0.04),3),round(min(dur,b+0.06),3)])
# 頭尾靜音修掉
if lead and lead[0][0]<0.02: clips[0][0]=round(max(0,lead[0][1]-0.04),3)
json.dump(clips,open(os.path.join(HERE,'clips.json'),'w'))
print(clips)
