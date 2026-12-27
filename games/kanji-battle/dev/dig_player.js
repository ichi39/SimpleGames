/* test_dig.py の 自動の遊び手。INIT(L): L そうめの はじめから（0 なら、いちばん さいしょ）。じは かかず、できばえは くじ引き　STEP: 1手 すすめる
   ぬしの へやは、いけば かったことに する（ぬしは test_nushi.py） */
window.INIT=(L=0,spd=30)=>{const know=c=>{c.rank=Math.min(4,2+(c.layer>>1));c.st0=2;for(let g=1;g<=Math.min(6,2+Math.ceil(c.layer*.7));g++)setKnown(c,BYG[g],true)},c={name:'ホリ',color:2,rank:1,m:{},layer:L,kn:''};DB.chars[0]=c;know(c);const D=digInit(c);window.R0=D.runs;window.CELL=[];window.HS=[];
 if(L){D.runs=40*L;D.seen.meet=1;STORY.filter(s=>s.L<=L).forEach((s,i)=>D.seen[s.id]=i+1);upTo(4).slice(0,L*93).forEach(k=>c.m[k]={n:2,v:1,d:1});D.coin=20;D.ask=D.scr=D.runs;D.x={b:{},rq:[],lamp:L>1?3:2,pick:2+L,helm:L>1?3:2,hv:{},g:{board:1,shelf:1,desk:1},w:null,ws:{},lv:L,nw:1,nk:1,no:1,let:1,bag:L>3?2:L>1?1:0};QS.forEach(q=>{if(q.L<L)D.x.b[q.b]=1});C=c;P=D.x;hvB();P.w=gen(L)}
 window.pvSmp0=k=>inkEnc(refPts(k).map(s=>s.map(([x,y])=>[x*360/109,y*360/109])));const st=setTimeout;window.setTimeout=(f,t,...a)=>st(f,(t||0)/spd,...a);sceneWrite=async(c,k)=>{inkOf(c).w[k]=pvSmp0(k)};recapScreen=async()=>{};glowWall=async()=>{};askLearned=(c,k,n)=>n();
 writeOne=async t=>{await sleep(120);const l=upTo(goalOf(c)).filter(k=>isKnown(c,k)&&kstat(c.m,k)<2),k=l[Math.floor(Math.random()*l.length)];if(k&&Math.random()<.42){c.m[k]={n:1,v:1,d:1};layK(c).k+=k}const D=c.dig;D.rec=(D.rec||[]).concat('山').slice(-8);const e=Math.random();return{p:fT(t,e<.2?1:e<.4?2:3),ok:1}};
 scribeJob=async ch=>{kakuQ.dn=1;digInit(ch).coin+=kakuQ.p;xBoard()};const go=()=>{window.NU=1;c.layer++;c.gq=null;know(c);const D=c.dig;D.examAt=D.runs;if(c.layer===6)STORY.filter(s=>/^(z|fin|sp|f9)/.test(s.id)).forEach((s,i)=>D.seen[s.id]=900+i);save();digHub(c)};nushiRoom=async()=>go();digHub(c)};
window.STEP=()=>{const q=s=>document.querySelector(s),c=e=>{e.click();return 1};let b;const tag=()=>` @${wL()+1}そう${CD().runs-(window.R0||0)}`;
  if(q('#sSk')){c(q('#sSk'));return'story'}
  if(b=q('#rB')||q('#alOK')||q('.ask .btn.big')){c(b);return'gate'}
  if(q('.sheet')){if(b=q('#nB')){c(b);return''}if(b=q('#rG:not(:disabled)')){const n=q('.sheet h2').textContent;c(b);return'fix '+n+tag()}if(b=q('.sheet [data-q]:not(:disabled)')||q('.sheet .btn[data-k]')){const z=P.rq[+(b.dataset.q||b.dataset.k)];(window.RD=window.RD||{})[z.t]=(RD[z.t]||0)+1;c(b);return'req'}if(b=q('#vN')){const n=q('.sheet h2').textContent;c(b);return'quest '+n+tag()}for(const k of['lamp','pick','helm'])if(b=q(`.sheet [data-t="${k}"]:not(:disabled)`)){c(b);return'up '+k+P[k]+tag()}if(b=q('.sheet [data-s]:not(:disabled)')){c(b);return'up shop'+tag()}if(!qAll().length&&(b=q('.sheet [data-u]:not(:disabled)'))){const n=QS[+b.dataset.u].n;c(b);return'up '+n+tag()}
   if(b=q('.sheet [data-l]')&&window.GO!==undefined&&q(`.sheet [data-l="${GO}"]`)){window.GO=undefined;c(b);return'goto '+tag()}c(q('#sX'));return''}
  if(q('#vc')){if(bOn(0)&&!q('#hbO .hsp'))return'';const vq=q('#vQ');if(vq.style.display!=='none'&&/なおす/.test(vq.textContent)){c(vq);return''}if(b=q('#v_kaji.gl')||q('#v_shop.gl')||q('#v_iti.gl')){c(b);return''}
   if(!qAll().length)for(const z of QS)if(bOn(z.b)===1&&enough(UP[z.id])&&z.L===wL()){c(q('#v_'+z.id));return''}
   window.V=CD().runs;c(q('#vB'));return''}
  if(q('#gD')){if(window.LV!==C.layer){window.LV=C.layer;window.R0=CD().runs}const D=CD();
   if(window.V!==D.runs){c(q('#gV'));return''}
   if(D.runs===(window.STOP||1e9))return'end';
   for(const[k,i]of[['board','#gB'],['desk','#gW'],['shelf','#gS'],['room','#gR']])if(!P.g[k]&&q(i)&&enough(GR[k].c)&&(k!=='board'||bOn(0))){c(q(i));return''}
   for(const z of P.rq)if(z.t==='pol'&&!rqOK(z)&&D.gems[z.k].k>0){D.gems[z.k].k--;D.gems[z.k].p++}
   if(P.g.board&&P.rq.some(z=>rqOK(z)||z.t==='kaku')){c(q('#gB'));return''}
   if(P.g.desk&&D.box.length){window.SQ=(window.SQ||0)+1;const z=D.box.shift(),r=rollContent(D,z);addGem(D,r.m);learn(C,z.k);if(r.m.r)window.RR=(window.RR||0)+1;return'seal'}
   if((b=q('#gE'))&&b.classList.contains('gl')&&(window.MINR||0)<=D.runs-R0&&!QS.some(z=>z.L===P.lv&&!bOn(z.b))){(window.RUNS=window.RUNS||[]).push(D.runs-R0);c(b);return'nushi'+tag()}
   if(D.runs-R0>(window.MAXR||45))return'end';
   if(q('#gN')){c(q('#gN'));c(q('#hY'));window.NH=(window.NH||0)+1;return'newhole'}c(q('#gD'));return'dive'}
  if(!q('#xu')||busy)return'';
  if(!oil||P.w.well&&P.hv.ido){(window.HS=window.HS||[]).push(gotN());goHome();return'home'}
  const w=P.w,air=[...vis.air].map(s=>s.split(',').map(Number)),adj=(x,y)=>NB.some(([u,v])=>vis.air.has((x+u)+','+(y+v)));
  const R=wL()===3&&!P.hv.kou&&nearT('R');if(R&&hero.t[0]===R[0]&&hero.t[1]===R[1]+1){const o=air.find(a=>a[0]!==R[0]);if(o){tapG(...o);return'aside'}}
  for(let y=0;y<w.H;y++)for(let x=0;x<w.W;x++)if('AT'.includes(getT(w,x,y))&&vis.V.has(x+','+y)&&adj(x,y)){tapG(x,y);return'take'}
  const Q=qHere(),mk=Q&&!P.hv[Q.id]&&mkOf(Q),ex=mk&&exHere().includes(Q.id)&&exC(Q.id),hq=P.rq.find(z=>hereQ(z)&&!z.ok),open=t=>t.filter(c=>getT(w,...c)!=='.');let tg=null;
  if(ex)tg=open(ex);else if(mk&&Q.id==='kou'){tg=[];for(let y=R[1]+1;y<w.ct[1];y++)tg.push([R[0],y]);tg=open(tg)}else if(mk)tg=[mk.slice(0,2)];else if(hq)tg=hq.t==='room'?open(roomC(hq)):[hq.at];
  else{for(let y=0;y<w.H&&!tg;y++)for(let x=0;x<w.W;x++)if(getT(w,x,y)==='T'&&window.TZT)tg=[[x,y]];if(!tg&&w.nd&&!P.nd&&wL()===P.lv)tg=[[w.nd[0]+1,w.nd[1]-1]];const lk=lackOf().map(z=>z[0]).filter(k=>(+k[1]||0)===wL());if(!tg&&lk.length){tg=[];for(let y=0;y<w.H;y++)for(let x=0;x<w.W;x++)if(lk.includes(ik(getT(w,x,y))))tg.push([x,y])}}
  if(tg&&!tg.length)tg=null;let bst=null;const D=a=>Math.min(...tg.map(c=>Math.abs(c[0]-a[0])+Math.abs(c[1]-a[1])));
  air.forEach(([x,y])=>{if(y<2)return;NB.forEach(([u,v])=>{if(getT(w,x+u,y+v)==='.')return;const l=lineOf(x+u,y+v,u,v);if(!l.length)return;const r=reach(l,fT(2,3)),e=r.sq.filter(z=>z[1]==='l').map(z=>z[0]),z=e.length?e[e.length-1]:l[0];let sc=r.all.filter(c=>vis.V.has(c+'')&&ORE.includes(getT(w,...c))).length*(gotN()>=cap()?.2:1.2)+r.m*.2+Math.random()*1.5+(r.all.some(c=>vis.V.has(c+'')&&('qL'.includes(getT(w,...c))||NB.some(([a,b])=>'qL'.includes(getT(w,c[0]+a,c[1]+b)))))?2.5:0);
    if(tg){sc-=D(z)*1.1;sc+=r.all.filter(c=>D(c)===0).length*5}else sc+=z[1]*.1;if(!r.m)sc-=3;if(!bst||sc>bst.sc)bst={sc,x:x+u,y:y+v}})});
  if(!bst)return'stuck';tapG(bst.x,bst.y);const t=1+Math.floor(Math.random()*3),d=q(`[data-t="${t}"]`);if(d){(window.CELL=window.CELL||[]).push(sel.r[t].m);c(d)}else return'nodig '+getT(w,bst.x,bst.y);return''};
/* おわるまで すすめる。かわった できごとを ならべて かえす */
window.RUNALL=async ms=>{const o=[],t0=performance.now(),raw=window.requestAnimationFrame;let last=t0;while(performance.now()-t0<ms){const r=STEP()||'';if(r)last=performance.now();if(performance.now()-last>6000){o.push('とまった');break}if(/fix|up|quest|stuck|end|nushi|nodig|goto/.test(r))o.push(r);if(/^(nushi|end)/.test(r))break;await new Promise(f=>raw(f))}return o};
0;
