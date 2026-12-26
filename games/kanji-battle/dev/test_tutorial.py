"""1回目のチュートリアルの画面"""
from paths import *
import asyncio
from playwright.async_api import async_playwright
from PIL import Image
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();p=await b.new_page(viewport={'width':375,'height':667});e=[];p.on('pageerror',lambda x:e.append(str(x)));n=0
        async def s():
            nonlocal n;await p.wait_for_timeout(300);await p.screenshot(path=f'{OUT}/u{n}.png');n+=1
        await p.goto(U);await p.evaluate("()=>{const c={name:'ホリ',color:2,rank:1,m:{},layer:0,kn:BYG[1].join('')};DB.chars[0]=c;const D=digInit(c);window.C=c;digHub(c)}")
        await p.click('#sSk');await s();await p.click('#hD');await s();await p.locator('.jcard').first.click()
        for i in range(2):
            await p.wait_for_selector('.bc',timeout=20000);await s();await p.locator('.bc').first.click();await p.wait_for_selector('#wP');await s();print('pad下端',(lambda b:b['y']+b['height'])(await p.locator('#wP').bounding_box()),'バー上端',(await p.locator('#wB').bounding_box())['y'])
            t=await p.inner_text('.prm');k=await p.evaluate("t=>KDATA.find(r=>r[2].replace(/[【】]/g,'')===t.trim())[0]",t);pts=await p.evaluate("k=>refPts(k)",k);bb=await p.locator('#wP').bounding_box();S=bb['width']/109
            for q in pts:
                await p.mouse.move(bb['x']+q[0][0]*S,bb['y']+q[0][1]*S);await p.mouse.down()
                for x,y in q[1::3]+[q[-1]]:await p.mouse.move(bb['x']+x*S,bb['y']+y*S)
                await p.mouse.up()
            await p.click('#wOK')
        await p.wait_for_selector('.rs',timeout=20000);await p.wait_for_timeout(1200);await s();await p.click('#dT');await s()
        print(n,e);await b.close()
    o=Image.new('RGB',(4*385,2*677),'white')
    for i in range(8):o.paste(Image.open(f'{OUT}/u{i}.png').convert('RGB'),(i%4*385,i//4*677))
    o.save(OUT+'/u.png')
asyncio.run(main())
