"""きょく: 楽譜の拍がそろっているか、どの場面にも曲があるか、場面・ぬし・エンディングで合う曲に変わるか、大きさがそろっているか。
村の音の増え方、書く間に旋律が休むこと、音を消したときに止まることも見る"""
from paths import *
import asyncio
from playwright.async_api import async_playwright
SCORE="""()=>{const o=[];for(const n in SONGS){const c=BGM.comp(SONGS[n]);c.parts.forEach((P,i)=>{const id=n+' '+P.i+i;if(P.M){if(P.M.length!==c.C.length)o.push(id+' しょうせつの かず '+P.M.length);P.M.forEach((b,k)=>{const t=b.reduce((s,q)=>s+q.d,0);if(b.length&&Math.abs(t-c.bt)>.01)o.push(id+' しょうせつ'+(k+1)+' はく '+t)})}
 [P.P,P.H].forEach(H=>H&&H.forEach(b=>{if(b.length%c.bt)o.push(id+' くぎり '+b.length)}));if(!P.M&&!P.P&&!P.H)o.push(id+' から')})}return o}"""
LOUD="""async n=>{const B=await BGM.render(n,()=>({I:1,b:Array(9).fill(1)}),n==='wall'?20:14),a=B.getChannelData(0),b=B.getChannelData(1),k=Math.exp(-2*Math.PI*180/B.sampleRate);let lo=0,e=0,m=0,pk=0;for(let i=B.sampleRate*(n==='wall'?12:1);i<a.length;i++){const x=(a[i]+b[i])/2;lo=x+(lo-x)*k;e+=(x-lo)**2;m++;pk=Math.max(pk,Math.abs(a[i]))}return[Math.round(100*Math.log10(e/m+1e-12))/10,Math.round(pk*100)/100]}"""
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch(args=['--mute-audio']);p=await b.new_page(viewport={'width':375,'height':667});e=[];p.on('pageerror',lambda x:e.append(str(x)));await p.goto(U);await p.wait_for_timeout(300)
        t=await p.evaluate(SCORE);print('楽譜のまちがい',t);assert not t
        t=await p.evaluate("()=>[STORY.filter(s=>scSong(s).some(n=>!SONGS[n])).map(s=>s.id),Object.keys(SCSONG).filter(i=>!STORY.some(s=>s.id===i))]");print('場面のまちがい',t);assert t==[[],[]],t
        L={}
        for n in await p.evaluate("()=>Object.keys(SONGS)"):L[n]=await p.evaluate(LOUD,n)
        print('大きさ',L);S=[v[0] for v in L.values()];assert max(S)-min(S)<9,S;assert all(v[1]<.5 for v in L.values()),L
        await p.mouse.click(5,5);N="n=>{const c=BGM.now;return c&&c.name===n}"
        await p.wait_for_function(N,arg='title',timeout=9000)
        await p.evaluate("()=>{const c={name:'ホリ',color:2,rank:6,st0:6,m:{},layer:5,kn:''};for(let g=1;g<=6;g++)setKnown(c,BYG[g],true);DB.chars[0]=c;const D=digInit(c);C=c;D.runs=60;BGS='xvill';window.PL=[];const o=bgm;bgm=n=>{if(PL[PL.length-1]!==n)PL.push(n);o(n)};window.SC=async i=>{PL.length=0;const P0=playStory(c,STORY.find(s=>s.id===i),true),z=setInterval(()=>{const b=document.querySelector('#sNx');b&&b.click()},5);await P0;clearInterval(z);return[PL.slice(),BGS]}}")
        W={'a1':['xcave1'],'a5':['xvill'],'b65':['xfun'],'c3':['xvill'],'c5':['xsad'],'c9':['xcave3','xsad'],'d6':['xsad'],'e5':['xfun','xsad'],'e3':['xgate'],'f5':['xcave6'],'z1':['xgate','xsad'],'z2':['xsad'],'z5':['ending'],'z6':['ending']}
        for i,w in W.items():
            r=await p.evaluate("i=>SC(i)",i);print(i,r);assert r==[w,'xvill'],(i,r,w)
        # ぬし。本当に その曲が鳴りだすまで待つ
        for L0,w in ((0,'nushi'),(4,'nushi2')):
            await p.evaluate("L=>{C.layer=L;C.ln=null;nushiRoom(C,C.rank)}",L0);await p.wait_for_selector('#nGo');n=await p.evaluate("()=>SND.song");print('ぬし',L0+1,n);assert n==w;await p.wait_for_function(N,arg=w,timeout=9000)
        assert await p.evaluate("()=>[-1,0,1,3,6,9].map(caveSong)")==['xcave1','xcave1','xcave2','xcave4','xcave7','xcave7']
        # 村: 9つ全部 直ると、曲が変わる。途中は、直した店の音だけが鳴る
        r=await p.evaluate("()=>{xIn(C);P.b={};const o=[];for(let i=0;i<=QS.length;i++){if(i)P.b[QS[i-1].b]=1;bgm('xvill');const s=bgmSt();o.push([SND.song,s.b.reduce((a,b)=>a+b)])}return o}");print('村を直す',r);assert r==[['xvill',i] for i in range(9)]+[['xvill2',9]],r
        await p.wait_for_function(N,arg='xvill2',timeout=9000)
        # 書く間は 旋律が休み、伴奏は残る
        G="()=>[BGM.now.ml.gain.value,BGM.now.ac.gain.value]"
        await p.evaluate("bgmDuck(true)");await p.wait_for_timeout(900);d=await p.evaluate(G);await p.evaluate("bgmDuck(false)");await p.wait_for_timeout(900);u=await p.evaluate(G);print('書く間',d,'もどる',u);assert d[0]<.05<.4<d[1]<.7 and min(u)>.95
        # 光る壁: 壁の曲になり、終わると もとの曲へ
        r=await p.evaluate("async()=>{PL.length=0;const q=glowWall(C,1);const s=SND.song;for(let i=0;i<200&&!document.querySelector('#gwB');i++){document.querySelector('.gww canvas').click();await sleep(50)}document.querySelector('#gwB').click();await q;return[s,SND.song]}");print('壁',r);assert r[0]=='wall' and r[1]!='wall',r
        # 音を消すと、先の音を作らない。もどすと また鳴る
        r=await p.evaluate("async()=>{bgm('title');for(let i=0;i<100&&!(BGM.now&&BGM.now.name==='title');i++)await sleep(50);setMute(true);await sleep(600);const a=BGM.now.bar;await sleep(3500);const b=BGM.now.bar;setMute(false);await sleep(600);return[a,b,BGM.now.bar]}");print('音を消す',r);assert r[0]==r[1]<r[2],r
        print(e);await b.close();assert not e
asyncio.run(main())
