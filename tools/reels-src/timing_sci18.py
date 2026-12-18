# 自 18：旁白切句（vo_raw.mp3 的秒數）→ 輸出時間；句間 0.5 秒，第 3 句後留 2.4 秒想
CLIP=[(0.00,3.70),(4.08,7.78),(8.45,9.15),(10.30,15.05),(15.53,18.83),(19.67,22.30),(22.84,26.51),(27.27,31.36),(31.97,33.79)]
GAP=[0.5,0.5,2.4,0.5,0.5,0.5,0.5,0.5]
START=0.25; END_HOLD=0.8
T=[]; a=START
for i,(s,e) in enumerate(CLIP):
    T.append((a,a+e-s)); a=a+e-s+(GAP[i] if i<len(GAP) else 0)
TOTAL=T[-1][1]+END_HOLD
if __name__=='__main__':
    print(round(TOTAL,2)); print([(round(x,2),round(y,2)) for x,y in T])
