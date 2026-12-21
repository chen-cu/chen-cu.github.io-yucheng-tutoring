# 社 14 短劇版 v4（原速）：vo4_comp.flac（已加速）切句；第 7 句「等等等…家屬」、第 8 句 CTA 為重錄
CLIP=[(0.0,6.69),(7.19,9.57),(9.87,10.49),(11.53,17.17),(17.31,19.81),(20.14,25.29),(25.77,31.32),(31.84,35.68)]
GAP=[0.25,0.2,1.4,0.25,0.5,0.25,0.3]
START=0.15; END_HOLD=0.6
T=[]; a=START
for i,(s,e) in enumerate(CLIP):
    T.append((a,a+e-s)); a=a+e-s+(GAP[i] if i<len(GAP) else 0)
TOTAL=T[-1][1]+END_HOLD
if __name__=='__main__':
    print(round(TOTAL,2)); print([(round(x,2),round(y,2)) for x,y in T])
