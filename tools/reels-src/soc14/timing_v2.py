# 社 14 轉生短劇版：vo2_raw.mp3 atempo 1.1 後的切句（秒）。換旁白後重填 CLIP。
import json, os
HERE=os.path.dirname(os.path.abspath(__file__))
_p=os.path.join(HERE,'clips_v2.json')
# 預設是估計值（7 句）：標題、第一關、先想三秒、解釋、揭曉、繼妹青梅竹馬、CTA
CLIP=json.load(open(_p)) if os.path.exists(_p) else [(0,4.6),(5,8.6),(9,9.8),(10,15.6),(16,18.9),(19.3,23.0),(23.4,25.9)]
GAP=[0.3,0.25,1.9,0.3,1.0,0.3]
START=0.15; END_HOLD=0.8
T=[]; a=START
for i,(s,e) in enumerate(CLIP):
    T.append((a,a+e-s)); a=a+e-s+(GAP[i] if i<len(GAP) else 0)
TOTAL=T[-1][1]+END_HOLD
if __name__=='__main__':
    print(round(TOTAL,2)); print([(round(x,2),round(y,2)) for x,y in T])
