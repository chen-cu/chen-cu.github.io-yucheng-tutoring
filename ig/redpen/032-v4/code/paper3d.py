"""紙片立體書引擎：不用 3D 軟體。每張紙片是 3D 空間裡的一塊平面，算好四角投影後直接貼圖，
所以鏡頭、透視、影子、景深都是真的，一格只要零點幾秒。座標：x 往右、y 往遠、z 往上，桌面 z=0。"""
import math, os
import numpy as np, cv2
cv2.setNumThreads(1)
W,H=1080,1920
SUN=np.array([.40,.62,-.66])                     # 光往右後方走，影子落在紙片右後面
TA="tex/"; _T={}
def load(n):
    """讀去背圖，存成預乘透明度，並備好 1、1/2、1/4 三種大小，縮小時才不會閃"""
    if n not in _T:
        im=cv2.imread(TA+n+".png",-1).astype("f"); im[...,:3]*=im[...,3:]/255; L=[im]
        for _ in range(2): L.append(cv2.resize(L[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
        _T[n]=L
    return _T[n]
def rot(rx,ry,rz):
    a,b,c=map(math.radians,(rx,ry,rz)); ca,sa,cb,sb,cc,sc=math.cos(a),math.sin(a),math.cos(b),math.sin(b),math.cos(c),math.sin(c)
    return np.array([[cc,-sc,0],[sc,cc,0],[0,0,1]])@np.array([[cb,0,sb],[0,1,0],[-sb,0,cb]])@np.array([[1,0,0],[0,ca,-sa],[0,sa,ca]])
SHEAR=np.eye(4); SHEAR[:3,2]-=SUN/SUN[2]          # 把任何一點沿著光推到桌面
class Cam:
    def aim(s,loc,to,lens=34):
        s.loc=np.array(loc,"d"); f=np.array(to)-s.loc; s.focus=np.linalg.norm(f); f/=s.focus; r=np.cross(f,(0,0,1)); r/=np.linalg.norm(r); d=np.cross(f,r)
        k=lens/36*H; K=np.array([[k,0,W/2],[0,k,H/2],[0,0,1]]); R=np.stack([r,d,f]); s.M=K@np.hstack([R,(-R@s.loc)[:,None]]); s.f=f; s.r=r; s.u=-d; s.k=k; return s
    def px(s,p): q=s.M@np.append(p,1); return q[0]/q[2],q[1]/q[2],q[2]
def over(fr,layer,x0,y0):
    h,w=layer.shape[:2]; v=fr[y0:y0+h,x0:x0+w]; v*=1-layer[...,3:]*(1/255); v+=layer[...,:3]
def warp(im,Hm,blur=0,gain=1,size=None):
    """把圖貼到畫面。Hm 從圖的像素到畫面像素。回傳（貼好的小塊，左上角）"""
    h,w=im.shape[:2]; c=Hm@np.array([[0,w,w,0],[0,0,h,h],[1,1,1,1.]])
    if (c[2]<.05).any(): return None
    p=c[:2]/c[2]; g=int(blur*3)+3; x0,y0=np.maximum(np.floor(p.min(1)).astype(int)-g,0); x1,y1=np.minimum(np.ceil(p.max(1)).astype(int)+g,size or (W,H))
    if x1<=x0 or y1<=y0: return None
    o=cv2.warpPerspective(im,np.array([[1,0,-x0],[0,1,-y0],[0,0,1.]])@Hm,(int(x1-x0),int(y1-y0)),flags=cv2.INTER_LINEAR)
    if blur>.6: o=cv2.GaussianBlur(o,(0,0),blur)
    if gain!=1: o[...,:3]=np.minimum(o[...,:3]*gain,o[...,3:])
    return o,x0,y0
class Quad:
    """一塊貼圖平面：o 左上角，ex 往右一個像素，ey 往下一個像素（都是 3D 向量）"""
    def __init__(s,name,o,ex,ey): s.n,s.B=name,np.array([np.append(ex,0),np.append(ey,0),np.append(o,1)]).T
    def mat(s,M4,l=0): return M4@s.B@np.diag([2.**l,2.**l,1])
    def draw(s,sc,fr,A=np.eye(4)):
        cam=sc.cam; B=A@s.B; im=load(s.n) if isinstance(s.n,str) else s.n; q=cam.M@B@np.array([im[0].shape[1]/2,im[0].shape[0]/2,1]); size=np.linalg.norm(cam.k*B[:3,0])/max(q[2],.1)
        l=0 if size>.7 else 1 if size>.35 else 2; blur=sc.dof(q[2])
        n=np.cross(B[:3,0],B[:3,1]); n/=np.linalg.norm(n)+1e-9; gain=.80+.23*min(1,abs(n@SUN)/.62)       # 斜著時暗一點，像真的紙
        r=warp(im[l],cam.M@B@np.diag([2.**l,2.**l,1]),blur,gain); r and over(fr,*r)
    def shadow(s,sc,m,A=np.eye(4)):
        im=load(s.n) if isinstance(s.n,str) else s.n; r=warp(im[2],np.diag([.5,.5,1])@sc.cam.M@SHEAR@A@s.B@np.diag([4,4,1.]),size=(W//2,H//2))
        if r: o,x,y=r; v=m[y:y+o.shape[0],x:x+o.shape[1]]; np.maximum(v,o[...,3]/255,out=v)
def _wood():
    x=np.linspace(-1,1,24); v=(.55+.45*np.sqrt(1-x*x*.96))*(1-.25*x); a=np.ones((400,24,4),"f")*255; a[...,:3]=np.array([98,154,201])*v[None,:,None]; return [np.minimum(a,255),cv2.resize(a,(12,200)),cv2.resize(a,(6,100))]
WOOD=_wood()
class Item:
    on=False
    def show(s,v): s.on=v
class Card(Item):
    """站在桌上的紙片。vb 是畫這張圖時的範圍（x,y,寬,高），U 是一個畫圖單位等於多少桌面單位"""
    def __init__(s,name,vb,U=1/180): s.n,s.vb,s.U=name,vb,U
    def img(s,n): s.n=n
    def place(s,x,y,z=0,rx=0,ry=0,rz=0,s_=1): s.p,s.R,s.k=np.array([x,y,z],"d"),rot(rx,ry,rz),s_; s.y=y
    def quads(s):
        w=load(s.n)[0].shape[1]; e=s.vb[2]*s.U*s.k/w; o=s.R@np.array([s.vb[0],0,-s.vb[1]])*s.U*s.k+s.p; return [Quad(s.n,o,s.R@np.array([e,0,0]),s.R@np.array([0,0,-e]))]
class Sign(Item):
    """插在桌上的字牌。給它在畫面上的位置和寬度（像素），自己算該立在哪、多大"""
    def __init__(s,name,V,px,py,w,Y):
        c=Cam().aim(*V); g=c.f+c.r*((px-W/2)/c.k)+c.u*((H/2-py)/c.k); q=(Y-c.loc[1])/g[1]; s.c=c.loc+g*q; s.w=w/c.k*q; s.n=name; s.y=Y; s.flip(1)
    def flip(s,k,ry=0): s.R=rot(-90+90*k,ry,0)
    def quads(s):
        h,w=load(s.n)[0].shape[:2]; e=s.w/w; p=np.array([s.c[0],s.y,0]); f=lambda x,y,z:s.R@np.array([x,y,z]); z1=s.c[2]+h*e/2; top=s.c[2]-h*e/2+.35; o=[]
        for x in (-.28,.28): o.append(Quad(WOOD,p+f(x*s.w-.045,.05,top),f(.09/24,0,0),f(0,0,-top/400)))
        return o+[Quad(s.n,p+f(-s.w/2,0,z1),f(e,0,0),f(0,0,-e))]
class Ink(Item):
    """紅墨線。照筆畫長度長出來。upright 是畫在直立紙片上，不然就是畫在桌面"""
    def __init__(s,pts,w,upright=False):
        s.pts,s.w,s.up=np.array(pts,"d"),w,upright; s.L=np.append(0,np.cumsum(np.linalg.norm(np.diff(s.pts,axis=0),axis=1))); s.y=99
    def place(s,x,y,k=1): s.o=(x,y); s.k=k; s.y=y if s.up else 99
    def grow(s,u): s.u=u
    def xyz(s,p): return np.array([s.o[0]+p[0]*s.k,s.o[1],p[1]*s.k]) if s.up else np.array([s.o[0]+p[0]*s.k,s.o[1]+p[1]*s.k,.02])
    def at(s,u): n=s.L[-1]*u; return s.xyz([np.interp(n,s.L,s.pts[:,i]) for i in (0,1)])
    def draw(s,sc,fr):
        if s.u<=0: return
        n=np.linspace(0,s.L[-1]*s.u,max(int(90*s.u),2)); P=[sc.cam.px(s.xyz((np.interp(a,s.L,s.pts[:,0]),np.interp(a,s.L,s.pts[:,1])))) for a in n]; m=np.zeros((H,W),"u1"); hi=m.copy()
        for (a,b,z),(c,d,_) in zip(P,P[1:]):
            t=max(2,int(s.w*2*sc.cam.k/z)); q=[(int(v[0]*16),int(v[1]*16)) for v in ((a,b),(c,d))]; cv2.line(m,*q,255,t,cv2.LINE_AA,4); cv2.line(hi,(q[0][0],q[0][1]-t*3),(q[1][0],q[1][1]-t*3),255,max(1,t//5),cv2.LINE_AA,4)
        x,y,w,h=cv2.boundingRect(m)
        if w: c=np.s_[y:y+h,x:x+w]; m,hi,v=m[c],hi[c],fr[c]; a=(m/255.).astype("f")[...,None]; v*=1-a; v+=np.array([24,30,212],"f")*a; a=(hi/255.*.35).astype("f")[...,None]*(m[...,None]>0); v*=1-a; v+=np.array([150,150,255],"f")*a
def _pen(L=12.2,r=.46,p=40):
    """紅色原子筆的貼圖：照圓柱算明暗。p 是一個單位幾個像素，筆尖在最下面"""
    h,w=int(L*p),int(1.6*p); im=np.zeros((h,w,4),"f"); z=L-(np.arange(h)+.5)/p; x=(np.arange(w)+.5)/p-.8; a=lambda *k:np.interp(z,*zip(*k))
    R=a((0,.03),(.22,.09),(1.0,.27),(1.9,r),(7.4,r),(7.41,r*1.05),(7.85,r*1.05),(7.86,r),(L-.7,r),(L-.69,r*.55),(L,r*.5)); red,st,wh,dk=[np.array(c,"f") for c in ((20,26,222),(220,214,206),(236,244,248),(38,30,28))]
    C=np.where(((z>1.9)&(z<7.4)|(z>7.85)&(z<L-.7))[:,None],red,st); C=np.where(((z>7.4)&(z<7.85))[:,None],wh,C); C=np.where((z<.22)[:,None],dk,C)
    for b in (2.1,2.4,2.7,3.0): C=np.where(((z>b)&(z<b+.13))[:,None],dk,C)
    n=np.clip(x[None]/R[:,None],-1,1); g=np.sqrt(1-n*n*.98); s=.42+.62*np.clip(g*.8-n*.45,0,1); hl=np.exp(-((n+.42)/.10)**2)*.62+np.exp(-((n-.72)/.07)**2)*.16
    c=C[:,None]*s[...,None]; c=c+(255-c)*hl[...,None]; al=np.clip((R[:,None]-abs(x[None]))*p+.5,0,1)
    clip=((abs(x-.30)<.09)[None]&((z>8.0)&(z<11.2))[:,None]); c=np.where(clip[...,None],st*(.75+.25*np.cos((x-.30)*30))[None,:,None],c); al=np.where(clip,1,al)
    im[...,:3]=np.minimum(c,255)*al[...,None]; im[...,3]=al*255; return [im]+[cv2.resize(im,None,fx=.5**i,fy=.5**i,interpolation=cv2.INTER_AREA) for i in (1,2)]
PEN=_pen()
class Pen(Item):
    """紅筆。pos 是筆尖，back 往後倒幾度，side 往右倒幾度"""
    def place(s,pos,back=8,side=30,k=1): s.p=np.array(pos,"d"); s.a=rot(-back,side,0)@np.array([0,0,1.]); s.k=k; s.y=s.p[1]
    def quad(s,toward,far=None):
        L=PEN[0].shape[0]; w=PEN[0].shape[1]; e=s.k/40; t=0
        if far is not None:      # 筆尾伸到鏡頭後面就先裁掉
            c,f=far; d0=(s.p-c)@f; d1=(s.p+s.a*L*e-c)@f
            if d1<.8: t=int(math.ceil(L*(1-(d0-.8)/(d0-d1))/4)*4) if d0>.9 else L
        x=np.cross(toward,s.a); x/=np.linalg.norm(x); return Quad([PEN[0][t:],PEN[1][t//2:],PEN[2][t//4:]],s.p+s.a*(L-t)*e-x*w*e/2,x*e,-s.a*e) if t<L-8 else None
    def quads(s): return []
class Scene:
    wall=(112,92,62); far=29.5; dof_k=26
    def __init__(s,items,paper="paper",U=64): s.items=items; s.cam=Cam(); s.paper=load3(paper); s.U=U; s.x0=0; s.blocks=[]; s.pen=next((i for i in items if isinstance(i,Pen)),None)
    def dof(s,z): return min(14,s.dof_k*max(0,abs(1/max(z,.2)-1/s.cam.focus)*s.cam.focus-.10)) 
    def draw(s):
        cam=s.cam; fr=np.empty((H,W,3),"f"); fr[:]=s.wall; ph,pw=s.paper[0].shape[:2]
        yh=int(cam.px((cam.loc[0],s.far,0))[1]); y0=max(yh,0)
        G=cam.M@np.array([[1/s.U,0,s.x0-pw/2/s.U],[0,-1/s.U,s.far],[0,0,0],[0,0,1]])       # 桌面：貼圖像素到畫面
        # 桌面越遠縮得越小，照每一列的縮放挑圖的大小，遠處才不會有條紋
        ry=cam.f[None]+(-cam.u[None])*((np.arange(H)-H/2)/cam.k)[:,None]; z=np.where(ry[:,2]<-1e-3,cam.loc[2]/-np.minimum(ry[:,2],-1e-3),1e3); lv=np.log2(np.clip(s.U*z*z/(cam.k*cam.loc[2])*1.0,1,2**(len(s.paper)-1)-1e-3))
        fl=np.zeros((H,W,3),"f")
        for l in range(len(s.paper)):
            wt=np.clip(1-abs(lv-l),0,1); r=np.where((wt>0)&(np.arange(H)>=y0-4))[0]
            if len(r)==0: continue
            r0,r1=r[0],r[-1]+1; f=cv2.warpPerspective(s.paper[l],np.array([[1,0,0],[0,1,-r0],[0,0,1.]])@G@np.diag([2.**l,2.**l,1]),(W,int(r1-r0)),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); fl[r0:r1]+=f*wt[r0:r1,None,None].astype("f")
        m=np.zeros((H//2,W//2),"f"); vis=[i for i in s.items if i.on]
        for i in vis:
            for q in i.quads() if not isinstance(i,(Ink,)) else []: q.shadow(s,m)
            if isinstance(i,Pen): q=i.quad(-SUN); q and q.shadow(s,m)
        for b in s.blocks: s.box(m,*b,shadow=True)
        m=cv2.resize(cv2.GaussianBlur(m,(0,0),3.5),(W,H))[...,None]*.46; yy=np.linspace(1.04,.93,H)[:,None,None]
        fl=fl*np.array([.90,.955,.99],"f")*yy*(1-m*np.array([.78,.95,1.06],"f"))
        a=np.clip((np.arange(H)-y0+3)/6,0,1)[:,None,None] if yh>0 else 1; fr=(fr*(1-a)+fl*a).astype("f")
        for b in s.blocks: s.box(fr,*b)
        o=sorted([i for i in vis if i is not s.pen],key=lambda i:-i.y)
        if s.pen in vis:      # 筆是斜的：跟每樣東西比同一個高度時誰比較靠近鏡頭
            z=lambda i:i.c[2] if isinstance(i,Sign) else 0
            o.insert(max([n+1 for n,i in enumerate(o) if i.y>s.pen.p[1]+s.pen.a[1]*z(i)/s.pen.a[2]],default=0),s.pen)
        for i in o:
            if isinstance(i,Ink): i.draw(s,fr)
            elif isinstance(i,Pen): q=i.quad(-cam.f,(cam.loc,cam.f)); q and q.draw(s,fr)
            else:
                for q in i.quads(): q.draw(s,fr)
        return fr
    def box(s,fr,c,size,col,shadow=False):
        """桌上的方塊（橡皮擦這類道具），都放在後面，反正會糊掉"""
        x,y,z=c; a,b,h=[v/2 for v in size]; P=lambda *v:s.cam.px(v)[:2]
        if shadow:
            t=[(np.array([x+i*a,y+j*b,z+k*h])) for i in (-1,1) for j in (-1,1) for k in (-1,1)]; q=[s.cam.px((SHEAR@np.append(v,1))[:3]) for v in t]
            if min(v[2] for v in q)>.5: h_=cv2.convexHull(np.array([v[:2] for v in q],"f")/2); cv2.fillConvexPoly(fr,h_.astype("i4"),1.,cv2.LINE_AA)
            return
        if s.cam.px((x,y,z))[2]<1: return
        col=np.array(col,"f"); side=1 if s.cam.loc[0]>x else -1
        F=[(g,np.array([P(*v) for v in q])) for g,q in ((.78,[(x+side*a,y-b,z-h),(x+side*a,y+b,z-h),(x+side*a,y+b,z+h),(x+side*a,y-b,z+h)]),(1.02,[(x-a,y-b,z+h),(x+a,y-b,z+h),(x+a,y+b,z+h),(x-a,y+b,z+h)]),(.9,[(x-a,y-b,z-h),(x+a,y-b,z-h),(x+a,y-b,z+h),(x-a,y-b,z+h)]))]
        p=np.vstack([q for _,q in F]); x0,y0=np.maximum(p.min(0).astype(int)-24,0); x1,y1=np.minimum(p.max(0).astype(int)+24,(W,H))
        if x1<=x0 or y1<=y0: return
        L=np.zeros((y1-y0,x1-x0,4),"f")
        for g,q in F: cv2.fillConvexPoly(L,(q-(x0,y0)).astype("i4"),tuple(float(v) for v in np.minimum(col*g,255))+(255.,),cv2.LINE_AA)
        over(fr,cv2.GaussianBlur(L,(0,0),7),x0,y0)
def load3(n):
    im=cv2.imread(TA+n+".png"); L=[im]
    for _ in range(5): L.append(cv2.resize(L[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    return L
_v=None
def finish(fr):
    """四角壓暗一點，轉成 8 位元"""
    global _v
    if _v is None: y,x=np.mgrid[-1:1:H*1j,-1:1:W*1j]; _v=(1.02-.13*np.clip(x*x*.6+y*y*.7-.25,0,1))[...,None].astype("f")
    return np.clip(fr*_v,0,255).astype("u1")
