from cast import P,C,G,K,W_,TEAL
import math
def leaf(x,y,a,l,w,f='#A9C98A',s=K,sw=7):
    return f'<g transform="translate({x} {y}) rotate({a})">'+P(f"M0 0C{l*.25} {-w} {l*.75} {-w} {l} 0C{l*.75} {w} {l*.25} {w} 0 0Z",f,s,sw)+P(f"M{l*.1} 0L{l*.8} 0","none",s,sw*.55)+'</g>'
def sprout(x,h,bend,big,f,stem,s=K,sw=7,t=15):
    """一株豆苗：底在 (x,0)，往上 h。big 是葉長"""
    tx=x+bend; d=f"M{x} 6C{x-bend*.6} {-h*.4} {tx+bend*.5} {-h*.7} {tx} {-h}"
    b=P(d,s=s,w=t+sw*1.6)+P(d,s=stem,w=t)
    return b+leaf(tx,-h,-28,big,big*.34,f,s,sw)+leaf(tx,-h,-152,big*.95,big*.34,f,s,sw)
def pot(w=250,h=190):
    """花盆，口在 y=0，底在 y=h"""
    a=w/2; b=a*.74
    return P(f"M{-a+14} 34L{-b} {h}Q0 {h+14} {b} {h}L{a-14} 34Z",W_,w=9)+P(f"M{b*.25} 40L{b*.2} {h+4}Q{b*.7} {h+4} {b} {h}L{a-14} 36Z",TEAL,"none")+P(f"M{-a} -6Q0 -22 {a} -6V34Q0 48 {-a} 34Z",W_,w=9)+P(f"M{a*.3} 38Q{a*.7} 37 {a-5} 33V2Q{a*.7} -4 {a*.3} -5Z",TEAL,"none")+P(f"M{-a+14} 34L{-b} {h}Q0 {h+14} {b} {h}L{a-14} 34M{-a} -6Q0 -22 {a} -6V34Q0 48 {-a} 34Z","none",w=9)
