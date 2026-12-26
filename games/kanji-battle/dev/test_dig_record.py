"""新しい掘り方: 前の記録の引き継ぎ、字の代筆のあとの画面、何もせず戻る、お願いの置き場所、道具と字の強さの順"""
from paths import *
import asyncio
from playwright.async_api import async_playwright
MK="""([f,seen])=>{const c={name:'ホリ',color:2,rank:1,m:{},layer:0,kn:BYG[1].join('')};DB.chars[0]=c;const D=digInit(c);BYG[1].slice(0,30).forEach(k=>c.m[k]={n:2,v:1,d:1});D.bk={};D.pgs=99;SCENES.forEach(s=>D.seen[s.id]=1);seen.forEach((s,i)=>D.seen[s]=i+1);Object.assign(D,f);D.ask=D.scr=D.runs;digHub(c)}"""
S=['a1','a2','a3','meet','a5']
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();p=await b.new_page(viewport={'width':320,'height':568});p.set_default_timeout(9000);e=[];p.on('pageerror',lambda x:e.append(str(x)));await p.goto(U)
        # 前の記録: 直った建物・石・こいし・飾りはそのまま、道具は近い強さ
        for n,f,want in [('5回',{'runs':5,'vp':5,'coin':7,'gems':{'nendo':{'n':3,'k':2,'p':0}}},[[0,1],1,1,False,7,2]),('40回',{'runs':40,'vp':36,'lamp':3,'coin':80},[[0,1,2,3,4],3,1,False,80,0]),('1回',{'runs':1},[[],1,1,True,0,0]),('強い',{'runs':60,'vp':300,'lamp':7},[list(range(10)),3,1,False,0,0])]:
            await p.evaluate(MK,[f,S]);r=await p.evaluate("()=>[Object.keys(P.b).map(Number),P.lamp,P.pick,!!P.w.well,IV.o,IV.w]");print(n,r);assert r==want,(r,want)
            await p.click('#gV');await p.wait_for_timeout(150);await p.click('#vB')
        # 何もせず戻る: 回数も物語も進まない
        await p.evaluate(MK,[{'runs':0},['a1']]);await p.click('#gD');await p.click('#xh');await p.wait_for_selector('#gD');assert await p.evaluate("CD().runs===0&&!CD().seen.a2")
        # 字の代筆: 村が戻った、という表示や日記は出ない
        await p.evaluate(MK,[{'runs':9,'vp':3},S]);await p.evaluate("()=>{P.g.board=1;P.rq=[{t:'kaku',i:SCRIBE.findIndex(x=>!x[1]),p:12}];P.rt=9;guild();boardS()}");await p.click('.up [data-k].btn');await p.click('#sGo')
        for i in range(4):
            await p.wait_for_selector('#wP');await p.wait_for_timeout(500);k=await p.evaluate("()=>{const t=document.querySelector('.prm').innerText.trim();return KDATA.find(r=>r[2].replace(/[【】]/g,'')===t)[0]}");pts=await p.evaluate("k=>refPts(k)",k);bb=await p.locator('#wP').bounding_box();z=bb['width']/109
            for q in pts:
                await p.mouse.move(bb['x']+q[0][0]*z,bb['y']+q[0][1]*z);await p.mouse.down()
                for x,y in q[1::3]+[q[-1]]:await p.mouse.move(bb['x']+x*z,bb['y']+y*z)
                await p.mouse.up()
            await p.click('#wOK');await p.wait_for_timeout(900)
        t=await p.inner_text('.rs');assert 'むら' not in t,t;await p.click('#sOK');assert await p.evaluate("IV.o===12&&!P.rq.some(q=>q.t==='kaku')&&!CD().diary.some(d=>d.k==='village')")
        # お願いは、届く所に置く。しゅるいは 4つ
        print(await p.evaluate("""()=>{let n=0;for(let i=0;i<60;i++){P.w=genW();P.rq=[];for(const t of['find','room']){const q={t,i:i%3,p:8};if(rqPlace(q))n++}}return [n+'/120',Object.keys(RTN).join()]}"""))
        # 強さ: よく書けたとき、道具が強いとき、むずかしい字のときに、掘れるマスが減らない
        rv=(await p.evaluate("""()=>{let bad=0;for(let n=0;n<12;n++){P.w=genW();for(let y=3;y<33;y+=2)for(let x=0;x<13;x+=3)for(const[u,v]of NB){let was=[];for(P.pick=1;P.pick<4;P.pick++){const l=lineOf(x,y,u,v),m=t=>[0,1,2,3].map(i=>reach(l,fT(t,i)).m),a=[m(1),m(2),m(3)];a.forEach((r,t)=>r.forEach((q,i)=>{if(i&&q<r[i-1]||t&&q<a[t-1][i]||was.length&&q<was[t][i])bad++}));was=a}}}P.pick=1;return bad}"""));print('逆転',rv);assert rv==0
        # ボタンに出るマスの数と、本当に掘れる数が同じ
        print('ちがい',await p.evaluate("""async()=>{const st=setTimeout;window.setTimeout=(f,t,...a)=>st(f,(t||0)/40,...a);let bad=0,n=0;writeOne=async t=>({p:fT(t,3),ok:1});P.rq=[];const dots=()=>P.w.g.join('').replace(/[^.]/g,'').length;for(let i=0;i<60;i++){if(i%6===0){P.w=genW();P.pick=1+i/6%3;P.hv={ido:1,kaji:1,pan:1};fitW();P.w.p=[6,2]}dive();oil=9;const c=[];vis.air.forEach(s=>{const[x,y]=s.split(',').map(Number);NB.forEach(([u,v])=>{if(y+v>1&&!'.XGPAD '.includes(getT(P.w,x+u,y+v)))c.push([x+u,y+v])})});tapG(...c[Math.floor(Math.random()*c.length)]);if(!sel)continue;const t=1+i%3,m=sel.r[t].m,d=dots();await digG(sel,t);n++;if(dots()-d!==m)bad++}return bad+' / '+n}"""))
        # 2層へ進んでも、直した村と道具が残る（2層から先は、まだ前の回り方）
        await p.evaluate(MK,[{'runs':30},S]);t=await p.evaluate("()=>{P.b={0:1,4:1,2:1};P.lamp=3;P.pick=2;P.helm=2;C.rank=2;C.layer=1;STORY.filter(s=>s.L===2).forEach(s=>CD().seen[s.id]=1);digHub(C);const D=CD();return[P===null,D.lamp,D.gear.pick,D.gear.helm,D.gear.bag,villageLv(D.vp)]}");print('2層へ',t);assert t==[True,3,2,2,2,5],t
        # 封印の石は、1つの穴に 7つくらい。窓口で、石を売るボタンは出ない
        await p.evaluate(MK,[{'runs':9,'vp':3},S]);t=await p.evaluate("()=>Array.from({length:30},()=>genW().g.join('').replace(/[^qL]/g,'').length)");print('ふういん',min(t),max(t));assert min(t)>=5,t
        await p.evaluate("()=>{CD().box=[...'山川木花空人石'].map(k=>({L:0,sealed:true,k,n:3}));guildWindow(C)}");assert await p.locator('.dst').count()==6 and await p.locator('.sl').count()==0
        await p.locator('.dst').nth(1).click();await p.wait_for_selector('#slP');assert await p.inner_text('.slh')
        await p.click('#slL');await p.wait_for_timeout(200);assert await p.locator('.dst').count()==6
        # かじやさんで強くできるとき、ギルドで気づける。ランタンが先
        await p.evaluate("()=>{CD().box=[];P.b={0:1,4:1};P.un={};P.nk=1;P.lamp=1;addGem(CD(),gemOf('nendo'));IV.w=9;IV.o=9;CD().runs=10;CD().scr=CD().ask=10;guild()}");await p.click('#uG');assert await p.locator('.sheet [data-t="lamp"]:not(:disabled)').count()==1
        print(e);await b.close()
asyncio.run(main())
