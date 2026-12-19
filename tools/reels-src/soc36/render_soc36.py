# 這題錯在哪 紅筆版：115 會考社會第 36 題（臺北市競選廣告物管理自治條例、立法院陷阱）
# 改自 render_sci18.py：同樣的筆記紙、鏡頭平移、上方標題、下方字幕
# 用法：python3 render_soc36.py pv 1,5,12 sheet.jpg   預覽
#       python3 render_soc36.py mp4 out_noaudio.mp4    出片（無聲）
import math, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE=os.path.dirname(os.path.abspath(__file__)); SRC=os.path.dirname(HERE)
REPO=os.path.dirname(os.path.dirname(SRC))
SS=2; W,H,FPS=1080,1920,30
CREAM=(247,244,236); INK=(30,38,58); RED=(204,52,42); GREY=(140,140,140); BLUE=(40,95,200); RULE=(214,218,226); GREEN=(40,150,80)
HAND=os.path.join(REPO,'tools/value-card/reels/no003/stick/web/fonts/AbbrFesFont.ttf')
SANS_B='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'; SANS_R='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
SPD=os.path.join(SRC,'xiaoyu')
_sp={n:Image.open(os.path.join(SPD,'sp_'+n+'.png')).convert('RGBA') for n in ['xy_think','xy_wow','xy_smile','xy_sad']}
_spc={}; _f={}
def SPR(n,h,rot=0.):
    k=(n,int(h),round(rot,1))
    if k not in _spc:
        im=_sp[n]; w=max(1,int(im.width*h/im.height)); r=im.resize((w,max(1,int(h))),Image.LANCZOS)
        if abs(rot)>0.05: r=r.rotate(rot,resample=Image.BICUBIC,expand=True)
        if len(_spc)>400: _spc.clear()
        _spc[k]=r
    return _spc[k]
def _sticker(fn,label=None):
    im=Image.open(os.path.join(HERE,fn)).convert('RGB')
    # 圖的米色底跟筆記紙顏色不同：從四角把外面的底色去掉，只留貼紙（白邊以內）
    m=im.copy(); KEY=(255,0,255)
    for c in ((0,0),(im.width-1,0),(0,im.height-1),(im.width-1,im.height-1)):
        ImageDraw.floodfill(m,c,KEY,thresh=28)
    import numpy as _np
    a=(~_np.all(_np.array(m)==KEY,axis=2)).astype('uint8')*255
    alpha=Image.fromarray(a).filter(ImageFilter.GaussianBlur(1.2))
    im=im.convert('RGBA'); im.putalpha(alpha)
    if label:
        dd=ImageDraw.Draw(im); f=ImageFont.truetype(HAND,132,layout_engine=ImageFont.Layout.BASIC)
        dd.text((575,236),label,font=f,fill=INK,anchor='mm',stroke_width=3,stroke_fill=INK)
    return im
_stk={}
def STK(fn,label=None):
    if fn not in _stk: _stk[fn]=_sticker(fn,label)
    return _stk[fn]
_hic={}
def F(size,w=800):
    k=(max(6,int(size)),w)
    if k not in _f:
        if w=='H': f=ImageFont.truetype(HAND,k[0],layout_engine=ImageFont.Layout.BASIC)
        else: f=ImageFont.truetype(SANS_B if w>=700 else SANS_R,k[0],index=3)
        _f[k]=f
    return _f[k]
def cl(x): return max(0.,min(1.,x))
def seg(t,a,b): return cl((t-a)/(b-a))
def eio(x): x=cl(x); return x*x*x*(x*(6*x-15)+10)
def eout(x): x=cl(x); return 1-(1-x)**3
def back(x): x=cl(x); c=1.6; return 1+(c+1)*(x-1)**3+c*(x-1)**2
sys.path.insert(0,HERE)
from timing_soc36 import T, TOTAL, TH, HP
S=[a for a,b in T]; E=[b for a,b in T]
Y0,Y1,Y2,Y3,Y4,Y5=700,2600,4500,6400,8300,10200
YH=Y0-1900  # v3 選舉鉤子
H0,H1=TH; P1,P2=H0+HP[0],H0+HP[1]; T0=S[0]-.15
KEYS=[(0,YH),(H1-.05,YH),(S[0]+.2,Y0),(E[0],Y0),(S[1],Y1),(E[2]+1.95,Y1),(S[3],Y2),(E[3],Y2),(S[4],Y3),(E[5],Y3),(S[6],Y4),(E[6],Y4),(S[7],Y5),(TOTAL,Y5)]
def cam(t):
    for a,b in zip(KEYS,KEYS[1:]):
        if t<=b[0]:
            u=eio((t-a[0])/(b[0]-a[0])) if b[0]>a[0] else 1; return 540,a[1]+(b[1]-a[1])*u
    return 540,KEYS[-1][1]
class V:
    def __init__(s,t): s.cx,s.cy=cam(t); s.z=1.0
    def p(s,x,y): return ((x-s.cx)*s.z*SS+W*SS/2,(y-s.cy)*s.z*SS+H*SS/2*0.92)
    def L(s,v): return v*s.z*SS
SUBS=[(H0,P2,[('選舉剛結束，街上的',INK),('競選看板',RED),('，',INK)]),
      (P2,S[0],[('到底',INK),('誰在管？',RED)]),
      (S[0],E[0]+.4,[('這題看起來是常識，卻有',INK),('超過四成',RED),('考生選錯',INK)]),
      (S[1],E[1]+.4,[('臺北市的競選廣告條例，',INK),('哪個最適當？',RED)]),
      (S[2],S[3]-.1,[('先想',INK),('三秒',RED)]),
      (S[3],E[3]+.4,[('罰鍰是',INK),('處罰',RED),('：不是獎勵，也不是',INK),('刑罰',RED)]),
      (S[4],E[4]+.4,[('三成',RED),('考生選 B，以為要',INK),('立法院',RED),('修',INK)]),
      (S[5],E[5]+.4,[('自治條例歸',INK),('臺北市議會',RED),('，不歸立法院',INK)]),
      (S[6],E[6]+.4,[('答案 C：不服處分，可以',INK),('提起訴願',RED)]),
      (S[7],E[7]+.4,[('自治條例',INK),('找議會',RED),('，不服處分',INK),('提訴願',RED)]),
      (S[8],TOTAL,[('免費測會考卡在哪',RED),('，連結在主頁',INK)])]
OPTS=[('(A)','臺北市採行正向誘因，處理違規'),('(B)','若需修正，應由立法院三讀通過'),
      ('(C)','違規受罰者若不服處分，可提起訴願'),('(D)','政府透過刑事處罰，預防選舉犯罪')]
OPT_Y=[Y1-170,Y1-0,Y1+170,Y1+340]
def frame(t):
    v=V(t)
    base=Image.new('RGB',(W*SS,H*SS),CREAM); d=ImageDraw.Draw(base,'RGBA')
    for k in range(-20,160):
        y=k*110; a=v.p(-2000,y); b=v.p(4000,y)
        if -50<a[1]<H*SS+50: d.line([a,b],fill=RULE,width=max(1,int(v.L(2))))
    mx=v.p(90,0)[0]; d.line([(mx,0),(mx,H*SS)],fill=(232,150,150),width=max(1,int(v.L(3))))
    def A(c,al): return c+(int(255*cl(al)),)
    def txt(x,y,s,size,fill,w=900,anchor='mm',alpha=1.,sc=1.):
        if alpha<=0 or sc<=0: return
        c=fill+(int(255*cl(alpha)),)
        if w=='H': d.text(v.p(x,y),s,font=F(v.L(size*sc),w),fill=c,anchor=anchor,stroke_width=max(1,int(v.L(size*sc/45))),stroke_fill=c)
        else: d.text(v.p(x,y),s,font=F(v.L(size*sc),w),fill=c,anchor=anchor)
    def tw(s,size,w=900): return F(size,w).getlength(s)
    def wline(pts,p,fill,width):
        if p<=0: return
        tot=sum(math.dist(a,b) for a,b in zip(pts,pts[1:])); goal=tot*cl(p); out=[pts[0]]; acc=0
        for a,b in zip(pts,pts[1:]):
            l=math.dist(a,b)
            if l==0: continue
            if acc+l<=goal: out.append(b); acc+=l
            else:
                r=(goal-acc)/l; out.append((a[0]+(b[0]-a[0])*r,a[1]+(b[1]-a[1])*r)); break
        sp=[v.p(*q) for q in out]
        if len(sp)>1: d.line(sp,fill=fill,width=max(1,int(v.L(width))),joint='curve')
    def ring(x,y,r,fill,alpha,width=4):
        if alpha<=0 or r<=0: return
        c=v.p(x,y); R=v.L(r)
        d.ellipse((c[0]-R,c[1]-R,c[0]+R,c[1]+R),outline=fill+(int(255*alpha),),width=max(1,int(v.L(width))))
    def oval(x,y,rx,ry,p,fill,w=7):
        pts=[(x+rx*math.cos(math.radians(-100+380*i/60)),y+ry*math.sin(math.radians(-100+380*i/60))) for i in range(61)]
        wline(pts,eout(p),fill,w)
    def cross(x,y,r,p,fill=RED,w=10):
        wline([(x-r,y-r*.7),(x+r,y+r*.7)],seg(p,0,.5),fill,w); wline([(x+r,y-r*.7),(x-r,y+r*.7)],seg(p,.5,1),fill,w)
    def strike(x0,x1,y,p,fill=RED,w=7):
        wline([(x0,y+4),(x1,y-4)],p,fill,w)
    def arrow(x0,y0,x1,y1,p,fill=INK,w=6):
        wline([(x0,y0),(x1,y1)],seg(p,0,.8),fill,w)
        if p>=.8:
            ang=math.atan2(y1-y0,x1-x0); al=seg(p,.8,1)
            for s in (-1,1):
                a2=ang+math.pi+s*.5; wline([(x1,y1),(x1+28*math.cos(a2),y1+28*math.sin(a2))],al,fill,w)
    def rect(x0,y0,x1,y1,fill,outline=None,w=4,r=0):
        a=v.p(x0,y0); b=v.p(x1,y1)
        if b[0]<a[0]+1 or b[1]<a[1]+1: return
        d.rounded_rectangle([a,b],radius=v.L(r),fill=fill,outline=outline,width=max(1,int(v.L(w))) if outline else 0)
    def card(x0,y0,x1,y1,al,edge=INK,w=4,sc=1.):
        cx,cy=(x0+x1)/2,(y0+y1)/2
        rect(cx-(cx-x0)*sc,cy-(cy-y0)*sc,cx+(x1-cx)*sc,cy+(y1-cy)*sc,(255,255,255,int(255*al)),edge+(int(255*al),),w,20)
    def sprite(n,x,yb,h,alpha=1.,sc=1.,rot=0.):
        if alpha<=0 or sc<=0: return
        hh=v.L(h*sc); im=SPR(n,hh,rot)
        if alpha<1:
            a=im.getchannel('A').point(lambda q:int(q*alpha)); im=im.copy(); im.putalpha(a)
        px,py=v.p(x,yb); base.paste(im,(int(px-im.width/2),int(py-im.height)),im)
    # ===== H 選舉時事鉤子（v4）：選舉剛結束（謝票）→ 競選看板 → 誰在管？
    # 謝票畫面是程式手繪的通用人形，不用任何照片；布條只寫「感謝支持」，沒有政黨顏色、旗子、名字
    ah=1-seg(t,H1,S[0]+.2)
    txt(540,YH-610,'選舉剛結束',110,INK,'H',alpha=ah)
    # v6：兩張使用者用 Gemini 生的圖。「選舉剛結束」= 謝票圖（布條上的「感謝支持」是程式寫的）；
    #     「街上的競選看板」= 換成街景看板圖，紅筆圈看板；「到底誰在管？」= 紅字＋小宇
    z=1+.05*eio(seg(t,0,H1)); IW=900*z; IH=IW*864/1152; cx,cy=540,YH-150
    def put(fn,al,sc=1.,label=None):
        if al<=0: return
        w,h=IW*sc,IH*sc; a0=v.p(cx-w/2,cy-h/2); a1=v.p(cx+w/2,cy+h/2)
        k=(fn,int(a1[0]-a0[0]),int(a1[1]-a0[1]))
        if k not in _hic:
            if len(_hic)>12: _hic.clear()
            _hic[k]=STK(fn,label).resize(k[1:],Image.LANCZOS)
        im=_hic[k]
        if al<1:
            im=im.copy(); im.putalpha(im.getchannel('A').point(lambda q:int(q*al)))
        base.paste(im,(int(a0[0]),int(a0[1])),im)
    pb=seg(t,P1-.2,P1+.15)
    put('hook_thanks_gemini.jpg',ah*(1-seg(t,P1-.2,P1)),label='感謝支持')
    put('hook_billboard_gemini.jpg',ah*eout(pb),sc=back(pb))
    # 看板在圖上的位置（圖座標 683,530）
    bx=cx-IW/2+683*IW/1152; by=cy-IH/2+530*IW/1152
    oval(bx,by,175*IW/1152,150*IW/1152,seg(t,P1+.3,P1+.9)*(1 if ah>0 else 0),RED,8)
    pq=seg(t,P2-.1,P2+.25)
    txt(470,YH+360,'誰在管？',160,RED,'H',alpha=eout(pq)*ah,sc=back(pq))
    oval(470,YH+360,300,100,seg(t,P2+.35,P2+.95)*(1 if ah>0 else 0),RED,6)
    sprite('xy_think',880,YH+520,240,eout(seg(t,P2,P2+.3))*ah,back(seg(t,P2,P2+.3)),rot=3*math.sin(t*3))
    # ===== S0 hook
    a0=1-seg(t,E[0]+.1,S[1])
    txt(540,Y0-560,'115 會考社會',54,GREY,800,alpha=eout(seg(t,T0,T0+.3))*a0)
    txt(540,Y0-380,'看似常識題',190,INK,'H',alpha=eout(seg(t,T0+.2,T0+.6))*a0,sc=back(seg(t,T0+.2,T0+.6)))
    sw=E[0]-1.7
    sprite('xy_smile',540,Y0+280,480,eout(seg(t,T0+.4,T0+.8))*(1-seg(t,sw,sw+.15))*a0,back(seg(t,T0+.4,T0+.8)),rot=2*math.sin(t*4))
    sprite('xy_wow',540,Y0+280,480,eout(seg(t,sw,sw+.2))*a0,1)
    txt(540,Y0+470,'超過四成選錯',160,RED,'H',alpha=eout(seg(t,sw,sw+.4))*a0,sc=back(seg(t,sw,sw+.4)))
    wline([(130,Y0+570),(950,Y0+570)],seg(t,sw+.5,sw+.9),RED,9)
    # ===== S1 題目＋選項＋倒數
    tq=S[1]; qa=eout(seg(t,tq-.3,tq))
    card(60,Y1-680,1020,Y1-320,qa)
    for i,s in enumerate(['臺北市制定《競選廣告物管理自治條例》，','違規者處以罰鍰，並限期移除廣告。','關於這條法規，下列何者最適當？']):
        txt(540,Y1-610+i*105,s,44,INK if i<2 else RED,800,alpha=eout(seg(t,tq-.2+i*.25,tq+.2+i*.25)))
    for i,((lt,lab),y) in enumerate(zip(OPTS,OPT_Y)):
        p=seg(t,tq+1.2+i*.45,tq+1.6+i*.45)
        if p<=0: continue
        al=eout(p); sc=back(p)
        card(60,y-68,1020,y+68,al,sc=sc)
        txt(98,y,lt,46,RED,900,'lm',alpha=al,sc=sc)
        txt(185,y,lab,42,INK,800,'lm',alpha=al,sc=sc)
    sprite('xy_think',190,Y1+700,240,eout(seg(t,S[2],S[2]+.3)),back(seg(t,S[2],S[2]+.3)),rot=3*math.sin(t*3))
    for k,n in enumerate('321'):
        t0=E[2]+.05+k*.68
        p=seg(t,t0,t0+.25); q=1-seg(t,t0+.6,t0+.75)
        if p>0 and q>0:
            txt(620,Y1+580,n,200,RED,'H',alpha=min(eout(p),q),sc=back(p))
            ring(620,Y1+580,75+45*eout(seg(t,t0,t0+.7)),RED,q*.7,6)
    # ===== S2 罰鍰＝處罰 → 刪 A、D
    t3=S[3]
    txt(540,Y2-600,'罰鍰',200,INK,'H',alpha=eout(seg(t,t3-.5,t3-.15)),sc=back(seg(t,t3-.5,t3-.15)))
    txt(540,Y2-450,'（就是罰錢）',44,GREY,700,alpha=eout(seg(t,t3-.3,t3)))
    # 對旁白：「這是處罰」+0、「不是獎勵」+1.06、「也不是刑罰」+1.86、「A 跟 D 先刪掉」+3.0
    txt(540,Y2-320,'＝ 處罰',130,RED,'H',alpha=eout(seg(t,t3,t3+.3)),sc=back(seg(t,t3,t3+.3)))
    for i,(x,lt,lab,why,tw_) in enumerate([(290,'(A)','正向誘因','不是獎勵',t3+1.0),(790,'(D)','刑事處罰','不是刑罰',t3+1.8)]):
        al=eout(seg(t,t3+.4,t3+.7))
        card(x-225,Y2-150,x+225,Y2+150,al)
        txt(x,Y2-80,lt,56,RED,900,alpha=al)
        txt(x,Y2+10,lab,58,INK,900,alpha=al)
        txt(x,Y2+250,why,90,RED,'H',alpha=eout(seg(t,tw_,tw_+.3)),sc=back(seg(t,tw_,tw_+.3)))
        cross(x,Y2-30,150,seg(t,t3+2.95+i*.35,t3+3.35+i*.35))
    txt(540,Y2+470,'罰鍰是行政罰',70,INK,'H',alpha=eout(seg(t,t3+2.2,t3+2.5)))
    # ===== S3 B 陷阱：立法院 vs 臺北市議會
    t4=S[4]; t5=S[5]
    ba=eout(seg(t,t4-.4,t4))
    card(80,Y3-640,1000,Y3-330,ba,RED,5)
    txt(540,Y3-555,'(B) 若需修正，應由立法院三讀通過',44,INK,800,alpha=ba)
    pc=eout(seg(t,t4+.3,t4+1.0))
    txt(540,Y3-430,f'{31.87*pc:.2f}% 的考生選這個',64,RED,900,alpha=min(ba,pc*3))
    _bs='(B) 若需修正，應由立法院三讀通過'; _x0=540-tw(_bs,44,800)/2; _i=_bs.index('立法院')
    strike(_x0+tw(_bs[:_i],44,800)-6,_x0+tw(_bs[:_i+5],44,800)+6,Y3-555,seg(t,t5+1.6,t5+2.1))
    sprite('xy_wow',930,Y3-130,200,eout(seg(t,t4+.9,t4+1.2)),back(seg(t,t4+.9,t4+1.2)))
    # 兩欄：中央 vs 地方
    ca=eout(seg(t,t5-.3,t5+.1))
    txt(290,Y3-80,'中央',52,GREY,800,alpha=ca); txt(790,Y3-80,'地方',52,GREY,800,alpha=ca)
    card(110,Y3-20,470,Y3+120,ca); txt(290,Y3+50,'法律',70,INK,'H',alpha=ca)
    card(610,Y3-20,970,Y3+120,ca,RED,5); txt(790,Y3+50,'自治條例',70,RED,'H',alpha=ca)
    arrow(290,Y3+140,290,Y3+300,seg(t,t5+.2,t5+.7),GREY); arrow(790,Y3+140,790,Y3+300,seg(t,t5+.4,t5+.9),RED)
    txt(290,Y3+380,'立法院',80,GREY,'H',alpha=eout(seg(t,t5+.5,t5+.8)))
    txt(790,Y3+380,'臺北市議會',80,RED,'H',alpha=eout(seg(t,t5+.7,t5+1.0)),sc=back(seg(t,t5+.7,t5+1.0)))
    oval(790,Y3+380,230,72,seg(t,t5+1.1,t5+1.7),RED,7)
    txt(540,Y3+560,'訂、改都歸它',72,RED,'H',alpha=eout(seg(t,t5+1.6,t5+1.9)))
    # ===== S4 揭曉
    t6=S[6]; ab=eout(seg(t,t6-.2,t6+.2))
    card(120,Y4-640,960,Y4-400,ab,GREEN,6,sc=back(seg(t,t6-.2,t6+.2)))
    txt(540,Y4-520,'答案 (C) 訴願',130,GREEN,'H',alpha=ab,sc=back(seg(t,t6-.2,t6+.2)))
    FL=[('被罰鍰',Y4-200),('不服處分',Y4+20),('提起訴願',Y4+240)]
    for i,(s,y) in enumerate(FL):
        tt=t6+.9+i*.7; al=eout(seg(t,tt,tt+.3))
        col=GREEN if i==2 else INK
        card(310,y-75,770,y+75,al,col,5 if i==2 else 4)
        txt(540,y,s,70,col,'H',alpha=al,sc=back(seg(t,tt,tt+.3)))
        if i<2: arrow(540,y+85,540,y+135,seg(t,tt+.35,tt+.65),INK)
    txt(540,Y4+400,'（向上級機關申請重新審查）',40,GREY,700,alpha=eout(seg(t,t6+2.6,t6+2.9)))
    sprite('xy_smile',900,Y4+560,220,eout(seg(t,t6+.4,t6+.7)),back(seg(t,t6+.4,t6+.7)),rot=3*math.sin(t*4))
    # ===== S5 紅筆一招＋CTA
    t7=S[7]; t8=S[8]
    txt(540,Y5-640,'紅筆一招',64,RED,900,alpha=eout(seg(t,t7-.2,t7+.2)))
    txt(540,Y5-480,'自治條例 → 找議會',104,INK,'H',alpha=eout(seg(t,t7+.2,t7+.5)),sc=back(seg(t,t7+.2,t7+.5)))
    txt(540,Y5-300,'不服處分 → 提訴願',104,RED,'H',alpha=eout(seg(t,t7+2.0,t7+2.3)),sc=back(seg(t,t7+2.0,t7+2.3)))
    wline([(150,Y5-200),(930,Y5-200)],seg(t,t7+2.6,t7+3.1),RED,8)
    sprite('xy_smile',200,Y5+420,320,eout(seg(t,t8-.3,t8)),back(seg(t,t8-.3,t8)),rot=4*math.sin(t*5))
    txt(650,Y5+120,'免費測會考卡在哪',62,INK,900,alpha=eout(seg(t,t8,t8+.3)))
    txt(650,Y5+230,'連結在主頁',62,RED,900,alpha=eout(seg(t,t8+.4,t8+.7)))
    oval(650,Y5+230,230,66,seg(t,t8+.8,t8+1.5),RED,6)
    # 合成：標題、字幕、出處
    d=ImageDraw.Draw(base,'RGBA')
    d.rectangle((0,0,W*SS,150*SS),fill=CREAM+(255,)); d.line((60*SS,150*SS,W*SS-60*SS,150*SS),fill=RULE,width=2*SS)
    d.text((W*SS/2,82*SS),'這題錯在哪？',font=F(66*SS,900),fill=INK,anchor='mm')
    d.rectangle((0,1620*SS,W*SS,H*SS),fill=CREAM+(255,))
    for j,(a,b,parts) in enumerate(SUBS):
        if j+1<len(SUBS): b=min(b,SUBS[j+1][0])
        if a<=t<b:
            p=1.0 if j==0 or SUBS[j-1][1]>=a else eout(seg(t,a,a+.2)); q=1.0 if j+1<len(SUBS) else 1-seg(t,b-.15,b)
            f=F(52*SS,800); tw_=sum(f.getlength(s) for s,_ in parts)
            x=W*SS/2-tw_/2; y=1720*SS
            for s,c in parts:
                d.text((x,y),s,font=f,fill=c+(int(255*min(p,q)),),anchor='lm'); x+=f.getlength(s)
    d.text((W*SS-40*SS,1880*SS),'改編自 115 會考社會第 36 題',font=F(26*SS,500),fill=GREY,anchor='rm')
    return base.resize((W,H),Image.LANCZOS)
def check_widths():
    from PIL import ImageFont as _F
    bad=[]
    for a,b,parts in SUBS:
        w=sum(F(52,800).getlength(s) for s,_ in parts)
        if w>1000: bad.append(('sub',''.join(s for s,_ in parts),int(w)))
    for lt,lab in OPTS:
        w=185+F(42,800).getlength(lab)
        if w>1000: bad.append(('opt',lab,int(w)))
    return bad
if __name__=='__main__':
    if sys.argv[1]=='check': print(check_widths() or 'ok'); sys.exit()
    if sys.argv[1]=='pv':
        ts=[float(x) for x in sys.argv[2].split(',')]
        ims=[frame(x).resize((360,640)) for x in ts]
        cols=min(6,len(ims)); rows=(len(ims)+cols-1)//cols
        sheet=Image.new('RGB',(360*cols,640*rows),'white')
        for i,im in enumerate(ims): sheet.paste(im,(360*(i%cols),640*(i//cols)))
        sheet.save(sys.argv[3])
    elif sys.argv[1]=='still':
        frame(float(sys.argv[2])).save(sys.argv[3],quality=92)
    else:
        out=sys.argv[2]
        p=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-preset','medium',out],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
        for i in range(int(TOTAL*FPS)): p.stdin.write(frame(i/FPS).tobytes())
        p.stdin.close(); p.wait()
