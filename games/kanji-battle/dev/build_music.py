"""新しい音楽の案を、ゲームの場面で聞きくらべるページを作る: out/music.html。
本番に入れたのは「新しいベース」（G）。本番の楽譜は ../index.html の SONGS で、ここを直しても本番は変わらない。
曲は music-archive/ の engine.js（音を作って鳴らす）、scores.js（楽譜）、levels.js（大きさの調整）。画面は music-tools.html"""
import re
from paths import *
R=lambda f:open(HERE+'/'+f,encoding='utf8').read()
def rep(s,a,b,n=1):
    assert s.count(a)==n,(a,s.count(a));return s.replace(a,b)
s=plain(open(GAME+'/index.html',encoding='utf8').read())
s=re.sub(r'<script src="(data/kdata-g\d\.js)\?v=\w+"></script>',lambda m:'<script>'+open(GAME+'/'+m[1],encoding='utf8').read()+'</script>',s)
s=rep(s,'<title>かんじほりびと</title>','<title>ほりびと 新しい音楽の案</title><meta name="claude:search" content="漢字を書いて地下を掘るドット絵ゲームの、新しい音楽を聞きくらべるページ。上のバーで、いまの曲と案（木琴のやさしい音、レトロゲーム風のピコピコ、はずむウッドベースなど）を切りかえながら、村、地下、ぬし、物語、エンディング、対戦の場面を選んで遊べる。サウンドトラックの試聴、BGMの比較用。">').replace(',viewport-fit=cover','',1)
s=rep(s,"const KEY='kanjiBattle.v1'","const KEY='kanjiBattle.music'")   # 本番の記録と混ざらないようにする
h,b=s.split('</style>',1);h=h.replace('100dvh','(100dvh - 50px)').replace('100vh','(100vh - 50px)');h=re.sub(r'min-height:\((100d?vh - 50px)\)',r'min-height:calc(\1)',h);s=h+'</style>'+b   # 上のバーの分だけ、画面を低くする
i=s.rindex('</body>')
s=s[:i]+R('preview-tools.html')+'<script>\n'+R('music-archive/engine.js')+R('music-archive/scores.js')+R('music-archive/levels.js')+'</script>\n'+R('music-tools.html')+s[i:]
open(OUT+'/music.html','w',encoding='utf8').write(s);print(OUT+'/music.html',len(s))
