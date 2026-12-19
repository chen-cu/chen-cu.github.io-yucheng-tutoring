# 社 36：旁白切句（vo_raw.mp3 秒數，clips.json 依靜音＋音節數人工校正）→ 輸出時間；句間 0.3 秒，「先想三秒」後留 2.4 秒倒數
# v3（12/19）：開頭加一句選舉時事鉤子 vo_hook.mp3（另外生成），排在原本第一句前面，其餘句子不動
import json, os, subprocess, re
HERE=os.path.dirname(os.path.abspath(__file__))
_p=os.path.join(HERE,'clips.json')
CLIP=json.load(open(_p)) if os.path.exists(_p) else [(0,3.7),(4,8.6),(9,9.8),(10,15.2),(15.6,18.9),(19.3,23.3),(23.7,27.1),(27.5,31.5),(31.9,34.9)]
HOOK_SRC=os.path.join(HERE,'vo_hook.mp3')
def _sil(f,db,d,ss=0,t=None):
    cmd=['ffmpeg','-ss',str(ss)]+(['-t',str(t)] if t else [])+['-i',f,'-af',f'silencedetect=noise={db}dB:d={d}','-f','null','-']
    o=subprocess.run(cmd,capture_output=True,text=True).stderr
    st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',o)]; en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',o)]
    en+= [None]*(len(st)-len(en))
    # 相鄰的短靜音合併
    out=[]
    for a,b in zip(st,en):
        if out and out[-1][1] is not None and a-out[-1][1]<0.03: out[-1]=(out[-1][0],b)
        else: out.append((a,b))
    return out
def _hook_clip():
    # 鉤子句頭尾靜音修掉；檔案還沒到時用估計長度
    if not os.path.exists(HOOK_SRC): return (0.0,3.0)
    dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',HOOK_SRC]))
    sil=_sil(HOOK_SRC,-40,0.05)
    a=0.0; b=dur
    if sil and sil[0][0]<0.02: a=max(0,sil[0][1]-0.04)
    tail=[x for x in sil if x[0]>0.7*dur and ((x[1] or dur)-x[0])>0.2]
    if tail: b=min(dur,tail[0][0]+0.06)
    return (round(a,3),round(b,3))
HOOK=_hook_clip()
def _hook_pauses():
    # 鉤子句內部的兩個停頓（逗號處），回傳相對鉤子開頭的秒數；沒有檔案時用估計值
    L=HOOK[1]-HOOK[0]
    if not os.path.exists(HOOK_SRC): return [0.33*L,0.62*L]
    mids=[((x-HOOK[0])+((y or HOOK[1])-HOOK[0]))/2 for x,y in _sil(HOOK_SRC,-40,0.05) if HOOK[0]+0.2<x<HOOK[1]-0.2]
    return mids[:2] if len(mids)>=2 else [0.33*L,0.62*L]
HP=_hook_pauses()
HOOK_GAP=0.3
GAP=[0.3,0.3,2.4,0.3,0.3,0.3,0.3,0.3]
START=0.25; END_HOLD=0.7
TH=(START,START+HOOK[1]-HOOK[0])
T=[]; a=TH[1]+HOOK_GAP
for i,(s,e) in enumerate(CLIP):
    T.append((a,a+e-s)); a=a+e-s+(GAP[i] if i<len(GAP) else 0)
TOTAL=T[-1][1]+END_HOLD
if __name__=='__main__':
    print('hook',HOOK,TH,'pauses',[round(x,2) for x in HP]); print(round(TOTAL,2)); print([(round(x,2),round(y,2)) for x,y in T])
