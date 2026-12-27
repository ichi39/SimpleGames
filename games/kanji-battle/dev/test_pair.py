"""「ふたりの あな」の試作: 字の見分け、本当に指で書いて最後まで進むこと、自動のリクと何回も最後まで進むこと、画面のはみ出しを確かめる"""
from paths import *
import asyncio,sys,subprocess
from playwright.async_api import async_playwright
SH=OUT+'/pair-';READ="""()=>{const ks=Object.keys(KD).filter((k,i)=>KD[k].g<7&&i%5===0);let t1=0,t4=0,t0=performance.now(),bad=[];for(const k of ks){const a=()=>Math.random()-.5,sx=1+a()*.3,sy=1+a()*.3,dx=a()*50,dy=a()*50;
const u=refPts(k).map(s=>{const ox=a()*16,oy=a()*16;return s.map(([x,y])=>[(x*S9f-180)*sx+180+dx+ox+a()*5,(y*S9f-180)*sy+180+dy+oy+a()*5])}),l=readF(u);if(l[0]===k)t1++;else bad.push(k+'→'+l[0]);if(l.includes(k))t4++}return{n:ks.length,t1,t4,ms:(performance.now()-t0)/ks.length,bad:bad.join(' ')}}"""
AUTO="""()=>{let N=[],w=[];for(let z=0;z<40;z++){F=NEW();F.auto=true;F.g=[1+z%6,1+(z>>1)%6];F.q=[4,z%2?2:4];F.go=z%3;mkF();let k=0;for(;k<30&&F.w.rk.some(r=>!r.w);k++){
 /* ミオの ばん: じどうの リクと おなじ うごきを、いれかえて する */
 F.n++;me=0;const g=goalF();if(g.k!=='T'){const[at]=digPathF(0,roadF(F.w,g.from,g.at),9);if(at+''===g.at+''){if(g.k==='N'){if(F.gem[0].ganen){F.w.melt=1;openF(box2(...F.w.ice),'N',0)}}else{const r=g.r,h=r.s.findIndex(s=>s&&s.i===1);if(h>=0){const c=matesF(r.s[h].k,h,KNf[0]).filter(b=>!usedF().includes(b));if(!c.length)throw Error('あいてが いない '+r.s[h].k);const x=fPick(c);r.s[1-h]={k:x,i:0,im:''};breakF(r,r.s[0].k+r.s[1].k,0)}else if(!r.s.some(Boolean)&&z%4===0){const c=[...KNf[0]].filter(k=>!badF(k,0,1));if(!c.length)throw Error('かける じが ない');r.s[0]={k:fPick(c),i:0,im:''}}}}}
 autoF()}if(k>=30)throw Error('おわらない '+z);N.push(k);w.push(...F.w.rk.map(r=>r.w))}return[Math.max(...N),N.reduce((a,b)=>a+b)/N.length,w.slice(0,24).join(' ')]}"""
async def main():
    subprocess.run([sys.executable,HERE+'/build_pair.py'],check=True)
    async with async_playwright() as pw:
        b=await pw.chromium.launch();bad=[]
        async def page(w=375,h=667):
            c=await b.new_context(viewport={'width':w,'height':h});p=await c.new_page();p.on('pageerror',lambda x:bad.append(str(x)));await p.goto('file://'+OUT+'/pair.html');return p
        async def draw(p,sel,k):
            q=await p.evaluate("k=>refPts(k)",k);r=await p.locator(sel).bounding_box();S=r['width']/109
            for s in q:
                await p.mouse.move(r['x']+s[0][0]*S,r['y']+s[0][1]*S);await p.mouse.down()
                for x,y in s[1:]:await p.mouse.move(r['x']+x*S,r['y']+y*S)
                await p.mouse.up()
        async def one(js):
            p=await page();print(await p.evaluate(js));await p.context.close()
        async def fit(p,sel):
            n=await p.evaluate("s=>{const e=document.querySelector(s);return[e.scrollWidth-e.clientWidth,e.scrollHeight-e.clientHeight,document.documentElement.scrollWidth-innerWidth]}",sel);assert max(n)<=1,(sel,n)
        async def tap(p,x,y):   # マスを押す
            q=await p.evaluate("([x,y])=>{const r=G.cv.getBoundingClientRect(),a=G.px(x,y);return[a[0]+r.left,a[1]+r.top]}",[x,y]);await p.mouse.click(*q);await p.wait_for_timeout(120)
        idle="()=>!busy&&document.querySelector('#xn')"
        async def write(p,k,pick=True):
            await draw(p,'.fup',k);await p.click('[data-a="o"]');await p.wait_for_selector('.fub [data-k]')
            if await p.locator(f'.fub [data-k="{k}"]').count()==0:await p.click('.fub [data-k="-"]')
            await p.click(f'.fub [data-k="{k}"]')
        async def home(p,s=None):
            await p.wait_for_function(idle);await p.click('#xh');await p.wait_for_selector('#fX');await fit(p,'body');await p.click('#fX' if s is None else f'[data-s="{s}"]');await p.wait_for_selector('[data-go]')
        async def rock(p,x,y):
            await p.wait_for_function(idle);await tap(p,x,y);await p.wait_for_selector('.fup')
        async def play(w,h):
            p=await page(w,h);t=f'{w}-';S=lambda n:p.screenshot(path=SH+t+n+'.png');await S('1hub');await p.click('[data-go="0"]');await p.wait_for_function(idle);await p.wait_for_timeout(500);await S('2dig')
            y=await p.evaluate("()=>{const w=P.w;for(let y=3;y<9;y++)if(getT(w,6,y)!=='.')return y}");await tap(p,6,y);await S('3sel');await p.click('[data-t="1"]');await p.wait_for_selector('.dgp');n=await p.evaluate("()=>F.w.g.join('').split('.').length")
            await p.wait_for_timeout(400);await S('4write');k=await p.evaluate("()=>[...used][0]")
            await draw(p,'#wP',k);await p.wait_for_timeout(200);await p.click('#wOK');await p.wait_for_function(idle,timeout=20000);assert await p.evaluate("()=>F.w.g.join('').split('.').length")>n;await S('5dug')
            await home(p,0);await p.click('#fS') if await p.locator('#fS').is_visible() else await p.evaluate("()=>document.querySelector('#fS').click()")
            await p.wait_for_timeout(200);await S('6hub')
            nx=await p.evaluate("()=>F.nx");assert nx==1;await p.click('[data-go="1"]');await p.wait_for_timeout(1200);await S('7trace');await p.evaluate("()=>walk(5,9)");await p.wait_for_timeout(1500);await rock(p,5,10);await fit(p,'.fur');await S('8rock')
            await write(p,'貝');assert 'くっつく' in await p.inner_text('#fM');await p.click('[data-p="1"]');await write(p,'火');await p.wait_for_function(idle);await p.wait_for_timeout(300);await S('9left');await home(p,2)
            await p.click('[data-go="0"]');await p.evaluate("()=>walk(5,9)");await p.wait_for_timeout(1500);await S('10partner');await rock(p,6,10);await fit(p,'.fur');await write(p,'本');assert 'ひび' in await p.inner_text('#fM');await S('11miss');await fit(p,'.fur');await write(p,'花');await p.wait_for_timeout(900);await S('12clash');await p.wait_for_function(idle);await p.wait_for_timeout(300);await S('13broke')
            assert await p.evaluate("()=>F.w.rk[0].w")=='花火';await home(p)
            await p.reload();assert await p.evaluate("()=>F.w.rk[0].w")=='花火'
            await p.evaluate("()=>document.querySelector('#fS').click()");await p.click('[data-go="1"]');await p.evaluate("()=>walk(9,19)");await p.wait_for_timeout(1800);await tap(p,9,20);assert 'がんえん' in await p.inner_text('#xn');assert await p.locator('#fB').count()==0;await home(p,4)
            await p.click('[data-go="0"]');await p.evaluate("()=>walk(9,19)");await p.wait_for_timeout(1800);await tap(p,9,20);await S('14ice');await p.click('#fB');await p.wait_for_function(idle);await p.wait_for_timeout(300);await S('15melt');await home(p)
            await p.evaluate("()=>document.querySelector('#fS').click()");await p.click('[data-go="1"]');await p.evaluate("()=>walk(3,28)");await p.wait_for_timeout(1800);await rock(p,3,29);await write(p,'花');assert 'つかった' in await p.inner_text('#fM');await write(p,'学');await home(p)
            await p.click('[data-go="0"]');await p.evaluate("()=>walk(3,28)");await p.wait_for_timeout(1800);await rock(p,3,29);await write(p,'校');await p.wait_for_function(idle,timeout=9000);await p.evaluate("()=>walk(6,31)");await p.wait_for_timeout(900);await S('16gem');await tap(p,7,31);await p.wait_for_function(idle);await p.wait_for_timeout(200);await S('17got')
            assert await p.evaluate("()=>F.done&&F.gem.every(g=>g.opal.k===1)");await home(p,5);await S('18end');print(w,'最後まで ok');await p.context.close()
        await asyncio.gather(one(READ),one(AUTO),play(375,667),play(320,568));assert not bad,bad;await b.close()
asyncio.run(main())
