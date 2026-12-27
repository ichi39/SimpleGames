"""1回目: いどを掘って、村へ知らせに行くまで。字は本当に書く"""
from paths import *
import asyncio
from playwright.async_api import async_playwright
from PIL import Image
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();p=await b.new_page(viewport={'width':375,'height':667});e=[];p.on('pageerror',lambda x:e.append(str(x)));n=0
        async def s():
            nonlocal n;await p.wait_for_timeout(300);await p.screenshot(path=f'{OUT}/u{n}.png');n+=1
        await p.goto(U);await p.evaluate("()=>{const c={name:'ホリ',color:2,rank:1,m:{},layer:0,kn:BYG[1].join('')};DB.chars[0]=c;digInit(c);digHub(c)}")
        await p.click('#sSk');await s();await p.click('#gD')
        for i in range(12):
            if await p.evaluate('P.hv.ido'):break
            if not await p.evaluate('oil'):
                await p.click('#xh');await p.wait_for_timeout(200)
                if await p.locator('#sSk').count():await p.click('#sSk')
                await p.click('#gD')
            if i==0:await s()
            # 大岩をよけて、印の所へ
            x,y=await p.evaluate("""()=>{const mk=P.w.mk.ido;let z=null;vis.air.forEach(s=>{const[x,y]=s.split(',').map(Number);NB.forEach(([u,v])=>{if('.XG'.includes(getT(P.w,x+u,y+v))||y+v<2)return;const l=lineOf(x+u,y+v,u,v),e=l[Math.min(l.length,3)-1],d=Math.abs(e[0]-mk[0])*1.5+Math.abs(e[1]-mk[1]);if(!z||d<z[0])z=[d,x+u,y+v]})});return z.slice(1)}""")
            await p.evaluate("([x,y])=>tapG(x,y)",[x,y])
            if i==0:await s()
            await p.click('[data-t="1"]');await p.wait_for_selector('#wP');await p.wait_for_timeout(100);print('pad下端',(lambda b:b['y']+b['height'])(await p.locator('#wP').bounding_box()),'バー上端',(await p.locator('#wB').bounding_box())['y'])
            t=await p.inner_text('.prm');k=await p.evaluate("t=>KDATA.find(r=>(SCEX[r[0]]||r[2]).replace(/[【】]/g,'')===t.trim())[0]",t);pts=await p.evaluate("k=>refPts(k)",k);bb=await p.locator('#wP').bounding_box();S=bb['width']/109
            for q in pts:
                await p.mouse.move(bb['x']+q[0][0]*S,bb['y']+q[0][1]*S);await p.mouse.down()
                for x,y in q[1::3]+[q[-1]]:await p.mouse.move(bb['x']+x*S,bb['y']+y*S)
                await p.mouse.up()
            if i==0:await s()
            await p.click('#wOK');await p.wait_for_function('()=>!busy',timeout=20000)
        assert await p.evaluate('P.hv.ido');await s();await p.click('#xh');await p.wait_for_timeout(300)
        if await p.locator('#sSk').count():await p.click('#sSk')
        await p.wait_for_selector('#vB.btn:not(.sub)',timeout=15000);await s();await p.click('#vB');await s();assert await p.locator('#nB').count()
        print(n,e);await b.close()
    o=Image.new('RGB',(4*385,2*677),'white')
    for i in range(n):o.paste(Image.open(f'{OUT}/u{i}.png').convert('RGB'),(i%4*385,i//4*677))
    o.save(OUT+'/u.png')
asyncio.run(main())
