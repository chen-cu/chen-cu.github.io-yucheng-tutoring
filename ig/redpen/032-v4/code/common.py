import sys,io,math,os
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,'out'); os.makedirs(OUT,exist_ok=True)
import numpy as np,cv2,resvg_py
from PIL import Image
W,H,S=1080,1350,2
F=[os.path.join(HERE,'fonts',f) for f in('NotoSansTC-Black.ttf','NotoSansTC-Bold.ttf','NotoSerifTC-Medium.ttf','NotoSerifTC-Black.ttf','Iansui.ttf','GoRound-Medium.ttf','GoRound-ExtraBold.ttf')]
hx=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],'f')
RED='#D8261C'; INK='#1B2740'
def svg(body,w=W,h=H,s=S,defs=''):
    t=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w*s}" height="{h*s}"><defs>{defs}</defs>{body}</svg>'
    return np.asarray(Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=t,font_files=F,skip_system_fonts=True)))).convert('RGBA')).astype('f')
def over(im,l,op=1):
    a=l[...,3:]/255*op; return im*(1-a)+l[...,:3]*a
def mult(im,l,op=1):
    a=l[...,3:]/255*op; return im*(1-a)+im*l[...,:3]/255*a
def T(x,y,s,size,fill=INK,fam='Noto Sans TC',wt=900,anchor='start',x_=''):
    return f'<text x="{x}" y="{y}" font-family="{fam}" font-weight="{wt}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" {x_}>{s}</text>'
def stroke(pts,w,seed=0):
    """紅筆線：粗細微變、圓頭"""
    g=np.zeros((H*S,W*S),'uint8'); n=len(pts)
    for i,(x,y) in enumerate(pts):
        r=w/2*(1+.13*math.sin(i/n*9+seed)); cv2.circle(g,(int(x*S*16),int(y*S*16)),int(r*S*16),255,-1,cv2.LINE_AA,4)
    return cv2.GaussianBlur(g,(0,0),.7).astype('f')
def ring(cx,cy,rx,ry,a0=-2.2,turns=1.09,n=1800):
    return [(cx+(rx+9*(i/n-.5))*math.cos(a0+i/n*2*math.pi*turns),cy+(ry+9*(i/n-.5))*math.sin(a0+i/n*2*math.pi*turns)) for i in range(n+1)]
def ink(im,g,c=RED):
    r=np.random.default_rng(1); n=cv2.GaussianBlur(r.normal(0,1,g.shape).astype('f'),(0,0),2.2)*4
    a=(g/255*np.clip(.93+n*.10,.7,1))[...,None]; return im*(1-a)+hx(c)*a
def noise(im,amt=5,sig=1.1,seed=3):
    r=np.random.default_rng(seed); n=cv2.GaussianBlur(r.normal(0,1,im.shape[:2]).astype('f'),(0,0),sig)*sig*1.8; return im+n[...,None]*amt
def save(im,p):
    im=np.clip(im,0,255).astype('uint8'); im=cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA); Image.fromarray(im).save(p,quality=95,subsampling=0)
def pen(im,tip,ang,k,shadow=(26,34),L=12.2):
    """真筆的貼圖：筆尖在 tip，ang 是筆身方向（度，0 往上，正的往右倒）"""
    from paper3d import PEN
    q=PEN[0]; h,w=q.shape[:2]; a=math.radians(ang); s=k*S
    M=np.array([[math.cos(a)*s,-math.sin(a)*s,0],[math.sin(a)*s,math.cos(a)*s,0]],'f'); 
    M[:,2]=np.array(tip,'f')*S-M[:,:2]@np.array([w/2,h-1])
    l=cv2.warpAffine(q,M,(W*S,H*S),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC)
    # 影子越靠筆尾離得越遠
    sh=np.zeros((H*S,W*S),'f')
    M2=M.copy(); d=math.radians(6); M2[:,:2]=np.array([[math.cos(a+d),-math.sin(a+d)],[math.sin(a+d),math.cos(a+d)]])*s; M2[:,2]=np.array(tip,'f')*S+np.array([4,8])*S*.5-M2[:,:2]@np.array([w/2,h-1])
    sh=cv2.GaussianBlur(cv2.warpAffine(q[...,3],M2,(W*S,H*S)),(0,0),11*S/2)/255
    im=im*(1-.34*sh[...,None]); al=np.clip(l[...,3:]/255,0,1); return im*(1-al)+np.clip(l[...,2::-1],0,255)
