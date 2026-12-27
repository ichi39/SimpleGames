/* 作った きょくを ぜんぶ 鳴らせる 音源（KBM）。きょくの 一覧は README.md。音声ファイルは つかわず、がっきの おとを はじめに つくって（BANK）ならす。
   がくふ: きょく = {bpm, ch: 和音（| で しょうせつ、, で はんぶん）, parts}
   part: {i:がっき, v:おおきさ, m:'C5:2 E5 -:1 |…'（メロディ。:は はくの かず、#は その じが よめるまで ならない）}
      または {i, v, p:'0 . 2 3'（和音の おとを したから かぞえた ばんごう。b=ベース f=5ど x=ぜんぶ . =やすみ）, lo:いちばん ひくい おと}
      または {i:だがっき, h:'x . o .'}
   at: むらの ふっこう（0〜1）が これ いじょうで はいる　bl: その たてものを なおすと はいる　on: 4しょうせつごとの あり・なし　pre: はじまりの ぶぶんから ならす */
const KBM=(()=>{
const SCORE={},SR=32000,f2=n=>440*Math.pow(2,(n-69)/12);let ctx=null,out=null,room=null,cave=null,mk=null;
/* ---------- がっき ---------- */
const buf=(sec,f)=>{const n=Math.floor(sec*SR),a=new Float32Array(n);f(a,n);return a};
let sd=7;const rnd=()=>(sd=(sd*1103515245+12345)&0x7fffffff)/0x3fffffff-1;
/* たたく がっき: [ばいおん, おおきさ, へる はやさ] を たす */
const hit=(P,sec,click=0,ck=.004)=>f=>buf(sec,(a,n)=>{for(const[r,v,d]of P){const w=2*Math.PI*f*r/SR;if(f*r>SR*.45)continue;const k=Math.exp(-d/SR),c=2*Math.cos(w);let y1=-Math.sin(w),y2=-Math.sin(2*w),e=v;for(let i=0;i<n;i++){const y=c*y1-y2;y2=y1;y1=y;a[i]+=y*e;e*=k}}
  let l=0;if(click)for(let i=0;i<ck*SR*6;i++){l+=(rnd()-l)*.4;a[i]+=l*click*Math.exp(-i/(ck*SR))}for(let i=0;i<48;i++)a[i]*=i/48;for(let i=0;i<800;i++)a[n-1-i]*=i/800});
/* はじく がっき: ps=はじく ところ, tl=たかい ばいおんの へりかた, d=へる はやさ, sl=たかい ばいおんほど はやく へる, bend=はじめの おとの ゆれ */
const pluck=(sec,ps,tl,d,sl,click,bend=0)=>f=>{const P=[],fd=Math.pow(f/330,.4);for(let n=1;n<=26;n++)P.push([n*Math.sqrt(1+8e-5*n*n),Math.abs(Math.sin(n*Math.PI*ps))/Math.pow(n,tl),d*fd*(1+(n-1)*sl)]);const a=hit(P,sec,click,.003)(f);let k=.01;a.forEach(v=>k=Math.max(k,Math.abs(v)));const s=a.slice(),N=a.length;let p=0;for(let i=0;i<N;i++){const q=p|0;a[i]=q<N-1?(s[q]+(s[q+1]-s[q])*(p-q))*.8/k:0;p+=1+bend*Math.exp(-i/(SR*.03))}return a};
/* のばす がっき: H=ばいおん, at=たちあがり, de=こえの かず（ずれ）, vb=ゆれ, br=いき */
const sus=(sec,H,at,de,vb,br,sc=0)=>f=>buf(sec,(a,n)=>{const W=2048,T=new Float32Array(W+1);H.forEach((v,j)=>{if(v&&f*(j+1)<SR*.42)for(let i=0;i<=W;i++)T[i]+=v*Math.sin(2*Math.PI*i*(j+1)/W)});
  const V=de?[-de,0,de*.9]:[0];V.forEach((c,q)=>{let p=q*311;const s=f*Math.pow(2,c/1200)*W/SR,vf=(4.6+q*.37)*2*Math.PI/SR;for(let i=0;i<n;i++){const t=i/SR,m=1+vb*Math.min(1,Math.max(0,(t-.35)/.6))*Math.sin(i*vf+q)-sc*Math.exp(-t/.05);p+=s*m;if(p>=W)p-=W;const k=p|0;a[i]+=(T[k]+(T[k+1]-T[k])*(p-k))/V.length}});
  let l=0,b=0;for(let i=0;i<n;i++){if(br){const x=rnd(),w=2*Math.sin(Math.PI*Math.min(f*2,5000)/SR);l+=w*b;const h=x-l-.5*b;b+=w*h;a[i]=a[i]*(1+.05*x)+b*br*(.35+Math.exp(-i/(SR*.06)))}a[i]*=1-Math.exp(-i/(SR*at))}});
const h1=(n,p)=>Array.from({length:n},(_,i)=>1/Math.pow(i+1,p));
/* ピコピコ: d=デューティ（四角の はば）, de=へる はやさ, su=のこる おおきさ */
const env=(g,de,su)=>f=>{const a=g(f);for(let i=0;i<a.length;i++)a[i]*=(su+(1-su)*Math.exp(-i/SR*de))*Math.min(1,(a.length-i)/900);return a};
const chip=(sec,d,de,su,vb=.0025)=>env(sus(sec,Array.from({length:28},(_,i)=>Math.sin((i+1)*Math.PI*d)/(i+1)*1.1/(1+Math.pow((i+1)/11,2))),.0015,0,vb,0),de,su),tria=(sec,de=0,vb=0)=>env(sus(sec,[1,0,-1/9,0,1/25,0,-1/49,0,1/81],.002,0,vb,0),de,0+(de?0:1));
const I={   // [つくりかた, はじめからの ながさで とめるか（のばす がっき=1）, おおきさ]
 mbox:[hit([[1,.62,2.1],[1.003,.2,1.7],[2,.12,4],[4.02,.16,9],[6.3,.1,17]],3,.04),0,.55],
 piano:[f=>{const b=Math.min(1,Math.pow(330/f,.35));return hit([[1,.55,1.3],[1.0016,.25,1],[2.001,.3*b,2],[3.004,.15*b,2.9],[4.01,.08*b,4],[5.02,.05*b,5.5],[6.04,.025*b,7]].map(([r,v,d])=>[r,v,d*Math.pow(f/260,.5)]),4,.05,.008)(f)},0,.6],
 harp:[pluck(3,.4,1.5,1.5,.3,.1),0,.6],pizz:[pluck(.8,.3,1.5,8,.45,.2),0,.8],
 bass:[hit([[1,.8,2.6],[2,.28,4.5],[3,.1,8]],2,.08,.006),0,.8],
 mari:[hit([[1,.8,4.4],[3.93,.2,15],[9.2,.06,34]],1.4,.14,.003),0,.7],kali:[hit([[1,.7,2.9],[1.004,.12,2.4],[2,.07,6],[5.4,.12,19],[8.2,.03,30]],2.2,.16,.004),0,.65],
 stone:[hit([[1,.6,5.5],[2.76,.3,11],[5.4,.14,22]],1.1,.1,.002),0,.6],glass:[hit([[1,.6,1.8],[2.32,.12,3.2],[4.25,.13,6]],3,.02),0,.5],bell:[hit([[1,.5,1.1],[2.01,.3,1.6],[2.98,.17,2.4],[4.6,.1,4],[.5,.2,.9]],4,.03),0,.45],
 str:[sus(6,h1(14,1.5),.16,9,.0035,0),1,.5],cello:[sus(6,[1,.7,.55,.3,.26,.16,.1,.07],.07,5,.004,.03),1,.45],pad:[sus(6,[1,.28,.12,.04],.5,8,.002,0),1,.5],
 reed:[sus(5,[1,.06,.42,.05,.2,.03,.08],.025,0,.0025,.03),1,.42],bsn:[sus(3,[.6,1,.75,.4,.25,.15,.1,.05],.018,0,.002,.02),1,.4],flute:[sus(5,[1,.22,.09,.02],.035,0,.0045,.1),1,.5],whis:[sus(5,[1,.03],.03,0,.006,.07,.02),1,.42]};
Object.assign(I,{
 /* ピコピコ版: ファミコン風の 四角い なみ（かどを すこし 丸めて ある） */
 p25:[chip(3,.25,1.6,.35),0,.42],p50:[chip(3,.5,.7,.6,.004),1,.36],p12:[chip(3,.125,2.2,.3),1,.5],pk:[chip(.7,.25,7,0),0,.42],pk12:[chip(1.2,.125,4.5,0),0,.55],tri:[tria(3),1,.62],trd:[tria(3,1.5,.0045),0,.62],sq:[sus(5,[1,0,.2,0,.06],.12,4,.002,0),1,.36],
 /* ウッドベース版: ちいさな スピーカーでも きこえるように、2〜5ばいの おとを つよめに いれて ある */
 ub:[f=>hit([[1,.62,2],[2,.5,2.7],[3,.3,3.9],[4,.17,5.4],[5,.1,7.5],[6.03,.05,10]].map(([r,v,d])=>[r,v,d*Math.pow(f/90,.35)]),2.2,.3,.006)(f),0,.8],
 pom:[f=>hit([[1,.75,4.2],[2,.32,6.5],[3,.17,10],[4,.07,15],[5,.04,20]].map(([r,v,d])=>[r,v,d*Math.pow(f/220,.3)]),1.4,.32,.005)(f),0,.8],
 gtr:[pluck(1.1,.24,1.35,5,.3,.18),0,.72],vib:[hit([[1,.7,1.7],[4,.16,5],[9.9,.03,14]],2.6,.03),0,.5]});
/* C案: 琴、三味線、尺八 */
Object.assign(I,{koto:[pluck(3.2,.14,.95,1.5,.2,.35,.008),0,1.05],
 sham:[pluck(1,.08,.7,6,.12,.8,.006),0,1.1],
 shaku:[sus(6,[1,.3,.16,.05,.02],.06,0,.0075,.6,.028),1,.23]});
const nz=(sec,f)=>()=>buf(sec,(a,n)=>{for(let i=0;i<n;i++)a[i]=f(i/SR,i)});
const bp=(fc,q)=>{let l=0,b=0;const w=2*Math.sin(Math.PI*fc/SR);return x=>{l+=w*b;const h=x-l-q*b;b+=w*h;return b}};
const drum=(f0,f1,k,d,v,ns)=>()=>{let p=0;const B=bp(900,.8);return buf(d*4,(a,n)=>{for(let i=0;i<n;i++){const t=i/SR;p+=2*Math.PI*(f1+(f0-f1)*Math.exp(-t/k))/SR;a[i]=(Math.sin(p)*v*Math.exp(-t/d)+B(rnd())*ns*Math.exp(-t/.018))*Math.min(1,i/40)*Math.min(1,(n-i)/900)}})};
const met=(P,sec,ns)=>()=>hit(P.map(([r,v,d])=>[r,v,d]),sec,ns,.002)(1);
const D={
 kick:[drum(120,52,.03,.14,.8,.15),.7],pon:[drum(260,150,.02,.12,.7,.2),.5],taiko:[drum(130,62,.05,.3,.9,.35),.8],
 shk:[()=>{const B=bp(6500,.9);return nz(.12,t=>B(rnd())*Math.min(1,t/.02)*Math.exp(-t/.028))()},.4],brush:[()=>{const B=bp(3200,1);return nz(.3,t=>B(rnd())*Math.min(1,t/.05)*Math.exp(-t/.07))()},.3],
 clap:[()=>{const B=bp(1500,.6);return nz(.2,t=>B(rnd())*((t<.03?Math.exp(-(t%.011)/.003):0)+Math.exp(-Math.max(0,t-.03)/.035)*(t>.03)))()},.5],
 snr:[()=>{const B=bp(2200,1),q=drum(230,180,.01,.05,.4,0)();return nz(.2,(t,i)=>B(rnd())*.55*Math.exp(-t/.05)+(q[i]||0))()},.45],hat:[()=>{let x=0;return nz(.06,t=>{const r=rnd(),y=r-x;x=r;return y*.4*Math.exp(-t/.012)})()},.3],
 wood:[met([[1050,.6,55],[2310,.25,80]],.2,.2),.5],wod2:[met([[760,.6,48],[1690,.25,70]],.2,.2),.5],
 clank:[met([[1480,.3,9],[2210,.24,12],[3370,.2,15],[4930,.14,22]],.7,.25),.35],
 drop:[()=>{let p=0;return nz(.3,t=>{p+=2*Math.PI*(700+900*Math.min(1,t/.05))/SR;return Math.sin(p)*.6*Math.min(1,t/.004)*Math.exp(-t/.05)})()},.4]};
/* ピコピコ版の だがっき: r=ざつおんの あらさ, lp=くりかえす ながさ（みじかいと きんぞくの おと） */
const cn=(sec,r,de,lp=0)=>()=>{const T=lp?Array.from({length:lp},rnd):0;let v=0,k=-1;return buf(sec,(a,n)=>{for(let i=0;i<n;i++){const q=Math.floor(i/r);if(q!==k){k=q;v=T?T[q%lp]:rnd()}a[i]=v*.5*Math.exp(-i/SR*de)*Math.min(1,(n-i)/200)}})},cb=(f0,f1,sec,de)=>()=>{let p=0;return buf(sec,(a,n)=>{for(let i=0;i<n;i++){p+=(f0+(f1-f0)*i/n)/SR;const x=p%1;a[i]=(x<.5?1:-1)*.4*Math.exp(-i/SR*de)*Math.min(1,(n-i)/100)}})};
Object.assign(D,{nk:[drum(190,55,.025,.08,.95,.1),.7],ns:[cn(.16,3,24),.5],nh:[cn(.05,1,75),.4],nb:[cn(.12,2,28),.35],bl:[cb(1180,1180,.035,30),.3],bl2:[cb(780,780,.04,30),.32],mt:[cn(.4,2,10,31),.3],swp:[cb(420,1500,.09,9),.3],snap:[()=>{const B=bp(2500,.35);return nz(.12,t=>B(rnd())*Math.exp(-t/.016))()},.6]});
/* C案: 小さい太鼓、拍子木、鉦、鈴、風 */
Object.assign(D,{tko:[drum(210,130,.02,.09,.7,.4),.5],
 hyo:[met([[1850,.5,42],[3900,.35,60],[5200,.12,90]],.25,.3),.5],
 kane:[met([[1230,.35,14],[2870,.3,16],[4410,.2,24]],.5,.15),.35],
 rin:[met([[620,.4,.9],[1690,.22,1.5],[3180,.1,2.6]],4,.02),.4],
 wind:[()=>{let l=0;const B=bp(500,.5);return nz(5,t=>B(rnd())*.5*Math.pow(Math.sin(Math.PI*t/5),2))()},.5]});
const B2=new WeakMap();
let need=null;   // need: 曲を ならす まえに、いる おとを しらべて いる あいだ
const abuf=(key,mkf)=>{if(need){need.set(key,mkf);return null}let m=B2.get(ctx);if(!m)B2.set(ctx,m=new Map());let b=m.get(key);if(!b){const a=mkf();b=ctx.createBuffer(1,a.length,SR);b.getChannelData(0).set(a);m.set(key,b)}return b};
/* ひびき */
const ir=(sec,dmp)=>{const n=Math.floor(sec*ctx.sampleRate),b=ctx.createBuffer(2,n,ctx.sampleRate);for(let c=0;c<2;c++){const a=b.getChannelData(c);let l=0;for(let i=0;i<n;i++){const t=i/n;l+=(rnd()-l)*(dmp*(1-t)+.04);a[i]=l*Math.pow(1-t,2.6)*Math.min(1,i/200)}}return b};
function init(c,dest){
  if(ctx===c)return;ctx=c;out=c.createGain();out.gain.value=1;const cp=c.createDynamicsCompressor();cp.threshold.value=-14;cp.ratio.value=3;cp.attack.value=.01;cp.release.value=.2;out.connect(cp);cp.connect(dest);
  [room,cave]=[[1.5,.6,.5],[4,.34,.95]].map(([s,d,g])=>{const v=c.createConvolver(),q=c.createGain();v.buffer=ir(s,d);q.gain.value=g;v.connect(q);q.connect(out);return v})}
/* ---------- がくふを よむ ---------- */
const PC={C:0,D:2,E:4,F:5,G:7,A:9,B:11},nn=s=>{const m=/^([A-G])([#b]?)(\d)$/.exec(s);if(!m)throw Error('おと '+s);return PC[m[1]]+(m[2]==='#'?1:m[2]==='b'?-1:0)+12*(+m[3]+1)};
const QL={'':[0,4,7],m:[0,3,7],7:[0,4,7,10],m7:[0,3,7,10],maj7:[0,4,7,11],sus4:[0,5,7],sus2:[0,2,7],5:[0,7],6:[0,4,7,9],m6:[0,3,7,9],add9:[0,2,4,7]};
const chord=s=>{const m=/^([A-G][#b]?)([^/]*)(?:\/([A-G][#b]?))?$/.exec(s.trim()),p=x=>nn(x+'0')-12,r=p(m[1]),q=QL[m[2]];if(!q)throw Error('わおん '+s);return{r:((m[3]?p(m[3]):r)%12+12)%12,f:(r+7)%12,s:q.map(i=>(r+i+12)%12)}};
const lad=(c,lo,k)=>{let n=lo-1,i=-1;while(i<k){n++;if(c.s.includes(n%12))i++}return n},near=(pc,lo)=>{let n=lo;while(n%12!==pc)n++;return n};
const bars=s=>s.split('|').map(x=>x.trim());
const mel=s=>bars(s).map(b=>{let t=0;return b?b.split(/\s+/).map(k=>{const m=/^([A-G][#b]?\d|-)(?:#(.))?(?::([\d.]+))?$/.exec(k),d=+(m[3]||1),o={t,d,n:m[1]==='-'?0:nn(m[1]),k:m[2]};t+=d;return o}):[]});
function comp(c){if(c.$)return c;c.$=1;c.bt=c.bt||4;c.C=bars(c.ch).map(b=>b.split(',').map(chord));c.X=c.pre?bars(c.pre).map(b=>b.split(',').map(chord)):[];c.parts.forEach(p=>{if(p.m)p.M=mel(p.m);if(p.p)p.P=bars(p.p).map(b=>b.split(/\s+/));if(p.h)p.H=bars(p.h).map(b=>b.split(/\s+/));if(p.lo)p.L0=nn(p.lo)});return c}
/* ---------- ならす ---------- */
/* st: いまの ようす {L:そう 0〜6, I:ふっこう 0〜1, b:なおした たてもの, k:よめる じ} */
function deck(c,st,t0){comp(c);const g=ctx.createGain(),ml=ctx.createGain(),ac=ctx.createGain(),wt=ctx.createGain();g.gain.value=.0001;ml.connect(g);ac.connect(g);g.connect(out);wt.gain.value=c.wet??.3;g.connect(wt);wt.connect(c.rv==='cave'?cave:room);return{c,g,ml,ac,wt,bar:0,t:t0,st,N:new Set(),t0}}
function play(d,buf,t,vol,pan,rate,dur,bus,tail){if(!buf)return;const s=ctx.createBufferSource(),g=ctx.createGain();s.buffer=buf;s.playbackRate.value=rate;g.gain.setValueAtTime(vol,t);if(dur){g.gain.setValueAtTime(vol,t+dur);g.gain.setTargetAtTime(0,t+dur,tail)}s.connect(g);if(pan&&ctx.createStereoPanner){const p=ctx.createStereoPanner();p.pan.value=pan;g.connect(p);p.connect(bus)}else g.connect(bus);s.start(t);if(dur)s.stop(t+dur+tail*6);d.N.add(s);s.onended=()=>{d.N.delete(s);g.disconnect()}}
function note(d,p,n,t,dur,v,bus){const q=I[p.i];if(!q)throw Error('がっき '+p.i);n+=d.c.tr||0;const base=Math.round(n/3)*3,b=abuf(p.i+base,()=>q[0](f2(base)));play(d,b,t,v*p.v*q[2],p.pan||0,Math.pow(2,(n-base)/12),q[1]?Math.min(dur*(p.st||.94),(b?b.duration:0)*.8):p.st?dur*p.st:0,bus,q[1]?(p.i==='pad'||p.i==='str'?.18:.07):.05)}
const R2=(a,b)=>{let x=Math.sin(a*127.1+b*311.7)*43758.5;return x-Math.floor(x)};
function bar(d){
  const c=d.c,st=typeof d.st==='function'?d.st():d.st,pre=d.bar<c.X.length,k=pre?d.bar:d.bar-c.X.length,C=pre?c.X:c.C,ch=C[k%C.length],sp=60/(c.bpm*(c.slow?1-c.slow*(1-st.I):1)),T=d.t;
  c.parts.forEach((p,pi)=>{
    if(pre&&!p.pre||pre&&p.m||!pre&&p.pre===2)return;if(p.at&&st.I<p.at||p.off!==undefined&&st.I>p.off||p.bl!==undefined&&!st.b[p.bl]||p.Ls&&!p.Ls.includes(st.L))return;if(p.on&&!pre&&p.on[Math.floor(k/(c.blk||4))%p.on.length]==='.')return;
    const sw=b=>{const s=c.sw||0,f=b%1;return T+(Math.floor(b)+(s&&Math.abs(f-.5)<.01?.5+s:f))*sp},hu=j=>(R2(d.bar*17+j,pi)-.5)*(p.hu??.014),ac=j=>.88+.24*R2(j+3,d.bar*7+pi);
    if(p.M)p.M[k%p.M.length].forEach((q,j)=>{if(!q.n||q.k&&!st.k.includes(q.k))return;note(d,p,q.n+(p.tr||0),sw(q.t+(p.dl||0))+Math.abs(hu(j)),q.d*sp,ac(j)*(q.t%2===0?1.06:.95),p.ac?d.ac:d.ml)});
    if(p.P){const s=p.P[k%p.P.length],u=c.bt/s.length;s.forEach((x,j)=>{if(x==='.'||x==='-')return;let l=1;while(j+l<s.length&&s[j+l]==='-')l++;const h=ch[Math.min(ch.length-1,Math.floor(j/s.length*ch.length))],lo=p.L0||48,V=ac(j)*(j===0?1.08:.92),t=sw(j*u)+Math.abs(hu(j)),dr=l*u*sp;
      if(x==='b')note(d,p,near(h.r,lo),t,dr,V,d.ac);else if(x==='f')note(d,p,near(h.f,lo),t,dr,V,d.ac);else if(x[0]==='x')for(let q=0;q<(+x[1]||h.s.length);q++)note(d,p,lad(h,lo,q),t+q*(p.ro||0),dr,V*.7,d.ac);else note(d,p,lad(h,lo,+x),t,dr,V,d.ac)})}
    if(p.H){const s=p.H[k%p.H.length],u=c.bt/s.length,q=D[p.i];if(!q)throw Error('だがっき '+p.i);s.forEach((x,j)=>{if(x==='.')return;if(x==='?'&&R2(d.bar*3.7+j,pi+9)>.4)return;play(d,abuf(p.i,q[0]),sw(j*u)+Math.abs(hu(j)),p.v*q[1]*(x==='o'?.5:1)*ac(j),p.pan||0,p.pr||1,0,d.ac)})}
  });
  d.bar++;d.t+=c.bt*sp}
const LV={};   // きょくごとの おおきさの ちょうせい（しけんの ときに はかって いれる）
const lvl=(set,cue,st)=>Math.pow(10,(LV[set+'.'+cue+(cue==='cave'?(typeof st==='function'?st():st).L:'')]??-17)/20);
let cur=null,tm=null,curKey='',dk=0;   // dk: 1=じを かいて いる（メロディを やすむ） 2=しずまる ばめん（ほとんど けす）
const find=(set,cue,st)=>{let q=SCORE[set][cue];return typeof q==='function'?q(typeof st==='function'?st():st):q};
function applyDuck(d,t=.15){if(!d)return;d.ml.gain.setTargetAtTime(dk?0:1,ctx.currentTime,t);d.ac.gain.setTargetAtTime(dk===2?.08:dk?.55:1,ctx.currentTime,t)}
function tick(){const d=cur;if(!d||ctx.state!=='running')return;if(d.t<ctx.currentTime-.05)d.t=ctx.currentTime+.05;while(d.t<ctx.currentTime+.4)bar(d)}
function drop(d,s=.9){if(!d)return;const t=ctx.currentTime;d.g.gain.cancelScheduledValues(t);d.g.gain.setTargetAtTime(0,t,s/3);setTimeout(()=>{d.N.forEach(n=>{try{n.stop()}catch(e){}});d.g.disconnect();d.wt.disconnect()},s*1000+400)}
/* いる おとを、画面が とまらないように すこしずつ つくってから、f を よぶ */
let tok=0;
function warm(c,st,f){const s=typeof st==='function'?st():st,me=++tok;need=new Map();try{for(const I of[0,1]){const d={c:comp(c),st:{...s,I,b:Array(9).fill(1),k:'主敵門閉私'},bar:0,t:0,N:new Set()};for(let i=0;i<c.X.length+c.C.length*(c.parts.some(p=>p.on)?2:1);i++)bar(d)}}finally{const l=need;need=null;let m=B2.get(ctx);if(!m)B2.set(ctx,m=new Map());let z=0;m.forEach(b=>z+=b.length*4);if(z>4e7)m.forEach((b,k)=>{if(!l.has(k))m.delete(k)});
  const q=[...l].filter(([k])=>!m.has(k)),C0=ctx;(function go(){if(me!==tok||ctx!==C0)return;const t=performance.now();while(q.length&&performance.now()-t<9)abuf(...q.shift());q.length?setTimeout(go,4):f()})()}}
return{SCORE,LV,init,comp,
 start(set,cue,key,st){if(!ctx||key===curKey)return;curKey=key;const o=cur;cur=null;drop(o);const c=find(set,cue,st);
  warm(c,st,()=>{const d=cur=deck(c,st,ctx.currentTime+(o?.25:.08)),t=d.t,v=lvl(set,cue,st);d.name=cue;d.key=key;if(c.X.length){const s=c.X.length*c.bt*60/c.bpm;d.g.gain.setValueAtTime(v*.35,t);d.g.gain.linearRampToValueAtTime(v,t+s)}else d.g.gain.setTargetAtTime(v,t-.02,.05);applyDuck(d,.01);if(!tm)tm=setInterval(tick,90);tick()})},
 stop(){tok++;drop(cur);cur=null;curKey=''},duck(on){dk=on;applyDuck(cur)},get now(){return cur},get key(){return curKey},
 /* しけん: ならさずに 計算して、おおきさを はかる */
 async render(set,cue,st,sec,only){const k=[ctx,out,room,cave,cur],R=24000,o=new OfflineAudioContext(2,R*sec,R);ctx=null;init(o,o.destination);const d=deck(find(set,cue,st),st,.05);d.g.gain.value=lvl(set,cue,st);if(only==='ml')d.ac.gain.value=0;if(only==='ac')d.ml.gain.value=0;while(d.t<sec)bar(d);[ctx,out,room,cave,cur]=k;return o.startRendering()}}})();

