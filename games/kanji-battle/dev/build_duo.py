"""2人で言葉を作って掘る試作ページを作る: out/duo.html（本番には入らない）。書く画面と土の絵は index.html のものを使う"""
import re,json
from paths import *
s=open(GAME+'/index.html',encoding='utf8').read()
s=re.sub(r'<script src="(data/kdata-g\d\.js)\?v=\w+"></script>',lambda m:'<script>'+open(GAME+'/'+m[1],encoding='utf8').read()+'</script>',s)
s=s.replace('<title>かんじほりびと</title>','<title>ふたりぼりの しさく</title><meta name="claude:search" content="2人で1台を使って遊ぶ、漢字の穴ほりゲームの試作。2人が1字ずつ書いて熟語を作ると、言葉の意味に合った形で地面が掘れ、宝箱を探す。作った言葉は、ことばちょうに集まる。ドット絵の、協力型の書き取りパズル。">',1).replace(',viewport-fit=cover','',1)
for a,h in(('const reach=(l,p)=>{','if(window.DUO)return DUO.reach(p);'),('const xBtn=(t,used,tr)=>{','if(window.DUO)return DUO.btn;')):   # 書く画面のボタンの言葉を、2人用にする
    assert s.count(a)==1;s=s.replace(a,a+h)
for a,h in(('const xGo=(t,o)=>','window.DUO?DUO.go:'),('xRe=t=>','window.DUO?DUO.re:')):
    assert s.count(a)==1;s=s.replace(a,a+h)
W=[l.split(' ',3) for l in open(HERE+'/duo-words.txt',encoding='utf8').read().split('\n') if l and l[0]!='#']
T=open(HERE+'/duo-tools.html',encoding='utf8').read().replace('__WORDS__',json.dumps(W,ensure_ascii=False))
i=s.rindex('</body>');open(OUT+'/duo.html','w',encoding='utf8').write(s[:i]+T+s[i:])
print(OUT+'/duo.html')
