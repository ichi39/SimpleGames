/* test_dig.py の 自動の遊び手。INIT: はじめの じゅんび（じは かかず、できばえは くじ引き）　STEP: 1手 すすめる */
window.INIT=()=>{const c={name:'ホリ',color:2,rank:1,m:{},layer:0,kn:BYG[1].join('')};DB.chars[0]=c;digInit(c);window.TD=0;window.pvSmp0=k=>inkEnc(refPts(k).map(s=>s.map(([x,y])=>[x*360/109,y*360/109])));const st=setTimeout;window.setTimeout=(f,t,...a)=>st(f,(t||0)/14,...a);sceneWrite=async(c,k)=>{inkOf(c).w[k]=pvSmp0(k)};recapScreen=async()=>{};askLearned=(c,k,n)=>n();writeOne=async t=>{await sleep(120);const k=BYG[1].find(k=>!c.m[k]);if(k&&Math.random()<.75){c.m[k]={n:1,v:1,d:1};const y=layK(c);if(!y.k.includes(k))y.k+=k}const D=c.dig;D.rec=(D.rec||[]).concat('山').slice(-8);const e=Math.random();return{p:fT(t,e<.2?1:e<.4?2:3),ok:1}};scribeJob=async(ch,j)=>{kakuQ.dn=1;digInit(ch).coin+=12;jobBoard(ch)};digHub(c)};
window.STEP=()=>{const q=s=>document.querySelector(s),c=e=>{e.click();return 1};let b;
  if(q('.stile2')){}if(q('#sSk')){c(q('#sSk'));return'story'}
  if(b=q('#rB')||q('#alOK')||q('.ask .btn.big')){c(b);return'gate'}if(q('.xsay')){c(q('.xsay button'));return'T'}
  if(q('.sheet')){if(b=q('#nB')){c(b);return'note @'+CD().runs}if(b=q('#rG:not(:disabled)')){const n=q('.sheet h2').textContent;c(b);return'fix '+n+' @'+CD().runs}if(b=q('.sheet [data-q]:not(:disabled)')||q('.sheet .btn[data-k]')){const z=P.rq[+(b.dataset.q||b.dataset.k)];(window.RD=window.RD||[]).push(z.t);c(b);return'req'}if(b=q('#vN')){c(b);return'quest '+bCnt()+' @'+CD().runs}for(const k of['lamp','pick','helm'])if(b=q(`.sheet [data-t="${k}"]:not(:disabled)`)){c(b);return'up '+k+P[k]+' @'+CD().runs}if(b=q('.sheet [data-s]:not(:disabled)')){c(b);return'up shop @'+CD().runs}if(bOn(2)&&(b=q('.sheet [data-u]:not(:disabled)'))){c(b);return'up bld'+b.dataset.u+' @'+CD().runs}c(q('#sX'));return''}
  if(q('#vc')){if(bOn(0)&&!q('#hbO .hsp'))return'';const vq=q('#vQ');if(vq.style.display!=='none'&&/なおす/.test(vq.textContent)){c(vq);return'fixing'}if(b=q('#v_kaji.gl')||q('#v_shop.gl')){c(b);return''}
   if(bOn(2))for(const z of QS)if(!bOn(z.b)>1&&enough(UP[z.id])){c(q('#v_'+z.id));return''}
   window.V=CD().runs;c(q('#vB'));return'vill'}
  if(q('#gD')){if(window.V!==CD().runs){c(q('#gV'));return''}
   for(const[k,i]of[['board','#gB'],['desk','#gW'],['shelf','#gS']])if(!P.g[k]&&enough(GR[k].c)&&(k!=='board'||bOn(0))){c(q(i));return''}
   if(P.g.board&&P.rq.some(z=>rqOK(z)||z.t==='kaku')){c(q('#gB'));return''}
   if(P.g.desk&&CD().box.length){window.SQ=(window.SQ||0)+1;CD().box=CD().box.slice(1);IV.K;addGem(CD(),gemOf(Math.random()<.4?'kokuyo':'oudo'));return'seal'}
   if(CD().runs>=22&&bOn(2)||CD().runs>=40||nushiInfo(C).ready&&bOn(2)>1&&P.nd)return'end';if(q('#gN')){c(q('#gN'));c(q('#hY'));window.NH=(window.NH||0)+1;return'dive'}c(q('#gD'));return'dive'}
  if(!window.PP){window.PP=1;const f=rqPay;rqPay=i=>{if(P.rq[i].t!=='get'&&P.rq[i].t!=='kaku')(window.PD=window.PD||[]).push(P.rq[i].t);f(i)}}if(P.nd&&!window.DT)window.DT=CD().runs;
  if(!q('#xu')||busy)return'';
  if(!oil||P.w.well&&P.hv.ido){(window.HS=window.HS||[]).push(gotN()+(bOn(2)?'b':P.w.well?'w':''));goHome();return'home'}
  let bst=null;const Q=qNow(),mk=Q&&!P.hv[Q.id]?P.w.mk[Q.id]:null;if(mk&&Q.id==='kaji'){for(const[u,v]of NB)if(vis.air.has((mk[0]+u)+','+(mk[1]+v))){tapG(...mk);return'anvil'}}
  const need=mk&&Q.id==='pan'?clayC():null;
  const hq=P.rq.find(z=>inHole(z)&&!z.ok),tg=mk?null:hq?hq.t==='room'?roomC(hq).filter(c=>getT(P.w,...c)!=='.'):[hq.at]:!P.nd&&bOn(2)?[[P.w.nd[0]+1,P.w.nd[1]-1]]:null;vis.air.forEach(s=>{const[x,y]=s.split(',').map(Number);if(y<2)return;NB.forEach(([u,v])=>{if(getT(P.w,x+u,y+v)==='.')return;const l=lineOf(x+u,y+v,u,v);if(!l.length)return;const R=[1,2,3].map(i=>reach(l,XP[i]).n),e=l.slice(0,Math.max(1,R[2])),z=e[e.length-1];let sc=e.filter(c=>vis.V.has(c+'')&&ORE.includes(getT(P.w,...c))).length*1.5+R[2]*.3+Math.random()*1.5;
    if(mk){const D=a=>need?Math.min(...need.filter(c=>getT(P.w,...c)!=='.').map(c=>Math.abs(c[0]-a[0])+Math.abs(c[1]-a[1]))):Math.abs(mk[0]-a[0])+Math.abs(mk[1]-a[1]);sc-=D(z)*.9;if(e.some(c=>D(c)===0))sc+=9}else if(tg){const D=a=>Math.min(...tg.map(c=>Math.abs(c[0]-a[0])+Math.abs(c[1]-a[1])));sc-=D(z)*.9;sc+=e.filter(c=>D(c)===0).length*4}else sc+=z[1]*.1;if(!R[2])sc-=3;if(!bst||sc>bst.sc)bst={sc,x:x+u,y:y+v}})});
  if(!bst)return'stuck';tapG(bst.x,bst.y);const t=1+Math.floor(Math.random()*3);window.LP=t;const d=q(`[data-t="${t}"]`);if(d){if(!window.SH&&CD().runs>1){window.SH=1;return'pw'}c(d)}return''};
0;
