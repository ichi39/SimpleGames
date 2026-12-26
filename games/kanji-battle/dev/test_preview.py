"""確認用ページのボタンが、全部最後まで進むか"""
from paths import *
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();p=await b.new_page(viewport={'width':375,'height':667});e=[];p.on('pageerror',lambda x:e.append(str(x)));await p.goto(PREVIEW)
        await p.evaluate("()=>{const c={name:'ホ',color:1,rank:1,m:{},layer:0,sho:true,kn:'一二三'};DB.chars[0]=c;digInit(c);SCENES.forEach(s=>c.dig.seen[s.id]=1);c.dig.runs=2;c.dig.scr=2;c.dig.ask=2;window.C=c;const o=inkOf(c);o.pv2=1;['山','川','木','花','空','人'].forEach(k=>o.f[k]=o.l[k]=inkEnc(refPts(k).map(s=>s.map(([x,y])=>[x*3.3,y*3.3]))));digHub(c)}");await p.wait_for_timeout(500);await p.evaluate("document.querySelector('#pvW').click()");n=await p.locator('.pvk').count();c=0
        for i in range(n):
            if await p.locator('.pvk').nth(i).get_attribute('data-v')=='w1':c+=1;continue   # じを かく がめん。test_own_ink で みる
            await p.locator('.pvk').nth(i).click()
            for _ in range(2500):
                await p.wait_for_timeout(40)
                if await p.locator('.pvk').count():c+=1;break
                for q in ['#rB','#gwB','#gwC','#erB','#erC','#wS + #cc button','#sNx']:
                    if await p.locator(q).count():await p.click(q,timeout=1500);break
        print(n,c,e);await b.close()
asyncio.run(main())
