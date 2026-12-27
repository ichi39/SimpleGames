"""新しい掘り方: 前の記録の引き継ぎ、字の代筆のあとの画面、何もせず戻る、お願いの置き場所、道具と字の強さの順"""
from paths import *
import asyncio
from playwright.async_api import async_playwright
MK="""([f,seen])=>{const c={name:'ホリ',color:2,rank:1,m:{},layer:0,kn:BYG[1].join('')};DB.chars[0]=c;const D=digInit(c);BYG[1].slice(0,30).forEach(k=>c.m[k]={n:2,v:1,d:1});D.bk={};D.pgs=99;seen.forEach((s,i)=>D.seen[s]=i+1);Object.assign(D,f);D.ask=D.scr=D.runs;digHub(c)}"""
S=['a1','a2','a3','meet','a5']
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();p=await b.new_page(viewport={'width':320,'height':568});p.set_default_timeout(9000);e=[];p.on('pageerror',lambda x:e.append(str(x)));await p.goto(U)
        # 前の記録: 直った建物・石・こいし・飾りはそのまま、道具は近い強さ
        for n,f,want in [('5回',{'runs':5,'vp':5,'coin':7,'gems':{'nendo':{'n':3,'k':2,'p':0}}},[[0,1],1,1,False,7,2]),('40回',{'runs':40,'vp':36,'lamp':3,'coin':80},[[0,1,2,3,4],3,1,False,80,0]),('1回',{'runs':1},[[],1,1,True,0,0]),('強い',{'runs':60,'vp':300,'lamp':7},[list(range(9)),3,1,False,0,0])]:
            await p.evaluate(MK,[f,S]);r=await p.evaluate("()=>[Object.keys(P.b).map(Number),P.lamp,P.pick,!!P.w.well,IV.o,IV.w]");print(n,r);assert r==want,(r,want)
            await p.click('#gV');await p.wait_for_timeout(150);await p.click('#vB')
        # 何もせず戻る: 回数も物語も進まない
        await p.evaluate(MK,[{'runs':0},['a1']]);await p.click('#gD');await p.click('#xh');await p.wait_for_selector('#gD');assert await p.evaluate("CD().runs===0&&!CD().seen.a2")
        # 字の代筆: 村が戻った、という表示や日記は出ない
        await p.evaluate(MK,[{'runs':9,'vp':3},S]);await p.evaluate("()=>{P.g.board=1;P.rq=[{t:'kaku',i:SCRIBE.findIndex(x=>!x[1]),p:12}];P.rt=9;guild();boardS()}");await p.click('.up [data-k].btn');await p.click('#sGo')
        for i in range(4):
            await p.wait_for_selector('#wP');await p.wait_for_timeout(500);k=await p.evaluate("()=>{const t=document.querySelector('.prm').innerText.trim();return KDATA.find(r=>(SCEX[r[0]]||r[2]).replace(/[【】]/g,'')===t)[0]}");pts=await p.evaluate("k=>refPts(k)",k);bb=await p.locator('#wP').bounding_box();z=bb['width']/109
            for q in pts:
                await p.mouse.move(bb['x']+q[0][0]*z,bb['y']+q[0][1]*z);await p.mouse.down()
                for x,y in q[1::3]+[q[-1]]:await p.mouse.move(bb['x']+x*z,bb['y']+y*z)
                await p.mouse.up()
            await p.click('#wOK');await p.wait_for_timeout(900)
        t=await p.inner_text('.rs');assert 'むら' not in t,t;await p.click('#sOK');assert await p.evaluate("IV.o===12&&!P.rq.some(q=>q.t==='kaku')&&!CD().diary.some(d=>d.k==='village')")
        # お願いは、届く所に置く。しゅるいは 4つ
        print(await p.evaluate("""()=>{let n=0;for(let i=0;i<60;i++){P.w=genW();P.rq=[];for(const t of['find','room']){const q={t,i:i%3,p:8};if(rqPlace(q))n++}}return [n+'/120',Object.keys(RTN).join()]}"""))
        # 強さ: よく書けたとき、道具が強いとき、むずかしい字のときに、掘れるマスが減らない（全部の層）
        rv=(await p.evaluate("""()=>{const o=[],lv=P.lv;for(let L=0;L<7;L++){P.lv=L;P.hv={};P.bk=0;P.tz={};let bad=0;for(let n=0;n<6;n++){P.w=gen(L);for(let y=3;y<P.w.H-3;y+=2)for(let x=n%2;x<13;x+=2)for(const[u,v]of NB){let was=[];for(P.pick=L?2+L:1;P.pick<=(L?3+L:3);P.pick++){const l=lineOf(x,y,u,v),m=t=>[0,1,2,3].map(i=>reach(l,fT(t,i)).m),a=[m(1),m(2),m(3)];a.forEach((r,t)=>r.forEach((q,i)=>{if(i&&q<r[i-1]||t&&q<a[t-1][i]||was.length&&q<was[t][i])bad++}));was=a}}}o.push(bad)}P.lv=lv;P.pick=1;P.hv={ido:1};P.w=gen(0);return o}"""));print('逆転',rv);assert sum(rv)==0
        # ボタンに出るマスの数と、本当に掘れる数が同じ（全部の層。まわりを掘ると取り出せる物と、落ちる大石は、別に数える）
        r=await p.evaluate("""async()=>{const st=setTimeout;window.setTimeout=(f,t,...a)=>st(f,(t||0)/60,...a);writeOne=async t=>({p:fT(t,3),ok:1});P.rq=[];const lv=P.lv,o=[],dots=()=>P.w.g.join('').replace(/[^.]/g,'').length;for(let L=0;L<7;L++){let bad=0,n=0;P.lv=L;for(let i=0;i<30;i++){if(i%6===0){P.pick=L?2+L+i/6%2:1+i/6%3;P.hv={};QS.forEach(q=>P.hv[q.id]=1);if(i%12)P.hv={ido:1};P.bk=0;P.tz={};P.bag=30;P.w=gen(L)}dive();P.w.g=P.w.g.map(r=>r.replace(/[qL]/g,'s'));/* ころがりでる ふういんの いしは test_long.py */lookAt();oil=9;const hv=Object.keys(P.hv).length,c=[];vis.air.forEach(s=>{const[x,y]=s.split(',').map(Number);NB.forEach(([u,v])=>{if(y+v>1&&!('G.'+BLK).includes(getT(P.w,x+u,y+v)))c.push([x+u,y+v])})});tapG(...c[Math.floor(Math.random()*c.length)]);if(!sel)continue;const t=1+i%3,m=sel.r[t].m,d=dots();await digG(sel,t);if(Object.keys(P.hv).length!==hv)continue;n++;if(dots()-d!==m)bad++}o.push([bad,n])}P.lv=lv;P.pick=1;P.bag=0;P.hv={ido:1};P.w=gen(0);guild();return o}""");print('ちがい',r);assert not sum(x[0] for x in r),r
        # 前の回り方で2〜6層にいた記録と、1層を新しい回り方で遊んで2層へ進んでいた記録
        for L,vp in [(1,30),(3,60),(5,120),(6,250)]:
            await p.evaluate("""([L,vp])=>{const c={name:'ホリ',color:2,rank:Math.min(6,L+1),m:{},layer:L,kn:BYG[1].join('')};DB.chars[0]=c;const D=digInit(c);D.runs=60;D.vp=vp;D.coin=33;D.lamp=5;D.gear={pick:4,bag:3,helm:2};D.pc={lamp:[1,1,0,0]};D.gems={sekitan:{n:4,k:2,p:0}};STORY.filter(s=>s.L<=L).forEach((s,i)=>D.seen[s.id]=i+1);D.ask=D.scr=60;digHub(c)}""",[L,vp])
            for _ in range(40):
                if await p.locator('#gD').count():break
                if await p.locator('#sSk').count():await p.click('#sSk')
                await p.wait_for_timeout(120)
            t=await p.evaluate("()=>[wL(),P.lv,Object.keys(P.b).length,P.lamp,P.pick,IV.o,IV.c1,!!App.querySelector('.sheet')]");print('前の記録',L+1,'層',t);assert t[0]==L and t[1]==L and t[4]>=2+L and t[5]==33 and t[6]==2 and t[7],t
        t=await p.evaluate("""()=>{const c={name:'ホリ',color:2,rank:2,m:{},layer:1,kn:BYG[1].join('')};DB.chars[0]=c;const D=digInit(c);D.runs=40;D.vp=34;D.ask=D.scr=40;STORY.filter(s=>s.L<=1).forEach((s,i)=>D.seen[s.id]=i+1);C=c;P=D.x={b:{0:2,4:1,2:1},rq:[{t:'find',i:0,p:7,at:[5,9],c:[5,9]}],lamp:3,pick:2,helm:2,hv:{ido:1,kaji:1,pan:1},g:{board:1,shelf:1,desk:1},w:genW(),old:1,let:1,nk:1,no:1};digHub(c);return[P.lv,wL(),JSON.stringify(P.b),P.lamp,P.pick,P.helm,qNow().id,!!P.ws[0]]}""");print('2層へ進んでいた',t);assert t==[1,1,'{"0":2,"2":1,"4":1}',3,3,2,'iie',True],t
        # 前の層へ行って、もどる。穴はそのまま残る
        t=await p.evaluate("""()=>{const a=P.w.g.join('');goL(0);guild();const z=[wL(),P.lv,document.querySelector('#gE')===null];goL(1);return[...z,wL(),P.w.g.join('')===a]}""");assert t==[0,1,True,1,True],t
        # エンディングのあと: アーチが立って10/10。中学へ進むボタンが出る
        t=await p.evaluate("""()=>{const c={name:'ホリ',color:2,rank:6,m:{},layer:6,sho:true,kn:[1,2,3,4,5,6].map(g=>BYG[g].join('')).join('')};DB.chars[0]=c;const D=digInit(c);D.runs=200;D.vp=300;D.ask=D.scr=200;D.rc=D.ld=dayNo();pgOf(c);STORY.filter(s=>s.id!=='sp').forEach((s,i)=>D.seen[s.id]=i+1);digHub(c);return[bCnt(),wL(),!!document.querySelector('#hCh'),!!document.querySelector('#gE')]}""");print('そのあと',t);assert t==[10,6,True,False],t
        # 封印の石は、1つの穴に 7つくらい。窓口で、石を売るボタンは出ない
        await p.evaluate(MK,[{'runs':9,'vp':3},S]);t=await p.evaluate("()=>Array.from({length:30},()=>genW().g.join('').replace(/[^qL]/g,'').length)");print('ふういん',min(t),max(t));assert min(t)>=5,t
        await p.evaluate("()=>{CD().box=[...'山川木花空人石'].map(k=>({L:0,sealed:true,k,n:3}));deskUI()}");assert await p.locator('.dst').count()==6 and await p.locator('.sl').count()==0
        await p.locator('.dst').nth(1).click();await p.wait_for_selector('#slP');assert await p.inner_text('.slh')
        await p.click('#slL');await p.wait_for_timeout(200);assert await p.locator('.dst').count()==6
        # かじやさんで強くできるとき、ギルドで気づける。ランタンが先
        await p.evaluate("()=>{CD().box=[];P.b={0:1,4:1};P.un={};P.nk=1;P.lamp=1;addGem(CD(),gemOf('nendo'));IV.w=9;IV.o=9;CD().runs=10;CD().scr=CD().ask=10;guild()}");await p.click('#uG');assert await p.locator('.sheet [data-t="lamp"]:not(:disabled)').count()==1
        print(e);await b.close()
asyncio.run(main())
