"""掘り方の試作ページを作る: 本体の部品（字を書く画面、字の選び方、人の絵、音）に proto.html を足した out/proto.html。本体は変えない"""
import re
from paths import *
s=open(GAME+'/index.html',encoding='utf8').read()
s=re.sub(r'<script src="(data/kdata-g\d\.js)\?v=\w+"></script>',lambda m:'<script>'+open(GAME+'/'+m[1],encoding='utf8').read()+'</script>',s)
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]);s=s.replace(a,b)
r('<title>かんじバトル</title>','<title>ほりかたの くらべっこ</title>\n<meta name="claude:search" content="漢字を書いて地下を掘るゲームの試作。地面を自由に掘る、洞窟をつなぐ、坑道を目の前の視点で掘る、の3つの掘り方を遊び比べる。拾った材料で村を建て、道具を強くする。ドット絵。">');r(',viewport-fit=cover','')
r("const KEY='kanjiBattle.v1'","const KEY='kanjiBattle.proto1'")   # 本体の記録には さわらない
# 字を書く画面の「◯m」を、メートルの無いことばに
r("""`ほる! <span class="gm${used?' lo':''}">${used?`<s>${m}</s> ${DIG_S}m`:m}</span>`""","'これで ほる!'")
r("`そのあと みないで かけたら、${F-DIG_S}m ほれるよ`","'そのあと みないで かけたら、もっと ほれるよ'")
r("""<small class="gosub">せいこうで ${b.m}m</small>""","")
r("`このまま ${o.m}m ほる`","'このまま ほる'",2)
r("`もういちど かく（せいこうで ${b.m}m）`","'もういちど かく'")
r("'このまま つぎへ'","'このまま ほる'")
i=s.rindex('</body>');open(OUT+'/proto.html','w',encoding='utf8').write(s[:i]+open(HERE+'/proto.html',encoding='utf8').read()+s[i:])
print(OUT+'/proto.html')
