"""掘り方の試作ページを作る: 本体の部品（字を書く画面、字の選び方、人の絵、音）に proto.html を足した out/proto.html。本体は変えない"""
import re
from paths import *
s=open(GAME+'/index.html',encoding='utf8').read()
s=re.sub(r'<script src="(data/kdata-g\d\.js)\?v=\w+"></script>',lambda m:'<script>'+open(GAME+'/'+m[1],encoding='utf8').read()+'</script>',s)
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]);s=s.replace(a,b)
r('<title>かんじバトル</title>','<title>ほりびとの しさく</title>\n<meta name="claude:search" content="漢字を書いて地面を掘るゲームの試作。字の出来で掘る強さが変わる。拾った石で、ぼろぼろのギルドと村を少しずつ直していく。横から見たドット絵の地下を、1人で探検する。">');r(',viewport-fit=cover','')
r("const KEY='kanjiBattle.v1'","const KEY='kanjiBattle.proto1'")   # 本体の記録には さわらない
# 字を書く画面の「◯m」を、「つよさ」に
r("""`ほる! <span class="gm${used?' lo':''}">${used?`<s>${m}</s> ${DIG_S}m`:m}</span>`""","xBtn(t,used,tries)")
r("`そのあと みないで かけたら、${F-DIG_S}m ほれるよ`","'そのあと みないで かけたら、もっと ほれるよ'")
r("""<small class="gosub">せいこうで ${b.m}m</small>""","""<small class="gosub">${xRe(t)}</small>""")
r("`このまま ${o.m}m ほる`","xGo(t,now)",2)
r("`もういちど かく（せいこうで ${b.m}m）`","`もういちど かく（${xRe(t)}）`")
r("'このまま つぎへ'","xGo(t,now)")
i=s.rindex('</body>');open(OUT+'/proto.html','w',encoding='utf8').write(s[:i]+open(HERE+'/proto.html',encoding='utf8').read()+s[i:])
print(OUT+'/proto.html')
