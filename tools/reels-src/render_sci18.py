# 這題錯在哪 紅筆版：115 會考自然第 18 題（量筒排水法、鉀塊陷阱）選項版
import math, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SS=2; W,H,FPS=1080,1920,30
CREAM=(247,244,236); INK=(30,38,58); RED=(204,52,42); GREY=(140,140,140); BLUE=(40,95,200); RULE=(214,218,226); GREEN=(40,150,80); YEL=(255,236,170)
_f={}
SPD='/mnt/project-files/reels-快速版/自18-角色/去背/'
_sp={n:Image.open(SPD+'sp_'+n+'.png').convert('RGBA') for n in ['xy_think','xy_wow','xy_smile','ob_salt','ob_k','ob_cu','ob_sugar']}
_spc={}
def SPR(n,h,rot=0.):
    k=(n,int(h),round(rot,1))
    if k not in _spc:
        im=_sp[n]; w=max(1,int(im.width*h/im.height)); r=im.resize((w,max(1,int(h))),Image.LANCZOS)
        if abs(rot)>0.05: r=r.rotate(rot,resample=Image.BICUBIC,expand=True)
        if len(_spc)>400: _spc.clear()
        _spc[k]=r
    return _spc[k]
def F(size,w=800):
    k=(max(6,int(size)),w)
    if k not in _f:
        if w=='H': f=ImageFont.truetype('/tmp/dl/AbbrFesFont.ttf',k[0],layout_engine=ImageFont.Layout.BASIC)
        else: f=ImageFont.truetype('/tmp/dl/NotoSansTC.ttf',k[0]); f.set_variation_by_axes([w])
        _f[k]=f
    return _f[k]
def cl(x): return max(0.,min(1.,x))
def seg(t,a,b): return cl((t-a)/(b-a))
def eio(x): x=cl(x); return x*x*x*(x*(6*x-15)+10)
def eout(x): x=cl(x); return 1-(1-x)**3
def back(x): x=cl(x); c=1.6; return 1+(c+1)*(x-1)**3+c*(x-1)**2
import random
sys.path.insert(0,'/mnt/project-files/reels-快速版')
from timing_sci18 import T, TOTAL
WATER=(150,200,240); LILAC=(190,120,230); COPPER=(196,112,60); KGREY=(165,170,178)
S=[a for a,b in T]; E=[b for a,b in T]
Y0,Y1,Y2,Y3,Y4=700,2600,4500,6400,8400
KEYS=[(0,540,Y0,1.0),(E[0],540,Y0,1.0),(S[1],540,Y1,1.0),(11.35,540,Y1,1.0),(S[3],540,Y2,1.0),(E[4],540,Y2,1.0),
      (S[5],540,Y3-150,1.0),(E[5],540,Y3-150,1.0),(S[6],540,Y3+380,1.0),(E[6],540,Y3+380,1.0),(S[7],540,Y4,1.0),(TOTAL,540,Y4,1.0)]
def cam(t):
    for a,b in zip(KEYS,KEYS[1:]):
        if t<=b[0]:
            u=eio((t-a[0])/(b[0]-a[0])) if b[0]>a[0] else 1; return tuple(x+(y-x)*u for x,y in zip(a[1:],b[1:]))
    return KEYS[-1][1:]
class V:
    def __init__(s,t): s.cx,s.cy,s.z=cam(t)
    def p(s,x,y): return ((x-s.cx)*s.z*SS+W*SS/2,(y-s.cy)*s.z*SS+H*SS/2*0.92)
    def L(s,v): return v*s.z*SS
SUBS=[(S[0],E[0]+.4,[('這題看起來送分，卻有',INK),('三成',RED),('考生選錯',INK)]),
      (S[1],E[1]+.4,[('用量筒和水量體積，',INK),('哪個最適合？',RED)]),
      (S[2],S[3]-.1,[('先想',INK),('三秒',RED)]),
      (S[3],E[3]+.4,[('排水法：',INK),('水面升多少',RED),('＝體積',INK)]),
      (S[4],E[4]+.4,[('不能',INK),('溶',RED),('，也不能跟水',INK),('反應',RED)]),
      (S[5],E[5]+.4,[('鹽和糖會溶，很多人選了',INK),('鉀塊',RED)]),
      (S[6],E[6]+.4,[('鉀碰水',INK),('劇烈反應',RED),('，答案是',INK),('銅片',RED)]),
      (S[7],E[7]+.4,[('排水法前先問：',INK),('會溶？會反應？',RED)]),
      (S[8],TOTAL,[('追蹤我們，',INK),('下一題繼續改',RED)])]
rnd=random.Random(7)
SALT=[(-26,-4,.1),(-8,-6,.5),(12,-4,.3),(28,-6,.8),(-16,-20,.6),(4,-22,.2),(20,-20,.9),(-4,-36,.4)]
BUB=[(rnd.uniform(-60,60),rnd.uniform(0,1),rnd.uniform(6,16)) for _ in range(40)]
SPK=[(rnd.uniform(0,360),rnd.uniform(60,150),rnd.uniform(0,.5)) for _ in range(16)]
def frame(t):
    v=V(t)
    base=Image.new('RGB',(W*SS,H*SS),CREAM); d=ImageDraw.Draw(base,'RGBA')
    glow=Image.new('RGBA',(W*SS,H*SS),(0,0,0,0)); g=ImageDraw.Draw(glow)
    for k in range(-20,140):
        y=k*110; a=v.p(-2000,y); b=v.p(4000,y)
        if -50<a[1]<H*SS+50: d.line([a,b],fill=RULE,width=max(1,int(v.L(2))))
    mx=v.p(90,0)[0]; d.line([(mx,0),(mx,H*SS)],fill=(232,150,150),width=max(1,int(v.L(3))))
    def A(c,al): return c+(int(255*cl(al)),)
    def txt(x,y,s,size,fill,w=900,anchor='mm',alpha=1.,sc=1.):
        if alpha<=0 or sc<=0: return
        c=fill+(int(255*cl(alpha)),)
        if w=='H': d.text(v.p(x,y),s,font=F(v.L(size*sc),w),fill=c,anchor=anchor,stroke_width=max(1,int(v.L(size*sc/45))),stroke_fill=c)
        else: d.text(v.p(x,y),s,font=F(v.L(size*sc),w),fill=c,anchor=anchor)
    def wline(pts,p,fill,width,glowit=False):
        if p<=0: return
        tot=sum(math.dist(a,b) for a,b in zip(pts,pts[1:])); goal=tot*cl(p); out=[pts[0]]; acc=0
        for a,b in zip(pts,pts[1:]):
            l=math.dist(a,b)
            if l==0: continue
            if acc+l<=goal: out.append(b); acc+=l
            else:
                r=(goal-acc)/l; out.append((a[0]+(b[0]-a[0])*r,a[1]+(b[1]-a[1])*r)); break
        sp=[v.p(*q) for q in out]
        if len(sp)>1:
            d.line(sp,fill=fill,width=max(1,int(v.L(width))),joint='curve')
            if glowit: g.line(sp,fill=fill[:3]+(110,),width=max(1,int(v.L(width*2.5))))
    def ring(x,y,r,fill,alpha,width=4):
        if alpha<=0 or r<=0: return
        c=v.p(x,y); R=v.L(r)
        d.ellipse((c[0]-R,c[1]-R,c[0]+R,c[1]+R),outline=fill+(int(255*alpha),),width=max(1,int(v.L(width))))
    def pulses(x,y,t0,fill,period=.6,rmax=170,until=99):
        for i in range(12):
            ts=t0+i*period
            if ts>until: break
            u=(t-ts)/1.4
            if 0<u<1: ring(x,y,30+rmax*eout(u),fill,(1-u)*.8,5)
    def oval(x,y,rx,ry,p,fill,w=7):
        pts=[(x+rx*math.cos(math.radians(-100+380*i/60)),y+ry*math.sin(math.radians(-100+380*i/60))) for i in range(61)]
        wline(pts,eout(p),fill,w)
    def cross(x,y,r,p,fill=RED,w=10):
        wline([(x-r,y-r),(x+r,y+r)],seg(p,0,.5),fill,w); wline([(x+r,y-r),(x-r,y+r)],seg(p,.5,1),fill,w)
    def check(x,y,r,p,fill=GREEN,w=11):
        wline([(x-r,y),(x-r*.3,y+r*.7),(x+r,y-r*.8)],p,fill,w)
    def rect(x0,y0,x1,y1,fill,outline=None,w=4,r=0):
        a=v.p(x0,y0); b=v.p(x1,y1)
        if b[0]<a[0]+1 or b[1]<a[1]+1: return
        d.rounded_rectangle([a,b],radius=v.L(r),fill=fill,outline=outline,width=max(1,int(v.L(w))) if outline else 0)
    def poly(pts,fill,outline=INK,w=4):
        sp=[v.p(*q) for q in pts]; d.polygon(sp,fill=fill,outline=outline,width=max(1,int(v.L(w))))
    def circ(x,y,r,fill,outline=None,w=3):
        a=v.p(x-r,y-r); b=v.p(x+r,y+r); d.ellipse([a,b],fill=fill,outline=outline,width=max(1,int(v.L(w))) if outline else 0)
    def sprite(n,x,yb,h,alpha=1.,sc=1.,rot=0.):
        if alpha<=0 or sc<=0: return
        hh=v.L(h*sc); im=SPR(n,hh,rot)
        if alpha<1:
            a=im.getchannel('A').point(lambda q:int(q*alpha)); im=im.copy(); im.putalpha(a)
        px,py=v.p(x,yb); base.paste(im,(int(px-im.width/2),int(py-im.height)),im)
    # --- 物件
    def salt(x,y,sc=1.,alpha=1.,dis=0.,col=(255,255,255)):
        for dx,dy,ph in SALT:
            a=alpha*(1-cl(dis*1.4-ph*.4))
            if a<=0: continue
            yy=y+dy*sc+dis*60*ph*sc; s=8*sc
            rect(x+dx*sc-s,yy-s,x+dx*sc+s,yy+s,A(col,a),A(INK,a),2)
    def spc(n,x,yc,h,alpha=1.,rot=0.):
        if alpha<=0 or h<=1: return
        hh=v.L(h); im=SPR(n,hh,rot)
        if alpha<1:
            a=im.getchannel('A').point(lambda q:int(q*alpha)); im=im.copy(); im.putalpha(a)
        px,py=v.p(x,yc); base.paste(im,(int(px-im.width/2),int(py-im.height/2)),im)
    def salt(x,y,sc=1.,alpha=1.,dis=0.,col=None):
        spc('ob_salt',x,y+dis*30*sc,62*sc*(1-.5*cl(dis)),alpha*(1-cl(dis)))
    def sugar(x,y,sc=1.,alpha=1.,dis=0.):
        spc('ob_sugar',x,y+dis*30*sc,68*sc*(1-.5*cl(dis)),alpha*(1-cl(dis)))
    def kchunk(x,y,sc=1.,alpha=1.,rot=0.):
        spc('ob_k',x,y,58*sc,alpha,math.degrees(rot)%360)
    def copper(x,y,sc=1.,alpha=1.):
        spc('ob_cu',x,y-20*sc,60*sc,alpha)
    def _old_sugar(x,y,sc=1.,alpha=1.,dis=0.):
        for i,(dx,dy) in enumerate(((-30,0),(30,0),(0,-50))):
            a=alpha*(1-cl(dis*1.5-i*.25))
            if a<=0: continue
            s=24*sc; yy=y+dy*sc+dis*50*sc
            rect(x+dx*sc-s,yy-s,x+dx*sc+s,yy+s,A((255,255,255),a),A(INK,a),3,5*sc)
            wline([(x+dx*sc-s*.5,yy-s*.5),(x+dx*sc-s*.1,yy-s*.5)],1,(210,215,225,int(255*a)),3)
    def marble(x,y,sc=1.,alpha=1.):
        circ(x,y,34*sc,A((90,170,230),alpha),A(INK,alpha),4)
        circ(x-11*sc,y-12*sc,9*sc,(255,255,255,int(200*alpha)))
    def _old_k(x,y,sc=1.,alpha=1.,rot=0.):
        pts=[(-40,-14),(-18,-30),(22,-26),(42,-6),(34,18),(-8,26),(-36,16)]
        c,s=math.cos(rot),math.sin(rot)
        poly([(x+(px*c-py*s)*sc,y+(px*s+py*c)*sc) for px,py in pts],A(KGREY,alpha),A(INK,alpha),4)
        wline([(x-20*sc,y-12*sc),(x+10*sc,y-16*sc)],1 if alpha>0.5 else 0,(235,238,242,int(255*alpha)),4)
    def _old_cu(x,y,sc=1.,alpha=1.):
        rect(x-55*sc,y-14*sc,x+55*sc,y+14*sc,A(COPPER,alpha),A(INK,alpha),4,4*sc)
        wline([(x-40*sc,y-6*sc),(x+20*sc,y-6*sc)],1 if alpha>.5 else 0,(235,170,120,int(255*alpha)),3)
    def stone(x,y,sc=1.,alpha=1.):
        poly([(x-45*sc,y+20*sc),(x-38*sc,y-18*sc),(x+5*sc,y-30*sc),(x+44*sc,y-8*sc),(x+40*sc,y+22*sc)],A(GREY,alpha),A(INK,alpha),4)
    def cyl(x,yb,w,h,level,alpha=1.,ticks=True):
        """level 0..1 of height; returns y of water surface"""
        if alpha<=0: return yb-h*level
        ys=yb-h*level
        rect(x-w/2,ys,x+w/2,yb,A(WATER,alpha*.85))
        wline([(x-w/2,ys),(x+w/2,ys)],1,A((70,130,200),alpha),4)
        wline([(x-w/2,yb-h-10),(x-w/2,yb),(x+w/2,yb),(x+w/2,yb-h-10)],1,A(INK,alpha),6)
        wline([(x-w/2-22,yb-h-14),(x-w/2,yb-h-10)],1,A(INK,alpha),6)
        rect(x-w/2-30,yb,x+w/2+30,yb+22,A((255,255,255),alpha),A(INK,alpha),5,6)
        if ticks:
            for i in range(1,10):
                yy=yb-h*i/10; wline([(x-w/2,yy),(x-w/2+(34 if i%5==0 else 20),yy)],1,A(INK,alpha*.8),3)
        return ys
    # ===== S0 hook
    a0=1-seg(t,E[0]+.1,S[1])
    txt(540,Y0-560,'115 會考自然',54,GREY,800,alpha=eout(seg(t,0,.3))*a0)
    txt(540,Y0-380,'看起來送分',190,INK,'H',alpha=eout(seg(t,.2,.6))*a0,sc=back(seg(t,.2,.6)))
    sp_s=seg(t,.4,.8)*(1-seg(t,2.0,2.15)); sp_d=seg(t,2.1,2.3)
    sprite('xy_smile',540,Y0+280,480,eout(sp_s)*a0,back(seg(t,.4,.8)),rot=2*math.sin(t*4))
    sprite('xy_wow',540,Y0+280,480,eout(sp_d)*a0,1)
    txt(540,Y0+470,'三成考生選錯',170,RED,'H',alpha=eout(seg(t,2.1,2.5))*a0,sc=back(seg(t,2.1,2.5)))
    wline([(150,Y0+570),(930,Y0+570)],seg(t,2.6,3.0),RED,9)
    # ===== S1 題目＋選項
    tq=S[1]
    rect(70,Y1-700,1010,Y1-430,(255,255,255,int(255*eout(seg(t,tq-.3,tq)))),INK+(int(255*eout(seg(t,tq-.3,tq))),),4,22)
    txt(540,Y1-615,'想用量筒和水量出物體的體積，',50,INK,800,alpha=eout(seg(t,tq-.2,tq+.2)))
    txt(540,Y1-515,'下列哪一個最適合？',50,INK,800,alpha=eout(seg(t,tq-.1,tq+.3)))
    OPT=[('(A)','0.5 克食鹽',290,Y1-200),('(B)','一小塊鉀',790,Y1-200),('(C)','一塊銅片',290,Y1+180),('(D)','0.5 克葡萄糖',790,Y1+180)]
    for i,(lt,lab,x,y) in enumerate(OPT):
        p=seg(t,tq+.9+i*.45,tq+1.3+i*.45)
        if p<=0: continue
        sc=back(p); al=eout(p)
        rect(x-220*sc,y-165*sc,x+220*sc,y+165*sc,(255,255,255,int(255*al)),INK+(int(255*al),),4,20)
        txt(x-150*sc,y-115*sc,lt,52,RED,900,alpha=al,sc=sc)
        if i==0: salt(x,y-30,2.6*sc,al)
        if i==1: kchunk(x,y-25,2.9*sc,al)
        if i==2: copper(x,y+15,3.0*sc,al)
        if i==3: sugar(x,y-30,2.5*sc,al)
        txt(x,y+100*sc,lab,48,INK,800,alpha=al,sc=sc)
    # 先想三秒
    sprite('xy_think',200,Y1+700,270,eout(seg(t,S[2],S[2]+.3)),back(seg(t,S[2],S[2]+.3)),rot=3*math.sin(t*3))
    for k,n in enumerate('321'):
        t0=E[2]+.05+k*.78
        p=seg(t,t0,t0+.25); q=1-seg(t,t0+.6,t0+.75)
        if p>0 and q>0: txt(600,Y1+560,n,260,RED,'H',alpha=min(eout(p),q),sc=back(p))
        if p>0 and q>0: ring(600,Y1+560,90+60*eout(seg(t,t0,t0+.7)),RED,q*.7,6)
    # ===== S2 排水法示範
    t4=S[3]
    ca=eout(seg(t,t4-.4,t4))
    lv=.5+.08*eio(seg(t,t4+1.5,t4+2.4))
    ys=cyl(330,Y2+560,230,900,lv,ca)
    sy=Y2-560+ (Y2+503-(Y2-560))*eio(seg(t,t4+.6,t4+1.5))
    if t>t4+.4: marble(330,sy+5,1.4,1)
    txt(330,Y2-620,'玻璃彈珠',52,BLUE,'H',alpha=eout(seg(t,t4+.3,t4+.6))*(1-seg(t,t4+1.2,t4+1.5)))
    if ca>0:
        txt(150,Y2+560-900*.5,'50',40,INK,700,'rm',alpha=ca)
        txt(150,Y2+560-900*.6,'60',40,INK,700,'rm',alpha=ca)
    wline([(470,Y2+560-450),(560,Y2+560-450)],seg(t,t4+.2,t4+.5),GREY,4)
    txt(580,Y2+560-450,'原本 50 mL',64,GREY,'H','lm',alpha=eout(seg(t,t4+.3,t4+.6)))
    wline([(470,Y2+560-900*.58),(560,Y2+560-900*.58)],seg(t,t4+2.4,t4+2.7),BLUE,4)
    txt(580,Y2+560-900*.58-40,'變成 58 mL',64,BLUE,'H','lm',alpha=eout(seg(t,t4+2.4,t4+2.7)))
    txt(780,Y2-420,'上升 8 mL',110,RED,'H',alpha=eout(seg(t,t4+3.0,t4+3.3)),sc=back(seg(t,t4+3.0,t4+3.3)))
    txt(780,Y2-300,'＝ 體積 8 cm³',96,RED,'H',alpha=eout(seg(t,t4+3.5,t4+3.8)))
    t5=S[4]
    rect(600,Y2-170,1020,Y2+250,(255,255,255,int(255*eout(seg(t,t5,t5+.3)))),RED+(int(255*eout(seg(t,t5,t5+.3))),),5,20)
    txt(810,Y2-110,'能用排水法的條件',40,RED,800,alpha=eout(seg(t,t5,t5+.3)))
    txt(810,Y2+10,'① 不會溶',96,INK,'H',alpha=eout(seg(t,t5+.4,t5+.7)),sc=back(seg(t,t5+.4,t5+.7)))
    txt(810,Y2+150,'② 不反應',96,INK,'H',alpha=eout(seg(t,t5+1.7,t5+2.0)),sc=back(seg(t,t5+1.7,t5+2.0)))
    # ===== S3 鹽糖溶掉 → 鉀陷阱 → 揭曉
    t6=S[5]
    for i,(x,lab,col) in enumerate(((270,'(A) 食鹽',(255,255,255)),(810,'(D) 葡萄糖',(255,250,225)))):
        a=eout(seg(t,t6-.4,t6))*(1-seg(t,E[5]+.1,S[6]-.1))
        if a<=0: continue
        yb=Y3-90; cyl(x,yb,200,380,.55,a,False)
        txt(x,Y3-560,lab,52,INK,800,alpha=a)
        fy=Y3-470+(yb-380*.55+20-(Y3-470))*eio(seg(t,t6+.1+i*.2,t6+.6+i*.2))
        (salt if i==0 else sugar)(x,fy if t<t6+.6+i*.2 else yb-50,1.5,a,dis=seg(t,t6+.7+i*.2,t6+1.6+i*.2))
        txt(x,yb-140,'溶掉了',64,BLUE,'H',alpha=eout(seg(t,t6+1.5+i*.2,t6+1.8+i*.2)))
        cross(x,Y3-560,60,seg(t,t6+1.7+i*.2,t6+2.1+i*.2))
    # 很多人選鉀
    bc=eout(seg(t,t6+1.9,t6+2.2))*(1-seg(t,S[6]+2.2,S[6]+2.5))
    rect(140,Y3+40,940,Y3+300,(255,255,255,int(255*bc)),RED+(int(255*bc),),5,20)
    txt(540,Y3+110,'很多人選了 (B) 鉀塊',56,INK,900,alpha=bc)
    pc=eout(seg(t,t6+2.2,t6+2.7))
    txt(540,Y3+225,f'{32.21*pc:.2f}% 的考生',64,RED,900,alpha=min(bc,pc*3))
    # 揭曉：鉀 vs 銅
    t7=S[6]; ra=eout(seg(t,t7-.5,t7-.1)); yb=Y3+980; hh=480
    ysK=cyl(290,yb,230,hh,.5,ra); ysC=cyl(790,yb,230,hh,.5+.05*eio(seg(t,t7+2.0,t7+2.6)),ra)
    txt(290,Y3+420,'(B) 鉀',56,INK,900,alpha=ra); txt(790,Y3+420,'(C) 銅片',56,INK,900,alpha=ra)
    # 鉀掉入、浮在水面亂竄＋紫色火焰＋氣泡
    kd=eio(seg(t,t7+.1,t7+.6))
    if t>t7:
        kx=290+(70*math.sin((t-t7)*9) if t>t7+.6 else 0); ky=Y3+560+(ysK-8-(Y3+560))*kd
        if t>t7+.6:
            fl=0.7+0.3*math.sin(t*40)
            for r,al in ((110,.18),(80,.25)):
                circ(kx,ky-45,r*fl,(LILAC[0],LILAC[1],LILAC[2],int(255*al)))
            for ang,ln,ph in SPK:
                u=((t-t7-.6)*2+ph)%1
                a=math.radians(ang); r0=30+ln*u
                wline([(kx+math.cos(a)*r0,ky-20+math.sin(a)*r0),(kx+math.cos(a)*(r0+22),ky-20+math.sin(a)*(r0+22))],1,(255,170,60,int(255*(1-u))),4)
            for bx,ph,r in BUB:
                u=((t-t7)*1.3+ph)%1; by=yb-10-(yb-ysK-10)*u
                circ(290+bx*1.4,by,r*.6,None,(255,255,255,int(220*(1-u))),3)
        kchunk(kx,ky,2.0,eout(seg(t,t7,t7+.2)),rot=(t-t7)*6 if t>t7+.6 else 0)
    txt(290,Y3+345,'劇烈反應！',80,RED,'H',alpha=eout(seg(t,t7+.8,t7+1.1)),sc=back(seg(t,t7+.8,t7+1.1)))
    cross(290,Y3+420,70,seg(t,t7+1.3,t7+1.7))
    # 銅片沉下
    cy_=Y3+560+(yb-22-(Y3+560))*eio(seg(t,t7+1.6,t7+2.4))
    if t>t7+1.5: copper(790,cy_,1.5,eout(seg(t,t7+1.5,t7+1.7)))
    oval(790,Y3+420,150,62,seg(t,t7+2.4,t7+3.0),GREEN,8)
    ab=eout(seg(t,t7+2.3,t7+2.7))
    rect(140,Y3+20,940,Y3+260,(255,255,255,int(255*ab)),GREEN+(int(255*ab),),6,20)
    txt(540,Y3+140,'答案 (C) 銅片',130,GREEN,'H',alpha=ab,sc=back(seg(t,t7+2.3,t7+2.7)))
    sprite('xy_wow',960,Y3+700,210,eout(seg(t,t7+.7,t7+1.0)),back(seg(t,t7+.7,t7+1.0)))
    # ===== S4 紅筆一招＋CTA
    t8=S[7]
    txt(540,Y4-600,'紅筆一招',64,RED,900,alpha=eout(seg(t,t8-.2,t8+.2)))
    txt(540,Y4-450,'用排水法前先問',110,INK,'H',alpha=eout(seg(t,t8+.3,t8+.7)))
    txt(540,Y4-260,'會溶嗎？',170,RED,'H',alpha=eout(seg(t,t8+1.9,t8+2.2)),sc=back(seg(t,t8+1.9,t8+2.2)))
    txt(540,Y4-80,'會反應嗎？',170,RED,'H',alpha=eout(seg(t,t8+2.9,t8+3.2)),sc=back(seg(t,t8+2.9,t8+3.2)))
    wline([(220,Y4+20),(860,Y4+20)],seg(t,t8+3.3,t8+3.8),RED,8)
    sprite('xy_smile',200,Y4+470,320,eout(seg(t,S[8]-.3,S[8])),back(seg(t,S[8]-.3,S[8])),rot=4*math.sin(t*5))
    txt(640,Y4+300,'追蹤，下一題繼續改',58,INK,900,alpha=eout(seg(t,S[8],S[8]+.3)))
    oval(640,Y4+300,330,70,seg(t,S[8]+.4,S[8]+1.1),RED,6)
    # 合成
    gl=glow.filter(ImageFilter.GaussianBlur(12*SS)); base.paste(gl,(0,0),gl)
    d=ImageDraw.Draw(base,'RGBA')
    d.rectangle((0,0,W*SS,150*SS),fill=CREAM+(255,)); d.line((60*SS,150*SS,W*SS-60*SS,150*SS),fill=RULE,width=2*SS)
    d.text((W*SS/2,82*SS),'這題錯在哪？',font=F(66*SS,900),fill=INK,anchor='mm')
    d.rectangle((0,1620*SS,W*SS,H*SS),fill=CREAM+(255,))
    for a,b,parts in SUBS:
        if a<=t<b:
            p=eout(seg(t,a,a+.25)); q=1-seg(t,b-.15,b)
            f=F(54*SS,800); tw=sum(f.getlength(s) for s,_ in parts)
            x=W*SS/2-tw/2; y=(1720+30*(1-p))*SS
            for s,c in parts:
                d.text((x,y),s,font=f,fill=c+(int(255*min(p,q)),),anchor='lm'); x+=f.getlength(s)
    d.text((W*SS-40*SS,1880*SS),'改編自 115 會考自然第 18 題',font=F(26*SS,500),fill=GREY,anchor='rm')
    return base.resize((W,H),Image.LANCZOS)
if __name__=='__main__':
    if sys.argv[1]=='pv':
        ts=[float(x) for x in sys.argv[2].split(',')]
        ims=[frame(x).resize((360,640)) for x in ts]
        sheet=Image.new('RGB',(360*len(ims),640),'white')
        for i,im in enumerate(ims): sheet.paste(im,(360*i,0))
        sheet.save(sys.argv[3])
    else:
        out=sys.argv[2]; a,b=(float(sys.argv[3]),float(sys.argv[4])) if len(sys.argv)>4 else (0,TOTAL)
        p=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-preset','medium',out],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
        for i in range(int(a*FPS),int(b*FPS)): p.stdin.write(frame(i/FPS).tobytes())
        p.stdin.close(); p.wait()
