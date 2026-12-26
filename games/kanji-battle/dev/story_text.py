"""物語の文を、全部1つのファイルに書き出す"""
from paths import *
import asyncio,sys
from playwright.async_api import async_playwright
out=sys.argv[1]
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();p=await b.new_page();await p.goto(U)
        t=await p.evaluate("""()=>{const P={letter:'古い手紙の絵（漢字は、まだ読めていない所が、こすって消されている）',newletter:'新しい手紙の絵（縦書き。宛名の字の所で紙が破れている）',wall:'ギルドの壁に、受付の人に頼まれて書いた字が並んでいる絵',boss:'ぬしの影の絵',wiped:'岩に、左側の3画だけ残して消された字の絵',board:'古い立て札の絵「大水が来る。急いで高い所へ。」',ha:'手紙の「は」と札の「は」を並べた絵',note:'置き手紙の絵',cups:'小さい湯のみと、大きな岩の湯のみの絵'};
         return STORY.map(s=>'\\n## '+s.L+'層: '+s.n+(s.id==='sp'?'（特別なエンディング）':'')+'\\n'+s.S.map(x=>x.bg?null:x.write?'（プレイヤーが「'+x.write+'」を書く）':x.act?{wall:'（これまでに書いた字が、まちがえた字もふくめて、壁一面に光る。言葉のない時間。最後に「◯◯かい かいた」）',door:'（門の「閉」の上に自由に字を書く。「開」を書くと開く）',credits:'（言葉のない絵が6枚。おしまい）',gold:'（壁の字が、すべて金色に光る）'}[x.act]:x.pic?'［絵: '+(x.pic==='rock'||x.pic==='icerock'?'壁に刻まれた字「'+[].concat(x.k).map(k=>Array.isArray(k)?k[0]:k).join('、')+'」':P[x.pic]||x.pic)+(x.fit?'。「'+x.fit+'」が読めるようになる':'')+'］':x.prop?(x.k?'［物: '+(x.y?'てほんちょう「'+x.k+'」よびなは「'+x.y+'」':x.prop+' '+x.k)+'］':null):x.wait||x.hush||x.pic===''||x.prop===''||x.out?null:(x[0]==='n'?'  ':CHR[x[0]].n+'「')+x[1]+(x[0]==='n'?'':'」')).filter(x=>x).join('\\n')).join('\\n')}""")
        open(out,'w').write(t);print(len(t));await b.close()
asyncio.run(main())
