"""日記、図鑑の画面"""
from paths import *
import asyncio
from playwright.async_api import async_playwright
from PIL import Image
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();p=await b.new_page(viewport={'width':375,'height':667});e=[];p.on('pageerror',lambda x:e.append(str(x)));n=0
        async def s():
            nonlocal n;await p.wait_for_timeout(450);await p.screenshot(path=f'{OUT}/y{n}.png',full_page=True);n+=1
        await p.goto(U);await p.evaluate("""()=>{const c={name:'ホリ',color:2,rank:1,m:{},layer:0,kn:BYG[1].join('')};DB.chars[0]=c;const D=digInit(c);window.C=c;D.runs=60;D.gems={menou:{n:1,k:0,p:1,cut:'round'}};diaryScreen(c)}""");await s()
        await p.evaluate("""()=>{const D=C.dig,d=864e5,t=Date.now(),A=(o,k,a,m)=>D.diary.push({t:t-o*d,k,a:a||{},...(m!==undefined?{sp:'t',m}:{})});
          A(3,'start');A(3,'gem',{id:'oudo'});A(3,'gem',{id:'nendo'});A(3,'gem',{id:'kohaku'},0);A(2,'best',{d:34},1);A(2,'gear',{slot:'pick',g:2});A(1,'rival',{g:'sakin'},0);A(1,'polish',{id:'menou'});A(1,'village',{lv:3});A(0,'rank',{R:1,L:1,up:0},0);A(0,'gem',{id:'kaseki'});A(0,'hori',{rank:1,st:2});
          ['a1','a2','a3','meet','a7','a5'].forEach((k,i)=>D.seen[k]=i+1);diaryScreen(C)}""");await s()
        for _ in range(4):
            await p.click('#dP');await s()
        bb=await p.locator('#nP').bounding_box();await p.mouse.move(300,300);await p.mouse.down();await p.mouse.move(100,300,steps=4);await p.mouse.up();await p.wait_for_timeout(300);print('はらって めくる',await p.inner_text('.nbn'))
        await p.click('#dS');await s()
        await p.evaluate("()=>{C.dig.seen={a1:1,a2:1,a3:1};}");await p.evaluate("async()=>{const q=playStory(C,STORY[3]);$('#sSk').click();await q;}");print(await p.evaluate("JSON.stringify(C.dig.seen)"))
        print(n,e);await b.close()
    o=Image.new('RGB',(4*385,2*860),'white')
    for i in range(7):o.paste(Image.open(f'{OUT}/y{i}.png').convert('RGB'),(i%4*385,i//4*860))
    o.save(OUT+'/y.png')
asyncio.run(main())
