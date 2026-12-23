#!/usr/bin/env python3
"""首頁「紅筆考卷」示意圖:115 會考數學真題 + 示範作答(鉛筆) + 老師批改(紅筆)。

輸入:心測中心公布的數學科試題本 PDF(cap.rcpet.edu.tw 歷屆試題 → 115 年 → 數學科)
      手寫字型 Iansui、Kalam(SIL OFL),放在 --fonts 資料夾,檔名 iansui-*.woff2 / kalam-*.woff2
輸出:img/exam/q7.webp 等(題目+作答+紅圈)、q7-pen.webp 等(點開後才出現的紅筆,透明底)
用法:python3 build.py 115P_Math.pdf --fonts <字型資料夾> --out ../../img/exam
"""
import argparse, glob, io, math, os, random, subprocess, tempfile
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("pdf"); ap.add_argument("--fonts", required=True); ap.add_argument("--out", required=True)
a = ap.parse_args()
S = 2                       # 以 400 dpi 畫,輸出 200 dpi
X0, X1 = 92, 1500           # 裁切左右界(200 dpi 座標)
PENCIL, PEN = (78, 88, 100, 255), (190, 48, 42, 255)
random.seed(7)

class Hand:
    """fontsource 把字型切成很多小檔,依字找對應的檔。"""
    def __init__(self, prefix):
        self.maps, self.cache = [], {}
        for f in sorted(glob.glob(os.path.join(a.fonts, prefix + "*.woff2"))):
            t = TTFont(f); cm = t.getBestCmap(); t.flavor = None
            b = io.BytesIO(); t.save(b); self.maps.append((set(cm), b.getvalue()))
    def font(self, ch, size):
        for i, (cm, data) in enumerate(self.maps):
            if ord(ch) in cm:
                k = (i, size)
                if k not in self.cache: self.cache[k] = ImageFont.truetype(io.BytesIO(data), size)
                return self.cache[k]
        raise SystemExit("字型缺字:" + ch)
IAN, KAL = Hand("iansui-"), Hand("kalam-")

def write(d, x, y, s, size, color, hand, jitter=1.6):
    """y 是基線;^ 後面一個字是上標。回傳結束的 x。"""
    x, y, size, sup = x * S, y * S, size * S, False
    for ch in s:
        if ch == "^": sup = True; continue
        if ch == " ": x += size * .26; continue
        h = hand if any(ord(ch) in m for m, _ in hand.maps) else IAN
        f = h.font(ch, int(size * (.62 if sup else 1)))
        dy = -size * .38 if sup else 0
        d.text((x, y + dy + random.uniform(-jitter, jitter) * S), ch, font=f, fill=color, anchor="ls")
        x += f.getlength(ch); sup = False
    return x / S

def stroke(d, pts, color, w):
    """手畫線:沿點走,粗細微微變化。"""
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        r = w * S / 2 * (.86 + .2 * math.sin(i / max(n, 1) * math.pi))
        d.ellipse((x * S - r, y * S - r, x * S + r, y * S + r), fill=color)

def seg(p, q, bow=0, n=None):
    n = n or int(math.dist(p, q) * 3) + 2
    dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy) or 1
    return [(p[0] + dx * t - dy / L * bow * math.sin(math.pi * t),
             p[1] + dy * t + dx / L * bow * math.sin(math.pi * t)) for t in (i / n for i in range(n + 1))]

def ring(cx, cy, r, ry=None):
    """紅筆圈:接近正圓,收尾線頭交叉一點。"""
    ry = ry or r; n = 900
    return [(cx + r * (1 + .05 * t) * math.cos(-2.0 + t * 6.75), cy + ry * (1 + .04 * t) * math.sin(-2.0 + t * 6.75))
            for t in (i / n for i in range(n + 1))]

def tick(x, y, k=1): return seg((x, y), (x + 11 * k, y + 15 * k)) + seg((x + 11 * k, y + 15 * k), (x + 38 * k, y - 22 * k), 2)
def arrow(d, p, q, bow, color=PEN):
    stroke(d, seg(p, q, bow), color, 3.4)
    e = seg(p, q, bow); ang = math.atan2(e[-1][1] - e[-12][1], e[-1][0] - e[-12][0])
    for s in (2.6, -2.6): stroke(d, seg(q, (q[0] + 17 * math.cos(ang + s), q[1] + 17 * math.sin(ang + s))), color, 3.4)

def page(n):
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(["pdftoppm", "-r", str(200 * S), "-f", str(n), "-l", str(n), "-gray", "-png", "-singlefile", a.pdf, t + "/p"], check=True)
        return Image.open(t + "/p.png").convert("L").copy()

def build(name, pg, y0, y1, pencil, red, pen, top=0):
    W, H = X1 - X0, y1 - y0 + top
    im = Image.new("RGBA", (W * S, H * S), "white")
    im.paste(page(pg).crop((X0 * S, y0 * S, X1 * S, y1 * S)), (0, top * S))
    def layer(fn, sheet=None):
        L = Image.new("RGBA", (W * S, H * S), (190, 48, 42, 0)); fn(ImageDraw.Draw(L))
        return L
    im.alpha_composite(layer(pencil)); im.alpha_composite(layer(red))
    im.convert("RGB").resize((W, H), Image.LANCZOS).save(f"{a.out}/{name}.webp", quality=82, method=6)
    layer(pen).resize((W, H), Image.LANCZOS).save(f"{a.out}/{name}-pen.webp", quality=86, method=6)
    print(name, W, H)

os.makedirs(a.out, exist_ok=True)

# ---------- 第 7 題:長除法第二行該減變成加 → 選 (B) ----------
def q7_pencil(d):
    write(d, 24, 72, "B", 50, PENCIL, KAL)
    stroke(d, seg((160, 188), (342, 185), 2), PENCIL, 2.6)
    z = 46; r1, r2, r3, r4, r5, r6 = 160, 214, 266, 337, 402, 464
    write(d, 806, r1, "4x + 5", z, PENCIL, KAL)
    stroke(d, seg((676, r1 + 14), (1010, r1 + 11), 1), PENCIL, 2.8)
    stroke(d, seg((676, r1 + 14), (664, r2 + 14), -9), PENCIL, 2.8)
    write(d, 552, r2, "x + 2", z, PENCIL, KAL)
    write(d, 690, r2, "4x^2 − 3x − 5", z, PENCIL, KAL)
    write(d, 690, r3, "4x^2 + 8x", z, PENCIL, KAL)
    stroke(d, seg((684, r3 + 14), (1006, r3 + 12), 1), PENCIL, 2.8)
    write(d, 822, r4, "5x", z, PENCIL, KAL); write(d, 902, r4, "− 5", z, PENCIL, KAL)
    write(d, 822, r5, "5x + 10", z, PENCIL, KAL)
    stroke(d, seg((814, r5 + 14), (1006, r5 + 12), 1), PENCIL, 2.8)
    write(d, 930, r6, "5", z, PENCIL, KAL)
    write(d, 1050, r6, "4x + 5 + 5 = 4x + 10", 40, PENCIL, KAL)
def q7_red(d): stroke(d, ring(40, 54, 33), PEN, 4.6)
def q7_pen(d):
    stroke(d, ring(846, 321, 33), PEN, 4.2)
    write(d, 1040, 280, "要減，不是加", 44, PEN, IAN)
    write(d, 1040, 338, "−3x − 8x = −11x", 44, PEN, IAN)
    stroke(d, tick(334, 102), PEN, 4.6)
build("q7", 4, 128, 606, q7_pencil, q7_red, q7_pen)

# ---------- 第 10 題:把「滿 1100」當成總價 → 選 (B) ----------
def q10_pencil(d):
    write(d, 24, 146, "B", 50, PENCIL, KAL)
    stroke(d, seg((160, 776), (282, 773), 2), PENCIL, 2.6)
    write(d, 470, 748, "1100", 48, PENCIL, KAL); write(d, 580, 748, "− 720 = 380", 48, PENCIL, KAL)
def q10_red(d): stroke(d, ring(40, 128, 33), PEN, 4.6)
def q10_pen(d):
    stroke(d, seg((834, 152), (1010, 149), 2), PEN, 4.6)
    write(d, 700, 52, "「滿」是門檻，不是總價", 44, PEN, IAN)
    stroke(d, ring(509, 732, 50, 36), PEN, 4.2)
    write(d, 470, 834, "總價還不知道", 44, PEN, IAN)
    stroke(d, tick(300, 866), PEN, 4.6)
build("q10", 5, 128 + 0, 940 + 0, q10_pencil, q10_red, q10_pen, top=74)

# ---------- 第 13 題:水平線記成 x = 數字 → 選 (A) ----------
def q13_pencil(d):
    write(d, 24, 72, "A", 50, PENCIL, KAL)
    stroke(d, seg((160, 192), (330, 189), 2), PENCIL, 2.6)
    write(d, 420, 184, "平行 x 軸，x = −3", 44, PENCIL, KAL)
def q13_red(d): stroke(d, ring(40, 54, 33), PEN, 4.6)
def q13_pen(d):
    ox, oy = 1110, 300
    arrow(d, (860, oy), (1330, oy - 2), 1); arrow(d, (ox, 452), (ox + 1, 176), 1)
    write(d, 1342, oy + 12, "x", 40, PEN, IAN); write(d, ox + 16, 196, "y", 40, PEN, IAN)
    stroke(d, seg((872, oy + 62), (1316, oy + 60), 1), PEN, 5.4)
    d.ellipse([c * S for c in (ox - 150 - 8, oy + 61 - 8, ox - 150 + 8, oy + 61 + 8)], fill=PEN)
    write(d, 862, oy + 116, "(−3, −1)", 38, PEN, IAN)
    write(d, 1186, oy + 116, "y = −1", 42, PEN, IAN)
    write(d, 420, 262, "畫出來是橫的線", 44, PEN, IAN)
    stroke(d, tick(338, 326), PEN, 4.6)
build("q13", 6, 128, 600, q13_pencil, q13_red, q13_pen)
