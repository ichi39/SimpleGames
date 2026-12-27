"""新しい穴へ移っても依頼が残るか。作りかけの部屋の引き継ぎと、確認画面"""
from paths import *
import asyncio,json
from playwright.async_api import async_playwright
RUN="""()=>{const R={bad:[]};QS.forEach(q=>{P.b[q.b]=1;P.hv[q.id]=1});P.lv=6;P.w=gen(0);
 for(let L=0;L<=6;L++){goL(L);let room=0,moved=0;
  for(let r=0;r<40;r++){P.rq=[{t:'find',i:r%RT.find.length,p:5},{t:'room',i:r%RT.room.length,p:5}];P.rq=P.rq.filter(rqPlace);const q=P.rq.find(z=>z.t==='room');if(!q||P.rq.length<2)continue;
   roomC(q).forEach(c=>setT(P.w,...c,'t'));const n=1+r%5,d=[0,1,2,5,4,3].slice(0,n);d.forEach(i=>setT(P.w,...roomC(q)[i],'.'));
   newHole();room++;if(P.rq.length!==2){R.bad.push(L+'層 依頼が消えた');continue}
   if(roomN(q)!==n){R.bad.push(L+'層 進み '+n+'→'+roomN(q));continue}moved++;
   lookAt();if(roomC(q).some(c=>vis.air.has(c+'')))R.bad.push(L+'層 入口とつながった');
   if(d.some(i=>getT(P.w,...roomC(q)[i])!=='.'))R.bad.push(L+'層 形がちがう');if(!rqReach(roomC(q)))R.bad.push(L+'層 掘って行けない');
   R.maxY=Math.max(R.maxY||0,q.at[1])}
  R[L]=moved+'/'+room;if(room<20)R.bad.push(L+'層 試せた数が少ない')}
 return R}"""
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();p=await b.new_page(viewport={'width':320,'height':568},device_scale_factor=2);bad=[];p.on('pageerror',lambda x:bad.append(str(x)))
        await p.goto(U);await p.wait_for_timeout(400)
        await p.evaluate("()=>{const c={name:'テ',color:1,rank:2,m:{},layer:0,kn:''};DB.chars[0]=c;digInit(c);C=c;c.dig.runs=9;c.dig.seen=Object.fromEntries(STORY.map((s,i)=>[s.id,i+1]));xIn(c)}")
        r=await p.evaluate(RUN);bad+=r.pop('bad');print(r)
        # 画面: 石を減らして、確認画面を出す
        await p.evaluate("""()=>{goL(0);P.lv=0;P.g={board:1,shelf:1,desk:1,room:1};P.w=gen(0);P.rq=[{t:'find',i:0,p:7},{t:'room',i:0,p:8}].filter(rqPlace);P.rq.push({t:'get',i:0,n:3,p:7});
          roomC(P.rq[1]).slice(0,4).forEach(c=>setT(P.w,...c,'.'));P.w.g=P.w.g.map(l=>l.replace(/[wcyni]/g,'t'));P.w.nh=0;P.rt=C.dig.runs;guild()}""")
        await p.wait_for_selector('.sheet');await p.wait_for_timeout(300);await p.screenshot(path=OUT+'/hole0.png');await p.click('#sX')
        await p.click('#gN');await p.wait_for_selector('#hY');await p.wait_for_timeout(300);await p.screenshot(path=OUT+'/hole1.png')
        t=await p.inner_text('.sheet')
        if 'あたらしい あなでも できるよ' not in t or '4/6' not in t:bad.append('確認画面: '+t)
        await p.click('#hY');await p.wait_for_selector('#xc');await p.wait_for_timeout(700)
        n=await p.evaluate("()=>[P.rq.length,roomN(P.rq[1])]")
        if n!=[3,4]:bad.append(f'移ったあと {n}')
        await p.evaluate("()=>{const q=P.rq[1];cam.drag=1;cam.x=q.at[0]*TS-70;cam.y=q.at[1]*TS-90;G.clamp()}");await p.wait_for_timeout(300);await p.screenshot(path=OUT+'/hole2.png')
        print(bad);await b.close()
asyncio.run(main())
