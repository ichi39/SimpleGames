"""前の回り方のギルドの画面（2層から先。最初、ふだん、ぬしに挑めるとき）"""
from paths import *
import asyncio
from playwright.async_api import async_playwright
from PIL import Image
INIT="""([v,m])=>{const c={name:'ホリ',color:2,rank:2,m:{},layer:1,kn:BYG[2].join('')};DB.chars[0]=c;const D=digInit(c);D.runs=m==='first'?0:61;D.seen.a1=1;D.ask=D.runs;D.scr=D.runs;D.jobs=61;D.vp=40;D.vs=m==='ready'?3:5;D.th={who:'おじいさん',ci:'g',t:'みずが でた!'};if(m!=='first'){storyProg(c,nushiInfo(c));BYG[2].slice(0,m==='ready'?80:40).forEach(k=>{c.m[k]={n:2,v:1,d:1};const y=layK(c);if(!y.k.includes(k))y.k+=k});['oudo','sekitek'].forEach(i=>D.gems[i]={n:2,k:1,p:0});D.box=[{L:0,sealed:true,k:'山'}];STORY.forEach(x=>D.seen[x.id]=1);SCENES.forEach(x=>D.seen[x.id]=1)}C=c;digHub(c)}"""
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();cx=await b.new_context(viewport={'width':320,'height':568},has_touch=True,is_mobile=True);p=await cx.new_page();e=[];fr=[];p.on('pageerror',lambda x:e.append(str(x)))
        async def shot():await p.wait_for_timeout(350);f=f'{OUT}/fr_i{len(fr)}.png';await p.screenshot(path=f);fr.append(f)
        await p.goto(U)
        for v in 'a':
            for m in('mid','ready','first'):
                await p.evaluate(INIT,[v,m]);await p.wait_for_timeout(80);n=await p.locator('.hsp').count();out=[]
                if m=='ready' or m=='first':await shot()
                for i in range(n):
                    await p.evaluate(INIT,[v,m]);await p.wait_for_timeout(40);q=p.locator('.hsp').nth(i);lb=await q.inner_text();bb=await q.bounding_box();lbx=await q.locator('i').bounding_box()
                    if min(bb['width'],bb['height'])<44:print('小さい',v,m,lb,bb)
                    if lbx['x']<0 or lbx['x']+lbx['width']>320:print('はみ出し',v,m,lb,lbx)
                    await p.touchscreen.tap(bb['x']+bb['width']/2,bb['y']+bb['height']/2);await p.wait_for_timeout(60);out.append(lb+'→'+(await p.evaluate("()=>document.querySelector('#hb')?'（ことば）'+document.querySelector('#hbT').innerText.slice(0,16).replace(/\\n/g,' '):(document.querySelector('h2,.jt')||App).innerText.slice(0,12).replace(/\\n/g,' ')")))
                print(v,m,out)
                if m=='mid':
                    for i in range(2):
                        await p.evaluate("()=>digHub(C)");bx=await p.locator('.hmn:not(.hbk):not(.me)').nth(i).bounding_box();await p.touchscreen.tap(bx['x']+bx['width']/2,bx['y']+bx['height']/2);print('  ひと',(await p.inner_text('#hbT')).replace('\n',' '));assert await p.locator('#hb').count()
                    await shot();await p.evaluate("()=>digHub(C)");await p.tap('#hM');
                    if v=='a':await shot()
                    ids=await p.evaluate("()=>[...document.querySelectorAll('.hbl button')].map(x=>x.id)")
                    for i in ids:
                        if i=='hB':continue
                        await p.evaluate("()=>digHub(C)");await p.tap('#hM');await p.tap('#'+i);await p.wait_for_timeout(50);assert i=='hX' or not await p.locator('#hb').count(),i
                await p.evaluate(INIT,[v,m]);await p.tap('#hD');assert await p.locator('.jb').count()
        print(e);await b.close()
    W=Image.new('RGB',(10*250,430))
    for i,f in enumerate(fr):W.paste(Image.open(f).convert('RGB').resize((242,430)),(i*250,0))
    W.save(OUT+'/hbt.png')
asyncio.run(main())
