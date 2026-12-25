"""老師的紅筆：考卷螢光筆版型。每頁都在同一張斜 4 度的考卷上。座標是轉之前的座標。"""
from common import *
R=-4.0; BK='#14161D'; TX='#20222B'; YL='#FFE14A'
SER,SAN,HND='Noto Serif TC','Noto Sans TC','Iansui'
def rot(x,y): a=math.radians(R); return 540+(x-540)*math.cos(a)-(y-675)*math.sin(a),675+(x-540)*math.sin(a)+(y-675)*math.cos(a)
class Page:
    def __init__(s,seed=8):
        s.rng=np.random.default_rng(seed); s.im=np.ones((H*S,W*S,3),'f')*hx('#F8F5EC')
        s.im+=cv2.resize(s.rng.normal(0,1,(27,22)).astype('f'),(W*S,H*S),interpolation=cv2.INTER_CUBIC)[...,None]*1.6; s.k=0
    def draw(s,b): s.im=over(s.im,svg(f'<g transform="rotate({R} 540 675)">{b}</g>'))
    def hl(s,xa,x1,y,t=33):
        """螢光筆一筆：xa 到 x1，y 是字的中線，t 是半高"""
        r=s.rng; d=r.uniform(-5,5); b=f'<path d="M{xa} {y-t+d}L{x1} {y-t-d+r.uniform(-3,3)}Q{x1+7} {y} {x1-3} {y+t-d}L{xa+4} {y+t+d}Q{xa-6} {y} {xa} {y-t+d}Z" fill="{YL}"/><path d="M{xa+6} {y+t*.45+d}L{x1-4} {y+t*.45-d}L{x1-5} {y+t-d-3}L{xa+8} {y+t+d-3}Z" fill="#FFD93A" opacity=".55"/>'
        s.im=mult(s.im,svg(f'<g transform="rotate({R} 540 675)">{b}</g>'),.96)
    def mark(s,pts,w=9): s.k+=1; s.last=pts[-1]; s.im=ink(s.im,stroke(pts,w,s.k*2))
    def circle(s,x,y,rx=73,ry=66,a0=-2.2):
        c=rot(x,y); o=[]
        for i in range(1801): u=i/1800; a=a0+u*2*math.pi*1.10; r=1.035+.13*(u-.4); o.append((c[0]+rx*r*math.cos(a),c[1]+ry*r*math.sin(a)))
        s.mark(o)
    def line(s,x0,x1,y,w=8):
        b=s.rng.uniform(-5,5); u=np.linspace(0,1,900); s.mark([rot(x0+(x1-x0)*t,y+b*math.sin(t*3)+2*math.sin(t*11)) for t in u],w)
    def tick(s,x,y,k=1):
        p=[rot(x+a*k,y+b*k) for a,b in zip(np.interp(np.linspace(0,1,900),[0,.3,1],[-26,-4,46]),np.interp(np.linspace(0,1,900),[0,.3,1],[-2,26,-44]))]; s.mark(p,10)
    def pen(s,at=None,ang=118,k=1.12): s.im=pen(s.im,at or s.last,ang,k)
    def head(s,right,no='032'): s.draw(T(92,94,f'老師的紅筆 No.{no}',36,RED,wt=700)+T(1020,94,right,36,RED,wt=700,anchor='end'))
    def save(s,p):
        y,x=np.mgrid[-1:1:H*S*1j,-1:1:W*S*1j]; s.im*=(1.01-.07*np.clip(x*x*.6+y*y*.7-.2,0,1))[...,None]; save(noise(s.im,3.5),p)
def para(P,L,x0,y0,fs,lh,gaps={},fill=TX,GP=26):
    """逐字排宋體。gaps={行:(第幾個字前面多空)}，給紅筆圈留位置。回傳 px(行,字)"""
    px=lambda i,k: x0+k*fs+GP*sum(k>=g for g in gaps.get(i,()))
    P.draw(''.join(T(px(i,k),y0+i*lh,c,fs,fill(i,k) if callable(fill) else fill,SER,500) for i,s in enumerate(L) for k,c in enumerate(s))); return px
def notes(P,rows,y0,lh=104,new=None):
    """三行筆記：黑體標籤＋紅筆手寫。rows=[(標籤,內容或None)]"""
    b=''
    for i,(a,t) in enumerate(rows):
        y=y0+i*lh; b+=T(92,y,a,50,BK if t else '#B9B5AA')+f'<path d="M262 {y+20}H1014" stroke="{"#8E8B84" if t else "#CFCBC0"}" stroke-width="2.5"/>'
        if t: b+=T(276,y+2,t,68,RED,HND,400,x_=f'stroke="{RED}" stroke-width="1.8"')
    P.draw(b)
