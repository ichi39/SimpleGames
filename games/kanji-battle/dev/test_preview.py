"""確認用ページのボタンが、全部最後まで進むか"""
from paths import *
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();p=await b.new_page(viewport={'width':375,'height':667});e=[];p.on('pageerror',lambda x:e.append(str(x)));await p.goto(PREVIEW)
        await p.evaluate("()=>{const c={name:'ホ',color:1,rank:1,m:{},layer:0,sho:true,kn:'一二三'};DB.chars[0]=c;digInit(c);c.dig.runs=2;c.dig.scr=2;c.dig.ask=2;C=c;const o=inkOf(c);o.pv2=1;['山','川','木','花','空','人'].forEach(k=>o.f[k]=o.l[k]=inkEnc(refPts(k).map(s=>s.map(([x,y])=>[x*3.3,y*3.3]))));digHub(c)}");await p.wait_for_timeout(500);await p.evaluate("pvNew(C)");n=await p.locator('.pvk').count();c=0
        for i in range(n):
            if await p.locator('.pvk').nth(i).get_attribute('data-v')=='w1':c+=1;continue   # じを かく がめん。test_own_ink で みる
            await p.locator('.pvk').nth(i).click()
            for _ in range(2500):
                await p.wait_for_timeout(40)
                if await p.locator('.pvk').count():c+=1;break
                for q in ['#rB','#gwB','#gwC','#erB','#erC','#wS + #cc button','#sNx']:
                    if await p.locator(q).count():await p.click(q,timeout=1500);break
        # どの層へもとべて、つぎの場面へも進める
        for L in range(7):
            await p.evaluate("()=>{C=DB.chars[0];digHub(C)}");await p.evaluate("()=>{guild();xMenu()}");await p.click('#pvJ');await p.click(f'[data-j="{L}"]')
            for _ in range(60):
                if await p.locator('#gD').count():break
                if await p.locator('#sSk').count():await p.click('#sSk')
                await p.wait_for_timeout(60)
            assert await p.evaluate("()=>wL()")==L,L
        await p.evaluate("()=>pvLayer(1)");n0=await p.evaluate("()=>Object.keys(C.dig.seen).length");await p.wait_for_timeout(200);await p.evaluate("()=>pvNext(C)");await p.wait_for_timeout(300);assert await p.locator('#sNx').count(),'つぎの場面'
        await p.evaluate("()=>{C=DB.chars[0];pvSong()}");k=await p.evaluate("()=>[...document.querySelectorAll('[data-s]')].map(b=>b.dataset.s).filter(k=>!SONGS[k])");assert not k,k;await p.locator('[data-s="nushi"]').click();assert await p.evaluate("()=>SND.song")=='nushi';await p.click('#sX');await p.wait_for_timeout(500);assert await p.evaluate("()=>SND.song")!='nushi'
        print(n,c,e);await b.close()
asyncio.run(main())
