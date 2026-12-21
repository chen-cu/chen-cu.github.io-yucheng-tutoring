# 社 14（繼父＝姻親）試用版 Reel：旁白 vo_raw.mp3 先 atempo 1.1 → vo_fast.wav，依下列切句（秒）
CLIP=[(0.0,3.36),(3.68,6.28),(6.42,7.33),(8.13,13.99),(14.54,18.34),(18.64,21.12),(21.69,24.20)]
GAP=[0.25,0.25,2.1,0.3,0.3,0.3]
START=0.2; END_HOLD=0.8
T=[]; a=START
for i,(s,e) in enumerate(CLIP):
    T.append((a,a+e-s)); a=a+e-s+(GAP[i] if i<len(GAP) else 0)
TOTAL=T[-1][1]+END_HOLD
if __name__=='__main__':
    print(round(TOTAL,2)); print([(round(x,2),round(y,2)) for x,y in T])
