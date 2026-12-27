"""きょく: 長さがそろっているか、どの場面にも曲があるか、場面・ぬし・エンディングで合う曲に変わるか、大きさがそろっているか。曲の大きさも出す"""
from paths import *
import asyncio
from playwright.async_api import async_playwright
LOUD="""async n=>{const R=22050,off=new OfflineAudioContext(1,R*30,R),g=off.createGain(),hp=off.createBiquadFilter();hp.type='highpass';hp.frequency.value=180;g.connect(hp);hp.connect(off.destination);const K=Object.assign({},SND);let T=0;
 SND.ctx={get currentTime(){return T},sampleRate:R,createOscillator:()=>off.createOscillator(),createGain:()=>off.createGain(),createBuffer:(...a)=>off.createBuffer(...a),createBufferSource:()=>off.createBufferSource(),createBiquadFilter:()=>off.createBiquadFilter()};
 SND.bgmG=SND.master=g;SND.song=n;SND.step=0;SND.next=.05;SND.muted=false;NBUF=null;for(;T<29;T+=.3)bgmTick();const b=(await off.startRendering()).getChannelData(0);Object.assign(SND,K);NBUF=null;
 let q=0,p=0;b.forEach(v=>{q+=v*v;p=Math.max(p,Math.abs(v))});return[Math.round(200*Math.log10(Math.sqrt(q/b.length)))/10,Math.round(p*100)/100]}"""
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();p=await b.new_page(viewport={'width':375,'height':667});e=[];p.on('pageerror',lambda x:e.append(str(x)));await p.goto(U);await p.wait_for_timeout(300)
        t=await p.evaluate("()=>[Object.entries(SONGS).filter(([n,s])=>s.lead.length!==s.len||s.bass.length!==s.len||s.lead.concat(s.bass).some(v=>typeof v!=='number'||v&&(v<28||v>90))).map(x=>x[0]),STORY.filter(s=>scSong(s).some(n=>!SONGS[n])).map(s=>s.id),Object.keys(SCSONG).filter(i=>!STORY.some(s=>s.id===i))]");print('曲・場面のまちがい',t);assert t==[[],[],[]],t
        L={}
        for n in await p.evaluate("()=>Object.keys(SONGS)"):L[n]=await p.evaluate(LOUD,n)
        print('大きさ',L);S=[v[0] for k,v in L.items() if not k.startswith(('battle','victory'))];assert max(S)-min(S)<9,S;assert all(v[1]<1.2 for v in L.values()),L
        await p.evaluate("()=>{const c={name:'ホリ',color:2,rank:6,st0:6,m:{},layer:5,kn:''};for(let g=1;g<=6;g++)setKnown(c,BYG[g],true);DB.chars[0]=c;const D=digInit(c);C=c;D.runs=60;BGS='xvill';window.PL=[];const o=bgm;bgm=n=>{if(PL[PL.length-1]!==n)PL.push(n);o(n)};window.SC=async i=>{PL.length=0;const P0=playStory(c,STORY.find(s=>s.id===i),true),z=setInterval(()=>{const b=document.querySelector('#sNx');b&&b.click()},5);await P0;clearInterval(z);return[PL.slice(),BGS]}}")
        W={'a1':['xcave'],'a5':['xvill'],'b65':['xfun'],'c3':['xvill'],'c5':['xsad'],'c9':['xcave2','xsad'],'d6':['xsad'],'e5':['xfun','xsad'],'e3':['xgate'],'f5':['xcave3'],'z1':['xgate','xsad'],'z2':['xsad'],'z4':None,'z5':['ending'],'z6':['ending']}
        for i,w in W.items():
            if w is None:continue
            r=await p.evaluate("i=>SC(i)",i);print(i,r);assert r==[w,'xvill'],(i,r,w)
        for L0,w in ((0,'nushi'),(4,'xgate')):
            await p.evaluate("L=>{C.layer=L;C.ln=null;nushiRoom(C,C.rank)}",L0);await p.wait_for_selector('#nGo');n=await p.evaluate("()=>SND.song");print('ぬし',L0+1,n);assert n==w
        for l,w in ((1,'xcave'),(3,'xcave2'),(6,'xcave3')):
            n=await p.evaluate("l=>caveSong(l)",l);assert n==w
        print(e);await b.close();assert not e
asyncio.run(main())
