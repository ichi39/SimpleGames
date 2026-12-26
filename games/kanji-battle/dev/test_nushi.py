"""ぬしの へや: 書けた字、書けない字、「わからない」を混ぜて、勝ち、負け、戦わないぬし（5層から）を最後まで流す"""
from paths import *
import asyncio,time
from playwright.async_api import async_playwright
SET="""L=>{const g=Math.max(1,L),c={name:'はな',color:2,rank:g,m:{},layer:L,kn:''};DB.chars[0]=c;for(let i=1;i<=g;i++){setKnown(c,BYG[i],true);BYG[i].forEach(k=>c.m[k]={n:2,v:1,d:1})}
  const D=digInit(c);D.runs=60;D.ask=60;D.best=42;D.vp=60;D.lamp=3;SCENES.concat(STORY).forEach(s=>D.seen[s.id]=1);if(!window.__h){window.__h=1;const f=digPad;digPad=function(...a){window.__k=a[2];return f.apply(this,a)}}
  c.gq={g:c.rank,n:1,done:0};nushiRoom(c,c.rank)}"""
READY="()=>{const w=document.querySelector('#wOK'),b=document.querySelector('#wB'),v=document.querySelector('#wP');return !!document.querySelector('#nOK')||!!(w&&getComputedStyle(b).visibility!=='hidden'&&getComputedStyle(v).visibility!=='hidden')}"
async def still(p):   # マスは下からすべって出る。止まる前に測ると、下の画がマスの外になる
    a=None
    while True:
        b=await p.locator('#wP').bounding_box()
        if a==b:return b
        a=b;await p.wait_for_timeout(60)
async def play(b,L,plan,h,errs):
    p=await b.new_page(viewport={'width':375,'height':h});p.on('pageerror',lambda e:errs.append(str(e)));await p.goto(U);await p.evaluate(SET,L);await p.click('#nGo');q=0;gap=[]
    while True:
        try:await p.wait_for_function(READY,timeout=25000)
        except Exception:
            await p.screenshot(path=f'{OUT}/nushi_stuck{L}.png');print('止まった',L,plan,'q',q,await p.evaluate("()=>[__k,App.innerText.slice(0,300),[...App.querySelectorAll('button')].map(b=>b.id+':'+getComputedStyle(b).visibility+(b.offsetParent?'':'x')).join(' ')]"));raise
        if await p.locator('#nOK').count():break
        a=plan[q] if q<len(plan) else 'o';q+=1
        if a=='?':await p.click('#wUnk')
        else:
            R=await p.evaluate("()=>refPts(__k).map(s=>s.filter((_,i)=>i%3===0||i===s.length-1))");x=await still(p);S=x['width']/109
            for s in (R if a=='o' else R[:1]):
                await p.mouse.move(x['x']+s[0][0]*S,x['y']+s[0][1]*S);await p.mouse.down()
                for u,v in s[1:]:await p.mouse.move(x['x']+u*S,x['y']+v*S)
                await p.mouse.up()
            if q==2:await p.screenshot(path=f'{OUT}/nushi{L}_{h}.png')
            await p.click('#wOK')
        t=time.time()
        if a!='o':await p.locator('#wGo').click(timeout=6000)
        elif q<7:
            await p.wait_for_timeout(60);await p.wait_for_function(READY,timeout=9000);gap.append(time.time()-t)
    bt=await p.locator('#nOK').bounding_box();assert bt['y']<h,'ボタンが画面の外'
    print(L,plan,h,'｜',(await p.inner_text('h2')),'｜ 層',await p.evaluate("()=>DB.chars[0].layer"),'｜ 次の字まで',round(max(gap),1) if gap else '-');await p.close()
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();errs=[]
        await asyncio.gather(play(b,0,'x?',664,errs),play(b,3,'x?x?',553,errs),play(b,4,'o?',700,errs))
        print('ERR');print(errs);await b.close()
asyncio.run(main())
