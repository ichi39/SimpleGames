"""2人で遊ぶ穴ほりの試作ページを作る: out/duo.html（本番には入らない）。書く画面と土の絵は index.html のものを使う"""
import re
from paths import *
s=open(GAME+'/index.html',encoding='utf8').read()
s=re.sub(r'<script src="(data/kdata-g\d\.js)\?v=\w+"></script>',lambda m:'<script>'+open(GAME+'/'+m[1],encoding='utf8').read()+'</script>',s)
s=s.replace('<title>かんじほりびと</title>','<title>ふたりぼりの しさく</title><meta name="claude:search" content="2人で1台を使って遊ぶ、漢字の穴ほりゲームの試作。漢字を書くと地面が掘れる。協力の3つ（ステージ、博物館、どこまで深く）と、対戦の3つ（石くらべ、じんとり、宝かくし）を選んで試す。ドット絵の地面を掘る、2人用の書き取りパズル。">',1).replace(',viewport-fit=cover','',1)
a='const reach=(l,p)=>{';assert s.count(a)==1;s=s.replace(a,a+'if(window.DUO)return DUO.reach(p);')   # 書く画面に出すマスの数を、2人用の穴で数える
i=s.rindex('</body>');open(OUT+'/duo.html','w',encoding='utf8').write(s[:i]+open(HERE+'/duo-tools.html',encoding='utf8').read()+s[i:])
print(OUT+'/duo.html')
