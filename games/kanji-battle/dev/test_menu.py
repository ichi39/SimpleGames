"""さいしょの がめん: キャラを つくる → ゲームを えらぶ → ほりびと・たいせん・ずかん など。もどる さきと、はみ出し、たいせんの けっかからの もどり"""
from paths import *
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch()
        for w,h in ((375,667),(320,568)):
            c=await b.new_context(viewport={'width':w,'height':h});p=await c.new_page();e=[];p.on('pageerror',lambda x:e.append(str(x)));p.on('dialog',lambda d:asyncio.create_task(d.accept()))
            async def fit(n,y=1):
                await p.wait_for_timeout(60);await p.screenshot(path=f'{OUT}/menu_{n}_{w}.png');o=await p.evaluate("()=>[document.documentElement.scrollHeight-innerHeight,document.documentElement.scrollWidth-innerWidth]");assert o[1]<=0 and(not y or o[0]<=0),(w,n,o)
            home=lambda:p.wait_for_selector('.hmw',timeout=4000)
            async def mk(n,g,pr,first=0):
                await p.click('#bN');await p.fill('#nm',n);await p.click(f'.sw >> nth={g}')
                if first:await fit('make1')
                await p.click('#bNx');await p.click(f'.rk[data-g="{g}"]');await p.click(f'.pr[data-n="{pr}"]')
                if first:
                    await fit('make2');await p.click('#bB');assert await p.input_value('#nm')==n;await p.click('#bNx');assert await p.locator(f'.rk.on[data-g="{g}"]').count()
                await p.click('#bOK');await home()
            await p.goto(U);await fit('title0');assert not await p.locator('.who').count();await mk('はな',2,2,1);await fit('home')
            k=await p.evaluate("()=>[DB.chars[0].name,DB.chars[0].rank,DB.chars[0].st0,DB.chars[0].kn.length]");assert k==['はな',2,2,160],k
            for x in ('#bZ','#bP','#bR'):
                await p.click(x);assert not await p.locator('.hmw').count();await p.click('#bB');await home()
            await p.click('#bS');await fit('set');await p.click('#bK');await p.wait_for_selector('.gb');await p.evaluate("()=>charDetail(0)");await p.click('#bB');await home()
            await p.click('#bV');assert await p.locator('.op').count()==1;await fit('vs1');await p.click('#bB');await p.click('#bC');await mk('けん',5,4);await p.click('#bC');await mk('おかあさんだよ'[:6],7,4);await p.click('#bC');await fit('title3');assert await p.locator('.who').count()==3
            # ほりびとへ いって、メニューから もどる
            await p.click('.who >> nth=1');await p.evaluate("()=>{const c=DB.chars[1];const D=digInit(c);STORY.forEach((s,i)=>s.L<2&&!s.end&&(D.seen[s.id]=i+1));D.runs=1;D.scr=1;D.ask=1}");await p.click('#bD');await p.wait_for_selector('#gM');await p.click('#gM');await p.click('#hB');await home();assert 'けん' in await p.inner_text('.hmw')
            # たいせん: じぶんは えらばない。さいごまで
            await p.click('#bV');assert await p.locator('.op').count()==3 and 'けん' not in await p.inner_text('.grid3');await p.click('[data-o="g"]');await fit('vs3',w>320);await p.click('[data-g="3"]');await p.click('[data-o="0"]');await p.click('#go');await p.wait_for_selector('#bd');await fit('board',0)
            await p.click('#bQ');await home();assert 'けん' in await p.inner_text('.hmw')
            await p.evaluate("()=>{const S=(n,c)=>({f:mkHero(c,c.rank),id:n,got:4-n});const A=S(1,DB.chars[HM]),B=S(2,DB.chars[0]);vsResult(A,B,A,'はたを さきに とったよ',null)}");await p.click('#rAg');assert await p.locator('.op').count()==3;await p.evaluate("()=>{const S=(n,c)=>({f:mkHero(c,c.rank),id:n,got:4-n});const A=S(1,DB.chars[HM]),B=S(2,DB.chars[0]);vsResult(A,B,A,'はたを さきに とったよ',null)}");await p.click('#rTt');await home()
            # けす
            await p.click('#bS');await p.click('#bD');await p.wait_for_selector('.who');assert await p.locator('.who').count()==2
            print(w,'ok',e);assert not e
        await b.close()
asyncio.run(main())
