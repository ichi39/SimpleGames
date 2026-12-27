"""エンディングまでに書く字の数と、学年ごとに書けるようになる割合の試算。画面なしで、本物の出題（digCards）、ぬしの条件（nushiInfo）、ぬしの問題（examQs）、記録（recordFull）を通しで回す。
仮定: 1日5回もぐる。書ける割合は 始めた学年までの習った字が KID。習っていない字は 0 で、ふういんの石で形を見て書いたあとは 0.4（nw はその字の数）。書くたびに +0.13（上限 0.97）。失敗したら 7割は書き直す。ランタンの油は test_dig.py の強化の時期に合わせる。子どもで測った値ではない。
引数: 試す回数（なければ11） 1つの層で新しく書けた字の上限（0なら今のまま）"""
from paths import *
import asyncio,sys
from playwright.async_api import async_playwright
JS=r"""([KID,RANK,FR,FR2,N,CAP])=>{if(CAP){const f=nushiInfo;nushiInfo=ch=>{const n=f(ch);if(n.none||n.part)return n;const left=Math.max(0,CAP-layK(ch).k.length),need=Math.min(n.need,left),lowNeed=Math.min(n.lowNeed,left-need);return{...n,need,lowNeed,ready:need+lowNeed<=0}}}
 const AFT=.4,med=a=>a.slice().sort((x,y)=>x-y)[a.length>>1],out=[],now0=Date.now();let day=0;Date.now=()=>now0+day*864e5;
 const learn=(ch,g,f)=>setKnown(ch,BYG[g].slice(0,Math.round(BYG[g].length*f)),true);
 for(let q=0;q<N;q++){day=0;
  const ch={name:'x',color:1,rank:RANK,m:{},layer:0,kn:''};DB.chars[0]=ch;for(let g=1;g<RANK;g++)learn(ch,g,1);learn(ch,RANK,FR);
  const D=digInit(ch),kid={},runs=[],cnt={dig:0,re:0,seal:0,kaku:0,nushi:0,story:0,nw:0};let r0=0,fail=0,exAt=-9,kr=0;
  const write=(k,to,must)=>{if(kid[k]===undefined)kid[k]=isKnown(ch,k)&&KD[k].g<=RANK?KID:0;let ok=Math.random()<kid[k],first=ok;cnt[to]++;kid[k]=Math.min(.97,kid[k]+.13);let n=0;while(!ok&&(must||n<1)&&(must||Math.random()<.7)){cnt.re++;n++;ok=Math.random()<Math.max(.8,kid[k])}
   recordFull(ch.m,k,{first:first?{raw:95,acc:.95,order:1,used:false}:{raw:55,acc:.6,order:1,used:true},raw:ok?95:55,acc:ok?.95:.6,order:1,used:false,grade:ok?'good':'miss',rw:!first,orderOK:true});return ok};
  while(ch.layer<6&&D.runs<3000){const L=ch.layer,here=D.runs-r0;
   const NI=nushiInfo(ch);
   if(NI.ready&&here>=(L?8:14)&&D.runs-exAt>=2){const qs=NI.part?examQsPart(ch):NI.final?examQs(ch,ch.rank):examQsMid(ch,ch.rank);let ok=0,ng=0;for(const k of qs){if(ok>=EXAM_PASS||ng>EXAM_N-EXAM_PASS)break;write(k,'nushi')?ok++:ng++}
     if(ok>=EXAM_PASS){runs.push(here);r0=D.runs;const R=ch.rank;ch.layer++;if(NI.part)ch.gq=null;else{NI.q.done++;if(NI.final){for(let g=1;g<=R;g++)learn(ch,g,1);if(R<ELEM){ch.rank=R+1;learn(ch,ch.rank,FR2)}}}cnt.story+=2;continue}fail++;exAt=D.runs}
   const used=new Set(),oil=L>2?5:L?4:here<14?2:here<15?3:4;
   for(let i=0;i<oil;i++){const cs=digCards(ch,used);if(!cs.length)break;const k=cs[Math.floor(Math.random()*cs.length)].k;used.add(k);write(k,'dig');D.rec=(D.rec||[]).filter(x=>x!==k).concat(k).slice(-8)}
   D.runs++;if(Math.random()<.27){const k=pickSeal(ch,new Set());if(k){const nw=!isKnown(ch,k);if(nw){cnt.seal++;recordFull(ch.m,k,{first:{raw:55,acc:.6,order:1,used:true},raw:95,acc:.95,order:1,used:true,grade:'good',rw:true,orderOK:true});setKnown(ch,[k],true);kid[k]=AFT;cnt.nw++}else write(k,'seal',1)}}
   if(D.runs>7&&D.runs-kr>=5&&Math.random()<.5){const pool=scribePool(ch);if(pool.length>3){kr=D.runs;const n=Math.min(pool.length,3+Math.floor(Math.random()*4));shuf(pool).slice(0,n).forEach(k=>write(k,'kaku',1))}}
   day=Math.floor(D.runs/5)}
  const pc=(g,v)=>Math.round(BYG[g].filter(k=>v?lvOf(ch.m[k])>=v:(ch.m[k]||{}).n).length/BYG[g].length*100);
  out.push({runs:D.runs,by:runs,tot:Object.values(cnt).reduce((a,b)=>a+b,0)-cnt.nw,cnt,kinds:Object.keys(ch.m).length,rank:ch.rank,fail,p1:[1,2,3,4,5,6].map(g=>pc(g,1)),p2:[1,2,3,4,5,6].map(g=>pc(g,2))})}
 Date.now=()=>now0+performance.now();const M=f=>med(out.map(f));
 return{runs:M(o=>o.runs),by:[0,1,2,3,4,5].map(i=>M(o=>o.by[i])),tot:M(o=>o.tot),cnt:Object.fromEntries(Object.keys(out[0].cnt).map(k=>[k,M(o=>o.cnt[k])])),kinds:M(o=>o.kinds),rank:M(o=>o.rank),fail:M(o=>o.fail),p1:[0,1,2,3,4,5].map(i=>M(o=>o.p1[i])),p2:[0,1,2,3,4,5].map(i=>M(o=>o.p2[i]))}}"""
CASES=[('1年の字を半分だけ習った子',.7,1,.5,0),('2年の字を半分習った子',.7,2,.5,0),('2年の字を全部習った子',.7,2,1,0),('3年の字を半分習った子',.75,3,.5,0),('3年の字を全部習った子',.75,3,1,0),('6年の字を半分習った子',.8,6,.5,.5),('6年の字を全部習った子',.8,6,1,1)]
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch()
        async def one(n,*a):
            p=await b.new_page();e=[];p.on('pageerror',lambda x:e.append(str(x)));await p.goto(U);r=await p.evaluate(JS,[*a,int(sys.argv[1]) if len(sys.argv)>1 else 11,int(sys.argv[2]) if len(sys.argv)>2 else 0]);await p.close()
            print(f"■{n}\n  もぐる {r['runs']}回（層ごと {r['by']}） 書く {r['tot']}回 {r['cnt']} 字の種類 {r['kinds']} 最後のランク {r['rank']}年 ぬしの失敗 {r['fail']}\n  手本なしで1回は書けた % {r['p1']}\n  日をあけて2回書けた %  {r['p2']}",*e,flush=True)
        await asyncio.gather(*[one(*c) for c in CASES]);await b.close()
asyncio.run(main())
