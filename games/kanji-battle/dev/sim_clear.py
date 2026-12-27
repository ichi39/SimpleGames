"""エンディングまでに書く字の数と、学年ごとに書けるようになる割合の試算（テストではない）。画面なしで、本物の出題（digCards）、ふういんの石（sealN・pickSeal）、ぬしの条件（nushiInfo）と問題（examQs…）、記録（recordFull）を通しで回す。
仮定: 1日5回もぐる。始めた学年までの習った字を、初めて手本なしで書ける割合は 1・2年.7、3年から.75、5年から.8。習っていない字は 0 で、ふういんの石で形を見て書いたあとは AFT。書くたびに +0.13（上限 0.97）。失敗したら 7割は書き直す。石は出た数の65%を拾って（test_dig.py）、全部開ける。
子どもで測った値ではない。引数: 試す回数（なければ3）"""
from paths import *
import asyncio,sys
from playwright.async_api import async_playwright
JS=r"""([RANK,FR,SHT,AFT,N])=>{const med=a=>a.slice().sort((x,y)=>x-y)[a.length>>1],KID=RANK>4?.8:RANK>2?.75:.7,out=[],now0=Date.now();let day=0;Date.now=()=>now0+day*864e5;
 for(let q=0;q<N;q++){day=0;const ch={name:'x',color:1,rank:RANK,st0:RANK,sht:SHT,m:{},layer:0,kn:''};DB.chars[0]=ch;for(let g=1;g<=RANK;g++)setKnown(ch,g<RANK?BYG[g]:BYG[g].slice(0,Math.round(BYG[g].length*FR)),true);
  const D=digInit(ch),kid={},by=[],c={dig:0,re:0,nw:0,old:0,kaku:0,nushi:0};let last=0,fail=0,ex=-9,kr=0,n1=0,o1=0;
  const wr=(k,to,must)=>{if(kid[k]===undefined)kid[k]=KID;let ok=Math.random()<kid[k];const f=ok;if(to==='dig'){n1++;f&&o1++}c[to]++;kid[k]=Math.min(.97,kid[k]+.13);let n=0;while(!ok&&to!=='nushi'&&(must||n<1)&&(must||Math.random()<.7)){c.re++;n++;ok=Math.random()<.8}
   recordFull(ch.m,k,{first:f?{raw:95,acc:.95,order:1,used:false}:{raw:55,acc:.6,order:1,used:true},raw:ok?95:55,acc:ok?.95:.6,order:1,used:false,grade:ok?'good':'miss',rw:!f,orderOK:true});return f};
  while(ch.layer<6&&D.runs<1500){const L=ch.layer,here=D.runs-last,NI=nushiInfo(ch);
   if(NI.ready&&here>=6&&D.runs-ex>=2){const qs=NI.long?examQsLong(ch):examQsPart(ch);let ok=0,ng=0;for(const k of qs){if(ok>=EXAM_PASS||ng>EXAM_N-EXAM_PASS)break;wr(k,'nushi')?ok++:ng++}
    if(ok>=EXAM_PASS){by.push(here);last=D.runs;ch.layer++;ch.gq=null;continue}fail++;ex=D.runs}
   const used=new Set(),oil=L>2?5:L?4:here<14?2:here<18?3:4;
   for(let i=0;i<oil;i++){const cs=digCards(ch,used);if(!cs.length)break;const k=cs[Math.floor(Math.random()*cs.length)].k;used.add(k);wr(k,'dig');D.rec=(D.rec||[]).filter(x=>x!==k).concat(k).slice(-8)}
   D.runs++;if(D.runs>4)for(let n=sealN(ch),ex=new Set();n>0;n--){if(Math.random()>.65)continue;const k=pickSeal(ch,ex);if(!k)break;ex.add(k);if(isKnown(ch,k))wr(k,'old',1);else{c.nw++;recordFull(ch.m,k,{first:{raw:55,acc:.6,order:1,used:true},raw:95,acc:.95,order:1,used:true,grade:'good',rw:true,orderOK:true});learn(ch,k);kid[k]=AFT}}
   if(D.runs>7&&D.runs-kr>=5&&Math.random()<.5){const p=scribePool(ch);if(p.length>5){kr=D.runs;shuf(p).slice(0,3+Math.floor(Math.random()*4)).forEach(k=>wr(k,'kaku',1))}}
   rankTick(ch);day=Math.floor(D.runs/5)}
  const pc=f=>[1,2,3,4,5,6].map(g=>Math.round(BYG[g].filter(f).length/BYG[g].length*100));
  out.push({runs:D.runs,by,tot:Object.values(c).reduce((a,b)=>a+b)+12,c,fail,rank:ch.rank,r:o1/n1,tc:pc(k=>isKnown(ch,k)),p:pc(k=>kstat(ch.m,k)>=2)})}
 Date.now=()=>now0+performance.now();const M=f=>med(out.map(f)),six=[0,1,2,3,4,5];
 return`もぐる${M(o=>o.runs)}回 層${six.map(i=>M(o=>o.by[i]))} 書く${M(o=>o.tot)} ${Object.keys(out[0].c).map(k=>k+M(o=>o.c[k]))} 1回目${M(o=>o.r).toFixed(2)} ぬし失敗${M(o=>o.fail)} ランク${M(o=>o.rank)}\n   触れた%${six.map(i=>M(o=>o.tc[i]))} 書けた%${six.map(i=>M(o=>o.p[i]))}`}"""
CASES=[('小1 全部',1,1,0,.4),('小1 半分',1,.5,0,.4),('小2 全部',2,1,0,.4),('小2 全部、石のあと.2',2,1,0,.2),('小3 半分',3,.5,0,.4),('小3 全部',3,1,0,.4),('小4 全部',4,1,0,.4),('小5 全部',5,1,0,.4),('小6 半分',6,.5,0,.4),('小6 全部',6,1,0,.4),('短い 小1 半分',1,.5,1,.4),('短い 小3 全部',3,1,1,.4),('短い 小6 全部',6,1,1,.4)]
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();S=asyncio.Semaphore(4)
        async def one(n,*a):
            async with S:
                p=await b.new_page();e=[];p.on('pageerror',lambda x:e.append(str(x)));await p.goto(U);r=await p.evaluate(JS,[*a,int(sys.argv[1]) if len(sys.argv)>1 else 3]);await p.close();print('■'+n,r,*e,flush=True)
        await asyncio.gather(*[one(*c) for c in CASES]);await b.close()
asyncio.run(main())
