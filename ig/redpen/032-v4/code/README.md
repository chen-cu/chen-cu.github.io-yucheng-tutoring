# 老師的紅筆 排版程式（No.032 v4）

需要 Python 3.10 以上，套件 `numpy opencv-python-headless pillow resvg-py`。

```bash
python3 get_fonts.py   # 下載字型，一次就好
python3 cover_v5.py    # 封面定稿，存成 out/p1-v5.jpg
python3 pages.py       # 第 2 到 6 頁，存成 out/p2.jpg 到 p6.jpg
```

- `cover_v5.py`、`pages.py`：這一期的文字和版面。做下一期時複製這兩個檔來改。
- `cover.py`：第四版封面，太滿版已不用，只留紀錄。
- `sheet.py`、`parts.py`、`props.py`、`common.py`：考卷、螢光筆、紅筆、撕紙、花盆等零件。
- `paper3d.py`：紅筆的貼圖。`cast.py`：畫線條的工具。
- 標誌讀 `tools/value-card/logo.png`，所以要在這個 repo 裡跑。
- 版型規則看上一層的 `SPEC.md`，先看規則再改程式。
