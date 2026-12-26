"""さがす、つくる、封印の石、しょうぶの依頼を、最後まで流す"""
from paths import *
# 各種の依頼を、乱雑に書いて最後まで流す（エラーが出ないか）
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();p=await b.new_page(viewport={'width':375,'height':667});errs=[];p.on('pageerror',lambda e:errs.append(str(e)))
        await p.goto(U);await p.evaluate("()=>{const c={name:'ホリ',color:2,rank:2,m:{},layer:1,kn:BYG[1].join('')+BYG[2].join('')};DB.chars[0]=c;BYG[1].forEach(k=>c.m[k]={n:2,v:1,d:1});const D=digInit(c);D.runs=44;D.ask=44;D.best=26;D.vp=20;SCENES.forEach(s=>D.seen[s.id]=1);window.C=c;window.pick=k=>{for(;;){const j=digJobs(C).find(x=>x.kind===k);if(j)return j}}}")
        for kd in ['find','make','seal','rival']:
            await p.evaluate("k=>{digRun(C,pick(k))}",kd)
            while True:
                await p.wait_for_selector('.bc,.rs',timeout=25000)
                if await p.locator('.rs').count():break
                await p.locator('.bc').last.click();await p.wait_for_selector('#wP')
                t=await p.inner_text('.prm');await p.evaluate("()=>{}")
                k=await p.evaluate("t=>KDATA.find(r=>r[2].replace(/[【】]/g,'')===t.trim())[0]",t);pts=await p.evaluate("k=>refPts(k).map(s=>[s[0],s[Math.floor(s.length/2)],s[s.length-1]])",k);bb=await p.locator('#wP').bounding_box();S=bb['width']/109
                for q in pts:
                    await p.mouse.move(bb['x']+q[0][0]*S,bb['y']+q[0][1]*S);await p.mouse.down()
                    for x,y in q[1:]:await p.mouse.move(bb['x']+x*S,bb['y']+y*S,steps=3)
                    await p.mouse.up()
                await p.click('#wOK')
                for _ in range(80):
                    await p.wait_for_timeout(120)
                    if not await p.locator('#wP').count():break
                    if await p.locator('#pGo').count():await p.click('#pGo')
                    elif await p.locator('#wGo:visible').count():
                        try:await p.click('#wGo',timeout=300)
                        except Exception:pass
            print(kd,(await p.inner_text('.rcd')).replace('\n',' / '),'|',(await p.inner_text('.rrew')).replace('\n',' ') if await p.locator('.rrew').count() else 'おれい なし')
        print('ERR',errs);await b.close()
asyncio.run(main())
