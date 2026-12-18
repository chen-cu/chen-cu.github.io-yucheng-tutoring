"""
115 會考各科最多人選錯的 10 題：免費資料 PDF 排版
2026-12-18 改版：從 Word(docx) 改成 HTML → Chromium 印 PDF，對齊宇誠既有風格
（網站 css/style.css、《錯題，不是粗心。》、IG「老師的紅筆」卡）：
  - 米白紙底 #faf8f3、深墨藍字、淡藍細線，不用整塊色底的標題列／表頭
  - 標題 Noto Serif TC、內文 Noto Sans TC（Google Fonts）
  - 紅色只當「老師的紅筆」：陷阱選項、手寫圈線、家長破解法手寫句
  - 手寫字：AbbrFesFont（justfont，SIL OFL 1.1），首次執行自動下載到 ~/.cache/yucheng-font
  - 拿掉綠色（不在品牌色票裡）；正解用深墨藍
用法：python3 build_pdf.py [輸出.pdf]（預設：115會考各科最多人選錯的10題.pdf，並重產 preview/）
需要：node + playwright（雲端環境已內建 Chromium）、pdftoppm
"""
import os, sys, subprocess, html, json, glob

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "115會考各科最多人選錯的10題.pdf")

# ---- 色票（與網站 css/style.css 相同）----
INK = "#1d2d3f"; TEXT = "#333a41"; MUTED = "#6e6a60"; PAPER = "#faf8f3"; PAPER_ALT = "#f2efe7"
LINE = "#d9d3c6"; ACCENT = "#7f6428"; PEN = "#b5352f"; RULE = "#c9d6e3"  # RULE：《錯題》分類表的淡藍橫線

CACHE = os.path.expanduser("~/.cache/yucheng-font")
HAND = os.path.join(CACHE, "font", "AbbrFesFont.ttf")
if not os.path.exists(HAND):
    subprocess.run(["git", "clone", "--depth", "1", "https://github.com/justfont/AbbrFesFont", CACHE], check=True)

QS = [
 dict(subj="國文", no=21, title="從誰的角度看？", page="p.26", n="180,939",
  stem=["（原題為一則笑話，以下為重點）有人問世上什麼最硬。沒鬍子的人說：鬍子最硬，連你那麼厚的臉皮都穿得出來。留鬍子的人回嘴：「足下面皮更老，這等硬鬚還鑽不透。」",
        "問：以鬚者（留鬍子的人）的立場來看，下列何者最硬？"],
  opts=["石頭與鋼鐵", "鬚者的面皮", "面皮上的髭鬚", "無鬚者的面皮"],
  rates=[4.08, 34.48, 12.41, 48.94], ans="D", trap="B", basic=("B", 41.95, 42.08),
  why="沒分清楚「足下」指的是誰。鬚者回嘴時說的「足下」是對方（無鬚者），意思是「你的臉皮更厚，連硬鬍子都穿不透」，所以鬚者認為最硬的是無鬚者的臉皮。選 B 的學生多半是把兩個人的話混在一起。",
  tip="讀對話題時，請孩子先在每句話旁邊標出「誰說的」「你、我指誰」，再作答。"),
 dict(subj="國文", no=39, title="「過」不一定是「經過」", page="p.50–51", n="180,939",
  passage="僮僕遂者，閩之海山人，至忠。吾妻劉孺人逝時，遂侵曉起，私市餺飥（湯餅），漬茗跪進於靈次，拜不止。他僮笑之，遂怒曰：「我孝主母，弗類若不孝也！」嘗從余客荔城，過綿亭山，輿翻，遂咎輿夫曰：「明日再跌，當擇其平坦者，勿令碎吾主人輿中物也。」其愚如此。余來杭城，遂哭，將從余，余止之。後得家書，遂乃以今年五月十八日被疫死矣。嗚呼！吾聞南方多疫，勞者先死，是必吾家役之無方耳，傳之亦所以志余過也。——改寫自林紓〈僮遂小傳〉",
  stem=["根據本文，下列「」中的字何者當動詞使用？"],
  opts=["「至」忠", "弗類「若」不孝也", "嘗從余「客」荔城", "傳之亦所以志余「過」也"],
  rates=[10.08, 8.05, 51.53, 30.08], ans="C", trap="D", basic=("D", 38.66, 41.84),
  why="「過」最常見的意思是「經過」（動詞），而且同一篇文章前面真的有「過綿亭山」當動詞用，學生就照搬。但「志余過」的「過」前面是「余」（我的），意思是「記下我的過錯」，是名詞。正解「客荔城」的「客」是「客居、旅居」，名詞當動詞用。",
  tip="一個字前面如果是「我的」「他的」，這個字多半是名詞；名詞後面直接接地點，就可能變成動詞。"),
 dict(subj="英語", no=15, title="句子要讀完", page="p.20", n="180,552",
  stem=["On windy days, the flowers in my garden _____ like shy children with their heads down."],
  opts=["bow", "fall", "rise", "smell"],
  rates=[38.17, 32.68, 17.36, 11.63], ans="A", trap="B", basic=("B", 39.98, 27.50),
  why="看到 windy days 就想到「花被吹落」，沒讀到後半句 like shy children with their heads down（像害羞的孩子低著頭）。另外很多學生只認得 bow 是「蝴蝶結、弓」，不知道也有「低頭、彎腰」的意思。",
  tip="單字題不要讀到空格就停，請孩子把整句讀完，圈出提示詞（這題是 heads down）。"),
 dict(subj="英語", no=18, title="中文的「這樣」不是 that", page="p.23", n="180,552",
  stem=["Our dog Lassie hides under the bed every time the moon comes out. She has been _____ for years, but we don't know why."],
  opts=["it", "like this", "like us", "that"],
  rates=[17.25, 44.02, 9.36, 29.23], ans="B", trap="D", basic=("D", 35.64, 36.39),
  why="用中文直翻「她這樣好幾年了」，把「這樣」對到 that。要說「一直是這個樣子」，英文用 like this 或 this way，不會只放一個 that。",
  tip="孩子用中文想好再翻英文時，提醒他「這樣、那樣」在英文常是 like this / like that，不是單獨的 this / that。"),
 dict(subj="數學", no=22, title="題目給的數字一定有用", page="p.26", n="181,013",
  stem=["（原題有圖）平行四邊形 ABCD 中，AB = 20，AD = 21。甲、乙兩人想找一點 P，使 P 到 BC 和 AD 的距離相等，且 P 到 AB 和 CD 的距離相等。",
        "【甲】連接兩條對角線 AC、BD，交點就是 P。　【乙】作∠C、∠D 的角平分線，交點就是 P。",
        "對於甲、乙兩人的作法，下列判斷何者正確？"],
  opts=["甲、乙皆正確", "甲、乙皆錯誤", "甲正確，乙錯誤", "甲錯誤，乙正確"],
  rates=[46.70, 9.09, 27.11, 16.83], ans="C", trap="A", basic=("A", 55.22, 19.74),
  extra="連精熟級考生都有 43.11% 選 A，比選對的 42.75% 還多。",
  why="記得「角平分線上的點到兩邊等距」，就以為乙也對。但乙的交點只保證到 BC、CD、AD 三邊等距，要到 AB 也等距，平行四邊形必須四邊等長（菱形）。題目特別給 AB = 20、AD = 21，就是在告訴你它不是菱形。",
  tip="問孩子「題目給的每個數字，你都用到了嗎？」沒用到的數字，常常就是陷阱的提示。"),
 dict(subj="數學", no=20, title="用一個例子驗算", page="p.24", n="181,013",
  stem=["正整數 M 的因數中，除了 M 之外最大的因數是 2²×11；正整數 N 的因數中，除了 N 之外最大的因數是 3×13。",
        "【甲】8 一定是 M 的因數　【乙】9 一定是 N 的因數　對於甲、乙兩人的看法，下列判斷何者正確？"],
  opts=["甲、乙皆正確", "甲、乙皆錯誤", "甲正確，乙錯誤", "甲錯誤，乙正確"],
  rates=[13.85, 34.78, 38.75, 12.39], ans="C", trap="B", basic=("B", 39.08, 34.52),
  why="以為 M 可以是 44 乘上任何數，所以「8 不一定是因數」。其實 M = 最小質因數 × 44，而最小質因數只能是 2（如果乘 3，M = 132，它最大的因數會是 66，不是 44），所以 M 一定是 88，8 一定是因數。N 則可能是 2×39 = 78 或 3×39 = 117，78 不是 9 的倍數，所以乙錯。",
  tip="孩子說「不一定」時，請他舉一個真的數字驗證；說「一定」時，請他找反例。"),
 dict(subj="自然", no=40, title="濃度要看兩個數字", page="p.46", n="180,726",
  stem=["（原題有燒杯示意圖）在 1.0 M 氫氧化鈉水溶液中（含數滴廣用指示劑）持續滴入 1.0 M 鹽酸，直到顏色顯示中性就停止。比較滴入前與停止時，燒杯中鈉離子濃度的變化，何者最合理？"],
  opts=["因為溶液體積增加，所以鈉離子濃度減少", "因為鈉離子數目沒有改變，所以鈉離子濃度不變", "因為鈉離子質量沒有改變，所以鈉離子濃度不變", "因為中和反應形成鹽類析出，所以鈉離子濃度減少"],
  rates=[26.78, 18.46, 14.94, 39.67], ans="A", trap="D", basic=("D", 43.06, 22.67),
  why="記得「酸鹼中和產生鹽」，就以為鹽會沉澱。但這裡產生的是氯化鈉（食鹽），在水中會溶解，鈉離子數目不變；真正讓濃度變小的是體積變大（加了一樣多的鹽酸，體積約變兩倍）。",
  tip="濃度題請孩子同時說出「數量有沒有變」「體積有沒有變」兩件事，再下結論。"),
 dict(subj="自然", no=26, title="板塊分開，不會有海溝", page="p.32", n="180,726",
  stem=["（原題有地圖）某海域東、西兩側的陸地受板塊運動影響，距離逐年增加，海域面積逐漸擴大。下列推論何者最合理？"],
  opts=["此海域底部可發現岩漿湧出所形成的火成岩", "此海域底部可發現地球上最古老的海洋地殼", "東、西兩側的陸地目前在同一板塊上", "東、西兩側的陸地之間有海溝的存在"],
  rates=[44.27, 12.87, 8.87, 33.88], ans="A", trap="D", basic=("D", 40.66, 39.84),
  why="把「板塊運動」和「海溝」直接畫上等號。兩塊陸地越離越遠是張裂型交界，會有岩漿湧出形成新的海洋地殼（火成岩）；海溝出現在板塊互相靠近的聚合型交界。",
  tip="請孩子用兩句話說清楚：「分開 → 岩漿上來、長出新地殼」「靠近 → 海溝、山脈」。"),
 dict(subj="社會", no=43, title="「變多」不等於「多數」", page="p.49", n="180,998",
  stem=["2007 年《民法》修正後，子女姓氏改由父母書面約定從父姓或從母姓。表(七)為新生兒約定從母姓的比例："],
  table=[("2012", "1.5"), ("2013", "1.6"), ("2014", "1.8"), ("2015", "1.9"), ("2016", "2.1"), ("2017", "2.1"), ("2018", "2.3")],
  stem2="根據表中資料，下列何種說法最合理？",
  opts=["從母姓的比例顯示性別歧視日趨嚴重", "選擇新生兒姓氏時仍會受到其他社會規範的影響", "法律變遷促使多數人改變新生兒姓氏的選擇結果", "基於傳宗接代需求約定從母姓的新生兒多為男嬰"],
  rates=[3.73, 46.84, 46.85, 2.34], ans="B", trap="C", basic=("C", 56.85, 39.81),
  extra="選錯誤選項 C 的人，比選正解 B 的還多 14 人。",
  why="看到比例從 1.5% 升到 2.3%，就以為「法律改變了多數人的選擇」。但最高也只有 2.3%，代表將近 98% 的新生兒仍從父姓，「多數人」根本沒改變，所以合理的是「仍受社會規範影響」。",
  tip="看到圖表上升，先問孩子「最大的數字是多少？」上升不等於多數。"),
 dict(subj="社會", no=36, title="先問：這條法是誰訂的？", page="p.42", n="180,998",
  stem=["臺北市為維護選舉時的市容與秩序，制定《臺北市競選廣告物管理自治條例》，違規者處以罰鍰並限期移除廣告。但有人認為規範不夠明確，希望修正。關於上述法規，下列何者最適當？"],
  opts=["臺北市採行正向誘因，處理競選廣告違規問題", "該條例若需修正，應由立法院依照規定三讀通過", "違規受罰者若不服處分，可提起訴願進行權利救濟", "政府透過刑事處罰手段，預防選舉期間發生犯罪行為"],
  rates=[6.09, 31.87, 55.74, 6.13], ans="C", trap="B", basic=("B", 39.41, 50.45),
  why="一看到「修正法規」就想到「立法院三讀」。但自治條例是臺北市自己的地方法規，要由臺北市議會通過。另外罰鍰是罰錢，屬於行政罰（負向制裁），不是 A 的正向誘因，也不是 D 的刑罰。正解 C：罰鍰是臺北市政府這個行政機關開的處分，不服可以向上級機關提起訴願。",
  tip="遇到法律題，請孩子先回答「這條規定是中央訂的，還是縣市訂的？」再看選項。"),
]
L = "ABCD"

E = html.escape
TOTAL = len(QS)


def pct(x):
    return f"{x:.2f}%"


# 手繪紅圈／底線（不規則一點，像紅筆）
CIRCLE = '<svg class="hand-circle" viewBox="0 0 120 60" preserveAspectRatio="none"><path d="M22 10 C48 1, 100 2, 114 22 C124 40, 96 58, 58 57 C20 57, 1 44, 5 28 C8 17, 22 9, 46 6"/></svg>'
UNDER = '<svg class="hand-under" viewBox="0 0 300 14" preserveAspectRatio="none"><path d="M3 9 C60 4, 140 3, 297 6 M20 12 C90 9, 180 9, 260 10"/></svg>'


def foot(n):
    return (f'<div class="foot"><span>宇誠文理家教團｜115 年會考各科最多人選錯的 10 題｜資料：心測中心 115 年試題分析</span>'
            f'<span>{n}</span></div>')


pages = []

# ---------- 封面 ----------
pages.append(f"""
<section class="page cover">
  <p class="label">宇誠文理家教團｜免費資料</p>
  <h1>115 年會考<br>各科最多人選錯的 10 題</h1>
  <p class="sub">每科 2 題，全部取自心測中心公布的官方選答率，附錯因與家長破解法</p>
  <hr class="rule short">
  <p class="key">10 題裡有 6 題，<span class="mark">基礎級的孩子選錯的比選對的多{UNDER}</span></p>
  <p class="key-sub">而且大家錯在同一個選項。這些不是粗心，是同一個觀念沒弄懂。</p>
  <p class="brand"><b>宇誠文理家教團</b>　孩子的專屬家教團隊</p>
</section>""")

# ---------- 一覽 ----------
rows = []
for q in QS:
    a = q["rates"][L.index(q["ans"])]; t = q["rates"][L.index(q["trap"])]
    b = q["basic"]; worse = b[1] > b[2]
    rows.append(f"<tr><td>{q['subj']}</td><td>第 {q['no']} 題</td>"
                f"<td class='ans'>{q['ans']}　{pct(a)}</td><td class='trap'>{q['trap']}　{pct(t)}</td>"
                f"<td class='{'trap' if worse else ''}'>{pct(b[1])}</td><td>{pct(b[2])}</td></tr>")
steps = ["先讓孩子自己做一遍，不看答案。", "對答案時，看他是不是選了那個「最多人選」的錯誤選項。", "選到了，就照「家長破解法」那一句問他，請他說出自己的想法。"]
pages.append(f"""
<section class="page">
  <h2>10 題一覽</h2>
  <table class="overview">
    <thead><tr><th>科目</th><th>題號</th><th>正解</th><th>最多人選的<br>錯誤選項</th><th>基礎級<br>選這個錯誤選項</th><th>基礎級<br>選對</th></tr></thead>
    <tbody>{''.join(rows)}</tbody>
  </table>
  <p class="note">「基礎級選這個錯誤選項」為紅色粗體的題目，表示基礎級考生選錯的人比選對的還多。</p>
  <p class="note">「基礎級」是會考表現等級為基礎的考生，人數最多的一群。</p>
  <h2 class="mt">怎麼用這份資料</h2>
  <ol class="steps">{''.join(f'<li>{E(s)}</li>' for s in steps)}</ol>
  {foot(2)}
</section>""")

# ---------- 題目 ----------
for i, q in enumerate(QS, 1):
    parts = []
    if q.get("passage"):
        parts.append(f'<div class="passage">{E(q["passage"])}</div>')
    parts += [f'<p class="stem">{E(s)}</p>' for s in q["stem"]]
    if q.get("table"):
        ys = "".join(f"<th>{y}</th>" for y, _ in q["table"]); vs = "".join(f"<td>{v}</td>" for _, v in q["table"])
        parts.append(f'<table class="data"><tr><th class="rh">年分</th>{ys}</tr><tr><th class="rh">從母姓(%)</th>{vs}</tr></table>')
        parts.append(f'<p class="stem">{E(q["stem2"])}</p>')
    parts.append('<ol class="opts">' + "".join(f'<li><span>({L[k]})</span>{E(o)}</li>' for k, o in enumerate(q["opts"])) + "</ol>")
    cells = []
    for k in range(4):
        r = q["rates"][k]; cls = "ans" if L[k] == q["ans"] else ("trap" if L[k] == q["trap"] else "")
        tag = "正解" if cls == "ans" else ("陷阱" if cls == "trap" else "")
        circ = CIRCLE if cls == "trap" else ""
        cells.append(f'<div class="rate {cls}"><div class="opt">{L[k]}<small>{tag}</small></div>'
                     f'<div class="num">{pct(r)}{circ}</div><div class="bar"><i style="width:{r:.2f}%"></i></div></div>')
    b = q["basic"]
    note = f"基礎級考生：選 {b[0]} 的有 {pct(b[1])}，選對的有 {pct(b[2])}。" + q.get("extra", "")
    pages.append(f"""
<section class="page q">
  <p class="label qhead"><span>{q['subj']}　第 {q['no']} 題</span><span>{i} / {TOTAL}</span></p>
  <h2 class="qt">{E(q['title'])}</h2>
  <hr class="rule">
  {''.join(parts)}
  <p class="rates-label">官方選答率（有效考生 {q['n']} 人）</p>
  <div class="rates">{''.join(cells)}</div>
  <p class="note">{E(note)}</p>
  <h3>為什麼會選錯</h3>
  <p class="why">{E(q['why'])}</p>
  <h3>家長破解法</h3>
  <p class="tip">{E(q['tip'])}</p>
  {foot(i + 2)}
</section>""")

# ---------- 最後一頁 ----------
srcs = ["國立臺灣師範大學心理與教育測驗研究發展中心，〈115 年國中教育會考各科試題分析〉（國文、英語閱讀、數學、自然、社會），國中教育會考網站「歷屆試題」頁公布。",
        "選答率為全體有效考生之百分比；頁碼為各科試題分析 PDF 的頁碼。題目文字為重點整理，原題以會考試題本為準。",
        "正解與解析已與翰林出版社 115 年會考解析卷及其他公開解析逐題核對。"]
pages.append(f"""
<section class="page last">
  <h2 class="big">想知道孩子會考卡在哪？</h2>
  <p class="lead">這 10 題的錯，多半不是粗心，而是同一個觀念沒弄懂。宇誠準備了免費的線上小測驗，幾分鐘就能看出孩子可能卡在哪裡。</p>
  <div class="cta"><p class="cta-t">免費測會考卡在哪</p><p class="cta-u">yuchengtutor.com/quiz/</p></div>
  <h3 class="src-h">資料來源</h3>
  {''.join(f'<p class="src">{E(s)}</p>' for s in srcs)}
  <p class="brand"><b>宇誠文理家教團</b>　yuchengtutor.com</p>
  {foot(TOTAL + 3)}
</section>""")

CSS = f"""
@font-face {{ font-family: "Yucheng Hand"; src: url("file://{HAND}"); }}
@page {{ size: A4; margin: 0; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ background: {PAPER}; }}
body {{ font-family: "Noto Sans TC", sans-serif; color: {TEXT}; font-size: 10.5pt; line-height: 1.75;
       -webkit-print-color-adjust: exact; print-color-adjust: exact; font-variant-numeric: tabular-nums; }}
.page {{ width: 210mm; height: 297mm; padding: 22mm 22mm 20mm; position: relative; overflow: hidden;
         background: {PAPER}; break-after: page; }}
.page:last-child {{ break-after: auto; }}
h1, h2, h3, .key, .cta-t {{ font-family: "Noto Serif TC", serif; color: {INK}; font-weight: 700; }}
.label {{ font-size: 8.5pt; letter-spacing: .25em; color: {MUTED}; }}
.rule {{ border: 0; border-top: 1px solid {RULE}; margin: 4mm 0 5mm; }}
.rule.short {{ width: 95mm; margin: 9mm 0 10mm; }}
.foot {{ position: absolute; left: 22mm; right: 22mm; bottom: 11mm; display: flex; justify-content: space-between;
         font-size: 7.5pt; color: {MUTED}; letter-spacing: .05em; }}
.note {{ font-size: 8.5pt; color: {MUTED}; margin-top: 1.5mm; line-height: 1.6; }}

/* 封面 */
.cover {{ padding-top: 78mm; }}
.cover h1 {{ font-size: 32pt; line-height: 1.4; margin-top: 7mm; letter-spacing: .02em; }}
.cover .sub {{ margin-top: 6mm; color: {MUTED}; font-size: 10.5pt; }}
.key {{ font-size: 15pt; line-height: 1.6; }}
.mark {{ position: relative; white-space: nowrap; }}
.hand-under {{ position: absolute; left: -1%; width: 102%; bottom: -7px; height: 12px; overflow: visible; }}
.hand-under path, .hand-circle path {{ fill: none; stroke: {PEN}; stroke-width: 1.8; stroke-linecap: round; vector-effect: non-scaling-stroke; }}
.key-sub {{ margin-top: 5mm; font-size: 10.5pt; color: {TEXT}; }}
.brand {{ position: absolute; left: 22mm; bottom: 22mm; font-size: 9pt; color: {MUTED}; letter-spacing: .08em; }}
.brand b {{ color: {INK}; letter-spacing: .12em; }}

/* 一覽 */
h2 {{ font-size: 18pt; margin-bottom: 5mm; }}
h2.mt {{ margin-top: 11mm; }}
table.overview {{ width: 100%; border-collapse: collapse; font-size: 9.5pt; }}
.overview th {{ text-align: left; font-weight: 700; color: {INK}; font-size: 8.5pt; line-height: 1.4;
               padding: 0 2mm 2.5mm 0; border-bottom: 1.5px solid {INK}; vertical-align: bottom; }}
.overview td {{ padding: 2.6mm 2mm 2.6mm 0; border-bottom: 1px solid {RULE}; }}
td.ans {{ color: {INK}; font-weight: 700; }}
td.trap {{ color: {PEN}; font-weight: 700; }}
.overview + .note {{ margin-top: 4mm; }}
.steps {{ padding-left: 6mm; }}
.steps li {{ margin-bottom: 2mm; }}

/* 題目頁 */
.q .label {{ margin-bottom: 3mm; }}
.qt {{ font-size: 21pt; line-height: 1.35; margin: 0; }}
.qhead {{ display: flex; justify-content: space-between; }}
.qno {{ display: block; font-size: 10pt; color: {MUTED}; letter-spacing: .12em; margin-bottom: 1.5mm; font-family: "Noto Sans TC", sans-serif; font-weight: 400; }}
.passage {{ font-size: 10pt; line-height: 1.85; color: {TEXT}; border-left: 2px solid {LINE}; padding: 0 0 0 5mm; margin-bottom: 4mm; }}
.stem {{ font-size: 11pt; color: {INK}; margin-bottom: 2mm; }}
.opts {{ list-style: none; margin: 1mm 0 6mm 4mm; font-size: 11pt; color: {INK}; }}
.opts li {{ margin-bottom: .6mm; }}
.opts span {{ display: inline-block; width: 8mm; color: {MUTED}; }}
table.data {{ border-collapse: collapse; margin: 2mm 0 4mm; font-size: 9pt; }}
.data th, .data td {{ border-bottom: 1px solid {RULE}; padding: 1.2mm 3mm; text-align: center; font-weight: 400; }}
.data th {{ color: {MUTED}; }}
.data th.rh {{ text-align: left; padding-left: 0; color: {INK}; font-weight: 700; }}
.rates-label {{ font-size: 8.5pt; letter-spacing: .1em; color: {MUTED}; margin-bottom: 2mm; }}
.rates {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 6mm; border-top: 1px solid {RULE}; padding-top: 3mm; }}
.rate .opt {{ font-size: 9pt; color: {MUTED}; font-weight: 700; }}
.rate .opt small {{ font-size: 8pt; font-weight: 400; margin-left: 2mm; letter-spacing: .1em; }}
.rate .num {{ position: relative; display: inline-block; font-size: 15pt; color: {MUTED}; line-height: 1.5; margin: .5mm 0 1.5mm; }}
.rate .bar {{ height: 3px; background: {PAPER_ALT}; }}
.rate .bar i {{ display: block; height: 100%; background: {LINE}; }}
.rate.ans .opt, .rate.ans .num {{ color: {INK}; }}
.rate.ans .num {{ font-weight: 700; }}
.rate.ans .bar i {{ background: {INK}; }}
.rate.trap .opt, .rate.trap .num {{ color: {PEN}; }}
.rate.trap .num {{ font-weight: 700; }}
.rate.trap .bar i {{ background: {PEN}; }}
.hand-circle {{ position: absolute; left: -22%; top: -30%; width: 144%; height: 160%; overflow: visible; }}
.rates + .note {{ margin-top: 3mm; }}
h3 {{ font-size: 12.5pt; margin: 6mm 0 1.5mm; }}
.why {{ font-size: 10.5pt; }}
.tip {{ font-family: "Yucheng Hand", "Noto Sans TC", sans-serif; color: {PEN}; font-size: 16pt; line-height: 1.6; }}

/* 最後一頁 */
.last {{ padding-top: 40mm; }}
.big {{ font-size: 22pt; margin-bottom: 6mm; }}
.lead {{ font-size: 11pt; color: {TEXT}; }}
.cta {{ margin: 12mm 0 18mm; border: 1.5px solid {INK}; border-radius: 8px; padding: 7mm 8mm; text-align: center; }}
.cta-t {{ font-size: 15pt; }}
.cta-u {{ margin-top: 1.5mm; font-size: 15pt; font-weight: 700; color: {INK}; letter-spacing: .03em; }}
.src-h {{ margin-top: 0; }}
.src {{ font-size: 8.5pt; color: {MUTED}; line-height: 1.7; margin-bottom: 1.5mm; }}
"""

DOC = f"""<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+TC:wght@700&family=Noto+Sans+TC:wght@400;700&display=block" rel="stylesheet">
<style>{CSS}</style></head><body>{''.join(pages)}</body></html>"""

html_path = os.path.join(HERE, "build", "115traps.html")
os.makedirs(os.path.dirname(html_path), exist_ok=True)
open(html_path, "w", encoding="utf-8").write(DOC)

JS = r"""
const { chromium } = require('playwright');
(async () => {
  const [htmlPath, out] = process.argv.slice(2);
  const proxy = process.env.HTTPS_PROXY ? { server: process.env.HTTPS_PROXY } : undefined;
  const b = await chromium.launch({ proxy });
  const p = await b.newPage();
  await p.goto('file://' + htmlPath, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  const bad = await p.evaluate(() => {
    const res = [];
    document.querySelectorAll('.page').forEach((pg, i) => {
      const lim = pg.getBoundingClientRect().bottom - 18 * 96 / 25.4;   // 頁尾上方
      let max = 0;
      pg.querySelectorAll(':scope > *:not(.foot):not(.brand)').forEach(el => { max = Math.max(max, el.getBoundingClientRect().bottom); });
      if (max > lim) res.push(i + 1);
    });
    return res;
  });
  const fonts = await p.evaluate(() => [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family));
  await p.pdf({ path: out, format: 'A4', printBackground: true, preferCSSPageSize: true });
  await b.close();
  console.log(JSON.stringify({ overflow: bad, fonts: [...new Set(fonts)] }));
})();
"""
js_path = os.path.join(HERE, "build", "print.js")
open(js_path, "w").write(JS)
r = subprocess.run(["node", js_path, html_path, OUT], capture_output=True, text=True,
                   env={**os.environ, "NODE_PATH": subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()})
print(r.stdout.strip(), r.stderr.strip()[-500:])
info = json.loads(r.stdout.strip().splitlines()[-1])
assert not info["overflow"], f"內容超出頁面：第 {info['overflow']} 頁"
for f in ("Noto Serif TC", "Noto Sans TC", "Yucheng Hand"):
    assert f in info["fonts"], f"字型沒載到：{f}"

prev = os.path.join(HERE, "preview")
for f in glob.glob(os.path.join(prev, "p-*.png")):
    os.remove(f)
subprocess.run(["pdftoppm", "-r", "60", "-png", OUT, os.path.join(prev, "p")], check=True)
print("saved", OUT)
