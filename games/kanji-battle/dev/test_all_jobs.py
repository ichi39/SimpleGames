"""お願い: 5種類を、置ける層ぜんぶで、最後（おれい）まで流す。あわせて、層ごとに1回、本当に字を書いて掘る"""
from paths import *
import asyncio
from playwright.async_api import async_playwright
RUN=r"""async([L,ms])=>{const out=[];for(const t of Object.keys(RTN)){INIT0(L);window.MAXR=30;window.MINR=99;let q=null;
  if(t==='get'){rqFill();q=P.rq.find(z=>z.t==='get')||{t,i:RQ.findIndex(r=>oreKeys(L).includes(r[0])),n:1,p:5}}else if(t==='kaku')q={t,i:0,p:12};else if(t!=='pol')for(let n=0;n<60&&!q;n++){if(n%6===5)P.w=gen(L);for(let i=0;i<RT[t].length;i++){const z={t,i,p:RT[t][i][4]};if((RT[t][i][5]||0)<=L&&rqPlace(z)){q=z;break}}}
  if(t==='pol'){if(L<3)continue;Object.keys(POL).forEach(k=>C.dig.gems[k]=C.dig.gems[k]||{n:3,k:3,p:0});for(let n=0;n<40&&!q;n++){P.rq=[];P.rt=-1;P.lt='';rqFill();q=P.rq.find(z=>z.t==='pol')}}
  if(!q){out.push([t,'おけない']);continue}
  P.rq=[q];xSave();const r0=CD().runs;const was=IV.o;window.RD={};const t0=performance.now();let ok=0;while(performance.now()-t0<ms&&CD().runs-r0<40){STEP();if(RD[t]||q.ok&&!P.rq.some(z=>z.t===t&&z.i===q.i)){ok=1;break}await new Promise(f=>requestAnimationFrame(f))}out.push([t,ok?'できた':'おわらない'].concat(ok?[]:[JSON.stringify(q)+' '+(CD().runs-r0)+'回 '+wL()+' '+JSON.stringify(P.rq)]))}return out}"""
async def write(p,L):
    """本物の入力で1回掘る。掘ったマスと、押す前に出ていたマスを返す"""
    await p.evaluate("""L=>{const c={name:'ホリ',color:2,rank:Math.min(6,L+1),m:{},layer:L,kn:BYG[1].join('')+BYG[Math.min(6,L+1)].join('')};DB.chars[0]=c;const D=digInit(c);D.runs=60;D.ask=D.scr=60;STORY.filter(s=>s.L<=L).forEach((s,i)=>D.seen[s.id]=i+1);xIn(c);P.b[0]=2;P.hv={};QS.forEach(q=>P.hv[q.id]=1);P.nw=0;P.rq=[];P.w=gen(L);dive();const a=[...vis.air].map(s=>s.split(',').map(Number));for(const[x,y]of a)for(const[u,v]of NB)if(!sel&&y+v>2&&!('.'+BLK).includes(getT(P.w,x+u,y+v)))tapG(x+u,y+v);window.DOT=()=>P.w.g.join('').replace(/[^.]/g,'').length;window.D0=DOT()}""",L)
    await p.wait_for_timeout(200);await p.click('[data-t="1"]');await p.wait_for_selector('#wP')
    t=await p.inner_text('.prm');k=await p.evaluate("t=>KDATA.find(r=>(SCEX[r[0]]||r[2]).replace(/[【】]/g,'')===t.trim())[0]",t);R=await p.evaluate("k=>refPts(k).map(s=>s.filter((_,i)=>i%3===0||i===s.length-1))",k);bb=await p.locator('#wP').bounding_box();S=bb['width']/109
    for s in R:
        await p.mouse.move(bb['x']+s[0][0]*S,bb['y']+s[0][1]*S);await p.mouse.down()
        for x,y in s[1:]:await p.mouse.move(bb['x']+x*S,bb['y']+y*S)
        await p.mouse.up()
    await p.click('#wOK')
    for _ in range(100):
        await p.wait_for_timeout(100)
        for i in ('#pGo','#wGo'):
            if await p.locator(i+':visible').count():
                try:await p.click(i,timeout=300)
                except Exception:pass
        if await p.evaluate("()=>!busy&&DOT()>D0"):return await p.evaluate("()=>DOT()-D0")
    return 0
async def one(b,L,bad):
    p=await b.new_page(viewport={'width':375,'height':667});p.on('pageerror',lambda e:bad.append(str(e)));await p.goto(U);m=await write(p,L);await p.screenshot(path=f'{OUT}/write{L}.png')
    if not m:bad.append(f'{L+1}層: 書いても掘れない')
    await p.goto(U);await p.evaluate(open(HERE+'/dig_player.js',encoding='utf8').read());await p.evaluate("()=>{let f=0;window.INIT0=L=>{if(!f){f=1;INIT(L,60)}else{const c={name:'ホリ',color:2,rank:Math.min(6,L+1),m:{},layer:L,kn:''};DB.chars[0]=c;for(let g=1;g<=c.rank;g++)setKnown(c,BYG[g],true);const D=digInit(c);D.runs=40*L+20;D.ask=D.scr=D.runs;STORY.filter(s=>s.L<=L).forEach((s,i)=>D.seen[s.id]=i+1);xIn(c);R0=D.runs}xIn(C);P.b[0]=P.b[0]||1;P.hv.ido=1;Object.assign(P.g,{board:1,shelf:1,desk:1});P.lamp=3;P.helm=3;P.pick=L?3+L:3;P.nw=0;P.nk=1;QS.forEach(q=>{P.b[q.b]=P.b[q.b]||1;P.hv[q.id]=1});P.w=gen(L);BYG[1].slice(0,30).forEach(k=>C.m[k]={n:2,v:1,d:1});guild()}}")
    r=await p.evaluate(RUN,[L,25000]);print(f'{L+1}層','書いて掘れた',m,'マス',r,flush=True);bad+=[f'{L+1}層 {x}' for x in r if x[1]=='おわらない' or x[1]=='おけない'];await p.close()
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();bad=[]
        for g in (range(4),range(4,7)):await asyncio.gather(*[one(b,L,bad) for L in g])
        print(bad);await b.close()
asyncio.run(main())
