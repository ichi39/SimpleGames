"""エンディングの最初から最後までと、読みかえし、特別なエンディング"""
from paths import *
import asyncio,sys,glob,os
from playwright.async_api import async_playwright
from PIL import Image
for f in glob.glob(OUT+'/l7/*'):os.remove(f)
os.makedirs(OUT+'/l7',exist_ok=True)
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();p=await b.new_page(viewport={'width':375,'height':667});e=[];p.on('pageerror',lambda x:e.append(str(x)));p.on('console',lambda m:e.append(m.text) if m.type=='error' else None);n=0;log=[]
        await p.goto(U);await p.evaluate("""()=>{const c={name:'ホリ',color:2,rank:6,m:{},layer:6,sho:true,kn:[1,2,3,4,5,6].map(g=>BYG[g].join('')).join('')};DB.chars[0]=c;const D=digInit(c);window.C=c;const o=inkOf(c),J=(k,a)=>inkEnc(refPts(k).map(s=>s.map(([x,y])=>[x*360/109+Math.sin(y/9+x)*a+(Math.random()-.5)*a,y*360/109+Math.cos(x/11)*a])));
         ['大','水','門','米','主','鉄','来','魚','気','急','敵','高','閉','私','所'].forEach(k=>o.w[k]=J(k,5));let i=0;[1,2,3,4,5,6].forEach(g=>BYG[g].slice(0,60).forEach(k=>{o.f[k]=J(k,8);if(i++%3===0)o.l[k]=J(k,4);if(i%4===0)o.x.push([k,J(k,34)])}));o.n=2345;o.r='私';
         D.runs=120;D.ask=120;D.best=60;D.vp=200;D.vq=200;STORY.filter(s=>!/^(z|fin|sp)/.test(s.id)).forEach((s,i)=>D.seen[s.id]=i+1);SCENES.forEach(s=>D.seen[s.id]=1);[1,2,3,4,5,6].forEach(g=>BYG[g].forEach(k=>c.m[k]={n:2,v:1,d:1}));D.scr=-1;digHub(c)}""")
        async def sh(w=0,sel=None):
            nonlocal n
            if w:await p.wait_for_timeout(w)
            await p.screenshot(path=f'{OUT}/l7/{n:02d}.png');n+=1
        async def wr(k):
            pts=await p.evaluate("k=>refPts(k)",k);bb=await p.locator('#ldP').bounding_box();S=bb['width']/109
            for q in pts:
                await p.mouse.move(bb['x']+q[0][0]*S,bb['y']+q[0][1]*S);await p.mouse.down()
                for x,y in q[1::2]+[q[-1]]:await p.mouse.move(bb['x']+x*S+(x%3-1)*S,bb['y']+y*S)
                await p.mouse.up()
        waits={'old2':300,'opening':3000,'hajime':200,'town':400,'reply2':200}
        for _ in range(220):
            await p.wait_for_timeout(80)
            if await p.locator('#gwC').count():
                await sh(900);await sh(3500);await sh(2500);await p.wait_for_selector('#gwB');await sh(1200);await p.click('#gwB');continue
            if await p.locator('#ldP').count():
                await sh(300);await p.click('#ldO');T=lambda:p.inner_text('#ldN')
                for k in ['花','閉','山','日','木']:
                    await wr(k)
                    if k in '閉木':await sh(1000)
                    await p.click('#ldO');await p.wait_for_timeout(100);log.append(k+':'+(await T()).replace('\n',' '));await p.wait_for_timeout(300)
                await p.click('#ldH');await sh(400);await wr('開');await p.click('#ldO');await sh(500);await p.wait_for_selector('#sNx',timeout=8000);continue
            if await p.locator('#nbP').count():
                await sh(300);await p.click('#nbO');await sh(1100);await p.wait_for_timeout(1300);await sh(100);await p.click('#nbO');continue
            if await p.locator('#erC').count():
                for i in range(6):await sh(1600);await p.click('#erC');await p.wait_for_timeout(950)
                await p.wait_for_selector('#erB');await sh(1200);await p.click('#erB');continue
            if await p.locator('#sNx').count():
                await p.click('#sNx');pic=await p.evaluate("document.querySelector('#sP')?document.querySelector('#sP').dataset.p:''");await sh(waits.get(pic,0)+420)
                if await p.evaluate("()=>{const q=document.querySelector('#sT');return q&&q.offsetHeight>150}"):log.append('4行 '+await p.inner_text('#st'))
                if await p.locator('#sNx').count():await p.click('#sNx')
                continue
            break
        await sh(400);print(log);print(await p.evaluate("[Object.keys(C.dig.seen).slice(-7).join(),document.querySelector('#hbT').innerText]"));n0=n
        await p.evaluate("()=>{C.dig.runs++;C.dig.ask=C.dig.runs;digHub(C)}")
        for _ in range(30):
            await p.wait_for_timeout(80)
            if await p.locator('#gwC').count():await sh(3000);await p.wait_for_selector('#gwB');await sh(1200);await p.click('#gwB');continue
            if await p.locator('#sNx').count():await p.click('#sNx');await sh(500);await p.click('#sNx');continue
            break
        print(n0,n,await p.evaluate("!!C.dig.seen.sp"),e)
        # 読みかえし
        for i in ['z3','z4','fin']:
            await p.evaluate("i=>{playStory(C,STORY.find(s=>s.id===i),true).then(()=>window.dn=i)}",i)
            for _ in range(60):
                await p.wait_for_timeout(120)
                if await p.evaluate("window.dn")==i:break
                if await p.locator('#gwC').count():await p.click('#gwC',force=True);await p.wait_for_timeout(300);await p.click('#gwB');continue
                if await p.locator('#nbO').count():
                    if await p.locator('#nbO').is_visible():await p.click('#nbO')
                    continue
                if await p.locator('#erC').count():
                    if await p.locator('#erB').count():await p.click('#erB')
                    else:await p.wait_for_timeout(650);await p.click('#erC')
                    continue
                if await p.locator('#sNx').count():await p.click('#sNx')
            print('読みかえし',i,await p.evaluate("window.dn")==i)
        print(e);await b.close()
asyncio.run(main())
f=sorted(glob.glob(OUT+'/l7/*.png'));print(len(f))
for j in range(0,len(f),21):
    o=Image.new('RGB',(7*250,3*445),'white')
    for i,x in enumerate(f[j:j+21]):o.paste(Image.open(x).convert('RGB').resize((246,438)),(i%7*250,i//7*445))
    o.save(f'{OUT}/l7m{j//21}.png')
