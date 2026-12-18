# 社 36：旁白切句（vo_raw.mp3 秒數，clips.json 依靜音＋音節數人工校正）→ 輸出時間；句間 0.3 秒，「先想三秒」後留 2.4 秒倒數
import json, os
HERE=os.path.dirname(os.path.abspath(__file__))
_p=os.path.join(HERE,'clips.json')
# 預設是估計值；有 vo_raw.mp3 後跑 cut_vo.py 會寫出 clips.json（實際切句）
CLIP=json.load(open(_p)) if os.path.exists(_p) else [(0,3.7),(4,8.6),(9,9.8),(10,15.2),(15.6,18.9),(19.3,23.3),(23.7,27.1),(27.5,31.5),(31.9,34.9)]
GAP=[0.3,0.3,2.4,0.3,0.3,0.3,0.3,0.3]
START=0.25; END_HOLD=0.7
T=[]; a=START
for i,(s,e) in enumerate(CLIP):
    T.append((a,a+e-s)); a=a+e-s+(GAP[i] if i<len(GAP) else 0)
TOTAL=T[-1][1]+END_HOLD
if __name__=='__main__':
    print(round(TOTAL,2)); print([(round(x,2),round(y,2)) for x,y in T])
