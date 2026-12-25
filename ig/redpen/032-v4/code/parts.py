"""內頁零件：底色、紅筆、螢光筆、頁首、花盆、土、水杯"""
import sheet; from sheet import *; from props import *
YB='#FFDF4D'; PW='#F8F5EC'; O='out/'; NP=6
def base(c,tex=1.2,seed=5):
    im=np.ones((H*S,W*S,3),'f')*hx(c); r=np.random.default_rng(seed)
    return im+cv2.resize(r.normal(0,1,(27,22)).astype('f'),(W*S,H*S),interpolation=cv2.INTER_CUBIC)[...,None]*tex
class Pg:
    def __init__(s,c): s.im=base(c); s.k=0; s.rng=np.random.default_rng(6)
    def d(s,b,defs=''): s.im=over(s.im,svg(b,defs=defs))
    def m(s,pts,w=10,c=RED): s.k+=1; s.im=ink(s.im,stroke(pts,w,s.k*2),c)
    def seg(s,a,b,w=10,j=5,c=RED):
        u=np.linspace(0,1,900); k=s.rng.uniform(-j,j,2); s.m([(a[0]+(b[0]-a[0])*t+k[0]*math.sin(t*3.1),a[1]+(b[1]-a[1])*t+k[1]*math.sin(t*3.1)) for t in u],w,c)
    def bez(s,p,w=10):
        u=np.linspace(0,1,1200)[:,None]; a,b,c,d=[np.array(q,'f') for q in p]; s.m(((1-u)**3*a+3*(1-u)**2*u*b+3*(1-u)*u*u*c+u**3*d).tolist(),w)
    def circ(s,x,y,rx,ry,a0=-2.2,w=12): s.m([(x+rx*(1.03+.1*(i/2400-.4))*math.cos(a0+i/2400*6.9),y+ry*(1.03+.1*(i/2400-.4))*math.sin(a0+i/2400*6.9)) for i in range(2401)],w)
    def hl(s,x0,x1,y,t,rot=0):
        s.im=mult(s.im,svg(f'<g transform="rotate({rot} {(x0+x1)/2} {y})"><path d="M{x0} {y-t+4}L{x1} {y-t-5}Q{x1+10} {y} {x1-5} {y+t-3}L{x0+7} {y+t+4}Q{x0-9} {y} {x0} {y-t+4}Z" fill="{YL}"/></g>'),.97)
    def head(s,n,c1=RED,c2=RED): s.d(T(60,84,'老師的紅筆 No.032',34,c1,wt=700)+T(1020,84,f'{n}／{NP}',34,c2,wt=700,anchor='end'))
    def strip(s,y,a,t,rot=-2,h=150,x0=70,x1=1010):
        """撕下來的一條紙：標籤加紅筆手寫"""
        r=np.random.default_rng(int(y)); top=[(x,y+r.uniform(-3,3)) for x in np.linspace(x0,x1,40)]; bot=[(x,y+h+r.uniform(-5,5)) for x in np.linspace(x1,x0,40)]
        p='M'+'L'.join(f'{a:.1f} {b:.1f}' for a,b in top+bot)+'Z'; g=f'<g transform="rotate({rot} 540 {y+h/2})">'
        sh=svg(g+f'<path d="{p}" fill="#000"/></g>')[...,3]; sh=cv2.GaussianBlur(cv2.warpAffine(sh,np.array([[1,0,8*S],[0,1,12*S]],'f'),(W*S,H*S)),(0,0),9*S)/255
        s.im=s.im*(1-.38*sh[...,None]); s.d(g+f'<path d="{p}" fill="#FBF9F2"/>'+T(x0+44,y+h*.67,a,58,BK)+T(x0+220,y+h*.70,t,86,RED,HND,400,x_=f'stroke="{RED}" stroke-width="2.2"')+'</g>')
    def save(s,p): save(noise(s.im,4),p)
def plant(cx,gy,kind,s,k=1.0,f='#D9825A',fs='#C06A45'):
    b=''.join(sprout(x,h,b_,g,c1,c2,s,7,t) for x,h,b_,g,c1,c2,t in kind)
    pt=pot().replace('fill="#FFF"',f'fill="{f}"').replace(f'fill="{TEAL}"',f'fill="{fs}"').replace(f'stroke="{K}"',f'stroke="{s}"')
    return G(b+pt,cx,gy-200*k,0,k)
GRN=lambda x,h,b,g,t=17:(x,h,b,g,'#4F9A4E','#A6CB79',t)
PAL=lambda x,h,b,g,t=13:(x,h,b,g,'#E8C95C','#F3E49A',t)
def soil(): return P_("M-120 60C-110 0 -60 -10 -40 -44C-10 -84 40 -70 56 -36C84 -20 112 10 120 60Z",'#8A5A3C')+''.join(C(x,y,6,'#5E3A25','none',0) for x,y in((-60,30),(-20,-10),(30,-40),(20,20),(70,24),(-84,46),(54,-4)))
def P_(d,f): return P(d,f,BK,9)
def beans():
    pts=[(-96,-34),(-48,-44),(0,-32),(50,-46),(98,-30),(-90,26),(-42,16),(8,30),(54,14),(100,28)]
    return ''.join(f'<g transform="translate({x} {y}) rotate({(i*47)%70-35})"><ellipse rx="25" ry="18" fill="#7DAE57" stroke="{BK}" stroke-width="7"/><path d="M-9 -8H9" stroke="#F8F5EC" stroke-width="5" stroke-linecap="round"/></g>' for i,(x,y) in enumerate(pts))
def cup(): return P_("M-74 -76H78L98 -92L70 74Q0 86 -64 74Z",'#FFFFFF')+P("M-66 -10Q0 4 80 -10L69 70Q0 80 -60 70Z",'#7CC0DE','none')+P("M-74 -76H78L98 -92L70 74Q0 86 -64 74Z",'none',BK,9)+P("M20 -46H56M30 -18H54M20 10H52M30 38H50",'none',BK,6)
