import sys
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUT = sys.argv[1]
INK = RGBColor(0x1d, 0x2d, 0x3f)
PEN = RGBColor(0xb5, 0x35, 0x2f)
MUTED = RGBColor(0x6e, 0x6a, 0x60)
ACC = RGBColor(0x7f, 0x64, 0x28)
GREEN = RGBColor(0x2e, 0x6b, 0x3f)
SANS = "Noto Sans CJK TC"
SERIF = "Noto Serif CJK TC"

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2.0)
sec.top_margin = Cm(1.8)
sec.bottom_margin = Cm(1.8)

st = doc.styles["Normal"]
st.font.name = SANS
st.font.size = Pt(10.5)
st.font.color.rgb = RGBColor(0x33, 0x3a, 0x41)
st.element.rPr.rFonts.set(qn("w:eastAsia"), SANS)
st.paragraph_format.space_after = Pt(4)
st.paragraph_format.line_spacing = 1.35


def run(p, text, size=None, bold=False, color=None, font=SANS):
    r = p.add_run(text)
    r.font.name = font
    r._element.rPr.rFonts.set(qn("w:eastAsia"), font)
    if size: r.font.size = Pt(size)
    r.bold = bold
    if color is not None: r.font.color.rgb = color
    return r


def para(text="", size=None, bold=False, color=None, font=SANS, align=None, before=0, after=4):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    if align: p.alignment = align
    if text: run(p, text, size, bold, color, font)
    return p


def shade(cell, hexcolor):
    tcPr = cell._element.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), hexcolor)
    tcPr.append(shd)


def borders(table, color="D9D3C6", size=4):
    tblPr = table._element.tblPr
    b = OxmlElement("w:tblBorders")
    for e in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{e}")
        el.set(qn("w:val"), "single"); el.set(qn("w:sz"), str(size)); el.set(qn("w:color"), color)
        b.append(el)
    tblPr.append(b)


def no_borders(table):
    tblPr = table._element.tblPr
    b = OxmlElement("w:tblBorders")
    for e in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{e}"); el.set(qn("w:val"), "nil"); b.append(el)
    tblPr.append(b)


def cell_text(cell, text, size=10, bold=False, color=None, align=WD_ALIGN_PARAGRAPH.CENTER, font=SANS):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.2
    parts = text.split("\n")
    for k, part in enumerate(parts):
        r = run(p, part, size, bold, color, font)
        if k < len(parts) - 1: r.add_break()
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def keep_with_next(p):
    p.paragraph_format.keep_with_next = True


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

# ---------- Cover ----------
p = para(after=2); run(p, "宇誠文理家教團　免費資料", 10, True, ACC)
p = para(before=8, after=0); run(p, "115 年會考", 30, True, INK, SERIF)
p = para(after=6); run(p, "各科最多人選錯的 10 題", 30, True, INK, SERIF)
p = para(after=10); run(p, "每科 2 題，全部取自心測中心公布的官方選答率，附錯因與家長破解法", 11.5, False, MUTED)

# key message box
t = doc.add_table(rows=1, cols=1); t.alignment = WD_TABLE_ALIGNMENT.CENTER; no_borders(t)
c = t.cell(0, 0); shade(c, "F2EFE7")
c.text = ""
pp = c.paragraphs[0]; pp.paragraph_format.space_before = Pt(6); pp.paragraph_format.space_after = Pt(2)
run(pp, "10 題裡有 6 題，", 14, True, INK, SERIF); run(pp, "基礎級的孩子選錯的比選對的多", 14, True, PEN, SERIF)
pp = c.add_paragraph(); pp.paragraph_format.space_after = Pt(6)
run(pp, "而且大家錯在同一個選項。這些不是粗心，是同一個觀念沒弄懂。", 11, False, INK)
para(after=8)

p = para(after=4); run(p, "10 題一覽", 13, True, INK, SERIF)
rows = [("科目", "題號", "正解", "最多人選的\n錯誤選項", "基礎級\n選這個錯誤選項", "基礎級\n選對")]
for q in QS:
    rows.append((q["subj"], f"第 {q['no']} 題", f"{q['ans']}　{q['rates'][L.index(q['ans'])]:.2f}%",
                 f"{q['trap']}　{q['rates'][L.index(q['trap'])]:.2f}%", f"{q['basic'][1]:.2f}%", f"{q['basic'][2]:.2f}%"))
t = doc.add_table(rows=len(rows), cols=6); t.alignment = WD_TABLE_ALIGNMENT.CENTER; borders(t)
widths = [Cm(1.7), Cm(2.0), Cm(2.9), Cm(3.2), Cm(3.4), Cm(2.6)]
for i, r in enumerate(rows):
    for j, v in enumerate(r):
        c = t.cell(i, j); c.width = widths[j]
        if i == 0:
            shade(c, "1D2D3F"); cell_text(c, v, 9.5, True, RGBColor(0xff, 0xff, 0xff))
        else:
            col = PEN if j in (3,) else (GREEN if j == 2 else None)
            q = QS[i - 1]
            if j == 4 and q["basic"][1] > q["basic"][2]: col = PEN
            cell_text(c, v, 9.5, j == 3 or (j == 4 and q["basic"][1] > q["basic"][2]), col)
para(after=2)
p = para(after=2); run(p, "「基礎級選這個錯誤選項」為紅色粗體的題目，表示基礎級考生選錯的人比選對的還多。", 8.5, False, MUTED)
p = para(after=2); run(p, "「基礎級」是會考表現等級為基礎的考生，人數最多的一群。", 8.5, False, MUTED)

p = para(before=6, after=2); run(p, "怎麼用這份資料", 13, True, INK, SERIF)
for i, s in enumerate(["先讓孩子自己做一遍，不看答案。", "對答案時，看他是不是選了那個「最多人選」的錯誤選項。", "選到了，就照「家長破解法」那一句問他，請他說出自己的想法。"], 1):
    p = para(after=1); run(p, f"{i}. {s}", 10.5)
    p.paragraph_format.left_indent = Cm(0.4)

# ---------- Questions ----------
cur = None
for q in QS:
    doc.add_page_break()
    p = para(after=6); run(p, f"{q['subj']}", 20, True, INK, SERIF); run(p, f"　{QS.index(q)+1} / 10", 11, False, MUTED)
    # title bar
    t = doc.add_table(rows=1, cols=1); no_borders(t); c = t.cell(0, 0); shade(c, "1D2D3F")
    cell_text(c, "", 12)
    pp = c.paragraphs[0]; pp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pp.paragraph_format.space_before = Pt(3); pp.paragraph_format.space_after = Pt(3)
    run(pp, f"  {q['subj']}　第 {q['no']} 題｜", 14, True, RGBColor(0xff, 0xff, 0xff), SERIF)
    run(pp, q["title"], 14, True, RGBColor(0xf2, 0xd9, 0x9a), SERIF)
    para(after=2)
    if q.get("passage"):
        tb = doc.add_table(rows=1, cols=1); no_borders(tb); c = tb.cell(0, 0); shade(c, "F2EFE7")
        cell_text(c, q["passage"], 11, False, INK, WD_ALIGN_PARAGRAPH.LEFT)
        c.paragraphs[0].paragraph_format.line_spacing = 1.5
        c.paragraphs[0].paragraph_format.space_before = Pt(4); c.paragraphs[0].paragraph_format.space_after = Pt(4)
        para(after=2)
    for s in q["stem"]:
        p = para(after=3); run(p, s, 12, False, INK)
    if q.get("table"):
        tb = doc.add_table(rows=2, cols=8); borders(tb); tb.alignment = WD_TABLE_ALIGNMENT.CENTER
        cell_text(tb.cell(0, 0), "年分", 9, True); shade(tb.cell(0, 0), "F2EFE7")
        cell_text(tb.cell(1, 0), "從母姓(%)", 9, True); shade(tb.cell(1, 0), "F2EFE7")
        for k, (y, v) in enumerate(q["table"]):
            cell_text(tb.cell(0, k + 1), y, 9); cell_text(tb.cell(1, k + 1), v, 9)
        para(after=2)
        p = para(after=3); run(p, q["stem2"], 12, False, INK)
    for k, o in enumerate(q["opts"]):
        p = para(after=1); p.paragraph_format.left_indent = Cm(0.4)
        run(p, f"({L[k]}) {o}", 12, False, INK)
    # rates bar table
    para(after=2)
    p = para(after=2); run(p, f"官方選答率（有效考生 {q['n']} 人）", 9.5, True, MUTED)
    tb = doc.add_table(rows=2, cols=4); borders(tb); tb.alignment = WD_TABLE_ALIGNMENT.CENTER
    for k in range(4):
        lab = L[k] + ("　正解" if L[k] == q["ans"] else ("　陷阱" if L[k] == q["trap"] else ""))
        h = tb.cell(0, k); v = tb.cell(1, k)
        if L[k] == q["ans"]:
            shade(h, "2E6B3F"); cell_text(h, lab, 9.5, True, RGBColor(0xff, 0xff, 0xff))
            shade(v, "E3F0E5"); cell_text(v, f"{q['rates'][k]:.2f}%", 16, True, GREEN)
        elif L[k] == q["trap"]:
            shade(h, "B5352F"); cell_text(h, lab, 9.5, True, RGBColor(0xff, 0xff, 0xff))
            shade(v, "F8E4E2"); cell_text(v, f"{q['rates'][k]:.2f}%", 16, True, PEN)
        else:
            shade(h, "F2EFE7"); cell_text(h, lab, 9.5, True, MUTED)
            cell_text(v, f"{q['rates'][k]:.2f}%", 14, False, MUTED)
    b = q["basic"]
    note = f"基礎級考生：選 {b[0]} 的有 {b[1]:.2f}%，選對的有 {b[2]:.2f}%。"
    if q.get("extra"): note += q["extra"]
    p = para(before=3, after=4); run(p, note, 10.5, False, MUTED)
    p = para(before=6, after=3); run(p, "為什麼會選錯", 13, True, PEN); p = para(after=8); run(p, q["why"], 12)
    p = para(after=3); run(p, "家長破解法", 13, True, GREEN); p = para(after=4); run(p, q["tip"], 12, True, INK)

# ---------- Last page ----------
doc.add_page_break()
p = para(after=6); run(p, "想知道孩子會考卡在哪？", 20, True, INK, SERIF)
p = para(after=10); run(p, "這 10 題的錯，多半不是粗心，而是同一個觀念沒弄懂。宇誠準備了免費的線上小測驗，幾分鐘就能看出孩子可能卡在哪裡。", 11, False, INK)
t = doc.add_table(rows=1, cols=1); no_borders(t); c = t.cell(0, 0); shade(c, "F2EFE7")
cell_text(c, "", 12)
pp = c.paragraphs[0]; pp.paragraph_format.space_before = Pt(8); pp.paragraph_format.space_after = Pt(2)
run(pp, "免費測會考卡在哪", 15, True, INK, SERIF)
pp = c.add_paragraph(); pp.alignment = WD_ALIGN_PARAGRAPH.CENTER; pp.paragraph_format.space_after = Pt(8)
run(pp, "yuchengtutor.com/quiz/", 15, True, PEN)
para(after=14)
p = para(after=4); run(p, "資料來源", 12, True, INK, SERIF)
for s in ["國立臺灣師範大學心理與教育測驗研究發展中心，〈115 年國中教育會考各科試題分析〉（國文、英語閱讀、數學、自然、社會），國中教育會考網站「歷屆試題」頁公布。",
          "選答率為全體有效考生之百分比；頁碼為各科試題分析 PDF 的頁碼。題目文字為重點整理，原題以會考試題本為準。",
          "正解與解析已與翰林出版社 115 年會考解析卷及其他公開解析逐題核對。"]:
    p = para(after=3); run(p, s, 9, False, MUTED)
p = para(before=10, after=0); run(p, "宇誠文理家教團　yuchengtutor.com", 9.5, True, ACC)

# footer
footer = sec.footer.paragraphs[0]; footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
run(footer, "宇誠文理家教團｜115 年會考各科最多人選錯的 10 題｜資料：心測中心 115 年試題分析", 8, False, MUTED)

doc.save(OUT)
print("saved", OUT)
