"""岩の壁に書く画面と、自分の字だけが光るか（確認用ページ）"""
from paths import *
import asyncio
from playwright.async_api import async_playwright
from PIL import Image
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();p=await b.new_page(viewport={'width':375,'height':667});e=[];p.on('pageerror',lambda x:e.append(str(x)));await p.goto(PREVIEW);n=0
        await p.evaluate("()=>{const c={name:'ホ',color:1,rank:2,m:{},layer:1,kn:'一二三'};DB.chars[0]=c;digInit(c);window.C=c;const o=inkOf(c);['一','二','三'].forEach(k=>o.f[k]=inkEnc(refPts(k)));o.w['門']=pvSmp('門');SCENES.forEach(s=>c.dig.seen[s.id]=1);c.dig.runs=2;c.dig.scr=2;c.dig.ask=2;digHub(c)}");await p.wait_for_timeout(400);await p.evaluate("document.querySelector('#pvW').click()")
        async def wr():
            nonlocal n
            k=await p.evaluate("()=>{const t=document.querySelector('.prm').innerText.trim();return ['門','山','川','木','花','空'].find(k=>KDATA.some(r=>r[0]===k&&r[2].replace(/[【】]/g,'')===t))}")
            pts=await p.evaluate("k=>refPts(k)",k);bb=await p.locator('#wP').bounding_box();S=bb['width']/109
            for q in pts:
                await p.mouse.move(bb['x']+q[0][0]*S+4,bb['y']+q[0][1]*S);await p.mouse.down()
                for x,y in q[1::3]+[q[-1]]:await p.mouse.move(bb['x']+x*S+4+(y%7-3)*.8,bb['y']+y*S+(x%9-4)*.7)
                await p.mouse.up()
            if n<1:await p.screenshot(path=OUT+'/own0.png')
            await p.click('#wOK');await p.wait_for_timeout(1300)
            if n<1:await p.screenshot(path=OUT+'/own1.png')
            await p.wait_for_selector('#wS',timeout=15000)
            if n<1:await p.screenshot(path=OUT+'/own2.png')
            n+=1;await p.locator('#cc button').first.click()
        await p.locator('.pvk[data-v=w1]').click();await p.wait_for_selector('#wP');await wr();await p.wait_for_selector('.pvk')
        await p.locator('.pvk[data-v=wall]').click()
        while True:
            await p.wait_for_timeout(200)
            if await p.locator('#wP').count():await wr()
            elif await p.locator('#gwC').count():break
        await p.wait_for_timeout(4200);await p.screenshot(path=OUT+'/own3.png');await p.wait_for_selector('#gwB',timeout=30000);await p.wait_for_timeout(800);await p.screenshot(path=OUT+'/own4.png')
        print(n,await p.evaluate("()=>{const o=inkOf(C);return [Object.keys(o.f).join(''),Object.keys(o.w).join(''),o.x.length,[...new Set(o.x.map(x=>x[0]))].join('')]}"),e);await b.close()
    o=Image.new('RGB',(5*380,667));[o.paste(Image.open(f'{OUT}/own{i}.png').convert('RGB'),(i*380,0)) for i in range(5)];o.save(OUT+'/own.png')
asyncio.run(main())
