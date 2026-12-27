"""2人用の試作: 6つの遊びを、自動の遊び手で何回も最後まで遊ぶ。回数・勝ち負け・掘り出すまでの日数を出す。引数: 回数"""
from paths import *
import asyncio,sys,json,subprocess
from playwright.async_api import async_playwright
N=int(sys.argv[1]) if len(sys.argv)>1 else 4
AI="""()=>{DS.no=true;DS.fast=1;const st0=window.setTimeout;window.setTimeout=(f,t,...a)=>st0(f,0,...a);sfx.win=()=>{};DS.ai=t=>{const r=Math.random();return fT(t,r<[0,.85,.75,.62][t]?3:r<.93?2:1)};window.LOG={};const E0=endS;window.END=null;endS=(h,t,b)=>{E0(h,t,b);window.END={h,t:t.replace(/<[^>]*>/g,' '),b}};
window.PLAY=async(start,want)=>{END=null;start();for(let n=0;n<400&&!END;n++){for(let i=0;i<60&&!END&&(!D2||D2.busy)&&!(D2&&D2.tap);i++)await new Promise(r=>setTimeout(r,1));if(END)break;const G=D2;if(!G)break;
 if(G.tap){const i=G.t;while(G.pick&&G.pick.length<3)G.tap(i?R0(6):7+R0(6),4+R0(8));const b=document.querySelector('#hk');b&&b.click();continue}
 let b=null;for(const[c,d]of G.edge(G.t)){const at=c.split(',').map(Number);G.sel={c:at,d};for(const t of[1,2,3]){const r=G.plan(fT(t,3));let v=r.l.length*.15+Math.random()*.6;if(G.M.obj)for(const q of r.l)v+=G.om.has(q+'')?1.5:0;if(G.M.obj&&G.M.k!=='k'){const L=[...G.om].map(s=>s.split(',').map(Number)).filter(([x,y])=>G.a[y][x]!=='.');v-=Math.min(9,...L.map(([x,y])=>Math.min(9,...r.l.map(q=>Math.abs(q[0]-x)+Math.abs(q[1]-y)))))*.7}
  if(G.M.goal)v+=Math.max(0,...r.l.map(q=>q[1]))+r.l.filter(q=>G.a[q[1]][q[0]]==='O').length*3;if(G.M.pts)r.l.forEach(q=>v+=PV[G.a[q[1]][q[0]]]||0);if(G.M.own)v+=r.l.length+r.l.filter(q=>G.a[q[1]][q[0]]==='i').length*5-Math.abs(at[0]-6)*.3;if(G.tr)v+=r.l.length*.2+(at[1]>3?1:0);if(r.ck)v+=.3;if(!b||v>b.v)b={v,c:at,d,t}}}
 G.sel={c:b.c,d:b.d};G.n=(G.n||0)+1;window.TN0=(window.TN0||0)+1;await G.go(b.t)}return END&&{h:END.h,t:END.t,b:END.b}}}"""
async def main():
    subprocess.run([sys.executable,HERE+'/build_duo.py'],check=True)
    async with async_playwright() as pw:
        b=await pw.chromium.launch();bad=[]
        async def job(name,s,js):
            p=await b.new_page(viewport={'width':375,'height':667});e=[];p.on('pageerror',lambda x:e.append(str(x)));await p.goto('file://'+OUT+'/duo.html');await p.evaluate(AI);await p.evaluate("s=>{DS.s=s}",s);r=await p.evaluate(js,N);print(name,s,json.dumps(r,ensure_ascii=False),e[:2]);bad.extend(e);await p.close()
        UP="""async n=>{const r={};for(const[id,k]of STG){const d=[];let w=0;for(let i=0;i<n;i++){TN0=0;let E=await PLAY(()=>digUp({id,k,back(){},win(){}})),q=1;while(E&&!E.h.includes('ほりだした')&&q<9){q++;E=await PLAY(E.b[0][1])}d.push(q);w+=TN0}r[id]=[d.filter(x=>x===1).length+'/'+n,Math.max(...d)+'日',(w/n).toFixed(1)+'字']}return r}"""
        DP="""async n=>{const d=[];let w=0;for(let i=0;i<n;i++){TN0=0;let f=1,E=await PLAY(()=>deep());while(E&&E.h.includes('とおりぬけた')&&f<25){f++;E=await PLAY(E.b[0][1])}d.push(f);w+=TN0}return[d.sort((a,b)=>a-b).join(),(w/n).toFixed(1)+'字']}"""
        VS="""async n=>{const r={};for(const[k,f]of[['race',race],['land',land],['hide',hide]])for(const h of[true,false]){DS.hd=h;const q={};let w=0;for(let i=0;i<n;i++){TN0=0;const E=await PLAY(f),z=E.h.includes('ひき')?'分':E.h.slice(0,2);q[z]=(q[z]||0)+1;w+=TN0}q.字=(w/n).toFixed(1);r[k+(h?' はんで':'')]=q}return r}"""
        await asyncio.gather(*[job('ほりだす',s,UP) for s in([0,0],[0,2],[2,2])],*[job('ふかく',s,DP) for s in([0,0],[0,2],[2,2])],*[job('バトル',s,VS) for s in([1,1],[0,2])])
        # 本当に字を書いて掘る（わくが すべって 入りおわってから。とちゅうだと、下の画が ボタンに かくれる）。書いたのは その番の人、出る字は その人の学年まで
        p=await b.new_page(viewport={'width':375,'height':667});e=[];p.on('pageerror',lambda x:e.append(str(x)));await p.goto('file://'+OUT+'/duo.html');await p.click('[data-m="race"]')
        for _ in range(2):
            await p.wait_for_function("()=>D2&&!D2.busy",timeout=9000);i,g,m=await p.evaluate("()=>{const G=D2,L=[...G.edge(G.t)].map(([c,d])=>({c:c.split(',').map(Number),d})),z=s=>{G.sel=s;return G.plan(4).l.length};C=G.p[G.t].c;P=C.dig.x;G.sel=L.reduce((a,b)=>z(b)>z(a)?b:a);G.ask();window.N0=G.a.flat().filter(t=>t==='.').length;return[G.t,DS.g[G.t],G.plan(fT(1,3)).l.length]}")
            await p.click('[data-z="1"]');await p.wait_for_selector('#wP');await p.wait_for_function("()=>!document.querySelector('#dg').getAnimations({subtree:true}).some(a=>a.effect.getTiming().iterations<9)");k=await p.evaluate("()=>[...used].pop()")   # 同じ文の字が ほかにも あるので、文から さがさない
            assert await p.evaluate("k=>KD[k].g",k)<=g
            q=await p.evaluate("k=>refPts(k).map(s=>s)",k);r=await p.locator('#wP').bounding_box();S=r['width']/109
            for s in q:
                await p.mouse.move(r['x']+s[0][0]*S,r['y']+s[0][1]*S);await p.mouse.down()
                for x,y in s[1:]:await p.mouse.move(r['x']+x*S,r['y']+y*S)
                await p.mouse.up()
            await p.click('#wOK')
            for _ in range(60):   # かきなおすか きく 画面が出たら、そのまま掘る
                if await p.evaluate("i=>D2.t!==i&&!D2.busy",i):break
                for z in ('#wS','#wGo','#wN2'):
                    if await p.locator(z).count() and await p.locator(z).is_visible():await p.locator(z).click()
                await p.wait_for_timeout(200)
            await p.wait_for_function("i=>D2.t!==i&&!D2.busy",arg=i,timeout=15000);n=await p.evaluate("()=>D2.a.flat().filter(t=>t==='.').length-N0");print('書いて掘れた',k,n,'マス（ボタンは',m,'）',e);assert n>=m>0 and not e   # ボタンに 出ていた数より 少なくない
        await b.close();assert not bad,bad[:3]
asyncio.run(main())
