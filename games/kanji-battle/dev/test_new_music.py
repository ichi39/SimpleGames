"""新しい音楽の案（out/music.html）: 楽譜の拍と和音、全曲の大きさと音割れ、場面ごとの曲、物語の途中の切りかわり、字を読むと旋律が戻ること、書く間は旋律が休むこと。
引数で分けて同時に走らせられる: loud（大きさ） scenes（場面） flow（物語と村）。引数があるときは build_music.py を先に走らせておく"""
from paths import *
import asyncio,runpy,sys
from playwright.async_api import async_playwright
W=sys.argv[1:] or ['loud','scenes','flow']
if not sys.argv[1:]:runpy.run_path(HERE+'/build_music.py')
M='file://'+OUT+'/music.html'
SCORE="""()=>{const o=[];for(const s in KBM.SCORE)for(const q in KBM.SCORE[s])for(const L of typeof KBM.SCORE[s][q]==='function'?[0,1,2,3,4,5,6]:[0]){const f=KBM.SCORE[s][q],c=KBM.comp(typeof f==='function'?f({L}):f);c.parts.forEach((P,i)=>{const id=[s,q,L,P.i,i].join(' ');if(P.m&&c.C.length%P.M.length)o.push(id+' 小節の数');(P.M||[]).forEach((b,k)=>{const n=b.reduce((a,x)=>a+x.d,0);if(b.length&&Math.abs(n-c.bt)>.01)o.push(id+' 小節'+(k+1)+' 拍'+n)})})}return o}"""
LOUD="""async s=>{const o={};for(const q in KBM.SCORE[s])for(let L=0;L<(q==='cave'?7:1);L++){const B=await KBM.render(s,q,{L,I:1,b:Array(9).fill(1),k:'主敵門閉私'},q==='wall'?20:14),a=B.getChannelData(0),b=B.getChannelData(1),k=Math.exp(-2*Math.PI*180/B.sampleRate);let l=0,e=0,n=0,p=0;for(let i=B.sampleRate*(q==='wall'?12:1);i<a.length;i++){const x=(a[i]+b[i])/2;l=x+(l-x)*k;e+=(x-l)**2;n++;p=Math.max(p,Math.abs(a[i]),Math.abs(b[i]))}o[q+(q==='cave'?L:'')]=[Math.round(100*Math.log10(e/n))/10,Math.round(p*100)/100]}return o}"""
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch(args=['--mute-audio']);e=[]
        async def page():
            p=await b.new_page(viewport={'width':375,'height':720});p.on('pageerror',lambda x:e.append(str(x)));await p.goto(M);await p.wait_for_timeout(300);return p
        async def loud(s):
            p=await page();r=await p.evaluate(LOUD,s);await p.close();print(s,'大きさ',r);v=[x[0] for x in r.values()];assert max(v)-min(v)<9,(s,v);assert all(x[1]<.5 for x in r.values()),r
        async def scenes(s):
            p=await page();await p.evaluate("s=>MT.setS(s)",s);await p.mouse.click(5,60);N=await p.evaluate("MT.SCENES.map(x=>x[1].map(y=>y[1]))")
            for i,l in enumerate(N):
                for j,q in enumerate(l):
                    if q=='battle':continue   # 2曲のどちらか
                    await p.evaluate("MT.pick(1)");await p.click(f'[data-g="{i}.{j}"]')
                    await p.wait_for_function("q=>KBM.now&&KBM.now.name===q",arg=await p.evaluate("([s,q])=>KBM.SCORE[s][q]?q:q.replace(/\\d$/,'')",[s,q]),timeout=9000)
            await p.close();print(s,'場面ごとの曲 OK')
        async def flow():
            p=await page();await p.evaluate("MT.setS('A')");J="n=>{const f=MT.SCENES.flatMap(x=>x[1]).findIndex(x=>x[0].startsWith(n));document.querySelectorAll('[data-g]')[f].click()}"
            await p.evaluate(J,'「門」');seen=[await p.evaluate("MT.ST().k")]
            for _ in range(60):
                if await p.locator('#wP').count():break
                if await p.locator('#sNx').count():await p.click('#sNx')
                await p.wait_for_timeout(60)
            await p.wait_for_function("()=>KBM.now&&KBM.now.ml.gain.value<.03",timeout=9000);d=await p.evaluate("[KBM.now.ml.gain.value,KBM.now.ac.gain.value]");print('書く間の 旋律と伴奏',d);assert d[0]<.1<.4<d[1]
            z=await p.locator('#wP').bounding_box();S=z['width']/109
            for s in await p.evaluate("()=>refPts('門').map(s=>s.filter((_,i)=>i%3===0||i===s.length-1))"):
                await p.mouse.move(z['x']+s[0][0]*S,z['y']+s[0][1]*S);await p.mouse.down()
                for x,y in s[1:]:await p.mouse.move(z['x']+x*S,z['y']+y*S)
                await p.mouse.up()
            await p.click('#wOK')
            for _ in range(80):
                if await p.locator('.scn').count():break
                if await p.locator('#cc button').count():await p.locator('#cc button').first.click(timeout=2000)
                await p.wait_for_timeout(150)
            await p.wait_for_timeout(300);seen.append(await p.evaluate("MT.ST().k"));print('読めた字',seen);assert seen==['','門'],seen
            await p.evaluate("MT.pick(1)");await p.evaluate(J,'わらうな');c=[]
            for _ in range(70):
                await p.wait_for_timeout(70);n=await p.evaluate("KBM.now&&KBM.now.name");c=c if c and c[-1]==n else c+[n]
                if await p.locator('#sNx').count() and await p.evaluate("document.querySelector('#mp').hidden"):await p.click('#sNx')
            c=[x for x in c if x];print('わらうな',c);assert c[c.index('fun'):][:2]==['fun','sad'],c;await p.close()
        async def rebuild():   # 建物が 新ベース（G）は9つ、B改は6つ 直ると、村の曲が「復興後」に変わる。B案は変わらない
            for s,w in (('G',['village']*9+['village2']),('D',['village']*6+['village2']*4),('B',['village']*10)):
                p=await page();await p.evaluate("s=>MT.setS(s)",s);await p.mouse.click(5,60);await p.click('[data-g="0.2"]');r=[]
                for i in range(10):
                    await p.wait_for_function("()=>KBM.now&&KBM.now.key===KBM.key");await p.wait_for_timeout(60);r.append(await p.evaluate("KBM.now.name"))
                    if i<9:await p.click('#vb')
                print(s,'村を直す',r);assert r==w,r;await p.close()
        p=await page();r=await p.evaluate(SCORE);print('楽譜のまちがい',r);assert not r;await p.close()
        await asyncio.gather(*[loud(s) for s in 'ABDEFG' if 'loud' in W],*[scenes(s) for s in 'ABDEFG' if 'scenes' in W],*([flow(),rebuild()] if 'flow' in W else []));print('ERR',e);await b.close();assert not e
asyncio.run(main())
