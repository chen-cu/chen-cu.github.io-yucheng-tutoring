"""No.032 第 2 到 6 頁。python3 pages.py 全部，python3 pages.py p3 只做一頁"""
from parts import *
from PIL import ImageFont
_f={}
GO='Chiron GoRound TC'; BD='#3B3E48'
def adv(s,fs,b=False):
    k=(fs,b)
    if k not in _f: _f[k]=ImageFont.truetype(F[-1 if b else -2],fs)
    return _f[k].getlength(s)
def body(P,L,x,y,fs=54,lh=86,c=BD,keys=(),kc=None,hl=True):
    """說明文：圓體 Medium，比標題淡一階。只有 keys 加粗，淺底再鋪螢光筆，深底改 kc 色。回傳 {詞:(左,右,基線)}"""
    b='';R={}
    for i,s in enumerate(L):
        X=x;yy=y+i*lh;seg=[(s,0)]
        for k in keys: seg=[z for t,f in seg for z in ([(t,f)] if f or k not in t else [(t[:t.index(k)],0),(k,1),(t[t.index(k)+len(k):],0)])]
        for t,f in seg:
            if not t: continue
            w=adv(t,fs,f)
            if f:
                R[t]=(X,X+w,yy)
                if hl and not kc: P.hl(X-5,X+w+5,yy-fs*.36,fs*.62)
            b+=T(f'{X:.1f}',yy,t,fs,(kc or BK) if f else c,GO,800 if f else 500,x_='xml:space="preserve"'); X+=w
    P.d(b); return R
def torn(P,x0,y0,x1,y1,rot=0,seed=3,fill='#FBF9F2',shadow=.36):
    r=np.random.default_rng(seed); n=36
    p='M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in [(x,y0+r.uniform(-4,4)) for x in np.linspace(x0,x1,n)]+[(x,y1+r.uniform(-5,5)) for x in np.linspace(x1,x0,n)])+'Z'
    g=f'<g transform="rotate({rot} {(x0+x1)/2} {(y0+y1)/2})"><path d="{p}" fill="%s"/></g>'
    sh=svg(g%'#000')[...,3]; sh=cv2.GaussianBlur(cv2.warpAffine(sh,np.array([[1,0,5*S],[0,1,9*S]],'f'),(W*S,H*S)),(0,0),8*S)/255
    P.im=P.im*(1-shadow*sh[...,None]); P.d(g%fill)
O=OUT+'/'
def p2():
    P=Pg(PW); P.head(2); P.d(T(54,262,'為什麼越讀越亂？',121,BK))
    body(P,['花盆、土、水、天數全寫在題目裡，','但真正在比的只有兩件事：','故意改了什麼，最後量了什麼。'],60,390,54,84,keys=('故意改了什麼','最後量了什麼'))
    # 從考卷剪下來的詞：配角灰、小；主角大、黃
    for (t,x,y,fs,r) in (('兩個相同的花盆',300,646,50,-5),('等量的土',800,682,50,4),('十顆綠豆',890,846,50,-5),('每天澆一樣多的水',284,1262,50,-3),('七天後',180,1080,50,7)):
        w=len(t)*fs/2+26; torn(P,x-w,y-44,x+w,y+44,r,int(x),'#ECE9DF',.22); P.d(f'<g transform="rotate({r} {x} {y})">'+T(x,y+18,t,fs,'#8C897F',SER,500,'middle')+'</g>')
    for (t,x,y,r,a0) in (('照光',320,860,-4,-2.2),('高度',752,1090,3,-.6)):
        torn(P,x-184,y-100,x+184,y+100,r,int(y),YL,.42); P.d(f'<g transform="rotate({r} {x} {y})">'+T(x,y+61,t,168,BK,SER,900,'middle')+'</g>'); P.circ(x,y,232,134,a0,11)
    hw=lambda x,y,t:T(x,y,t,80,RED,HND,400,x_=f'stroke="{RED}" stroke-width="2"')
    P.d(hw(588,886,'改了')+hw(330,1124,'量了')); P.save(O+'p2.jpg')
def p3():
    P=Pg(YB); M=540; P.im[:,M*S:]=base(BK)[:,M*S:]
    df=f'<clipPath id="l"><rect width="{M}" height="{H}"/></clipPath><clipPath id="r"><rect x="{M}" width="{M}" height="{H}"/></clipPath>'
    P.head(3,BK,PW); t=lambda c:T(540,356,'找改了什麼',186,c,anchor='middle')
    P.d(f'<g clip-path="url(#l)">{t(BK)}</g><g clip-path="url(#r)">{t(PW)}</g>',df)
    P.d(T(60,154,'第一步',48,RED,wt=900))
    kd=[GRN(-58,120,-14,58),GRN(56,112,14,56),GRN(0,150,4,64)]
    P.d('<g clip-path="url(#l)">'+''.join(f'<path d="M0 700L{a} 1350L{a+70} 1350Z" fill="#FFF3B0" opacity=".8"/>' for a in(20,150,280,410))+'</g>',df)
    gy=1186; k=1.0; dy=gy-880
    P.d(plant(270,gy,kd,BK,k)); P.d(plant(810,gy,kd,'#0B0C10',k)); P.d(f'<g transform="translate(0 {dy})"><rect x="614" y="452" width="392" height="444" fill="#0B0C10" opacity=".5"/><path d="M612 896V462L646 432H974L1008 462V896" fill="none" stroke="#C89B66" stroke-width="20" stroke-linejoin="round"/><path d="M612 462H1008" stroke="#A87C49" stroke-width="8"/><path d="M786 434V470H834V434" fill="#E3C79B" stroke="#A87C49" stroke-width="4"/></g>')
    P.d(T(270,gy-62,'甲盆',58,PW,anchor='middle')+T(810,gy-62,'乙盆',58,'#D9D4C6',anchor='middle'))
    torn(P,-30,404,1110,706,0,5)
    body(P,['比比看甲盆和乙盆哪裡不同。','甲盆照光，乙盆蓋紙箱，','所以改的是「有沒有照光」。'],60,490,56,86,keys=('有沒有照光',))
    P.d(T(270,1282,'照光',72,BK,anchor='middle')+T(810,1282,'蓋紙箱',72,PW,anchor='middle')); P.seg((180,1306),(360,1302),11,3); P.seg((690,1304),(930,1307),11,3)
    P.save(O+'p3.jpg')
def p4():
    P=Pg('#F4F3EC'); P.d(''.join(f'<path d="M{v} 0V1350M0 {v}H1080" stroke="#9DB8C9" stroke-width="{3 if v%150==0 else 1.2}" opacity="{.6 if v%150==0 else .42}"/>' for v in range(0,1351,30))); P.head(4,BK,BK)
    P.d(T(60,154,'第二步',48,RED,wt=900)+''.join(T(160,356+i*217,c,204,BK,anchor='middle') for i,c in enumerate('找量了什麼')))
    body(P,['找「測量、記錄、觀察」','這些字，後面接的就是。','這題是測量「豆苗的高度」。'],318,196,53,86,keys=('測量、記錄、觀察','豆苗的高度'))
    torn(P,296,448,1044,640,-1.5,9); q='他測量兩盆豆苗的高度。'; fs=58; xs=[320+i*fs+(22 if i>=1 else 0)+(22 if i>=3 else 0)-(0 if i<8 else 0)+(14 if i>=8 else 0)+(24 if i>=10 else 0) for i in range(len(q))]
    P.d('<g transform="rotate(-1.5 670 544)">'+''.join(T(x,592,c,fs,TX if c in '測量高度' else '#8C897F',SER,900 if c in '測量高度' else 500) for x,c in zip(xs,q))+'</g>')
    m=(xs[1]+fs,576); h=(xs[8]+fs,562); P.circ(*m,76,50,-2.2,8); P.circ(*h,76,50,-.6,8)
    P.bez([(m[0]+30,m[1]-54),(m[0]+110,m[1]-112),(h[0]-120,h[1]-108),(h[0]-14,h[1]-62)],8); P.seg((h[0]-14,h[1]-62),(h[0]-54,h[1]-66),8,2); P.seg((h[0]-14,h[1]-62),(h[0]-34,h[1]-98),8,2)
    gy=1290; k=.9; h1,h2=440,165; xa,xb=470,848
    P.d(plant(xa,gy,[GRN(-60,130,-20,66),GRN(58,120,20,64),GRN(0,h2,4,76)],BK,k)+plant(xb,gy,[PAL(-54,360,-30,38),PAL(56,320,28,36),PAL(4,h1,14,44)],BK,k)+T(xa,gy-60,'甲盆',52,PW,anchor='middle')+T(xb,gy-60,'乙盆',52,PW,anchor='middle'))
    b=gy-200*k; ty=b-h1*k; sy=b-h2*k; X=xa
    P.seg((400,ty-6),(812,ty-4),10); P.seg((X,ty+12),(X,sy-58),11)
    for a in ((ty+50,ty+10),(sy-96,sy-56)):
        for dx in(-28,28): P.seg((X+dx,a[0]),(X,a[1]),11,2)
    P.save(O+'p4.jpg')
def p5():
    P=Pg(YB); P.head(5,BK,BK)
    P.d(T(60,154,'第三步',48,RED,wt=900)+T(54,300,'確認其他都一樣',138,BK))
    body(P,['土和水都一樣，高度不同才能說是','光造成的。水如果也不同，','就分不出是誰的影響。'],60,422,54,86,keys=('都一樣',),hl=False)
    P.seg((64,444),(60+adv('土和水',54)+adv('都一樣',54,True),440),8,3)
    torn(P,48,640,500,1296,-1,21); torn(P,580,640,1032,1296,1,22)
    P.d(T(274,722,'甲盆',58,BK,anchor='middle')+T(806,722,'乙盆',58,BK,anchor='middle'))
    for i,(n,g,k) in enumerate((('土',soil(),1.3),('水',cup(),1.3))):
        y=860+i*286; P.d(G(g,274,y,0,k)+G(g,806,y,0,k)); 
        P.d(f'<circle cx="540" cy="{y}" r="98" fill="{PW}"/>'); P.circ(540,y,94,94,-2+i,12); P.d(T(540,y+2,n,76,BK,anchor='middle')); P.seg((498,y+28),(582,y+25),10,2); P.seg((498,y+52),(582,y+50),10,2)
    P.save(O+'p5.jpg')
def p6():
    P=Pg(BK); P.head(6,PW,PW); P.d(T(54,262,'最後才看選項',160,YB))
    body(P,['改的是光照，量的是高度，所以選 B。','A 錯在澆水量兩盆都一樣，','根本沒有改。'],60,378,54,88,'#CFCBBF',keys=('改的是光照，量的是高度','澆水量兩盆都一樣'),kc=YB)
    torn(P,70,620,1010,1180,-2,2,PW,.5); hw=lambda x,y,t,f=62:T(x,y,t,f,RED,HND,400,x_=f'stroke="{RED}" stroke-width="1.8"')
    P.d('<g transform="rotate(-2 540 900)">'+T(122,752,'(A) 澆水量和高度',80,'#8C897F',SER,500)+hw(250,842,'兩盆都一樣，沒有改')+T(122,994,'(B) 光照和高度',88,TX,SER,900)+hw(296,1100,'改的')+hw(558,1100,'量的')+'</g>')
    a=lambda x,y:(540+(x-540)*.99939+(y-900)*.0349,900-(x-540)*.0349+(y-900)*.99939)
    P.seg(a(254,774),a(488,774),9,3)
    for p,q in ((a(840,690),a(930,780)),(a(930,690),a(840,780))): P.seg(p,q,15,3)
    P.seg(a(274,1016),a(442,1016),9,3); P.seg(a(536,1016),a(704,1016),9,3)
    P.seg(a(810,980),a(850,1028),17,3); P.seg(a(850,1028),a(944,890),17,3)
    im=Image.open(os.path.join(HERE,'../../../../tools/value-card/logo.png')).convert('RGB'); d=svg('<circle cx="540" cy="540" r="478" fill="#fff"/>',1080,1080,1)[...,3]
    l=cv2.resize(np.dstack([np.asarray(im,'f'),d]),(96*S,96*S),interpolation=cv2.INTER_AREA); t=np.zeros((H*S,W*S,4),'f'); X,Y=924*S,1212*S; t[Y:Y+96*S,X:X+96*S]=l
    P.im=over(P.im,t); P.d(T(904,1254,'宇誠文理家教團',32,PW,wt=700,anchor='end')+T(904,1292,'孩子的專屬家教團隊',26,'#C9C5B8',wt=700,anchor='end')); P.save(O+'p6.jpg')
if __name__=='__main__':
    for n in sys.argv[1:] or ['p2','p3','p4','p5','p6']: globals()[n]()
