# 社 14 試用版 Reel（12/21）
- 旁白：AnyToSpeech Gemini Orus zh-TW（vo_raw.mp3），atempo 1.1；切句見 timing_soc14.py
- 字型：Noto Sans TC（google/fonts 可變字型，wght 400/700/900 用 fonttools instancer 切出，放 NOTO_TC_DIR）＋ AbbrFesFont
- 出片：python3 mix_audio.py /tmp/soc14/audio.wav /tmp/soc14；python3 render_soc14.py mp4 /tmp/soc14/v.mp4；ffmpeg 合併（-af volume=-1dB）
