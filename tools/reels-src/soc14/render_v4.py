# 老師的紅筆 試用版 Reel v3（v2 加「等等等…家屬」與新 CTA；整支加速 SPEED 倍輸出）：
# AI 短劇式標題丟出「繼妹算你的什麼親？」→ 會考社會第 14 題（繼父＝姻親）→ 最後回答繼妹
# 粗黑體標題、紙紋鋪滿四邊、不用小宇；Gemini 圖放 IMG_DIR/img1.png img2.png img3.png（沒有就畫占位框）
# 用法：python3 render_v2.py pv 0,2,5,9,13,18,22,26 sheet.jpg | still 3 cover.jpg | mp4 out.mp4
import math, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import render_soc14 as R
from timing_v4 import T, TOTAL
S=[a for a,b in T]; E=[b for a,b in T]
W,H,SS,FPS=R.W,R.H,R.SS,R.FPS
INK,RED,GREY,GREEN=R.INK,R.RED,R.GREY,R.GREEN
F=R.F; cl=R.cl; seg=R.seg; eio=R.eio; eout=R.eout; back=R.back
IMG_DIR=os.environ.get('IMG_DIR','/mnt/project-files/ig-review/redpen-reel-trial-1221/gemini')
# 標題（使用者選定後改這裡）：每行是 [(字, 顏色)]
TITLE=[[('被迫搬進新家，',INK)],[('我用一道',INK),('會考題',RED)],[('拆穿整個',INK),('家族關係',RED)]]
_img={}
def IMG(n,w,h):
    k=(n,w,h)
    if k in _img: return _img[k]
    p=os.path.join(IMG_DIR,f'img{n}.png')
    if not os.path.exists(p):
        for ext in ('jpg','jpeg','webp'):
            q=os.path.join(IMG_DIR,f'img{n}.{ext}')
            if os.path.exists(q): p=q; break
    if os.path.exists(p):
        im=Image.open(p).convert('RGB'); r=max(w/im.width,h/im.height)
        im=im.resize((math.ceil(im.width*r),math.ceil(im.height*r)),Image.LANCZOS)
        x=(im.width-w)//2; y=(im.height-h)//2; im=im.crop((x,y,x+w,y+h))
    else:
        im=Image.new('RGB',(w,h),(236,232,222)); d=ImageDraw.Draw(im)
        for i in range(0,w+h,28*SS): d.line([(i,0),(i-h,h)],fill=(226,221,210),width=6*SS)
        d.text((w/2,h/2),f'圖{n}（Gemini）',font=F(56*SS,900),fill=(150,140,120),anchor='mm')
    _img[k]=im; return im

def frame(t):
    if R.PAPER_IMG is None: R.PAPER_IMG=R.make_paper()
    base=R.PAPER_IMG.copy(); d=ImageDraw.Draw(base,'RGBA')
    def P(x,y): return (x*SS,y*SS)
    def A(c,a): return c+(int(255*cl(a)),)
    def txt(x,y,s,size,fill,w=900,anchor='mm',alpha=1.,sc=1.):
        if alpha<=0 or sc<=0: return
        d.text(P(x,y),s,font=F(size*sc*SS,w),fill=A(fill,alpha),anchor=anchor)
    def mtxt(x,y,parts,size,w=900,alpha=1.,sc=1.,stroke=0):
        if alpha<=0: return
        f=F(size*sc*SS,w); tot=sum(f.getlength(s) for s,_ in parts); xx=x*SS-tot/2
        for s,c in parts:
            d.text((xx,y*SS),s,font=f,fill=A(c,alpha),anchor='lm',stroke_width=int(stroke*SS),stroke_fill=(255,255,255,int(255*cl(alpha))))
            xx+=f.getlength(s)
    def wline(pts,p,fill,width,dash=None):
        if p<=0: return
        tot=sum(math.dist(a,b) for a,b in zip(pts,pts[1:])); goal=tot*cl(p); out=[pts[0]]; acc=0
        for a,b in zip(pts,pts[1:]):
            l=math.dist(a,b)
            if l==0: continue
            if acc+l<=goal: out.append(b); acc+=l
            else: r=(goal-acc)/l; out.append((a[0]+(b[0]-a[0])*r,a[1]+(b[1]-a[1])*r)); break
        sp=[P(*q) for q in out]
        if len(sp)<2: return
        if dash:
            on,off=dash
            for a,b in zip(sp,sp[1:]):
                L=math.dist(a,b); k=0.
                while k<L:
                    e=min(L,k+on*SS); r0,r1=k/L,e/L
                    d.line([(a[0]+(b[0]-a[0])*r0,a[1]+(b[1]-a[1])*r0),(a[0]+(b[0]-a[0])*r1,a[1]+(b[1]-a[1])*r1)],fill=fill,width=int(width*SS)); k=e+off*SS
        else: d.line(sp,fill=fill,width=int(width*SS),joint='curve')
    def ring(x,y,r,fill,alpha,width=6):
        if alpha<=0: return
        c=P(x,y); Rr=r*SS; d.ellipse((c[0]-Rr,c[1]-Rr,c[0]+Rr,c[1]+Rr),outline=A(fill,alpha),width=int(width*SS))
    def oval(x,y,rx,ry,p,fill,w=7):
        pts=[(x+rx*math.cos(math.radians(-100+380*i/60)),y+ry*math.sin(math.radians(-100+380*i/60))) for i in range(61)]
        wline(pts,eout(p),fill,w)
    def cross(x,y,r,p,fill,w=10):
        wline([(x-r,y-r*.8),(x+r,y+r*.8)],seg(p,0,.5),fill,w); wline([(x+r,y-r*.8),(x-r,y+r*.8)],seg(p,.5,1),fill,w)
    def card(x0,y0,x1,y1,al,edge=INK,w=4,sc=1.,dy=0,fill=(255,255,255),r=22):
        if al<=0 or sc<=0: return
        cx,cy=(x0+x1)/2,(y0+y1)/2+dy
        a=P(cx-(cx-x0)*sc,cy-(cy-(y0+dy))*sc); b=P(cx+(x1-cx)*sc,cy+((y1+dy)-cy)*sc)
        d.rounded_rectangle([(a[0]+6*SS,a[1]+8*SS),(b[0]+6*SS,b[1]+8*SS)],radius=r*SS,fill=(60,50,30,int(28*al)))
        d.rounded_rectangle([a,b],radius=r*SS,fill=fill+(int(255*al),),outline=A(edge,al),width=int(w*SS))
    def photo(n,x0,y0,x1,y1,al,sc=1.,rot=0.):
        # 貼紙相片：白邊＋陰影，可微旋轉
        if al<=0 or sc<=0: return
        w,h=int((x1-x0)*SS*sc),int((y1-y0)*SS*sc); bd=int(12*SS)
        im=IMG(n,w,h); fr=Image.new('RGBA',(w+2*bd,h+2*bd),(255,255,255,255)); fr.paste(im,(bd,bd))
        sh=Image.new('RGBA',fr.size,(50,40,20,60))
        if abs(rot)>.05: fr=fr.rotate(rot,resample=Image.BICUBIC,expand=True); sh=sh.rotate(rot,resample=Image.BICUBIC,expand=True)
        if al<1:
            for im_ in (fr,sh):
                a=im_.getchannel('A').point(lambda q:int(q*al)); im_.putalpha(a)
        cx,cy=(x0+x1)/2*SS,(y0+y1)/2*SS
        base.paste(sh,(int(cx-sh.width/2+8*SS),int(cy-sh.height/2+10*SS)),sh)
        base.paste(fr,(int(cx-fr.width/2),int(cy-fr.height/2)),fr)
        nonlocal_d[0]=ImageDraw.Draw(base,'RGBA')
    nonlocal_d=[d]

    txt(540,104,'老師的紅筆｜這題錯在哪？',38,GREY,700)
    # ===== A 開場：短劇標題＋圖1，丟出繼妹問題（0 秒就在畫面上）
    aa=1-eio(seg(t,S[1]-.3,S[1]+.05))
    if aa>0:
        p0=seg(t,-.1,.2)
        photo(1,150,590,930,1470,aa*eout(seg(t,0,.3)),sc=.96+.04*eout(seg(t,0,.5)),rot=-1.5)
        d=nonlocal_d[0]
        card(40,160,1040,560,aa*eout(p0),INK,5,fill=(255,255,255))
        for i,ln in enumerate(TITLE):
            mtxt(540,240+i*118,ln,82 if i else 76,900,alpha=aa*eout(seg(t,i*.12-.1,i*.12+.2)))
        # 丟出問題：繼妹在法律上算你的什麼親？
        qa=eout(seg(t,S[0]+.7,S[0]+1.0))*aa
        if qa>0:
            sc=back(seg(t,S[0]+.7,S[0]+1.05))
            card(70,1330,1010,1470,qa,RED,6,sc=sc,fill=(255,247,240))
            mtxt(540,1400,[('繼妹',RED),('在法律上算我的',INK),('什麼親？',RED)],64,900,alpha=qa,sc=sc)
    d=nonlocal_d[0]
    # ===== B 第一關：會考第 14 題
    out=eio(seg(t,S[4]-.35,S[4]+.05)); ba=eout(seg(t,S[1]-.15,S[1]+.2))*(1-out); dy=-90*out
    if ba>0:
        # 第一關 橫幅
        card(300,150,780,226,ba,RED,0,fill=RED,r=38,dy=dy)
        txt(540,188+dy,'第一關｜會考真題',42,(255,255,255),900,alpha=ba)
        card(40,250,1040,640,ba,INK,5,dy=dy)
        txt(540,300+dy,'115 會考社會 第 14 題',34,GREY,700,alpha=ba)
        mtxt(540,392+dy,[('媽媽再婚，',INK),('繼父',RED)],80,900,alpha=ba)
        mtxt(540,500+dy,[('在法律上算你的',INK),('什麼親？',RED)],80,900,alpha=ba)
        txt(540,588+dy,'（繼父沒辦過收養等法律手續）',36,GREY,700,alpha=ba*eout(seg(t,S[1]+.4,S[1]+.7)))
        # 圖2：魔王（選項出來前）
        ia=eout(seg(t,S[1],S[1]+.3))*(1-seg(t,S[1]+2.1,S[1]+2.4))*(1-out)
        photo(2,140,690,940,1460,ia,sc=.95+.05*eout(seg(t,S[1],S[1]+.4)),rot=1.2)
        d=nonlocal_d[0]
        BOX=[(40,690,530,900),(550,690,1040,900),(40,925,530,1135),(550,925,1040,1135)]
        for i,((lt,lab),(x0,y0,x1,y1)) in enumerate(zip(R.OPTS,BOX)):
            pp=seg(t,S[1]+2.2+i*.15,S[1]+2.5+i*.15)
            if pp<=0: continue
            al=eout(pp)*(1-out); sc=back(pp)
            dim=1-.55*seg(t,S[3]+5.4,S[3]+5.7) if lt=='D' else 1
            card(x0,y0,x1,y1,al,INK,4,sc=sc,dy=dy)
            txt(x0+64,(y0+y1)/2+dy,lt,62,RED,900,alpha=al*dim,sc=sc)
            txt((x0+x1)/2+34,(y0+y1)/2+dy,lab,72 if len(lab)<=2 else 62,INK,900,alpha=al*dim,sc=sc)
        # 先想三秒＋倒數
        ca=1-seg(t,S[3]-.1,S[3]+.1)
        if t>=S[2]-.1 and ca>0:
            txt(540,1300,'先想三秒',80,INK,900,alpha=ca*eout(seg(t,S[2],S[2]+.2))*(1-seg(t,E[2]-.1,E[2]+.02)))
            n=3; step=(S[3]-.1-E[2])/3
            for k,ch in enumerate('321'):
                t0=E[2]+.02+k*step; p=seg(t,t0,t0+.2); q=1-seg(t,t0+step-.12,t0+step)
                if p>0 and q>0:
                    txt(540,1300,ch,170,RED,900,alpha=min(eout(p),q),sc=back(p))
                    ring(540,1300,90+30*eout(seg(t,t0,t0+step)),RED,q*.7,7)
        # 解釋：將近四成答錯 → 圈 D → 有血緣？被收養？
        t4=S[3]
        x0,y0,x1,y1=BOX[3]; cx,cy=(x0+x1)/2,(y0+y1)/2+dy
        sa=eout(seg(t,t4-.05,t4+.25))*(1-seg(t,t4+2.2,t4+2.45))*(1-out)
        txt(540,1290,'將近 4 成答錯',96,RED,900,alpha=sa,sc=back(seg(t,t4-.05,t4+.3)))
        mtxt(540,1400,[('連 A 級考生也有 ',INK),('16%',RED),(' 選 D',INK)],46,700,alpha=sa*eout(seg(t,t4+.4,t4+.7)))
        oval(cx,cy,262,118,seg(t,t4+1.0,t4+1.6),A(RED,1-out),8)
        txt(cx,y1+38+dy,'20.88% 選這個',36,RED,900,alpha=(1-out)*eout(seg(t,t4+1.4,t4+1.7)))
        la=eout(seg(t,t4+2.4,t4+2.7))*(1-out)
        if la>0:
            txt(540,1232,'直系血親，要符合其中一個：',44,INK,700,alpha=la)
            for i,(lab,tt) in enumerate([('有血緣？',t4+3.4),('被收養？',t4+4.3)]):
                x=290+i*500; al=eout(seg(t,tt-.4,tt-.15))*(1-out)
                card(x-220,1282,x+220,1422,al,INK,4)
                txt(x-50,1352,lab,64,INK,900,alpha=al)
                cross(x+140,1352,36,seg(t,tt+.2,tt+.55),A(RED,1-out),10)
        cross(cx,cy,120,seg(t,t4+5.2,t4+5.6),A(RED,1-out),11)
    # ===== C 揭曉：繼父＝姻親
    t5=S[4]; ra=eout(seg(t,t5-.1,t5+.25))*(1-seg(t,S[5]-.35,S[5]-.08))
    if ra>0:
        sc=back(seg(t,t5-.1,t5+.3))
        card(130,160,950,350,ra,GREEN,6,sc=sc,fill=(240,250,242))
        mtxt(540,256,[('答案 (A) 姻親',GREEN)],100,900,alpha=ra,sc=sc)
        N={'媽媽':(260,540),'繼父':(820,540),'你':(540,920)}
        for a,b,lab,col,dash,tt,off in [('媽媽','你','直系血親',INK,None,t5+.4,(-160,0)),('媽媽','繼父','配偶',INK,None,t5+1.0,(0,-62)),('繼父','你','姻親',GREEN,(22,16),t5+1.4,(150,0))]:
            (xa,ya),(xb,yb)=N[a],N[b]
            wline([(xa,ya),(xb,yb)],eout(seg(t,tt,tt+.45)),A(col,ra),7 if col==GREEN else 5,dash)
            al=eout(seg(t,tt+.25,tt+.55))*ra
            if al>0:
                bx,by=(xa+xb)/2+off[0],(ya+yb)/2+off[1]; tw=F(54*SS,900).getlength(lab)/SS
                d.rounded_rectangle([P(bx-tw/2-18,by-40),P(bx+tw/2+18,by+40)],radius=14*SS,fill=(250,247,239,int(235*al)))
                txt(bx,by,lab,54,col,900,alpha=al)
                if lab=='姻親': oval(bx,by,tw/2+42,62,seg(t,tt+.5,tt+1.1),A(RED,ra),7)
        for i,(k,(x,y)) in enumerate(N.items()):
            al=eout(seg(t,t5+.15+i*.1,t5+.45+i*.1))*ra
            card(x-125,y-72,x+125,y+72,al,RED if k=='你' else INK,5 if k=='你' else 4,sc=back(seg(t,t5+.15+i*.1,t5+.45+i*.1)))
            txt(x,y,k,68,RED if k=='你' else INK,900,alpha=al)
        ba2=eout(seg(t,t5+1.9,t5+2.2))*ra
        card(90,1110,990,1420,ba2,INK,4,fill=(255,255,255))
        mtxt(540,1190,[('姻親',GREEN),('＝血親的配偶',INK)],64,900,alpha=ba2)
        txt(540,1290,'媽媽是你的血親，繼父是她的配偶',44,INK,700,alpha=ba2)
        txt(540,1368,'民法第 969 條',34,GREY,700,alpha=ba2)
    # ===== D 繼妹的答案
    t6=S[5]; pk=eout(seg(t,t6-.08,t6+.22))*(1-seg(t,S[7]-.25,S[7]+.05)); ka=pk*(1-seg(t,S[6]-.2,S[6]+.05))
    if pk>0:
        photo(3,300,150,780,790,pk,sc=.96+.04*eout(seg(t,t6-.08,t6+.3)),rot=-1.2)
        d=nonlocal_d[0]
    if ka>0:
        card(60,840,1020,960,ka,INK,4)
        mtxt(540,900,[('繼妹',RED),('＝繼父（前一段婚姻）的女兒',INK)],48,900,alpha=ka)
        # 關係鏈
        chain=[('你',INK),('媽媽',INK),('繼父',INK),('繼妹',RED)]; xs=[140,400,660,920]
        for i,((s_,c),x) in enumerate(zip(chain,xs)):
            al=eout(seg(t,t6+.9+i*.25,t6+1.2+i*.25))*ka
            card(x-100,1000,x+100,1100,al,c,4); txt(x,1050,s_,56,c,900,alpha=al)
            if i<3:
                lab=['血親','配偶','血親'][i]; al2=eout(seg(t,t6+1.1+i*.25,t6+1.4+i*.25))*ka
                txt((x+xs[i+1])/2,1050,'→',40,GREY,700,alpha=al2); txt((x+xs[i+1])/2,1136,lab,36,INK,700,alpha=al2)
        st=seg(t,t6+3.0,t6+3.3)
        mtxt(540,1250,[('不是姻親，',INK),('不是親屬！',RED)],84,900,alpha=ka*eout(st),sc=back(st))
        _f=F(84,900); _w1=_f.getlength('不是姻親，'); _w2=_f.getlength('不是親屬！'); _cx=540-(_w1+_w2)/2+_w1+_w2/2
        oval(_cx,1250,_w2/2+24,68,seg(t,t6+3.7,t6+4.2),A(RED,ka),7)
        txt(540,1350,'民法第 969 條：姻親只有三種，不含「血親的配偶的血親」',30,GREY,700,alpha=ka*eout(seg(t,t6+3.9,t6+4.2)))
        txt(540,1410,'（一起生活算「家屬」，第 1123 條）',30,GREY,700,alpha=ka*eout(seg(t,t6+4.1,t6+4.4)))
    # ===== F 等等等：不是親屬≠陌生人 → 家屬
    t8=S[6]; fa=eout(seg(t,t8-.05,t8+.2))*(1-seg(t,S[7]-.25,S[7]+.05))
    if fa>0:
        st=seg(t,t8,t8+.25)
        txt(540,890,'等等等！',96,RED,900,alpha=fa*eout(st),sc=back(st))
        p2=seg(t,t8+.45,t8+.75)
        mtxt(540,1010,[('不是親屬 ＝ ',INK),('陌生人？',INK)],60,900,alpha=fa*eout(p2))
        _f=F(60,900); _w=_f.getlength('不是親屬 ＝ 陌生人？'); _x0=540-_w/2+_f.getlength('不是親屬 ')
        wline([(_x0+4,1040),(_x0+_f.getlength('＝')-4,980)],seg(t,t8+2.1,t8+2.3),A(RED,fa),8)
        p3=seg(t,t8+2.1,t8+2.35)
        txt(540+_w/2+70,1000,'錯！',72,RED,900,alpha=fa*eout(p3),sc=back(p3))
        p4=seg(t,t8+2.85,t8+3.15)
        card(80,1090,1000,1330,fa*eout(p4),GREEN,5,fill=(240,250,242))
        txt(540,1160,'住在同一個家',58,INK,900,alpha=fa*eout(p4))
        mtxt(540,1258,[('法律上還是一家人（',INK),('家屬',GREEN),('）',INK)],62,900,alpha=fa*eout(seg(t,t8+3.7,t8+4.0)))
        txt(540,1388,'民法第 1123 條：以永久共同生活為目的同居一家者，視為家屬',28,GREY,700,alpha=fa*eout(seg(t,t8+4.0,t8+4.3)))
    # ===== E CTA
    t7=S[7]
    if t>=t7-.25:
        ea=eout(seg(t,t7-.2,t7+.15))
        photo(1,250,170,830,940,ea*.95,rot=1.5)
        d=nonlocal_d[0]
        card(70,1010,1010,1420,ea,RED,5,fill=(255,255,255))
        txt(540,1110,'你答對了嗎？留言你選哪個',50,INK,700,alpha=ea)
        txt(540,1220,'免費測會考卡在哪',76,INK,900,alpha=eout(seg(t,t7,t7+.3)))
        txt(540,1338,'連結在主頁',80,RED,900,alpha=eout(seg(t,t7+.5,t7+.8)),sc=back(seg(t,t7+.5,t7+.8)))
        oval(540,1338,235,70,seg(t,t7+.9,t7+1.5),RED,7)
    # 字幕＋出處
    for j,(a,b,parts) in enumerate(SUBS):
        if j+1<len(SUBS): b=min(b,SUBS[j+1][0])
        if a<=t<b:
            q=1.0 if j+1<len(SUBS) else 1-seg(t,b-.15,b)
            f=F(50*SS,700); tw=sum(f.getlength(s) for s,_ in parts); x=W*SS/2-tw/2; y=1530*SS
            d.polygon([(x-22*SS,y-34*SS),(x+tw+26*SS,y-40*SS),(x+tw+20*SS,y+36*SS),(x-26*SS,y+40*SS)],fill=(255,222,80,int(170*q)))
            for s,c in parts: d.text((x,y),s,font=f,fill=c+(int(255*q),),anchor='lm'); x+=f.getlength(s)
    txt(540,1610,'改編自 115 年國中教育會考社會科第 14 題',26,GREY,400)
    return base.resize((W,H),Image.LANCZOS)

# 字幕（跟旁白一句一句對）
SUBS=[(S[0],S[0]+4.7,[('我用一道會考題，拆穿',INK),('整個家族關係',RED)]),
      (S[0]+4.7,E[0]+.2,[('繼妹',RED),('在法律上，算我的什麼親？',INK)]),
      (S[1],E[1]+.2,[('先過會考這關：',INK),('繼父',RED),('算你的什麼親？',INK)]),
      (S[2],S[3]-.05,[('先想',INK),('三秒',RED)]),
      (S[3],S[3]+2.9,[('將近四成',RED),('答錯，很多人選 D',INK)]),
      (S[3]+2.9,E[3]+.25,[('沒血緣、沒收養，就',INK),('不是血親',RED)]),
      (S[4],S[5]-.05,[('答案是',INK),('姻親',GREEN),('，繼父是媽媽的配偶',INK)]),
      (S[5],S[5]+.85,[('那',INK),('繼妹',RED),('呢？',INK)]),
      (S[5]+.85,E[5]+.25,[('繼妹連姻親都不算，',INK),('不是你的親屬',RED)]),
      (S[6],S[6]+2.12,[('等等等，不是親屬就等於',INK),('陌生人',RED),('？',INK)]),
      (S[6]+2.12,E[6]+.25,[('錯！住同一個家，法律上還是',INK),('一家人',GREEN)]),
      (S[7],S[7]+1.95,[('你答對了嗎？',INK),('留言你選哪個',RED)]),
      (S[7]+1.95,TOTAL,[('再去主頁',INK),('免費測會考卡在哪',RED)])]

if __name__=='__main__':
    if sys.argv[1]=='pv':
        ts=[float(x) for x in sys.argv[2].split(',')]
        ims=[frame(x).resize((360,640)) for x in ts]
        cols=min(6,len(ims)); rows=(len(ims)+cols-1)//cols
        sheet=Image.new('RGB',(360*cols,640*rows),'white')
        for i,im in enumerate(ims): sheet.paste(im,(360*(i%cols),640*(i//cols)))
        sheet.save(sys.argv[3])
    elif sys.argv[1]=='still': frame(float(sys.argv[2])).save(sys.argv[3],quality=92)
    else:
        SP=float(os.environ.get('SPEED','1.0'))
        p=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-preset','medium',sys.argv[2]],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
        for i in range(int(TOTAL/SP*FPS)): p.stdin.write(frame(i/FPS*SP).tobytes())
        p.stdin.close(); p.wait()
