"""「ゆめの あな」の試作: 変な所に閉じこめられる8か所と、前に作った3つの夢を、自動で何回も最後まで遊ぶ。門の開き方と、本当に字を書く流れも確かめる。引数: 回数"""
from paths import *
import asyncio,sys,json,subprocess
from playwright.async_api import async_playwright
N=int(sys.argv[1]) if len(sys.argv)>1 else 12
PLAY="""async([id,n,miss])=>{const st0=window.setTimeout;window.setTimeout=(f,t,...a)=>st0(f,0,...a);Object.assign(DS,{no:true,fast:1,all:true});DS.ai=()=>Math.random()>=miss;const cnt=[];
for(let z=0;z<n;z++){delete DS.done[id];const G=GO[id]();let k=0;for(;k<20000&&!DS.done[id];k++){await new Promise(r=>st0(r,1));if(D2!==G||G.busy)continue;
 const w=document.querySelectorAll('.wc');if(w.length){if(w.length!==3)throw Error('ことばが 3まい ない');const go=document.querySelector('#wgo');go?go.click():w[Math.floor(Math.random()*3)].click();continue}
 if(id==='ship'||id==='last')G.act(1+Math.floor(Math.random()*3));
 else if(id==='bone'){if(G.s.hold){const f=[0,1,2,3,4,5].filter(i=>!G.s.parts[i]);G.set(f[Math.floor(Math.random()*f.length)])}else{const f=[0,1,2,3,4,5].filter(i=>!G.s.rk[i].gone);G.act(f[Math.floor(Math.random()*f.length)])}}}
 if(!DS.done[id])throw Error(id+' が おわらない');cnt.push(G.n)}return cnt}"""
PLACE="""async([id,n,miss])=>{const st0=window.setTimeout;window.setTimeout=(f,t,...a)=>st0(f,0,...a);Object.assign(DS,{no:true,fast:1});DS.ai=()=>Math.random()>=miss;const cnt=[],o=PL.find(o=>o.id===id);
for(let z=0;z<n;z++){delete DS.done[id];const G=place(o);let k=0;for(;k<20000&&!DS.done[id];k++){await new Promise(r=>st0(r,1));if(D2!==G||G.busy)continue;const go=document.querySelector('#go');go&&go.click()}
 if(!DS.done[id])throw Error(id+' が おわらない');if(!document.querySelector('#f3'))throw Error('おわりの ボタンが ない');cnt.push(G.n)}return cnt}"""
async def main():
    subprocess.run([sys.executable,HERE+'/build_duo.py'],check=True)
    async with async_playwright() as pw:
        b=await pw.chromium.launch();bad=[]
        async def page():
            p=await b.new_page(viewport={'width':375,'height':667});p.on('pageerror',lambda x:bad.append(str(x)));await p.goto('file://'+OUT+'/duo.html');return p
        async def job(id,miss):
            p=await page();r=await p.evaluate(PLAY,[id,N,miss]);print(id,'失敗',miss,'ひとりの字数(大岩の1字は別)',min(r)/2,'〜',max(r)/2,'平均',round(sum(r)/len(r)/2,1));await p.close()
        async def pl(ids):   # 1つのページで順に。同時に開くページを増やしすぎない
            p=await page()
            for id in ids:
                for miss in(0,1):
                    r=await p.evaluate("async a=>await ("+PLACE+")(a)",[id,3,miss]);print(id,'失敗',miss,'書く回数',min(r),'〜',max(r));assert max(r)<=(5 if miss else 4)
            await p.close()
        async def draw(p,sel,k,rot=False):   # 手本どおりに、本当に指でなぞる
            q=await p.evaluate("k=>refPts(k)",k);r=await p.locator(sel).bounding_box();S=r['width']/109;f=(lambda x,y:(r['x']+(109-x)*S,r['y']+(109-y)*S)) if rot else (lambda x,y:(r['x']+x*S,r['y']+y*S))
            for s in q:
                await p.mouse.move(*f(*s[0]));await p.mouse.down()
                for x,y in s[1:]:await p.mouse.move(*f(x,y))
                await p.mouse.up()
        async def realpl():   # 向かい合って本当に書く。1回まちがえると手本が出て、もう1回ならどんな字でも進む。片方は先に終わって待つ
            p=await page();await p.evaluate("()=>{const o=mPad;window.KS=[];mPad=(c,k,q)=>{KS.push(k);return o(c,k,q)};place(PL[0])}");await p.click('#go');await p.wait_for_selector('.vh .mpd')
            await draw(p,'[data-i="1"] .mpd',await p.evaluate("()=>KS[1]"),True);await p.locator('[data-i="1"] [data-a="o"]').click();await p.locator('.chg').click()
            c=p.locator('[data-i="0"] .mpd');await c.click();await p.locator('[data-i="0"] [data-a="o"]').click();assert 'おしい' in await p.locator('[data-i="0"]').inner_text();await c.click();await p.locator('[data-i="0"] [data-a="o"]').click()
            await p.wait_for_function("()=>D2.s.dive");n=await p.evaluate("()=>D2.s.gone.size");await p.mouse.click(40,120);assert await p.evaluate("()=>D2.s.gone.size")>n;await p.wait_for_function("()=>D2.s.p===.25&&!D2.busy",timeout=15000);print('向かい合って本当に書いて進む ok');await p.close()
        async def gates():
            p=await page();r=await p.evaluate("""async()=>{DS.L=[3,0];DS.done={ship:1};gate(CH[1]);const q=()=>[...document.querySelectorAll('.gsk')];q()[0].click();q()[1].click();await new Promise(r=>setTimeout(r,2400));const shut=!D2&&!document.querySelector('.gdoor').classList.contains('op'),t=q()[1].innerText;DS.L=[3,3];gate(CH[1]);q()[0].click();await new Promise(r=>setTimeout(r,2400));const one=!D2;q()[1].click();await new Promise(r=>setTimeout(r,2600));return{shut,one,open:!!D2,t}}""");print('門',json.dumps(r,ensure_ascii=False));assert r['shut'] and r['one'] and r['open'];await p.close()
        async def real():   # 本当に書く: 船で1字、つづけて大岩の2字
            p=await page()
            async def wr(k):
                q=await p.evaluate("k=>refPts(k)",k);r=await p.locator('#wP').bounding_box();S=r['width']/109
                for s in q:
                    await p.mouse.move(r['x']+s[0][0]*S,r['y']+s[0][1]*S);await p.mouse.down()
                    for x,y in s[1:]:await p.mouse.move(r['x']+x*S,r['y']+y*S)
                    await p.mouse.up()
                await p.click('#wOK')
            st="()=>document.querySelector('#wP')&&!document.querySelector('#dg').getAnimations({subtree:true}).some(a=>a.effect.getTiming().iterations<9)"
            await p.evaluate("()=>{shipG();D2.s.l=[4,5]}");await p.wait_for_function("()=>D2&&!D2.busy");await p.evaluate("()=>D2.turn(0)");await p.locator('[data-t="1"]').click();await p.wait_for_function(st);await wr(await p.evaluate("()=>[...used].pop()"))
            await p.wait_for_selector('.wc',timeout=15000);await p.locator('.wc').first.click();await p.click('#wgo');r=await p.evaluate("()=>[...document.querySelectorAll('#dg')].length")
            for j in (0,1):
                await p.wait_for_function("j=>document.querySelector('#wP')&&!!document.querySelector('.prm img')===!!j&&!document.querySelector('#dg').getAnimations({subtree:true}).some(a=>a.effect.getTiming().iterations<9)",arg=j,timeout=15000);assert not await p.locator('#wH').is_visible(),'大岩で てほんが 押せる'
                w=await p.evaluate("j=>WORDS.filter(x=>document.querySelector('.prm').textContent.includes(x.h)&&document.querySelector('.prm em').textContent===x.r[j]).map(x=>x.w)",j);await wr(w[0][j])
            await p.wait_for_function("()=>DS.done.ship",timeout=20000);print('書いて最後まで',w[0]);await p.close()
        await asyncio.gather(*[job(i,m) for i in('ship','bone','last') for m in(.15,1)],*[pl(x) for x in(('earth','whale','gacha','egg'),('fridge','kaki','desk','self'))],realpl(),gates(),real())
        await b.close();assert not bad,bad[:3]
asyncio.run(main())
