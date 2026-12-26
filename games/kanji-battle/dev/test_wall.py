"""壁に字が光る演出。字の数を変えて、見た目と動く速さを見る"""
from paths import *
import asyncio
from playwright.async_api import async_playwright
from PIL import Image
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();n=0
        for cnt,th,gold in [(430,1,0),(12,1,0),(120,8,0),(1026,1,1)]:
            p=await b.new_page(viewport={'width':375,'height':667},device_scale_factor=2);e=[];p.on('pageerror',lambda x:e.append(str(x)));await p.goto(U);c=await p.context.new_cdp_session(p)
            await p.evaluate("n=>{const c={name:'ホ',color:1,rank:6,m:{},layer:6,kn:''};DB.chars[0]=c;digInit(c);const o=inkOf(c),J=(k,a)=>inkEnc(refPts(k).map((s,i)=>s.map(([x,y])=>[x*360/109+Math.sin(y/9+i)*a*.6+(Math.random()-.5)*a*.7,y*360/109+Math.cos(x/11+i)*a*.6])));const l=allKanji();if(n<200)l.slice(0,n).forEach(k=>o.f[k]=J(k,6));else{l.slice(0,Math.min(1026,n)).forEach((k,i)=>{o.f[k]=J(k,7);if(i%3===0)o.l[k]=J(k,4);if(i%3===1)o.x.push([k,J(k,22)])})}o.n=n*3;window.C=c}",cnt)
            if th>1:await c.send('Emulation.setCPUThrottlingRate',{'rate':th})
            await p.evaluate("g=>{window.fr=0;(function f(){window.fr++;requestAnimationFrame(f)})();window.q0=performance.now();glowWall(C,0,g);window.q1=performance.now()-q0}",gold);t=0
            if n==0:
                for w in [1200,2400,1900,1900]:
                    await p.wait_for_timeout(w);await p.screenshot(path=f'{OUT}/gw{n}.png');n+=1
            while not await p.locator('#gwB').count():
                await p.wait_for_timeout(200);t+=.2
                if t>40:break
            f=await p.evaluate("[window.fr/(performance.now()-q0)*1000,window.q1]");await p.wait_for_timeout(1200);await p.screenshot(path=f'{OUT}/gw{n}.png');n+=1;print(cnt,'遅さ',th,'毎秒',round(f[0]),'こま 準備',round(f[1]),'ms',e);await p.close()
        await b.close()
    o=Image.new('RGB',(4*380,2*667))
    for i in range(n):o.paste(Image.open(f'{OUT}/gw{i}.png').convert('RGB').resize((375,667)),(i%4*380,i//4*667))
    o.save(OUT+'/gwm.png')
asyncio.run(main())
