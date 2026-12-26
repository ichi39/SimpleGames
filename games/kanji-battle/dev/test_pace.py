"""周のペース: 本物の出題、依頼、カケラ、ぬしの条件だけを画面なしで回す。ランタンの強化が遅すぎないか、ぬしの手前で足踏みしないか、じの ほんの ページが 途切れずに うまるか"""
from paths import *
import asyncio
from playwright.async_api import async_playwright
JS=r"""([KID,RANK,FR,N])=>{const med=a=>a.slice().sort((x,y)=>x-y)[a.length>>1],out=[];
 for(let q=0;q<N;q++){
  const ch={name:'x',color:1,rank:RANK,m:{},layer:0,kn:''};DB.chars[0]=ch;for(let g=1;g<=RANK;g++)setKnown(ch,g<RANK?BYG[g]:BYG[g].slice(0,Math.round(BYG[g].length*FR)),true);
  const D=digInit(ch),kid={},lv={};let t10=null;
  const pg=[];while(D.runs<200){
   const NI=nushiInfo(ch);if(NI.need<=10&&t10===null)t10=D.runs;if(NI.ready)break;
   const js=boardJobs(ch).map((j,i)=>[j,i]).filter(x=>x[0].kind!=='scribe'),[j0,slot]=js[Math.floor(Math.random()*js.length)],job=Object.assign({},j0,{slot}),used=new Set();let dep=0,pcs=0,ds=9+Math.random()*6;
   for(let i=0;i<job.N;i++){
     const cs=digCards(ch,used);if(!cs.length)break;const c=cs.find(c=>dep+DIG_F[c.t]>=job.goal.at)||cs[Math.random()<.25?Math.min(1,cs.length-1):cs.length-1],k=c.k;   // とどくなら いちばん やさしい もの、とどかなければ むずかしい もの
     used.add(k);if(kid[k]===undefined)kid[k]=KID;const win=Math.random()<kid[k],re=!win&&Math.random()<.7;kid[k]=Math.min(.97,kid[k]+.13);D.rec=(D.rec||[]).filter(x=>x!==k).concat(k).slice(-8);
     recordFull(ch.m,k,{first:win?{raw:95,acc:.95,order:1,used:false}:{raw:55,acc:.6,order:1,used:true},raw:win||re?95:55,acc:win||re?.95:.6,order:1,used:false,grade:win||re?'good':'miss',rw:!win,orderOK:true});
     dep+=win?DIG_F[c.t]+pickBonus(D):re?DIG_F[c.t]-3:3;
     while(ds<=dep){ds+=9+Math.random()*6;const x=((!pcs&&pieceDue(D))||(Math.random()>=SEAL_P&&Math.random()<PIECE_P))?rollPiece(D):null;if(x){D.pc[x.slot][x.i]=1;pcs++}}
     if(dep>=job.goal.at)break}
   const ok=dep>=job.goal.at;if(ok)jobDone(ch,job);D.np=pcs?0:(D.np||0)+1;D.runs++;while(pg.length<Math.floor(pgOf(ch).length/PGN))pg.push(D.runs);D.best=Math.max(D.best,dep);jobReward(D,ok?job.lv:0);
   for(const s of SLOTS)if(D.pc[s.id].every(v=>v)){const g=GRADE_OF(D,s.id)+1;SET_GRADE(D,s.id,g);D.pc[s.id]=[0,0,0,0];if(s.id==='lamp'){lv[g]=D.runs;lampUp(ch)}}
  }
  out.push([D.runs,D.runs-t10,lv[2]||200,lv[3]||200,pg[0]||200,pg.length?Math.max(...pg.map((v,i)=>v-(pg[i-1]||0))):200])}
 return[0,1,2,3,4,5].map(i=>med(out.map(o=>o[i])))}"""
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();p=await b.new_page();bad=[];p.on('pageerror',lambda e:bad.append(str(e)));await p.goto(U)
        for kid,rank,fr in [(.65,1,1),(.9,1,1),(.8,3,.5),(.85,6,1)]:
            n,t,l2,l3,p1,pm=await p.evaluate(JS,[kid,rank,fr,30]);print(f'はじめに書ける割合{kid} {rank}年 習った{fr}: 1体目のぬしまで{n}周、最後の10字{t}周、ランタンLv2 {l2}周め、Lv3 {l3}周め、じの ほんの 1ページめ {p1}周め、ページの間は 最長{pm}周')
            if l2>13 or t>9 or p1>16 or pm>18:bad.append([kid,rank,n,t,l2])
        print('ERR');print(bad);await b.close()
asyncio.run(main())
