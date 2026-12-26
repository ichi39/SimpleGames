"""4層の場面"""
from paths import *
import asyncio
from playwright.async_api import async_playwright
from PIL import Image
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();p=await b.new_page(viewport={'width':375,'height':667});e=[];p.on('pageerror',lambda x:e.append(str(x)));n=0;log=[]
        await p.goto(U);await p.evaluate("()=>{const c={name:'ホリ',color:2,rank:4,m:{},layer:3,kn:BYG[1].join('')+BYG[2].join('')+BYG[3].join('')+BYG[4].join('')};DB.chars[0]=c;const D=digInit(c);window.C=c;['大','水','門','米','主','鉄','来'].forEach(k=>{inkOf(c).w[k]=inkEnc(refPts(k).map(s=>s.map(([x,y])=>[x*360/109+Math.sin(y/9)*5,y*360/109+Math.cos(x/11)*5])))});D.runs=60;D.ask=60;D.best=60;D.vp=20;STORY.filter(s=>s.L<4).forEach((s,i)=>D.seen[s.id]=i+1);SCENES.forEach(s=>D.seen[s.id]=1);[...BYG[1],...BYG[2],...BYG[3]].forEach(k=>c.m[k]={n:2,v:1,d:1});nushiInfo(c);digHub(c)}")
        async def scene():
            nonlocal n;t=[]
            for _ in range(60):
                await p.wait_for_timeout(60)
                if await p.locator('#wP').count():
                    k=await p.evaluate("()=>{const t=document.querySelector('.prm').innerText.trim();return KDATA.find(r=>r[2].replace(/[【】]/g,'')===t)[0]}");t.append('書'+k)
                    pts=await p.evaluate("k=>refPts(k)",k);bb=await p.locator('#wP').bounding_box();S=bb['width']/109
                    for q in pts:
                        await p.mouse.move(bb['x']+q[0][0]*S,bb['y']+q[0][1]*S);await p.mouse.down()
                        for x,y in q[1::3]+[q[-1]]:await p.mouse.move(bb['x']+x*S,bb['y']+y*S)
                        await p.mouse.up()
                    await p.click('#wOK');await p.wait_for_selector('#wS',timeout=15000);await p.locator('#cc button').first.click();continue
                if not await p.locator('#sNx').count():break
                await p.click('#sNx');await p.wait_for_timeout(100)
                pic=await p.evaluate("(document.querySelector('#sP')||{dataset:{}}).dataset.p||''")
                if pic in('overlap','wall','cold','wind','hole','ground'):await p.wait_for_timeout({'wind':1500,'overlap':900,'wall':1100,'ground':1700}.get(pic,2300))
                await p.wait_for_timeout(350);
                if not await p.locator('.scn').count():break
                await p.locator('.scn').screenshot(path=f'{OUT}/l4/{n:02d}.png');n+=1
                ov=await p.evaluate("()=>{const q=document.querySelector('#sT');return q.scrollHeight>q.clientHeight+2}")
                if ov:log.append('はみ出し '+await p.inner_text('#st'))
                await p.click('#sNx')
            return t
        for i in range(15):
            before=set(await p.evaluate("Object.keys(C.dig.seen)"));w=await scene();new=set(await p.evaluate("Object.keys(C.dig.seen)"))-before
            print(i,sorted(new),w,'進み',round(await p.evaluate("storyProg(C,nushiInfo(C))"),2))
            await p.evaluate("()=>{const D=C.dig;D.runs++;D.ask=D.runs;const p=storyProg(C,nushiInfo(C));if(D.seen.d3&&p<1){const l=BYG[4];const need=Math.min(1,p+.17);for(const k of l){if(storyProg(C,nushiInfo(C))>=need)break;C.m[k]=C.m[k]&&C.m[k].v?C.m[k]:{n:1,v:1,d:1}}}else if(D.seen.d8){C.layer=4}digHub(C)}")
        print(log,e);await p.evaluate("()=>villageScreen(C)");await p.wait_for_timeout(200);await p.screenshot(path=OUT+'/l4v.png')
        print(await p.evaluate("()=>{C.layer=3;C.dig.hl=null;const o=new Set();for(let i=0;i<60;i++){C.dig.runs+=5;C.dig.scr=-1;const h=hubLine(C);if(h)o.add(h[0])}return [...o].join()}"))
        await p.evaluate("()=>storyList(C)");await p.wait_for_timeout(200);await p.screenshot(path=OUT+'/l4s.png')
        await b.close();print(n)
asyncio.run(main())
