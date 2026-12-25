"""No.032 封面。python3 cover.py"""
from common import *
R=-4.0
rng=np.random.default_rng(8)
G=lambda b:f'<g transform="rotate({R} 540 675)">{b}</g>'
im=np.ones((H*S,W*S,3),'f')*hx('#F8F5EC')
im+=cv2.resize(rng.normal(0,1,(27,22)).astype('f'),(W*S,H*S),interpolation=cv2.INTER_CUBIC)[...,None]*1.6
L=['小明想知道光照對豆苗的影響。他用','兩個相同的花盆，裝入等量的土，各','種十顆綠豆，每天澆一樣多的水。甲','盆照光，乙盆蓋著紙箱不照光。七','天後，他測量兩盆豆苗的高度。','這題在問哪兩件事的關係？']
fs=53; lh=96; x0=118; y0=738; GP=34
GAPS={3:(1,3),4:(11,13)}
def px(i,k): return x0+k*fs+GP*sum(k>=g for g in GAPS.get(i,()))
# 螢光筆：每行一筆，兩端不齊，疊到的地方深一點
hl=''
for i,s in enumerate(L):
    x1=px(i,len(s))-(GP if i==4 else 0)+rng.uniform(4,22); xa=x0-rng.uniform(10,24); y=y0+i*lh-fs*.36; d=rng.uniform(-5,5); t=33
    im=mult(im,svg(G(f'<path d="M{xa} {y-t+d}L{x1} {y-t-d+rng.uniform(-3,3)}Q{x1+7} {y} {x1-3} {y+t-d}L{xa+4} {y+t+d}Q{xa-6} {y} {xa} {y-t+d}Z" fill="#FFE14A"/><path d="M{xa+6} {y+t*.45+d}L{x1-4} {y+t*.45-d}L{x1-5} {y+t-d-3}L{xa+8} {y+t+d-3}Z" fill="#FFD93A" opacity=".55"/>')),.96)
q=''.join(T(px(i,k),y0+i*lh,c,fs,'#20222B','Noto Serif TC',500) for i,s in enumerate(L) for k,c in enumerate(s))
q+=T(x0-60,y0,'7.',46,'#20222B','Noto Serif TC',500)
o=['(A) 澆水量和高度','(B) 光照和高度','(C) 土量和高度','(D) 顆數和高度']
for i,s in enumerate(o[:2]): q+=T(x0+(i%2)*470,y0+6*lh-6,s,44,'#20222B','Noto Serif TC',500)
tl=T(84,282,'整題都畫重點',157,'#14161D')+T(78,524,'等於沒畫',236,'#14161D')
hd=T(84,628,'實驗題其實只要<tspan font-weight="800" fill="#14161D">圈兩個詞</tspan>。',52,'#3B3E48','Chiron GoRound TC',500)+T(92,106,'老師的紅筆 No.032',36,RED,wt=700)+T(1020,106,'往左滑',36,RED,wt=700,anchor='end')
im=over(im,svg(G(q+tl+hd)))
def rot(x,y): a=math.radians(R); return 540+(x-540)*math.cos(a)-(y-675)*math.sin(a),675+(x-540)*math.sin(a)+(y-675)*math.cos(a)
c1=rot(px(3,1)+fs,y0+3*lh-fs*.37); c2=rot(px(4,11)+fs,y0+4*lh-fs*.37)
def loop(c,a0,seed):
    n=1800; o=[]
    for i in range(n+1):
        u=i/n; a=a0+u*2*math.pi*1.10; r=1.035+.13*(u-.4); o.append((c[0]+73*r*math.cos(a),c[1]+66*r*math.sin(a)))
    return o
for c,a0,s in((c1,-2.2,0),(c2,-.35,2)): p=loop(c,a0,s); im=ink(im,stroke(p,9,s))
im=pen(im,p[-1],118,1.12)
y,x=np.mgrid[-1:1:H*S*1j,-1:1:W*S*1j]; im*=(1.01-.07*np.clip(x*x*.6+y*y*.7-.2,0,1))[...,None]
save(noise(im,3.5),OUT+'/p1.jpg')
