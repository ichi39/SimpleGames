"""音楽の保管庫（music-archive/index.html）: 全部の曲のボタンを押して、本当に音が出るか"""
from paths import *
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch(args=['--mute-audio']);e=[]
        async def group(k):
            p=await b.new_page(viewport={'width':375,'height':667});p.on('pageerror',lambda x:e.append(str(x)));await p.goto('file://'+HERE+'/music-archive/index.html')
            n=await p.locator(f'[data-k="{k}"]').count();assert n
            for i in range(n):
                await p.locator(f'[data-k="{k}"]').nth(i).click()
                await p.evaluate("()=>{if(!window.AN){AN=ctx.createAnalyser();AN.fftSize=2048;G0.connect(AN)}}")
                try:await p.wait_for_function("()=>{const a=new Float32Array(2048);AN.getFloatTimeDomainData(a);return document.querySelector('.on')&&a.some(v=>Math.abs(v)>.002)}",timeout=15000)
                except Exception:e.append(k+' '+await p.locator(f'[data-k="{k}"]').nth(i).inner_text()+' 鳴らない')
                await p.click('#st');await p.wait_for_function("()=>{const a=new Float32Array(2048);AN.getFloatTimeDomainData(a);return a.every(v=>Math.abs(v)<.002)}",timeout=15000)
            w=await p.evaluate("document.documentElement.scrollWidth");assert w<=375,w
            print(k,n,'曲');await p.close()
        for g in ('GAB','CDE','FH0'):await asyncio.gather(*[group(k) for k in g])
        print(e);await b.close();assert not e
asyncio.run(main())
