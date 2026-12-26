"""ギルドと村の画面（1〜7層、幅320）。押す所が小さすぎないか、札がはみ出したり重なったりしないか、どこを押しても何か起きるか"""
from paths import *
import asyncio
from playwright.async_api import async_playwright
BAD="""()=>{const o=[],R=e=>e.getBoundingClientRect(),W=innerWidth,l=[...document.querySelectorAll('.hsp,.vb,[id^=v_]')],bar=document.querySelector('.hbb');l.forEach(b=>{const r=R(b),t=(b.innerText||b.id).trim();if(Math.min(r.width,r.height)<40)o.push('小さい '+t+' '+Math.round(r.width)+'x'+Math.round(r.height));const i=b.querySelector('i');if(!i||!i.textContent)return;const q=R(i);if(q.left<-1||q.right>W+1)o.push('はみ出し '+t);if(bar&&q.bottom>R(bar).top+2)o.push('文の下 '+t)});
 const s=l.map(b=>b.querySelector('i')).filter(i=>i&&i.textContent);for(let a=0;a<s.length;a++)for(let b=a+1;b<s.length;b++){const p=R(s[a]),q=R(s[b]),w=Math.min(p.right,q.right)-Math.max(p.left,q.left),h=Math.min(p.bottom,q.bottom)-Math.max(p.top,q.top);if(w>3&&h>3)o.push('重なり '+s[a].innerText+' / '+s[b].innerText)}if(document.documentElement.scrollWidth>W)o.push('横にはみ出す');return o}"""
async def one(b,L,bad):
    p=await b.new_page(viewport={'width':320,'height':568});p.on('pageerror',lambda x:bad.append(str(x)));await p.goto(U);await p.evaluate(open(HERE+'/dig_player.js',encoding='utf8').read());await p.evaluate("L=>{INIT(L,30);C.dig.runs++;C.dig.box=[{L:0,sealed:true,k:'山'}]}",L)
    async def go(f):
        await p.evaluate(f"()=>{{P.nw=0;P.ar=2;P.un={{pick:P.pick,lamp:P.lamp,helm:P.helm}};document.querySelectorAll('.sheet').forEach(s=>s.remove());{f}}}");await p.wait_for_timeout(60)
        for _ in range(3):
            if await p.locator('#sX').count():await p.click('#sX')
    out=[]
    for f in ('guild()','village()'):
        if L==0 and f=='village()':await p.evaluate('()=>{P.b[0]=1}')
        await go(f);await p.wait_for_timeout(200);await p.screenshot(path=f'{OUT}/hub{L}_{f[0]}.png');bad+=[f'{L+1}層 {f} {x}' for x in await p.evaluate(BAD)]
        ids=await p.evaluate("()=>[...document.querySelectorAll('.hsp,[id^=v_],#gM')].map(x=>x.id).filter(x=>x)")
        for i in ids:
            await go(f)
            a=await p.evaluate("()=>App.innerHTML.length+App.innerText");await p.evaluate("i=>document.getElementById(i).click()",i);await p.wait_for_timeout(50);z=await p.evaluate("()=>App.innerHTML.length+App.innerText")
            if a==z:bad.append(f'{L+1}層 {f} {i} を押しても何も起きない')
            w=await p.evaluate("()=>document.documentElement.scrollWidth>innerWidth");w and bad.append(f'{L+1}層 {i} の先が横にはみ出す')
            out.append(i)
    print(L+1,'層',' '.join(out),flush=True);await p.close()
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();bad=[]
        for g in (range(4),range(4,7)):await asyncio.gather(*[one(b,L,bad) for L in g])
        print(bad);await b.close()
asyncio.run(main())
