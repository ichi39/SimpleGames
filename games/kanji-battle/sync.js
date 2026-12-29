/* かんじほりびとの どうき（家族の たんまつで、同じ キャラの つづきを あそぶ）。サーバーと決まりは server/README.md
   - 送り先は、index.html の CSP の connect-src に書いた https の URL。書いていなければ、この機能は出ない
   - サーバーから来たものは、サーバーと同じ検査（server/src/shape.js）に通ったものだけを使う。画面に出すときは esc() を通す
   - 記録は混ぜない。2台でずれたら、この たんまつの方を 新しいIDの キャラに分ける
   画面の部品（screen, on, esc など）と DB は index.html のもの */
window.KBSync=(()=>{
const URL_=((document.querySelector('meta[http-equiv="Content-Security-Policy"]')||{}).content||'').match(/connect-src\s+(https?:\/\/[^\s;]+)/)?.[1]?.replace(/\/$/,'')||'';
const ON=!!URL_&&/^https?:$/.test(location.protocol),SK='kanjiBattle.sync.v1',WAIT=30e3,INK_WAIT=5*60e3,SLOTS=10;
/* S.c[キャラのID]={h:送れた記録の印, sig:その中の「進み具合」の印, r:sig が どの版の ものか, tried:返事が来ていない op, last:最後に送ったもの, iq:まだ送っていない筆跡の字（nullなら全部）, it:筆跡を送った時}
   取り込んだ版の番号は、ここではなく 記録の中（キャラの srev）に 置く。べつべつに 保存すると、「中身は古いのに 番号は新しい」組み合わせが できて、サーバーの新しい記録を 上書きしてしまう */
const S=(()=>{let o=null;try{o=JSON.parse(localStorage.getItem(SK))}catch(e){}o=o&&typeof o==='object'?o:{};o.c=o.c&&typeof o.c==='object'?o.c:{};o.want=Array.isArray(o.want)?o.want:[];return o})();
/* old: べつの タブが 記録を書いた。この タブの中身は もう古いので、なにも 書かない・送らない */
let old=false;
const keep=()=>{if(old)return;try{localStorage.setItem(SK,JSON.stringify(S))}catch(e){}};
const live=()=>ON&&!!S.token&&!old;
let shape=null;const loadShape=async()=>shape||(shape=await import(new URL('server/src/shape.js',document.baseURI).href));

/* ---------- 通信 ---------- */
const fail=(code,o)=>Object.assign(new Error(code),{code},o);
async function req(method,path,body,o={}){
  const c=new AbortController(),t=setTimeout(()=>c.abort(),o.ms||10e3),tok=S.token,h={};
  if(tok&&!o.open)h.Authorization='Bearer '+tok;if(o.admin)h['X-Admin-Key']=o.admin;if(body)h['Content-Type']='application/json';
  try{
    const r=await fetch(URL_+'/v1/'+path,{method,headers:h,body:body?JSON.stringify(body):undefined,signal:c.signal,keepalive:!!o.keep,credentials:'omit',referrerPolicy:'no-referrer',redirect:'error',cache:'no-store'});
    const j=await r.json();if(r.ok)return j;
    if(r.status===401&&!o.open&&S.token===tok){S.token=null;S.note='この たんまつは、どうきから はずされました。あそんだ きろくは のこっています';keep()}
    throw fail(typeof j.error==='string'?j.error:'unavailable',{status:r.status,rev:j.rev,field:j.field});
  }catch(e){throw e.code&&typeof e.code==='string'?e:fail('offline')}finally{clearTimeout(t)}
}
/* 通信は1つずつ、順番に */
let Q=Promise.resolve();const lock=f=>{const p=Q.then(f);Q=p.catch(()=>{});return p};

/* ---------- 記録 ---------- */
const hash=s=>{let a=0xdeadbeef,b=0x41c6ce57;for(let i=0;i<s.length;i++){const c=s.charCodeAt(i);a=Math.imul(a^c,2654435761);b=Math.imul(b^c,1597334677)}a=Math.imul(a^a>>>16,2246822507)^Math.imul(b^b>>>13,3266489909);b=Math.imul(b^b>>>16,2246822507)^Math.imul(a^a>>>13,3266489909);return(b>>>0).toString(36)+(a>>>0).toString(36)};
const strip=({sid,from,srev,...d})=>d;   // これらは べつに送る
/* 「進み具合」だけの印。画面を開いただけで変わる項目（日付、ひとことなど）は入れない */
const sig=d=>{const g=d.dig||{},x=g.x||{};return hash(JSON.stringify([d.name,d.color,d.rank,d.layer||0,d.kn||'',d.m,g.runs||0,g.coin||0,g.vp||0,g.jobs||0,g.gems||{},(g.box||[]).length,Object.keys(g.deco||{}),Object.keys(g.seen||{}).length,x.b||0,x.pick||0,x.lamp||0,x.helm||0]))};
/* 遊んでいる途中の書きかけではなく、さいごに保存した記録を送る */
const saved=sid=>{try{const o=JSON.parse(localStorage.getItem(KEY));return o.chars.find(c=>c&&c.sid===sid)||null}catch(e){return null}};
const st=sid=>S.c[sid]||(S.c[sid]={tried:[],iq:null});
const byId=sid=>DB.chars.find(c=>c&&c.sid===sid),slot=()=>DB.chars.findIndex(c=>!c);
const newIid=()=>Date.now().toString(36)+Math.random().toString(36).slice(2,7);
const mark=(s,d,r)=>{Object.assign(s,{r,h:hash(JSON.stringify(d)),sig:sig(d),tried:[],last:null,bad:null})};
/* 取り込んだ版から、進み具合が 変わっていないか。版がちがう印とは くらべない（古い記録を 新しいと まちがえないため） */
const same=(s,d,rev)=>s.r===rev&&s.sig===sig(d);
const rv=sid=>{const c=saved(sid);return c&&Number.isInteger(c.srev)?c.srev:0};
/* 送れた番号を、保存してある記録に 書きこむ。送ったときの記録と 番号がちがえば（べつの タブが書いた など）さわらない */
function setRev(sid,a,b){
  try{const o=JSON.parse(localStorage.getItem(KEY)),c=o.chars.find(c=>c&&c.sid===sid);if(old||!c||(c.srev||0)!==a)return false;c.srev=b;localStorage.setItem(KEY,JSON.stringify(o))}catch(e){return false}
  const l=byId(sid);if(l)l.srev=b;return true;
}
function drop(ch){const i=DB.chars.indexOf(ch);if(i<0)return;if(ch.iid){delete INK[ch.iid];try{localStorage.removeItem(INK_KEY+ch.iid)}catch(e){}}DB.chars[i]=null;save();delete S.c[ch.sid];keep()}

/* ずれたとき: この たんまつの キャラを、新しいIDの キャラに する。遊んでいる途中でも、そのまま続けられる */
function split(ch,want=true){
  const old=ch.sid,ink=ch.iid?JSON.stringify(inkOf(ch)):null,oi=ch.iid;
  ch.from=old;ch.sid=newSid();delete ch.srev;
  if(ink){ch.iid=newIid();INK[ch.iid]=JSON.parse(ink);if(inkSave(ch)){delete INK[oi];try{localStorage.removeItem(INK_KEY+oi)}catch(e){}}}
  save();delete S.c[old];st(ch.sid);if(want&&!S.want.includes(old))S.want.push(old);
  S.note=`「${ch.name}」は、ほかの たんまつの きろくと ずれたので、2つに わけました。この たんまつの つづきは ${sidFmt(ch.sid)} です。いらない ほうは けして ください`;keep();
}

async function push(ch,o={}){
  const s=st(ch.sid),sid=ch.sid,full=saved(sid);if(!full)return'same';const base=full.srev||0;
  const d=strip(full),t=JSON.stringify(d),h=hash(t);if(h===s.h||s.bad&&s.bad.h===h)return'same';
  const re=s.last&&s.last.h===h,op=re?s.last.op:newSid()+newSid()+newSid();   // 同じ中身の送りなおしは、同じ番号で
  const tried=s.tried.filter(x=>x!==op).slice(-49);s.tried=[...tried,op];s.last={op,h};keep();
  const body={base,op,tried,fmt:DB_VER,wrote:wrote(d),origin:full.from||null,data:d};
  try{
    const e=(await loadShape()).checkSave(body);if(e)throw fail('invalid',{field:e});
    const r=await req('PUT','chars/'+sid,body,{keep:o.keep&&t.length<18e3});   // keepalive は 64KB まで（漢字は3バイト）
    if(!Number.isInteger(r.rev))throw fail('unavailable');
    if(r.stale)mark(s,d,base);else if(setRev(sid,base,r.rev))mark(s,d,r.rev);else s.h=null;   // 番号を書けなければ、送った番号（tried）を残しておく
    keep();return'ok';
  }catch(e){
    const cur=byId(sid);
    if(e.code==='conflict'||e.code==='deleted'){
      if(!cur)return'gone';
      /* サーバー側が、開いただけ（日付など）の ちがいなら、ずれでは ない。番号だけ合わせて 送りなおす */
      if(e.code==='conflict'&&base&&!o.again&&s.r===base&&s.sig!==sig(d)){const r=await req('GET','chars/'+sid);if(!await bad(r)&&sig(r.data)===s.sig&&setRev(sid,base,r.rev)){s.r=r.rev;s.tried=[];s.last=null;keep();return push(ch,{...o,again:true})}}
      if(old||byId(sid)!==cur)return'gone';s.tried=[];s.last=null;
      if(same(s,d,base)){s.h=h;keep();return'behind'}   // 遊んではいない。つぎに開くとき 取り込む
      split(cur,e.code==='conflict');kick();return'split';
    }
    if(e.code==='not_found'&&base>0&&setRev(sid,base,0)){Object.assign(s,{h:null,tried:[],last:null,iq:null});keep();kick();return'fail'}   // サーバーを作りなおしたとき: もういちど 登録する
    if(['invalid','too_large','old_game','too_many_chars'].includes(e.code)){s.bad={h,code:e.code,field:e.field};s.tried=tried;s.last=null;keep();return'bad'}
    throw e;
  }
}

/* ---------- 筆跡 ---------- */
async function pushInk(ch){
  const s=st(ch.sid),q=s.iq;if(!rv(ch.sid)||q===''||!ch.iid&&q===null&&!Object.keys(ch.m).length)return;
  const o=inkOf(ch),pick=m=>q===null?m:Object.fromEntries([...q].filter(k=>m[k]).map(k=>[k,m[k]]));
  const b=JSON.parse(JSON.stringify({n:o.n,f:pick(o.f),l:pick(o.l),w:pick(o.w),x:q===null?o.x:o.x.filter(e=>q.includes(e[0]))}));if(o.r)b.r=o.r;
  s.iq='';let ok=false;
  try{const e=(await loadShape()).checkInk(b);if(e){s.it=Date.now();ok=true;return}await req('PUT',`chars/${ch.sid}/ink`,b,{ms:20e3});s.it=Date.now();ok=true}
  finally{if(!ok)s.iq=q===null?null:[...new Set(q+s.iq)].join('');keep()}
}
/* サーバーの筆跡を足す。まだ送っていない字は、この たんまつの方を使う */
async function pullInk(ch){
  const a=(await req('GET',`chars/${ch.sid}/ink`,null,{ms:20e3})).data;if(!a||(await loadShape()).checkInk(a)||byId(ch.sid)!==ch)return;
  const s=st(ch.sid),o=inkOf(ch),mine=m=>s.iq===null?m:Object.fromEntries(Object.entries(m).filter(([k])=>s.iq.includes(k))),seen=new Set();
  o.n=Math.max(o.n||0,a.n||0);o.f={...o.f,...a.f};o.l={...o.l,...a.l,...mine(o.l)};o.w={...o.w,...a.w,...mine(o.w)};
  o.x=[...(a.x||[]),...o.x].filter(e=>{const k=e[0]+e[1];return!seen.has(k)&&seen.add(k)}).slice(-INK_X);if(!o.r&&a.r)o.r=a.r;inkSave(ch);
}

/* ---------- いつ送るか ---------- */
let timer=0,due=0;const runs={};
function later(ms){const t=Date.now()+ms;if(timer&&due<=t)return;clearTimeout(timer);due=t;timer=setTimeout(()=>{timer=0;flush()},ms)}
const kick=()=>{if(live())later(500)};
async function flush(o={}){
  if(!live())return;
  return lock(async()=>{try{
    for(const ch of DB.chars.slice()){if(!ch||!live()||!DB.chars.includes(ch))continue;
      /* 1人の しっぱいで、ほかの キャラまで 止めない。つながらないとき などは、全部 やめる */
      try{const r=await push(ch,o);if(r==='ok'||r==='same'){const s=st(ch.sid);if(o.ink||s.iq===null||Date.now()-(s.it||0)>INK_WAIT)await pushInk(ch)}}
      catch(e){if(!['deleted','not_found','too_large','invalid','conflict'].includes(e.code))throw e;st(ch.sid).it=Date.now()}}
    if(old)return;S.ok=Date.now();S.err=null;keep();
  }catch(e){S.err=e.code||'offline';keep();if(live())later(60e3)}});
}
/* save() のたびに よばれる。1回ほりおえたら すぐ、ほかは 30秒ごと */
function touch(){if(!live())return;let now=false;for(const c of DB.chars){const n=c&&c.dig&&c.dig.runs||0;if(!c)continue;if(runs[c.sid]!==undefined&&runs[c.sid]!==n)now=true;runs[c.sid]=n}later(now?500:WAIT)}
function ink(ch,k){if(!ON||!S.c[ch.sid])return;const s=S.c[ch.sid];if(s.iq!==null&&!s.iq.includes(k)){s.iq+=k;keep()}}
let hid=0;
document.addEventListener('visibilitychange',()=>{if(!live())return;if(document.hidden){hid=Date.now();flush({keep:true,ink:true})}else if(Date.now()-hid>60e3)back()});
/* 同じ たんまつで 2つの タブを開いているとき: ほかの タブが書いたら、こちらは とめる（save() も 書かなくなる） */
addEventListener('storage',e=>{if(e.key!==KEY&&e.key!==null||!live())return;old=true;clearTimeout(timer);
  const o=document.createElement('div');o.className='syo';o.innerHTML='<div class="panel"><p>べつの がめん（タブ）で あそんで います。こちらは とめました。</p><button class="btn big">こちらで あそぶ</button></div>';document.body.appendChild(o);o.querySelector('button').onclick=()=>location.reload()});
addEventListener('pagehide',()=>flush({keep:true}));addEventListener('online',kick);
/* 画面を開いたまま、ほかの たんまつで 進んでいたとき。つづけて遊ぶと ずれるので、先に 知らせる */
const back=()=>lock(async()=>{
  const ch=DB.chars[HM];if(!ch||!live())return;const sid=ch.sid,s=st(sid);if(!rv(sid))return;
  if(s.tried.length&&await push(ch)!=='ok')return;
  const r=await req('GET',`chars/${sid}?rev=${rv(sid)}`),d=saved(sid);if(r.same||!d||byId(sid)!==ch||!same(s,strip(d),d.srev))return;
  if(await bad(r))return;
  const o=document.createElement('div');o.className='syo';o.innerHTML=`<div class="panel"><p>「${esc(ch.name)}」は、ほかの たんまつで さきに すすんで います。</p><button class="btn big">つづきを よみこむ</button></div>`;document.body.appendChild(o);
  o.querySelector('button').onclick=()=>{try{put(DB.chars.indexOf(ch),sid,r)}catch(e){alert(msg(e));o.remove();return}try{sessionStorage.setItem('kb.home',DB.chars.findIndex(c=>c&&c.sid===sid));sessionStorage.removeItem('kb.back')}catch(e){}location.reload()};
}).catch(()=>{});

/* ---------- 取り込む ---------- */
/* 使えない記録なら、その理由 */
async function bad(r){
  if(!Number.isInteger(r.rev)||!Number.isInteger(r.fmt))return'invalid';if(r.fmt!==DB_VER)return'old_game';
  return(await loadShape()).checkSave({base:0,op:'12345678',fmt:r.fmt,wrote:0,origin:r.origin??null,data:r.data})?'invalid':null;
}
/* 記録と版番号を いっしょに書く。書けなければ（いれものが いっぱい など）、もとに もどす */
function put(i,sid,r){
  const was=DB.chars[i],c={...r.data,sid,srev:r.rev};if(r.origin)c.from=r.origin;
  if(was&&was.iid)c.iid=was.iid;else if(c.iid&&DB.chars.some(o=>o&&o.iid===c.iid))c.iid=newIid();
  DB.chars[i]=c;if(!save()||rv(sid)!==r.rev){DB.chars[i]=was;throw fail('space')}
  const s=st(sid);mark(s,r.data,r.rev);if(!was)s.iq='';
  if(c.iid!==r.data.iid)s.h=hash(JSON.stringify(strip(c)));keep();return c;
}
/* 一覧から、空いた わくへ */
async function adopt(id){
  if(byId(id))return true;if(slot()<0)throw fail('full');
  const r=await req('GET','chars/'+id),e=await bad(r);if(e)throw fail(e);if(slot()<0)throw fail('full');
  const c=put(slot(),id,r);S.want=S.want.filter(x=>x!==id);keep();await pullInk(c).catch(()=>{});return true;
}
async function pull(ch,dead){
  const sid=ch.sid,s=st(sid);if(s.tried.length&&await push(ch)==='split')return false;
  const rev=rv(sid);if(!rev)return true;
  let r;try{r=await req('GET',`chars/${sid}?rev=${rev}`)}catch(e){
    if(e.code==='deleted'&&!dead()&&byId(sid)===ch){if(same(s,strip(saved(sid)),rev)){S.note=`「${ch.name}」（${sidFmt(sid)}）は、ほかの たんまつで けされました`;drop(ch)}else split(ch,false);return false}
    if(e.code==='not_found'&&setRev(sid,rev,0)){Object.assign(s,{h:null,iq:null});keep()}
    return true}
  if(r.same||dead())return true;
  const e=await bad(r);if(e){S.err=e;keep();return true}
  const d=saved(sid);if(dead()||!d||byId(sid)!==ch)return true;
  if(!same(s,strip(d),rev)){split(ch);await want();return false}
  let c;try{c=put(DB.chars.indexOf(ch),sid,r)}catch(e){alert(msg(e));return false}await pullInk(c).catch(()=>{});return true;
}
async function want(){for(const id of S.want.slice()){if(slot()<0)return;try{await adopt(id)}catch(e){if(e.code==='deleted'||e.code==='not_found'){S.want=S.want.filter(x=>x!==id);keep()}else return}}}
/* キャラを えらんだとき。true なら そのまま遊ぶ。false なら キャラが変わったので、えらぶ画面に もどる */
async function open(i){
  const ch=DB.chars[i];if(!live()||!ch)return true;
  let over=false;const o=document.createElement('div');o.className='syo';o.innerHTML='<p>よみこみちゅう…</p>';document.body.appendChild(o);
  try{return await Promise.race([lock(()=>over?true:pull(ch,()=>over)),sleep(7000).then(()=>true)])}catch(e){return true}finally{over=true;o.remove();kick()}
}

/* ---------- 画面 ---------- */
const MSG={offline:'つながりませんでした。でんぱを たしかめてね',country:'にほんの そとからは つながりません',admin_key:'かんりの かぎが ちがいます',code:'すうじが ちがうか、じかんぎれです。もういちど だしてね',too_many:'なんども まちがえたので、10ぷん まってね',too_many_devices:'つなげる たんまつは 20だいまでです',too_many_chars:'ほぞんできる キャラが いっぱいです。いらない キャラを「ぜんぶの たんまつから」けしてね',
  full:'キャラの わくが いっぱいです。1つ はずしてからに してね',deleted:'この キャラは けされています',old_game:'ゲームが ふるいようです。ページを よみこみなおしてね',invalid:'つかえない きろく でした',token:'この たんまつは、どうきから はずされています',not_configured:'サーバーの せっていが まだです',too_large:'きろくが おおきすぎます',space:'この たんまつの いれものが いっぱいで、つづきを よみこめませんでした。いらない キャラを はずしてね'};
const msg=e=>MSG[e&&e.code||e]||'うまく いきませんでした。すこし まってね';
const when=t=>{const d=new Date(t);return Number.isFinite(t)?`${d.getMonth()+1}/${d.getDate()} ${d.getHours()}:${String(d.getMinutes()).padStart(2,'0')}`:''};
const int=(v,a,b)=>Number.isInteger(v)&&v>=a&&v<=b;
const devName=n=>shape&&shape.okName(n,20)?n:'？';
/* 一覧の1行も、形が合うものだけ使う */
const row=c=>c&&shape.okId(c.id)&&shape.okName(c.name,6)&&int(c.color,0,7)&&int(c.rank,1,7)&&int(c.layer,0,20)&&int(c.wrote,0,10000)&&int(c.updatedAt,0,1e14);
const card=(c,b)=>`<div class="syr"><img src="${heroThumb(c.color)}" alt=""><div><b>${esc(c.name)}${c.origin?'（2）':''}</b><small>${GNAME[c.rank]}　かけた じ ${c.wrote}</small><small>${when(c.updatedAt)}　${esc(devName(c.device))}</small><small class="cid">${sidFmt(c.id)}</small></div>${b}</div>`;
const page=(h,back)=>{screen(h+`<p class="small sym" id="sm" role="status"></p><button class="btn sub" id="bB">← もどる</button>`);on(App,'#bB',back)};
const say=t=>{const e=App.querySelector('#sm');if(e)e.textContent=t||''};
/* ボタンを押している間は 2回押せない。失敗したら 理由を出す */
const act=(b,f)=>b&&(b.onclick=async()=>{if(b.disabled)return;b.disabled=true;say('…');try{await f();say('')}catch(e){say(msg(e))}finally{b.disabled=false}});
const guess=()=>{const u=navigator.userAgent;return/iPhone/.test(u)?'iPhone':/iPad/.test(u)||/Mac/.test(u)&&navigator.maxTouchPoints>1?'iPad':/Android/.test(u)?'Android':'パソコン'};

function menu(link){
  if(live())return dash();
  page(`<h2>たんまつを つなぐ</h2><p class="small">ほかの たんまつでも、おなじ キャラの つづきが あそべます。おとなの ひとと いっしょに やってね。</p>
   <label for="sN">この たんまつの なまえ</label><input type="text" id="sN" maxlength="20" autocomplete="off">
   ${link?'<button class="btn big" id="sL">つなぐ</button>':`<label for="sC">つないで ある たんまつに でた 8けたの すうじ</label><input type="text" id="sC" inputmode="numeric" maxlength="11" autocomplete="off"><button class="btn big" id="sG">つなぐ</button>
   <details class="syd"><summary>はじめて つかう（1だいめ・おとなの ひと）</summary><label for="sA">かんりの かぎ</label><input type="password" id="sA" autocomplete="off"><button class="btn sub" id="sR">この たんまつを とうろくする</button></details>`}`,title);
  $('#sN').value=guess();
  const go=(path,b)=>async()=>{const name=$('#sN').value.trim();if(!(await loadShape()).okName(name,20))return Promise.reject(fail('nm'));
    const r=await req('POST',path,{...b(),name},{open:true});if(typeof r.token!=='string'||!/^[\w-]{43}$/.test(r.token))throw fail('unavailable');
    S.token=r.token;S.name=name;S.note=null;keep();sfx.good();flush({ink:true});dash()};
  MSG.nm='たんまつの なまえに、つかえない きごうが あります';
  act(App.querySelector('#sL'),go('pair/claim',()=>({link})));
  act(App.querySelector('#sG'),go('pair/claim',()=>({code:$('#sC').value})));
  act(App.querySelector('#sR'),go('register',()=>({adminKey:$('#sA').value})));
}
function state(){
  const b=DB.chars.filter(c=>c&&S.c[c.sid]&&S.c[c.sid].bad).map(c=>{const x=S.c[c.sid].bad;return`「${c.name}」が おくれません: ${x.field==='data.name'?'なまえに つかえない きごうが あります。「キャラの せってい」で かえてね':msg(x.code)+(x.field?`（${x.field}）`:'')}`});
  return b.length?b.join('\n'):S.err?'まだ おくれていない きろくが あります。'+msg(S.err):S.ok?`${when(S.ok)} に ほぞん しました`:'';
}
function dash(){
  if(!live())return menu();
  page(`<h2>ほかの たんまつ</h2><p class="small sym" id="sS"></p>
   <h3>ほかの たんまつの キャラ</h3><div id="sO" class="small">よみこみちゅう…</div>
   <button class="btn" id="sP">あたらしい たんまつを つなぐ</button><button class="btn sub" id="sX">けした キャラを もどす</button><button class="btn sub" id="sD">つないで ある たんまつ</button>`,title);
  $('#sS').textContent=state();
  on(App,'#sP',pair);on(App,'#sX',trash);on(App,'#sD',devices);
  const box=$('#sO');lock(async()=>{await loadShape();return req('GET','chars')}).then(r=>{if(!box.isConnected)return;$('#sS').textContent=state();
    const l=(r.chars||[]).filter(c=>row(c)&&!byId(c.id));box.innerHTML=l.length?l.map((c,i)=>card(c,`<button class="btn" data-n="${i}">よぶ</button>`)).join(''):'いまは ありません';
    box.querySelectorAll('button').forEach(b=>act(b,async()=>{await lock(()=>adopt(l[+b.dataset.n].id));sfx.good();dash()}))}).catch(e=>{if(!box.isConnected)return;live()?box.textContent=msg(e):title()});
}
function pair(){
  page(`<h2>あたらしい たんまつを つなぐ</h2><p class="small">つなぎたい たんまつの カメラで よみとるか、ゲームの「ほかの たんまつ」で すうじを いれてね。5ふんで つかえなく なります。<br>しらない ひとに みせないでね。</p><div class="syq"><canvas id="sQ" width="0" height="0"></canvas><b id="sK">…</b></div><button class="btn sub" id="sM">もういちど だす</button>`,dash);
  const k=$('#sK'),cv=$('#sQ');act($('#sM'),async()=>pair());
  lock(()=>req('POST','pair/new')).then(r=>{if(!k.isConnected)return;if(!/^\d{8}$/.test(r.code)||!/^[\w-]{32}$/.test(r.link))throw fail('unavailable');
    k.textContent=r.code.slice(0,4)+' '+r.code.slice(4);const u=location.origin+location.pathname+'#link='+r.link,q=qr(u);if(q)qrDraw(cv,q);
    setTimeout(()=>{if(k.isConnected){k.textContent='じかんぎれ';cv.width=cv.height=0}},Math.max(0,Math.min(3e5,r.expiresAt-Date.now()||3e5)))}).catch(e=>{if(k.isConnected){k.textContent='';say(msg(e))}});
}
function trash(){
  page('<h2>けした キャラを もどす</h2><p class="small">「ぜんぶの たんまつから けす」で けした キャラです。けしてから 30にち のこります。</p><div id="sO" class="small">よみこみちゅう…</div>',dash);
  const box=$('#sO');lock(async()=>{await loadShape();return req('GET','chars')}).then(r=>{if(!box.isConnected)return;const l=(r.deleted||[]).filter(row);
    box.innerHTML=l.length?l.map((c,i)=>card(c,`<button class="btn" data-n="${i}">もどす</button>`)).join(''):'ありません';
    box.querySelectorAll('button').forEach(b=>act(b,async()=>{const id=l[+b.dataset.n].id;await lock(()=>req('POST',`chars/${id}/undelete`));sfx.good();dash()}))}).catch(e=>{if(box.isConnected)box.textContent=msg(e)});
}
function devices(){
  page('<h2>つないで ある たんまつ</h2><div id="sO" class="small">よみこみちゅう…</div><label for="sA">ほかの たんまつを はずす ときは、かんりの かぎ</label><input type="password" id="sA" autocomplete="off">',dash);
  const box=$('#sO');lock(async()=>{await loadShape();return req('GET','devices')}).then(r=>{if(!box.isConnected)return;const l=(r.devices||[]).filter(d=>d&&/^[\w-]{12}$/.test(d.id)),by=d=>d.invitedBy?(x=>x?`「${devName(x.name)}」から つないだ`:'はずした たんまつから つないだ')(l.find(x=>x.id===d.invitedBy)):'かんりの かぎで とうろく';
    box.innerHTML=l.map((d,i)=>`<div class="syr"><div><b>${esc(devName(d.name))}${d.me?'（これ）':''}</b><small>${when(d.createdAt)}　${esc(by(d))}</small><small>さいごに つかった ひ ${when(d.seenAt)}</small></div><button class="btn red" data-n="${i}">はずす</button></div>`).join('');
    box.querySelectorAll('button').forEach(b=>act(b,async()=>{const d=l[+b.dataset.n];if(!confirm(`「${devName(d.name)}」を はずしますか?\n（その たんまつの なかの きろくは のこります）`))return;
      /* なくした たんまつが、しらない たんまつを つないで いることが ある */
      const kids=[];for(let q=[d.id];q.length;){const p=q.pop();l.forEach(x=>{if(x.invitedBy===p&&!x.me&&x!==d&&!kids.includes(x)){kids.push(x);q.push(x.id)}})}
      const more=!d.me&&kids.length&&confirm(`そこから つないだ ${kids.map(x=>`「${devName(x.name)}」`).join('')}も はずしますか?\n（なくした・ぬすまれた ときは「OK」）`);
      const key=$('#sA').value;if(d.me)await flush({ink:true});for(const x of[d,...(more?kids:[])])await lock(()=>req('DELETE','devices/'+x.id,null,{admin:d.me?'':key}));if(d.me){S.token=null;S.note=null;keep();title()}else devices()}))}).catch(e=>{if(box.isConnected)box.textContent=msg(e)});
}
/* まえの きろく: 上書きせず、新しいIDの キャラとして 出す */
function history(i){
  const ch=DB.chars[i];if(!ch)return title();
  page(`<h2>まえの きろく</h2><p class="small">えらんだ ときの「${esc(ch.name)}」を、べつの キャラとして だします。いまの キャラは そのままです。</p><div id="sO" class="small">よみこみちゅう…</div>`,()=>charDetail(i));
  const box=$('#sO');lock(async()=>{await loadShape();return req('GET',`chars/${ch.sid}/history`)}).then(r=>{if(!box.isConnected)return;const l=(r.versions||[]).filter(v=>v&&int(v.rev,1,1e9)&&int(v.at,0,1e14)&&int(v.wrote,0,10000)&&int(v.rank,1,7));
    box.innerHTML=l.length?l.map((v,n)=>`<div class="syr"><div><b>${when(v.at)}</b><small>${GNAME[v.rank]}　かけた じ ${v.wrote}　${esc(devName(v.device))}</small></div><button class="btn" data-n="${n}">だす</button></div>`).join(''):'まだ ありません';
    box.querySelectorAll('button').forEach(b=>act(b,async()=>{await lock(async()=>{if(slot()<0)throw fail('full');const r=await req('GET',`chars/${ch.sid}/history/${l[+b.dataset.n].rev}`),e=await bad(r);if(e)throw fail(e);if(slot()<0)throw fail('full');
      const c={...r.data,sid:newSid(),from:ch.sid,iid:newIid()};INK[c.iid]=JSON.parse(JSON.stringify(inkOf(ch)));DB.chars[slot()]=c;save();inkSave(c);st(c.sid);keep()});kick();sfx.good();title()}))}).catch(e=>{if(box.isConnected)box.textContent=msg(e)});
}

/* キャラの せっていに 足す ぶぶん */
function detail(i){
  const ch=DB.chars[i],box=$('#sy');if(!live()||!ch||!box)return;
  box.innerHTML='<button class="btn sub" id="sH">まえの きろくを だす</button><button class="btn sub" id="sU">この たんまつから はずす</button><p class="small sym" id="sm" role="status"></p>';
  App.querySelector('#bD').textContent='ぜんぶの たんまつから けす';
  on(App,'#sH',()=>history(i));
  act($('#sU'),async()=>{if(!confirm(`${ch.name}（${sidFmt(ch.sid)}）を この たんまつから はずしますか?\n（「ほかの たんまつ」から また よべます）`))return;
    await flush({ink:true});const s=st(ch.sid),d=saved(ch.sid);if(!rv(ch.sid)||!d||!same(s,strip(d),d.srev))throw fail(s.bad?s.bad.code:S.err||'offline');drop(ch);title()});
  act($('#bD'),async()=>{if(!confirm(`${ch.name}（${sidFmt(ch.sid)}）を、ぜんぶの たんまつから けしますか?\n（30にちの あいだは もどせます）`))return;
    await lock(async()=>{if(rv(ch.sid)||st(ch.sid).tried.length)try{await req('DELETE','chars/'+ch.sid)}catch(e){if(e.code!=='not_found')throw e}});drop(ch);title()});
}
/* えらぶ画面に 足す ぶぶん */
function onTitle(){
  if(!ON)return;const n=$('#sy');if(!n)return;
  n.innerHTML=`${S.note?'<p class="small sym syn"></p>':''}<button class="link syl">${live()?'☁ ほかの たんまつ':'☁ たんまつを つなぐ'}</button>`;
  if(S.note){n.querySelector('.syn').textContent=S.note;S.note=null;keep()}
  n.querySelector('.syl').onclick=()=>{sfx.tap();menu()};
  if(live()){kick();if(S.want.length&&slot()>=0)lock(want).then(()=>{if(HM<0&&n.isConnected&&S.want.length===0)title()}).catch(()=>{})}
}
/* 起動したとき。QRコードから来たなら、つなぐ画面を出して true。つなぐための値は、すぐ アドレスから消す */
function boot(){
  if(!ON)return false;const m=/^#link=([\w-]{32})$/.exec(location.hash);if(!m)return false;
  history_();if(live()){S.note='この たんまつは、もう つながって います';keep();return false}menu(m[1]);return true;
}
addEventListener('hashchange',()=>{if(ON&&/^#link=/.test(location.hash)&&!boot())title()});
const history_=()=>{try{window.history.replaceState(null,'',location.pathname+location.search)}catch(e){}};

/* ---------- QRコード（バージョン5・誤り訂正L・マスク0 だけ。106文字まで） ---------- */
function qr(t){
  const b=[...new TextEncoder().encode(t)];if(b.length>106)return null;
  const bits=[];const add=(v,n)=>{for(let i=n-1;i>=0;i--)bits.push(v>>i&1)};add(4,4);add(b.length,8);b.forEach(x=>add(x,8));add(0,Math.min(4,864-bits.length));while(bits.length%8)bits.push(0);
  const d=[];for(let i=0;i<bits.length;i+=8)d.push(parseInt(bits.slice(i,i+8).join(''),2));for(let i=0;d.length<108;i++)d.push(i%2?17:236);
  const ex=[],lg=[];for(let i=0,x=1;i<255;i++){ex[i]=x;lg[x]=i;x<<=1;if(x&256)x^=285}const mul=(a,c)=>a&&c?ex[(lg[a]+lg[c])%255]:0;
  let g=[1];for(let i=0;i<26;i++){const n=Array(g.length+1).fill(0);g.forEach((c,j)=>{n[j]^=c;n[j+1]^=mul(c,ex[i])});g=n}
  const r=[...d,...Array(26).fill(0)];for(let i=0;i<108;i++){const c=r[i];if(c)g.forEach((q,j)=>r[i+j]^=mul(q,c))}
  const all=[...d,...r.slice(108)],N=37,m=Array.from({length:N},()=>Array(N).fill(-1)),set=(y,x,v)=>{if(y>=0&&x>=0&&y<N&&x<N)m[y][x]=v?1:0};
  [[0,0],[0,N-7],[N-7,0]].forEach(([y,x])=>{for(let i=-1;i<8;i++)for(let j=-1;j<8;j++){const k=Math.max(Math.abs(i-3),Math.abs(j-3));set(y+i,x+j,k!==2&&k<4)}});
  for(let i=8;i<N-8;i++){set(6,i,i%2===0);set(i,6,i%2===0)}for(let i=-2;i<3;i++)for(let j=-2;j<3;j++)set(30+i,30+j,Math.max(Math.abs(i),Math.abs(j))!==1);
  const F=0b111011111000100,f=i=>F>>i&1;for(let i=0;i<15;i++){const v=f(i);   // 形式の情報（L・マスク0）
    if(i<6)m[i][8]=v;else if(i<8)m[i+1][8]=v;else m[N-15+i][8]=v;
    if(i<8)m[8][N-1-i]=v;else if(i===8)m[8][7]=v;else m[8][14-i]=v}m[N-8][8]=1;
  let k=0;for(let x=N-1,up=true;x>0;x-=2,up=!up){if(x===6)x--;for(let i=0;i<N;i++){const y=up?N-1-i:i;for(const c of[x,x-1])if(m[y][c]===-1){const v=k<1072?all[k>>3]>>7-k%8&1:0;k++;m[y][c]=v^((y+c)%2===0?1:0)}}}
  return m;
}
function qrDraw(cv,m){const s=6,q=4,n=m.length+q*2;cv.width=cv.height=n*s;const g=cv.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,n*s,n*s);g.fillStyle='#000';m.forEach((r,y)=>r.forEach((v,x)=>{if(v)g.fillRect((x+q)*s,(y+q)*s,s,s)}))}

return{get old(){return old},touch,ink,open,boot,onTitle,detail,flush,qr,get live(){return live()}};
})();
