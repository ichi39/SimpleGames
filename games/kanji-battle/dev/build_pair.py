"""2人で遊ぶ「ふたりの あな」の試作ページを作る: out/pair.html（本番には入らない）。掘る画面・書く画面は index.html のものをそのまま使う"""
import re,json
from paths import *
s=plain(open(GAME+'/index.html',encoding='utf8').read())
s=re.sub(r'<script src="(data/kdata-g\d\.js)\?v=\w+"></script>',lambda m:'<script>'+open(GAME+'/'+m[1],encoding='utf8').read()+'</script>',s)
def sub(a,b):
    global s
    assert s.count(a)==1,a;s=s.replace(a,b)
sub('<title>かんじほりびと</title>','<title>ふたりの あなの しさく</title><meta name="claude:search" content="2人で交代に同じ穴を掘り進める、漢字の書き取りゲームの試作。相手が岩に残した漢字に、くっつく漢字を考えて書くと、熟語になって岩が割れる。">')
sub('const goHome=f=>{','const goHome=f=>{if(window.FT)return FT.home();')
T=open(HERE+'/pair-tools.html',encoding='utf8').read().replace('__WORDS__',json.dumps(open(HERE+'/pair-words.txt',encoding='utf8').read(),ensure_ascii=False))
i=s.rindex('</body>');open(OUT+'/pair.html','w',encoding='utf8').write(s[:i]+T+s[i:])
print(OUT+'/pair.html')
