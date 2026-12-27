/* 2026年12月まで 本番で 鳴っていた きょく。index.html から そのまま うつした（SONGS と 鳴らす しくみ）。OLD.play('title', AudioContext, つなぐ さき) で 鳴る */
const OLD=(()=>{
const SND={ctx:null,master:null,bgmG:null,song:null,timer:null,step:0,next:0};
const mhz=n=>440*Math.pow(2,(n-69)/12);
function tone(n,t,d,type,vol,dest,slide){
  const c=SND.ctx;if(!c)return;
  const o=c.createOscillator(),g=c.createGain();
  o.type=type||'square';o.frequency.setValueAtTime(mhz(n),t);
  if(slide)o.frequency.exponentialRampToValueAtTime(mhz(slide),t+d);
  g.gain.setValueAtTime(.0001,t);g.gain.exponentialRampToValueAtTime(vol||.15,t+.012);g.gain.exponentialRampToValueAtTime(.0001,t+d);
  o.connect(g);g.connect(dest||SND.master);o.start(t);o.stop(t+d+.03);
}
let NBUF=null;
function noiseBurst(t,d,vol,hp,dest){
  const c=SND.ctx;if(!c)return;
  if(!NBUF){NBUF=c.createBuffer(1,c.sampleRate,c.sampleRate);const a=NBUF.getChannelData(0);for(let i=0;i<a.length;i++)a[i]=Math.random()*2-1}
  const s=c.createBufferSource(),g=c.createGain(),f=c.createBiquadFilter();
  f.type='highpass';f.frequency.value=hp||900;
  g.gain.setValueAtTime(vol||.15,t);g.gain.exponentialRampToValueAtTime(.0001,t+d);
  s.buffer=NBUF;s.loop=true;s.connect(f);f.connect(g);g.connect(dest||SND.master);s.start(t);s.stop(t+d+.02);
}
/* BGM。1ステップ = 1拍の 1/div。0 = 休み。lead(メロディ) bass arp(分散和音) k/s/h = キック/スネア/ハイハット */
function makeBattleSong(){
  const L=64,z=()=>Array(L).fill(0),lead=z(),bass=z(),arp=z(),k=z(),s=z(),h=z();
  const bars=[{r:33,t:[57,60,64]},{r:29,t:[53,57,60]},{r:31,t:[55,59,62]},{r:33,t:[57,60,64]}];   // Am | F | G | Am
  const mel=[[76,0,0,76,74,0,72,0,74,0,76,0,81,0,0,0],[77,0,0,77,76,0,74,0,72,0,74,0,77,0,0,0],
             [79,0,0,79,77,0,76,0,74,0,76,0,79,0,83,0],[81,0,0,81,79,0,76,0,74,0,72,0,76,0,81,0]];
  for(let b=0;b<4;b++)for(let st=0;st<16;st++){
    const i=b*16+st;
    lead[i]=mel[b][st];
    if(st%2===0)bass[i]=bars[b].r+((st===6||st===14)?12:0);
    arp[i]=bars[b].t[[0,1,2,1][st%4]]+12;
    k[i]=(st%4===0||st===10)?1:0;
    s[i]=(st===4||st===12)?1:0;
    h[i]=st%2===1?1:(st%4===2?.5:0);
  }
  [60,61,62,63].forEach(i=>{s[i]=1});   // さいごの小節は、スネアのロール
  return{bpm:132,div:4,len:L,lead,bass,arp,k,s,h};
}
/* 2曲目: ニ短調（Dm→B♭→C→A）。ギャロップするベース、シンコペのメロディ、16分のハイハット。1曲目よりも速く、せまってくる感じ */
function makeBattleSong2(){
  const L=64,z=()=>Array(L).fill(0),lead=z(),bass=z(),arp=z(),k=z(),s=z(),h=z();
  const bars=[{r:38,t:[62,65,69]},{r:34,t:[58,62,65]},{r:36,t:[60,64,67]},{r:33,t:[57,61,64]}];   // Dm | B♭ | C | A
  const mel=[[81,0,0,81,0,79,77,0,74,0,77,0,79,0,0,0],[77,0,0,77,0,74,70,0,74,0,77,0,82,0,0,0],
             [79,0,0,79,0,76,72,0,76,0,79,0,84,0,0,0],[81,0,81,0,79,0,76,0,73,0,76,0,81,0,0,0]];
  for(let b=0;b<4;b++)for(let st=0;st<16;st++){
    const i=b*16+st,m=st%4;
    lead[i]=mel[b][st];
    if(m===0||m===2||m===3)bass[i]=bars[b].r+(st===8?12:0);                  // ダダ・ダ（ギャロップ）
    if(st%2===0)arp[i]=bars[b].t[[0,1,2,1,2,1,0,1][(st/2)%8]]+12;
    k[i]=(st===0||st===6||st===8||st===14)?1:0;
    s[i]=(st===4||st===12)?1:0;
    h[i]=st%2===1?.7:.35;
  }
  [58,59,60,61,62,63].forEach(i=>{s[i]=1});
  return{bpm:138,div:4,len:L,lead,bass,arp,k,s,h};
}
/* 勝利の曲: ハ長調（C→G→Am→F）。行進曲ふうの、明るい はずむ リズム */
function makeVictorySong(){
  const L=64,z=()=>Array(L).fill(0),lead=z(),bass=z(),arp=z(),k=z(),s=z(),h=z();
  const bars=[{r:36,t:[64,67,72]},{r:31,t:[62,67,71]},{r:33,t:[64,69,72]},{r:29,t:[65,69,72]}];     // C | G | Am | F
  const mel=[[84,0,0,79,0,76,0,79,84,0,0,88,0,84,0,0],[83,0,0,79,0,74,0,79,83,0,0,86,0,83,0,0],
             [81,0,0,76,0,72,0,76,81,0,0,84,0,81,0,0],[77,0,81,0,84,0,81,0,79,0,77,0,79,0,84,0]];
  for(let b=0;b<4;b++)for(let st=0;st<16;st++){
    const i=b*16+st;
    lead[i]=mel[b][st];
    if(st%4===0||st===6||st===10)bass[i]=bars[b].r+(st%8===4?12:0);
    if(st%2===0)arp[i]=bars[b].t[[0,1,2,1][(st/2)%4]]+12;
    k[i]=(st===0||st===6||st===8)?1:0;
    s[i]=(st===4||st===12)?1:0;
    h[i]=st%2===0?.6:0;
  }
  return{bpm:120,div:4,len:L,lead,bass,arp,k,s,h};
}
const SONGS={
  title:{soft:1,ln:.8,bl:1.4,bpm:92,div:2,len:32,
    lead:[72,0,76,0,79,0,76,0, 77,0,81,0,84,0,81,0, 79,0,83,0,86,0,83,0, 84,0,0,0,79,0,0,0],
    bass:[48,0,0,0,48,0,0,0, 53,0,0,0,53,0,0,0, 55,0,0,0,55,0,0,0, 48,0,0,0,43,0,0,0]},
  battle:makeBattleSong(),
  battle2:makeBattleSong2(),
  victory:makeVictorySong(),
  ending:{soft:1,ln:1.2,bl:1.2,bpm:76,div:2,len:64,
    lead:[76,0,79,0,84,0,83,79, 81,0,0,79,77,0,76,0, 74,0,77,0,81,0,79,77, 79,0,0,0,0,0,0,0, 76,0,79,0,84,0,86,84, 83,0,81,0,79,0,76,0, 77,0,81,0,79,0,74,0, 72,0,0,0,0,0,0,0],
    bass:[48,0,55,0,52,0,55,0, 53,0,57,0,53,0,57,0, 50,0,57,0,53,0,57,0, 55,0,59,0,55,0,59,0, 48,0,55,0,52,0,55,0, 52,0,59,0,45,0,52,0, 53,0,57,0,55,0,59,0, 48,0,55,0,48,0,0,0]}
};
function bgmTick(){
  const c=SND.ctx;if(!c||!SND.song||SND.muted)return;
  const sg=SONGS[SND.song],sd=60/sg.bpm/sg.div,D=SND.bgmG;
  if(SND.next<c.currentTime)SND.next=c.currentTime+.05;
  while(SND.next<c.currentTime+.35){
    const i=SND.step%sg.len,t=SND.next;
    if(sg.soft){   // しずかな きょく（ちか・むら）
      const ln=sg.ln||1.5;   // ln: メロディの のび　bl: ベースの のび　hb: しんぞうの ような ひくい おと　dp: しずく　gl: きらめき
      if(sg.lead[i]){tone(sg.lead[i],t,ln,'sine',.15,D);tone(sg.lead[i]+12,t,ln/3,'sine',.03,D);tone(sg.lead[i],t+sd*1.5,ln*.73,'sine',sg.ln<1?.02:.045,D)}
      if(sg.bass[i])tone(sg.bass[i]+12,t,sg.bl||2.4,'triangle',.07,D);
      if(sg.hb&&(i%8===0||i%8===1))tone(45,t,.16,'sine',i%8?.12:.2,D,30);
      if(sg.gl&&i%4===3&&Math.random()<.3)tone([91,93,96,98,100][Math.floor(Math.random()*5)],t,.9,'sine',.025,D);
      if(sg.dp&&i%8===5&&Math.random()<.35)tone(96+Math.floor(Math.random()*5),t,.12,'sine',.05,D,84);   // しずく
      SND.step++;SND.next+=sd;continue}
    if(sg.lead[i])tone(sg.lead[i],t,sd*(sg.div>2?2.2:1.7),'square',.05,D);
    if(sg.bass[i]){tone(sg.bass[i],t,sd*(sg.div>2?1.9:3.4),'triangle',sg.div>2?.17:.1,D);if(sg.div>2)tone(sg.bass[i]+12,t,sd*1.1,'square',.02,D)}
    if(sg.arp&&sg.arp[i])tone(sg.arp[i],t,sd*.9,'triangle',.035,D);
    if(sg.k&&sg.k[i])tone(64,t,.12,'sine',.24,D,32);
    if(sg.s&&sg.s[i]){noiseBurst(t,.12,.085,1500,D);tone(190,t,.07,'triangle',.05,D)}
    if(sg.h&&sg.h[i])noiseBurst(t,.03,.03*sg.h[i],7000,D);
    SND.step++;SND.next+=sd;
  }
}
SONGS.xcave={soft:1,dp:1,bpm:58,div:2,len:64,
 lead:[69,0,0,0,72,0,0,0,76,0,0,0,0,0,74,0, 0,0,0,0,0,0,0,0,67,0,0,0,69,0,0,0, 72,0,0,0,0,0,0,0,74,0,72,0,0,0,0,0, 64,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
 bass:[45,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0, 41,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0, 48,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0, 43,0,0,0,0,0,0,0,40,0,0,0,0,0,0,0]};
SONGS.xvill={soft:1,bpm:84,div:2,len:64,
 lead:[72,0,76,0,79,0,0,0,76,0,74,0,72,0,0,0, 69,0,72,0,77,0,0,0,76,0,72,0,74,0,0,0, 72,0,76,0,79,0,0,0,81,0,79,0,76,0,0,0, 77,0,74,0,71,0,74,0,72,0,0,0,0,0,0,0],
 bass:[48,0,0,0,55,0,0,0,52,0,0,0,55,0,0,0, 53,0,0,0,57,0,0,0,50,0,0,0,55,0,0,0, 48,0,0,0,55,0,0,0,45,0,0,0,52,0,0,0, 50,0,0,0,55,0,0,0,48,0,0,0,43,0,0,0]};
/* 1ぎょう = 1しょうせつ（8ぶおんぷ 8つ）: [ひくい おと, メロディ…]。ひくい おとは、まんなかで 5ど うえも そっと ならす */
const softSong=(o,bars)=>Object.assign({soft:1,div:2,len:bars.length*8,lead:bars.flatMap(b=>b.slice(1)),bass:bars.flatMap(([n])=>[n,0,0,0,o.b2?n+7:0,0,0,0])},o);
/* 3〜4そう: くらく、しずか */
SONGS.xcave2=softSong({bpm:54,dp:1},[[40,71,0,0,0,0,0,67,0],[36,0,0,0,0,64,0,0,0],[45,69,0,0,0,72,0,71,0],[35,66,0,0,0,0,0,0,0],[40,76,0,0,0,0,0,74,0],[43,71,0,0,0,0,0,0,0],[45,72,0,0,0,69,0,0,0],[40,64,0,0,0,0,0,0,0]]);
/* 5そうめから: こおりと ひかりごけ。たかい おとが まばらに ひかる */
SONGS.xcave3=softSong({bpm:52,gl:1},[[41,84,0,0,0,0,0,83,0],[43,79,0,0,0,0,0,0,0],[40,0,0,0,0,83,0,79,0],[45,76,0,0,0,0,0,0,0],[41,81,0,0,0,84,0,0,0],[43,86,0,0,0,0,0,83,0],[48,79,0,0,0,76,0,0,0],[48,0,0,0,0,0,0,0,0]]);
/* しんみり */
SONGS.xsad=softSong({bpm:62,b2:1},[[45,76,0,0,0,72,0,71,0],[41,69,0,0,0,0,0,72,0],[48,67,0,0,0,76,0,74,0],[43,71,0,0,0,0,0,0,0],[38,74,0,0,0,77,0,76,0],[45,72,0,0,0,0,0,69,0],[40,71,0,0,0,68,0,71,0],[45,69,0,0,0,0,0,0,0]]);
/* わらえる ばめん: ぽんぽん はずむ */
SONGS.xfun=softSong({bpm:108,b2:1,ln:.45,bl:.45},[[41,72,0,77,0,76,77,0,0],[46,74,0,70,0,72,74,0,0],[48,76,0,72,0,74,76,0,0],[41,77,0,0,72,0,0,0,0],[41,72,0,77,0,76,77,0,0],[38,81,0,77,0,74,0,0,0],[48,79,0,76,0,74,72,0,74],[41,77,0,0,0,0,0,0,0]]);
/* ぬしと わかりあう、もんの まえ: ゆっくり、あたたかい */
SONGS.xgate=softSong({bpm:60,b2:1},[[38,74,0,0,0,78,0,0,0],[45,76,0,0,0,0,0,73,0],[35,74,0,0,0,78,0,81,0],[43,79,0,0,0,0,0,0,0],[38,78,0,0,0,0,0,74,0],[43,71,0,0,0,74,0,0,0],[45,76,0,0,0,73,0,0,0],[38,74,0,0,0,0,0,0,0]]);
/* 1〜4そうの ぬし: はりつめて いるが、じっくり かける はやさ */
SONGS.nushi=softSong({bpm:92,hb:1,b2:1,ln:.9,bl:.8},[[38,62,0,0,65,0,0,64,0],[34,62,0,0,0,0,0,0,0],[36,64,0,0,67,0,0,65,0],[33,64,0,0,0,61,0,0,0],[38,74,0,0,77,0,0,76,0],[34,74,0,0,70,0,0,0,0],[36,72,0,0,76,0,0,74,0],[33,73,0,0,0,69,0,0,0]]);
return{SONGS,play(n,ctx,dest){SND.ctx=ctx;SND.master=dest;if(SND.bgmG)SND.bgmG.disconnect();SND.bgmG=ctx.createGain();SND.bgmG.gain.value=.35;SND.bgmG.connect(dest);SND.song=n;SND.step=0;SND.next=ctx.currentTime+.05;if(!SND.timer)SND.timer=setInterval(bgmTick,120)},stop(){clearInterval(SND.timer);SND.timer=null;SND.song=null;if(SND.bgmG){SND.bgmG.disconnect();SND.bgmG=null}}}})();
