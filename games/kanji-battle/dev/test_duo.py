"""「ゆめの あな」の試作: 4つの夢を自動で何回も最後まで遊び、1人あたりの字数を出す。門の開き方と、本当に字を書く流れも確かめる。引数: 回数"""
from paths import *
import asyncio,sys,json,subprocess
from playwright.async_api import async_playwright
N=int(sys.argv[1]) if len(sys.argv)>1 else 12
PLAY="""async([id,n,miss])=>{const st0=window.setTimeout;window.setTimeout=(f,t,...a)=>st0(f,0,...a);Object.assign(DS,{no:true,fast:1,all:true});DS.ai=()=>Math.random()>=miss;const cnt=[];
for(let z=0;z<n;z++){delete DS.done[id];const G=GO[id]();let k=0;for(;k<20000&&!DS.done[id];k++){await new Promise(r=>st0(r,1));if(D2!==G||G.busy)continue;
 const w=document.querySelectorAll('.wc');if(w.length){if(w.length!==3)throw Error('ことばが 3まい ない');const go=document.querySelector('#wgo');go?go.click():w[Math.floor(Math.random()*3)].click();continue}
 if(id==='ship'||id==='last')G.act(1+Math.floor(Math.random()*3));
 else if(id==='bone'){if(G.s.hold){const f=[0,1,2,3,4,5].filter(i=>!G.s.parts[i]);G.set(f[Math.floor(Math.random()*f.length)])}else{const f=[0,1,2,3,4,5].filter(i=>!G.s.rk[i].gone);G.act(f[Math.floor(Math.random()*f.length)])}}
 else{const o=1-G.t,l=['d','l','r'].map(d=>[d,G.ray(o,d).length]).filter(q=>q[1]);if(!l.length)throw Error('とじこめられた');G.act((l[0][0]==='d'&&Math.random()<.7?l[0]:l[Math.floor(Math.random()*l.length)])[0])}}
 if(!DS.done[id])throw Error(id+' が おわらない');cnt.push(G.n)}return cnt}"""
async def main():
    subprocess.run([sys.executable,HERE+'/build_duo.py'],check=True)
    async with async_playwright() as pw:
        b=await pw.chromium.launch();bad=[]
        async def page():
            p=await b.new_page(viewport={'width':375,'height':667});p.on('pageerror',lambda x:bad.append(str(x)));await p.goto('file://'+OUT+'/duo.html');return p
        async def job(id,miss):
            p=await page();r=await p.evaluate(PLAY,[id,N,miss]);print(id,'失敗',miss,'ひとりの字数(大岩の1字は別)',min(r)/2,'〜',max(r)/2,'平均',round(sum(r)/len(r)/2,1));await p.close()
        async def gates():
            p=await page();r=await p.evaluate("""async()=>{DS.L=[3,1];DS.done={ship:1,bone:1};gate(CH[2]);const q=()=>[...document.querySelectorAll('.gsk')];q()[0].click();q()[1].click();await new Promise(r=>setTimeout(r,2400));const shut=!D2&&!document.querySelector('.gdoor').classList.contains('op'),t=q()[1].innerText;DS.L=[3,3];gate(CH[2]);q()[0].click();await new Promise(r=>setTimeout(r,2400));const one=!D2;q()[1].click();await new Promise(r=>setTimeout(r,2600));return{shut,one,open:!!D2,t}}""");print('門',json.dumps(r,ensure_ascii=False));assert r['shut'] and r['one'] and r['open'];await p.close()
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
        await asyncio.gather(*[job(i,m) for i in('ship','bone','mirror','last') for m in(.15,1)],gates(),real())
        await b.close();assert not bad,bad[:3]
asyncio.run(main())
