"""從 Google Fonts 下載字型，都是 SIL Open Font License。跑一次就好"""
import re,os,urllib.request
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'fonts'); os.makedirs(D,exist_ok=True)
for n,f in [("NotoSansTC-Black","Noto+Sans+TC:wght@900"),("NotoSansTC-Bold","Noto+Sans+TC:wght@700"),("NotoSerifTC-Medium","Noto+Serif+TC:wght@500"),("NotoSerifTC-Black","Noto+Serif+TC:wght@900"),("Iansui","Iansui"),("GoRound-Medium","Chiron+GoRound+TC:wght@500"),("GoRound-ExtraBold","Chiron+GoRound+TC:wght@800")]:
    css=urllib.request.urlopen("https://fonts.googleapis.com/css2?family="+f).read().decode()
    urllib.request.urlretrieve(re.search(r"url\((https://[^)]+\.ttf)\)",css)[1],os.path.join(D,n+".ttf")); print(n)
