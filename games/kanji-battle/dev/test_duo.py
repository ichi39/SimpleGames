"""「ふたりで ことばぼり」の試作: 自動の遊び手で何回ももぐり、宝の数・言葉の種類・字数を出す。そのあと本当に字を書いて掘る。引数: 回数"""
from paths import *
import asyncio,sys,json,subprocess
from playwright.async_api import async_playwright
N=int(sys.argv[1]) if len(sys.argv)>1 else 30
# smart: 宝にいちばん近づく言葉を選ぶ　rand: てきとうに選ぶ
PLAY="""async([g,q,s,n,mode,mis])=>{DS={...DS,g,q,s,no:true,fast:1,wd:{},got:{},ob:null};DS.ai=()=>Math.random()<mis?0:Math.random()<.5?3:2;const st0=window.setTimeout;window.setTimeout=(f,t,...a)=>st0(f,0,...a);
const R={found:{},words:0,full:0,types:{},least:9,first:0,trips:n,nocard:0};let all=new Set();for(let i=0;i<n;i++){DS.ob=null;window.END=null;const G=trip();for(let k=0;k<4000&&!window.END;k++){if(G.busy){await new Promise(r=>st0(r,1));continue}R.least=Math.min(R.least,G.cards.length);
 for(const c of G.cards)for(const j of[0,1])if(!G.p[j?1-c.f:c.f].kn.has(c.x.w[j]))throw Error('ならっていない じ '+c.x.w);
 const sc=c=>{const l=G.max(c),e=[G.pos,...l];return Math.min(...G.ch.filter(z=>!z.o).map(z=>Math.min(...e.map(p=>Math.hypot(p[0]-z.x,p[1]-z.y)))))-l.length*.05};
 const c=mode==='smart'?G.cards.slice().sort((a,b)=>sc(a)-sc(b))[0]:G.cards[Math.floor(Math.random()*G.cards.length)];all.add(c.x.w);await G.go(c)}
 if(!window.END)throw Error('おわらない');const E=window.END;R.found[E.g]=(R.found[E.g]||0)+1;R.words+=E.n;E.t.forEach(t=>R.types[t]=(R.types[t]||0)+1)}
R.words=(R.words/n).toFixed(1);R.uniq=all.size;return R}"""
async def main():
    subprocess.run([sys.executable,HERE+'/build_duo.py'],check=True)
    async with async_playwright() as pw:
        b=await pw.chromium.launch();bad=[]
        async def job(name,*a):
            p=await b.new_page(viewport={'width':375,'height':667});e=[];p.on('pageerror',lambda x:e.append(str(x)));await p.goto('file://'+OUT+'/duo.html');r=await p.evaluate(PLAY,[*a[:3],N,*a[3:]]);print(name,json.dumps(r,ensure_ascii=False),e[:2]);bad.extend(e+([] if r['least']==3 else [name+' 札が3枚そろわない']));await p.close()
        await asyncio.gather(job('1年はじめ×1年はじめ',[1,1],[1,1],[0,0],'smart',.2),job('1年×4年',[1,4],[2,4],[0,1],'smart',.2),job('1年×4年 てきとう',[1,4],[2,4],[0,1],'rand',.2),job('1年×4年 ぜんぶ まちがい',[1,4],[2,4],[0,1],'smart',1),job('6年×6年 つよい',[6,6],[4,4],[2,2],'smart',.1))
        # 本当に字を書いて、言葉を2つ作る（枠がすべって入り終わってから書く）
        p=await b.new_page(viewport={'width':375,'height':667});e=[];p.on('pageerror',lambda x:e.append(str(x)));await p.goto('file://'+OUT+'/duo.html');await p.click('#b0')
        for n in range(2):
            await p.wait_for_function("()=>D2&&!D2.busy",timeout=15000);await p.locator('.wc').nth(n).click();w,m=await p.evaluate("()=>{window.N0=D2.a.flat().filter(t=>t==='.').length;return[D2.sel.x.w,D2.max(D2.sel).length]}");await p.click('#wgo')
            for k in w:
                await p.wait_for_function("([i])=>document.querySelector('#wP')&&document.querySelector('.dhp.on')&&(!i||document.querySelector('.prm img'))&&!document.querySelector('#dg').getAnimations({subtree:true}).some(a=>a.effect.getTiming().iterations<9)",arg=[w.index(k)],timeout=15000)
                assert k not in await p.inner_text('.prm'),'答えの字が見えている'
                q=await p.evaluate("k=>refPts(k)",k);r=await p.locator('#wP').bounding_box();S=r['width']/109
                for s in q:
                    await p.mouse.move(r['x']+s[0][0]*S,r['y']+s[0][1]*S);await p.mouse.down()
                    for x,y in s[1:]:await p.mouse.move(r['x']+x*S,r['y']+y*S)
                    await p.mouse.up()
                await p.click('#wOK')
            await p.wait_for_function("n=>!D2||D2.n>n",arg=n,timeout=20000);g=await p.evaluate("()=>D2?D2.a.flat().filter(t=>t==='.').length-N0:-1");print('書いて掘れた',w,g,'マス（見こみ',m,'）',e);assert g in(-1,m) and not e
        await b.close();assert not bad,bad[:3]
asyncio.run(main())
