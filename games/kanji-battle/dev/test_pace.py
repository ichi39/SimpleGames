"""字のペース: 本物の出題とぬしの条件だけを、画面なしで回す。ぬしの手前で足踏みしないか、てほんちょうのページが途切れずにうまるか（建物と道具のペースは test_dig.py）"""
from paths import *
import asyncio
from playwright.async_api import async_playwright
JS=r"""([KID,RANK,FR,N])=>{const med=a=>a.slice().sort((x,y)=>x-y)[a.length>>1],out=[];
 for(let q=0;q<N;q++){
  const ch={name:'x',color:1,rank:RANK,m:{},layer:0,kn:''};DB.chars[0]=ch;for(let g=1;g<=RANK;g++)setKnown(ch,g<RANK?BYG[g]:BYG[g].slice(0,Math.round(BYG[g].length*FR)),true);
  const D=digInit(ch),kid={},pg=[];let t10=null;
  while(D.runs<200){
   const NI=nushiInfo(ch);if(NI.need<=10&&t10===null)t10=D.runs;if(NI.ready)break;
   const used=new Set(),oil=RANK>1?4:D.runs<14?2:D.runs<18?3:4;   // ランタン: test_dig.py で 1層の 13〜16回めに つよく なる
   for(let i=0;i<oil;i++){const cs=digCards(ch,used);if(!cs.length)break;const c=cs[Math.floor(Math.random()*cs.length)],k=c.k;
     used.add(k);if(kid[k]===undefined)kid[k]=KID;const win=Math.random()<kid[k],re=!win&&Math.random()<.7;kid[k]=Math.min(.97,kid[k]+.13);D.rec=(D.rec||[]).filter(x=>x!==k).concat(k).slice(-8);
     recordFull(ch.m,k,{first:win?{raw:95,acc:.95,order:1,used:false}:{raw:55,acc:.6,order:1,used:true},raw:win||re?95:55,acc:win||re?.95:.6,order:1,used:false,grade:win||re?'good':'miss',rw:!win,orderOK:true})}
   D.runs++;while(pg.length<Math.floor(pgOf(ch).length/PGN))pg.push(D.runs)}
  out.push([D.runs,D.runs-t10,pg[0]||200,pg.length?Math.max(...pg.map((v,i)=>v-(pg[i-1]||0))):200])}
 return[0,1,2,3].map(i=>med(out.map(o=>o[i])))}"""
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();p=await b.new_page();bad=[];p.on('pageerror',lambda e:bad.append(str(e)));await p.goto(U)
        for kid,rank,fr in [(.65,1,1),(.9,1,1),(.8,3,.5),(.85,6,1)]:
            n,t,p1,pm=await p.evaluate(JS,[kid,rank,fr,30]);print(f'はじめに書ける割合{kid} {rank}年 習った{fr}: ぬしまで{n}回、最後の10字{t}回、てほんちょうの1ページめ {p1}回め、ページの間は 最長{pm}回')
            if n>60 or t>9 or p1>16 or pm>18:bad.append([kid,rank,n,t,p1,pm])
        print('ERR');print(bad);await b.close()
asyncio.run(main())
