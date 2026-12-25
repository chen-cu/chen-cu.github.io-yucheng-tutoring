"""封面定稿（No.032 第五版，留白多）。python3 cover_v5.py，存成 out/p1-v5.jpg"""
from sheet import *
GO='Chiron GoRound TC'; BD='#3B3E48'
Q=['小明拿兩個相同的花盆，裝等量的土，','各種十顆綠豆，每天澆一樣多的水。','甲盆照光，乙盆蓋著紙箱不照光。','七天後，他測量兩盆豆苗的高度。']
G={2:(2,4),3:(12,14)}
def question(P,x0,y0,fs,lh,GP,t):
    px=lambda i,k:x0+k*fs+GP*sum(k>=g for g in G.get(i,()))
    for i,s in enumerate(Q): P.hl(x0-14,px(i,len(s))-(fs*.35),y0+i*lh-fs*.36,t)
    para(P,Q,x0,y0,fs,lh,G,TX,GP)
    for i,k,a in ((2,2,-2.2),(3,12,-.35)): P.circle(px(i,k)+fs,y0+i*lh-fs*.37,fs*1.36,fs*1.12,a)
def sub(x,y,fs,anchor='start'): return T(x,y,'實驗題其實只要<tspan font-weight="800" fill="#14161D">圈兩個詞</tspan>。',fs,BD,GO,500,anchor)
def A():
    P=Page(8)
    P.draw(T(146,150,'老師的紅筆 No.032',32,RED,wt=700)+T(934,150,'往左滑',32,RED,wt=700,anchor='end')
      +T(140,352,'整題都畫重點',132,BK)+T(136,558,'等於沒畫',198,BK)+sub(146,1190,46))
    question(P,152,740,43,98,32,25)
    P.im=pen(P.im,P.last,118,.92); P.save(OUT+'/p1-v5.jpg')
A()
