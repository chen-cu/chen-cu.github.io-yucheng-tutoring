# 老師的紅筆 試用版 Reel：115 會考社會第 14 題（繼父＝姻親）
# 四項改法：筆記紙紋理與橫線鋪滿四邊、題目卡放大、題目 0 秒就在畫面上、約 16 秒揭曉、總長約 26 秒
# 用法：python3 render_soc14.py pv 0,1.5,5,8,12,17,21,24 sheet.jpg
#       python3 render_soc14.py still 5.5 cover.jpg
#       python3 render_soc14.py mp4 out_noaudio.mp4
import math, subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE=os.path.dirname(os.path.abspath(__file__)); SRC=os.path.dirname(HERE)
REPO=os.path.dirname(os.path.dirname(SRC))
SS=2; W,H,FPS=1080,1920,30
PAPER=(250,247,239); INK=(30,38,58); RED=(204,52,42); GREY=(128,128,128); RULE=(196,206,222); GREEN=(32,140,72)
HAND=os.path.join(REPO,'tools/value-card/reels/no003/stick/web/fonts/AbbrFesFont.ttf')
FD=os.environ.get('NOTO_TC_DIR','/home/user/fonts')
SANS={400:os.path.join(FD,'NotoSansTC-400.ttf'),700:os.path.join(FD,'NotoSansTC-700.ttf'),900:os.path.join(FD,'NotoSansTC-900.ttf')}
SPD=os.path.join(SRC,'xiaoyu')
_sp={n:Image.open(os.path.join(SPD,'sp_'+n+'.png')).convert('RGBA') for n in ['xy_think','xy_wow','xy_smile']}
_spc={}; _f={}
sys.path.insert(0,HERE)
from timing_soc14 import T, TOTAL
S=[a for a,b in T]; E=[b for a,b in T]

def SPR(n,h,rot=0.):
    k=(n,int(h),round(rot,1))
    if k not in _spc:
        im=_sp[n]; w=max(1,int(im.width*h/im.height)); r=im.resize((w,max(1,int(h))),Image.LANCZOS)
        if abs(rot)>0.05: r=r.rotate(rot,resample=Image.BICUBIC,expand=True)
        if len(_spc)>400: _spc.clear()
        _spc[k]=r
    return _spc[k]
def F(size,w=700):
    k=(max(6,int(size)),w)
    if k not in _f:
        _f[k]=ImageFont.truetype(HAND,k[0],layout_engine=ImageFont.Layout.BASIC) if w=='H' else ImageFont.truetype(SANS[w],k[0])
    return _f[k]
def cl(x): return max(0.,min(1.,x))
def seg(t,a,b): return cl((t-a)/(b-a))
def eio(x): x=cl(x); return x*x*x*(x*(6*x-15)+10)
def eout(x): x=cl(x); return 1-(1-x)**3
def back(x): x=cl(x); c=1.6; return 1+(c+1)*(x-1)**3+c*(x-1)**2

# ---------- 紙：紋理＋橫線＋紅邊線，鋪滿四邊（無平塗邊框）
def make_paper():
    rng=np.random.default_rng(14)
    w,h=W*SS,H*SS
    base=np.ones((h,w,3),np.float32)*np.array(PAPER,np.float32)
    # 細顆粒＋低頻斑駁
    fine=rng.normal(0,4.0,(h,w,1)).astype(np.float32)
    low=rng.normal(0,1,(h//64+2,w//64+2)).astype(np.float32)
    low=np.array(Image.fromarray(((low-low.min())/(np.ptp(low)+1e-6)*255).astype(np.uint8)).resize((w,h),Image.BICUBIC),np.float32)[...,None]/255.
    base=base+fine+(low-0.5)*10
    # 紙纖維：細長淡線
    img=Image.fromarray(np.clip(base,0,255).astype(np.uint8))
    d=ImageDraw.Draw(img,'RGBA')
    for _ in range(900):
        x=rng.uniform(0,w); y=rng.uniform(0,h); L=rng.uniform(10,40)*SS; a=rng.uniform(0,math.pi)
        d.line([(x,y),(x+L*math.cos(a),y+L*math.sin(a))],fill=(150,140,120,int(rng.uniform(10,26))),width=1)
    # 橫線：從最上到最下、左右到邊
    for y in range(64,H+96,96):
        d.line([(0,y*SS),(w,y*SS)],fill=RULE+(255,),width=2*SS)
    # 紅邊線（雙線）
    for x in (86,94):
        d.line([(x*SS,0),(x*SS,h)],fill=(226,130,130,200),width=2*SS)
    # 輕微暗角，讓邊緣有紙的立體感
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    r=np.sqrt(((xx-w/2)/(w/2))**2+((yy-h/2)/(h/2))**2)
    vig=1-0.07*np.clip(r-0.55,0,1)**1.5
    arr=np.array(img,np.float32)*vig[...,None]
    return Image.fromarray(np.clip(arr,0,255).astype(np.uint8))
PAPER_IMG=None

SUBS=[(S[0],E[0]+.25,[('媽媽再婚，繼父在法律上算你的',INK),('什麼親？',RED)]),
      (S[1],E[1]+.25,[('這題',INK),('將近四成',RED),('考生答錯',INK)]),
      (S[2],S[3]-.05,[('先想',INK),('三秒',RED)]),
      (S[3],S[3]+2.05,[('很多人選 D：',INK),('直系血親',RED)]),
      (S[3]+2.05,E[3]+.3,[('但直系血親要',INK),('有血緣',RED),('，或',INK),('被收養',RED)]),
      (S[4],S[4]+1.95,[('答案是 A：',INK),('姻親',GREEN)]),
      (S[4]+1.95,E[4]+.3,[('繼父是媽媽的',INK),('配偶',GREEN)]),
      (S[5],E[5]+.3,[('沒血緣、沒收養，就',INK),('不是血親',RED)]),
      (S[6],TOTAL,[('免費測會考卡在哪',RED),('，連結在主頁',INK)])]
OPTS=[('A','姻親'),('B','配偶'),('C','旁系血親'),('D','直系血親')]
OPT_BOX=[(50,700,530,900),(550,700,1030,900),(50,930,530,1130),(550,930,1030,1130)]

def frame(t):
    global PAPER_IMG
    if PAPER_IMG is None: PAPER_IMG=make_paper()
    base=PAPER_IMG.copy(); d=ImageDraw.Draw(base,'RGBA')
    def P(x,y): return (x*SS,y*SS)
    def txt(x,y,s,size,fill,w=700,anchor='mm',alpha=1.,sc=1.):
        if alpha<=0 or sc<=0: return
        c=fill+(int(255*cl(alpha)),)
        f=F(size*sc*SS,w)
        if w=='H': d.text(P(x,y),s,font=f,fill=c,anchor=anchor,stroke_width=max(1,int(size*sc*SS/45)),stroke_fill=c)
        else: d.text(P(x,y),s,font=f,fill=c,anchor=anchor)
    def mtxt(x,y,parts,size,w='H',alpha=1.,sc=1.):
        # 多色一行，置中
        if alpha<=0: return
        f=F(size*sc*SS,w); tot=sum(f.getlength(s) for s,_ in parts); xx=x*SS-tot/2
        for s,c in parts:
            cc=c+(int(255*cl(alpha)),)
            if w=='H': d.text((xx,y*SS),s,font=f,fill=cc,anchor='lm',stroke_width=max(1,int(size*sc*SS/45)),stroke_fill=cc)
            else: d.text((xx,y*SS),s,font=f,fill=cc,anchor='lm')
            xx+=f.getlength(s)
    def wline(pts,p,fill,width,dash=None):
        if p<=0: return
        tot=sum(math.dist(a,b) for a,b in zip(pts,pts[1:])); goal=tot*cl(p); out=[pts[0]]; acc=0
        for a,b in zip(pts,pts[1:]):
            l=math.dist(a,b)
            if l==0: continue
            if acc+l<=goal: out.append(b); acc+=l
            else:
                r=(goal-acc)/l; out.append((a[0]+(b[0]-a[0])*r,a[1]+(b[1]-a[1])*r)); break
        sp=[P(*q) for q in out]
        if len(sp)<2: return
        if dash:
            on,off=dash
            for a,b in zip(sp,sp[1:]):
                L=math.dist(a,b); k=0.
                while k<L:
                    e=min(L,k+on*SS); r0=k/L; r1=e/L
                    d.line([(a[0]+(b[0]-a[0])*r0,a[1]+(b[1]-a[1])*r0),(a[0]+(b[0]-a[0])*r1,a[1]+(b[1]-a[1])*r1)],fill=fill,width=int(width*SS))
                    k=e+off*SS
        else: d.line(sp,fill=fill,width=int(width*SS),joint='curve')
    def ring(x,y,r,fill,alpha,width=5):
        if alpha<=0 or r<=0: return
        c=P(x,y); R=r*SS
        d.ellipse((c[0]-R,c[1]-R,c[0]+R,c[1]+R),outline=fill+(int(255*alpha),),width=int(width*SS))
    def oval(x,y,rx,ry,p,fill,w=7):
        pts=[(x+rx*math.cos(math.radians(-100+380*i/60)),y+ry*math.sin(math.radians(-100+380*i/60))) for i in range(61)]
        wline(pts,eout(p),fill,w)
    def cross(x,y,r,p,fill=RED,w=10):
        wline([(x-r,y-r*.8),(x+r,y+r*.8)],seg(p,0,.5),fill,w); wline([(x+r,y-r*.8),(x-r,y+r*.8)],seg(p,.5,1),fill,w)
    def card(x0,y0,x1,y1,al,edge=INK,w=4,sc=1.,dy=0,fill=(255,255,255)):
        if al<=0 or sc<=0: return
        cx,cy=(x0+x1)/2,(y0+y1)/2+dy
        a=P(cx-(cx-x0)*sc,cy-(cy-(y0+dy))*sc); b=P(cx+(x1-cx)*sc,cy+((y1+dy)-cy)*sc)
        sh=(a[0]+6*SS,a[1]+8*SS); shb=(b[0]+6*SS,b[1]+8*SS)
        d.rounded_rectangle([sh,shb],radius=22*SS,fill=(60,50,30,int(28*al)))
        d.rounded_rectangle([a,b],radius=22*SS,fill=fill+(int(255*al),),outline=edge+(int(255*al),),width=int(w*SS))
    def sprite(n,x,yb,h,alpha=1.,sc=1.,rot=0.):
        if alpha<=0 or sc<=0: return
        im=SPR(n,h*sc*SS,rot)
        if alpha<1:
            a=im.getchannel('A').point(lambda q:int(q*alpha)); im=im.copy(); im.putalpha(a)
        px,py=P(x,yb); base.paste(im,(int(px-im.width/2),int(py-im.height)),im)

    # 小標
    txt(540,112,'老師的紅筆｜這題錯在哪？',40,GREY,700)

    # ===== 題目場景（0 秒就在畫面上，到揭曉前往上滑出）
    out=eio(seg(t,S[4]-.35,S[4]+.05)); qa=1-out; dy=-90*out
    if qa>0:
        p=seg(t,-.12,.18)
        card(40,176,1040,650,qa*eout(p),INK,4,sc=.94+.06*eout(p),dy=dy)
        txt(540,232+dy,'115 會考社會 第 14 題',34,GREY,700,alpha=qa*eout(p))
        mtxt(540,352+dy,[('媽媽再婚，繼父',INK)],96,'H',alpha=qa*eout(p))
        mtxt(540,480+dy,[('在法律上算你的',INK),('什麼親？',RED)],96,'H',alpha=qa*eout(p))
        txt(540,588+dy,'（繼父沒辦過收養等法律手續）',38,GREY,700,alpha=qa*eout(seg(t,.3,.6)))
        for i,((lt,lab),(x0,y0,x1,y1)) in enumerate(zip(OPTS,OPT_BOX)):
            pp=seg(t,.45+i*.18,.75+i*.18)
            if pp<=0: continue
            al=eout(pp)*qa; sc=back(pp)
            # D 在 L4 被打叉後變淡
            dim=1-.55*seg(t,S[3]+5.3,S[3]+5.6) if lt=='D' else 1
            card(x0,y0,x1,y1,al,INK,4,sc=sc,dy=dy)
            txt(x0+62,(y0+y1)/2+dy,lt,60,RED,900,alpha=al*dim,sc=sc)
            txt((x0+x1)/2+30,(y0+y1)/2+dy,lab,84 if len(lab)<=2 else 76,INK,'H',alpha=al*dim,sc=sc)
        # L4：圈 D、20.88%
        x0,y0,x1,y1=OPT_BOX[3]; cx,cy=(x0+x1)/2,(y0+y1)/2+dy
        oval(cx,cy,262,118,seg(t,S[3]+.15,S[3]+.8),RED+(int(255*qa),),8)
        txt(cx,y1+60+dy,'20.88% 的考生選這個',40,RED,900,alpha=qa*eout(seg(t,S[3]+.6,S[3]+.9)))
        cross(cx,cy,120,seg(t,S[3]+5.2,S[3]+5.6),RED+(int(255*qa),),11)

    # ===== L2 數據章（3.8–6.4）
    sa=eout(seg(t,S[1]-.05,S[1]+.25))*(1-seg(t,S[2]-.05,S[2]+.2))
    if sa>0:
        txt(470,1262,'將近 4 成答錯',104,RED,'H',alpha=sa,sc=back(seg(t,S[1]-.05,S[1]+.3)))
        wline([(170,1322),(770,1316)],seg(t,S[1]+.35,S[1]+.7),RED+(int(255*sa),),8)
        mtxt(470,1392,[('連 A 級考生也有 ',INK),('16%',RED),(' 選 D',INK)],46,700,alpha=sa*eout(seg(t,S[1]+.9,S[1]+1.2)))
        sprite('xy_wow',935,1450,250,sa*eout(seg(t,S[1]+.2,S[1]+.45)),back(seg(t,S[1]+.2,S[1]+.45)))
    # ===== L3 倒數
    ca=1-seg(t,S[3]-.1,S[3]+.15)
    if t>=S[2]-.1 and ca>0:
        sprite('xy_think',935,1450,250,ca*eout(seg(t,S[2]-.1,S[2]+.2)),back(seg(t,S[2]-.1,S[2]+.2)),rot=3*math.sin(t*3))
        txt(470,1290,'先想三秒',72,INK,'H',alpha=ca*eout(seg(t,S[2],S[2]+.25))*(1-seg(t,E[2]-.1,E[2]+.02)))
        for k,n in enumerate('321'):
            t0=E[2]+.05+k*.68
            p=seg(t,t0,t0+.22); q=1-seg(t,t0+.58,t0+.7)
            if p>0 and q>0:
                txt(470,1300,n,190,RED,'H',alpha=min(eout(p),q),sc=back(p))
                ring(470,1300,80+40*eout(seg(t,t0,t0+.66)),RED,q*.7,6)
    # ===== L4 直系血親檢查表
    la=eout(seg(t,S[3]+1.9,S[3]+2.2))*(1-out)
    if la>0:
        txt(540,1252,'直系血親，要符合其中一個：',44,INK,700,alpha=la)
        for i,(lab,tt) in enumerate([('有血緣？',S[3]+3.1),('被收養？',S[3]+4.2)]):
            x=300+i*480
            al=eout(seg(t,tt-.5,tt-.2))*(1-out)
            card(x-200,1296,x+200,1416,al,INK,4)
            txt(x-40,1356,lab,64,INK,'H',alpha=al)
            cross(x+130,1356,34,seg(t,tt+.25,tt+.6),RED+(int(255*(1-out)),),9)
    # ===== 揭曉
    t5=S[4]; ra=eout(seg(t,t5-.1,t5+.25))
    if ra>0:
        sc=back(seg(t,t5-.1,t5+.3))
        card(130,190,950,370,ra,GREEN,6,sc=sc,fill=(240,250,242))
        mtxt(540,282,[('答案 ',GREEN),('(A) 姻親',GREEN)],112,'H',alpha=ra,sc=sc)
        # 家庭圖
        N={'媽媽':(260,560),'繼父':(820,560),'你':(540,930)}
        LBL=[('媽媽','你','直系血親',INK,None,t5+1.0),('媽媽','繼父','配偶',INK,None,t5+2.3),('繼父','你','姻親',GREEN,(22,16),t5+2.9)]
        for a,b,lab,col,dash,tt in LBL:
            (x0,y0),(x1,y1)=N[a],N[b]
            p=seg(t,tt,tt+.5)
            wline([(x0,y0),(x1,y1)],eout(p),col+(255,),7 if col==GREEN else 5,dash)
            mx,my=(x0+x1)/2,(y0+y1)/2
            off={'直系血親':(-150,0),'配偶':(0,-64),'姻親':(140,0)}[lab]
            al=eout(seg(t,tt+.3,tt+.6))
            if al>0:
                f=F(58*SS,'H'); tw=f.getlength(lab)/SS
                bx,by=mx+off[0],my+off[1]
                d.rounded_rectangle([P(bx-tw/2-18,by-40),P(bx+tw/2+18,by+40)],radius=14*SS,fill=(250,247,239,int(235*al)))
                txt(bx,by,lab,58,col,'H',alpha=al)
                if lab=='姻親': oval(bx,by,tw/2+40,62,seg(t,tt+.6,tt+1.2),RED,7)
        for i,(k,(x,y)) in enumerate(N.items()):
            al=eout(seg(t,t5+.45+i*.15,t5+.75+i*.15))
            card(x-120,y-70,x+120,y+70,al,RED if k=='你' else INK,5 if k=='你' else 4,sc=back(seg(t,t5+.45+i*.15,t5+.75+i*.15)))
            txt(x,y,k,76,RED if k=='你' else INK,'H',alpha=al)
        sprite('xy_smile',935,1060,220,eout(seg(t,t5+.5,t5+.8)),back(seg(t,t5+.5,t5+.8)),rot=3*math.sin(t*4))
    # ===== 紅筆一招
    t6=S[5]; pa=1-seg(t,S[6]-.15,S[6]+.15)
    if t>=t6-.2 and pa>0:
        txt(540,1108,'紅筆一招',52,RED,900,alpha=pa*eout(seg(t,t6-.2,t6+.1)))
        mtxt(540,1214,[('沒血緣、沒收養',INK)],92,'H',alpha=pa*eout(seg(t,t6+.05,t6+.35)),sc=back(seg(t,t6+.05,t6+.35)))
        mtxt(540,1328,[('→ 不是血親',RED)],92,'H',alpha=pa*eout(seg(t,t6+1.3,t6+1.6)),sc=back(seg(t,t6+1.3,t6+1.6)))
        wline([(260,1392),(820,1386)],seg(t,t6+1.7,t6+2.1),RED+(int(255*pa),),8)
    # ===== CTA
    t7=S[6]
    if t>=t7-.2:
        txt(540,1170,'免費測會考卡在哪',70,INK,900,alpha=eout(seg(t,t7,t7+.3)))
        txt(540,1300,'連結在主頁',76,RED,900,alpha=eout(seg(t,t7+.5,t7+.8)),sc=back(seg(t,t7+.5,t7+.8)))
        oval(540,1300,230,70,seg(t,t7+.9,t7+1.5),RED,7)

    # ===== 字幕：螢光筆底（半透明，不是平塗框）
    for j,(a,b,parts) in enumerate(SUBS):
        if j+1<len(SUBS): b=min(b,SUBS[j+1][0])
        if a<=t<b:
            q=1.0 if j+1<len(SUBS) else 1-seg(t,b-.15,b)
            f=F(52*SS,700); tw=sum(f.getlength(s) for s,_ in parts)
            x=W*SS/2-tw/2; y=1522*SS
            d.polygon([(x-22*SS,y-34*SS),(x+tw+26*SS,y-40*SS),(x+tw+20*SS,y+36*SS),(x-26*SS,y+40*SS)],fill=(255,222,80,int(150*q)))
            for s,c in parts:
                d.text((x,y),s,font=f,fill=c+(int(255*q),),anchor='lm'); x+=f.getlength(s)
    txt(540,1604,'改編自 115 年國中教育會考社會科第 14 題',26,GREY,400)
    return base.resize((W,H),Image.LANCZOS)

def check_widths():
    bad=[]
    for a,b,parts in SUBS:
        w=sum(F(52,700).getlength(s) for s,_ in parts)
        if w>960: bad.append(('sub',''.join(s for s,_ in parts),int(w)))
    for s,sz,lim in [('媽媽再婚，繼父',96,960),('在法律上算你的什麼親？',96,960),('（繼父沒辦過收養等法律手續）',38,960),
                     ('將近 4 成答錯',104,720),('沒血緣、沒收養',92,900),('直系血親，要符合其中一個：',44,960),('免費測會考卡在哪',70,900)]:
        w=F(sz,'H' if sz>=90 else 700).getlength(s)
        if w>lim: bad.append(('txt',s,int(w)))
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
