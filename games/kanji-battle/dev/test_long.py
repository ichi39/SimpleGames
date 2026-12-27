"""ふつうの みち（はじめた がくねん＋2ねんまで、ふういんの いしで 6ねんまで）: ぬしの じょうけん、いしの じの かたより、いしが ころがりでる こと、まどぐちで あけると ならった じに なる こと、みじかい みちとの きりかえ、まえからの キャラ"""
from paths import *
import asyncio
from playwright.async_api import async_playwright
MK="""([r,L,o])=>{const c=Object.assign({name:'ホリ',color:2,rank:r,st0:r,m:{},layer:L,kn:''},o||{});if(o&&o.old)delete c.st0;for(let g=1;g<=r;g++)setKnown(c,BYG[g],true);DB.chars[0]=c;for(let g=1;g<=r;g++)setKnown(c,BYG[g],true);const D=digInit(c);D.runs=60;D.ask=D.scr=60;STORY.filter(s=>s.L<=L||s.L===L+1&&!s.end).forEach((s,i)=>D.seen[s.id]=i+1);D.x={b:{0:1,4:1,2:1},rq:[],lamp:3,pick:2+L,helm:2,hv:{ido:1,kaji:1,pan:1},g:{board:1,shelf:1,desk:1},w:null,ws:{},lv:L,nw:0,nk:1,no:1,let:1};digHub(c)}"""
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();p=await b.new_page(viewport={'width':320,'height':568},device_scale_factor=2);e=[];p.on('pageerror',lambda x:e.append(str(x)));await p.goto(U)
        # 条件: 6つの層で、目標までの字の 85%（端数は切り上げ）。層の差は 2倍まで
        for r in range(1,7):
            await p.evaluate(MK,[r,0,None])
            t=await p.evaluate("""()=>{const c=C,g=goalOf(c),G=upTo(g),o=[];G.forEach(k=>setKnown(c,[k],true));for(let L=0;L<6;L++){c.layer=L;const n=nushiInfo(c),l=G.filter(k=>kstat(c.m,k)<2).slice(0,n.need);o.push(n.need);l.forEach(k=>{c.m[k]={n:2,v:1,d:1};layK(c).k+=k});const q=examQs0(c);if(!nushiInfo(c).ready||q.length!==10||new Set(q).size!==10||q.some(k=>kstat(c.m,k)<2))o.push('だめ')}c.layer=6;return[g,o,starCnt(c,G)/G.length,!!nushiInfo(c).none]}""".replace('examQs0','examQsLong'))
            print(f'小{r} 目標{t[0]}年 層ごと{t[1]} 合計{t[2]:.3f}');assert t[0]==min(6,r+2) and all(isinstance(x,int) for x in t[1]) and max(t[1])<=2*min(t[1]) and .85<=t[2]<.87 and t[3],t
        # 石の字: 近い学年が多い。6年の子は 6・5年が中心で、数は減らない
        for r in (2,4,5,6):
            await p.evaluate(MK,[r,0,None]);t=await p.evaluate("()=>{const n=[0,0,0,0,0,0];let w=0;for(let i=0;i<600;i++){const k=pickSeal(C,new Set());n[KD[k].g-1]++;isKnown(C,k)||w++}return[n,w/600,sealN(C)]}")
            print(f'小{r} 石の学年{t[0]} 新しい字{t[1]:.2f} 出す数{t[2]}');n=t[0];assert t[2]>=3 and (n[2]>n[3]>n[4] if r==2 else n[4]+n[5]>300 if r==4 else n[5]+n[4]>330 and n[5]>n[3]),t
        # 習っていない字は、掘る問題に出ない。目標より上は出にくい
        await p.evaluate(MK,[2,0,None]);t=await p.evaluate("()=>{const c=C;BYG[5].concat(BYG[4]).forEach((k,i)=>i%2&&setKnown(c,[k],true));let bad=0,n=[0,0,0,0,0,0];for(let i=0;i<500;i++)digCards(c,new Set()).forEach(q=>{isKnown(c,q.k)||bad++;n[KD[q.k].g-1]++});return[bad,n]}");print('掘る字の学年',t);assert t[0]==0 and t[1][3]>1.6*t[1][4] and not t[1][5],t
        # 石が、いつも届く所にある。となりの土がなくなると転がり出て、ふくろの数に入らない
        await p.evaluate(MK,[2,1,None]);t=await p.evaluate("""()=>{let lo=9,av=0;for(let i=0;i<70;i++){P.lv=i%7;P.w=gen(i%7);dive();const n=[...vis.air].reduce((z,k)=>{const[x,y]=k.split(',').map(Number);P.w.g.forEach((r,b)=>[...r].forEach((t,a)=>{if('qL'.includes(t)&&Math.abs(a-x)+Math.abs(b-y)<4)z.add(a+','+b)}));return z},new Set()).size;lo=Math.min(lo,n);av+=n/70}P.lv=1;P.w=gen(1);got={};const w=P.w,[x,y]=w.p;setT(w,x,y+1,'q');lookAt();popQ();return[lo,got.q>0,gotN(),getT(w,x,y+1),av]}""");print('石',t);assert t[0]>=2 and t[4]>=2.8 and t[1] and t[2]==0 and t[3]=='.',t
        # 窓口で開ける → 習った字になる
        await p.evaluate("()=>{busy=false;const k=newK(C)[0];window.NK=k;CD().box=[{L:1,sealed:true,k,n:1,rare:0}];digHub(C)}");await p.wait_for_selector('#gW');await p.screenshot(path=OUT+'/long_hub.png');await p.evaluate("()=>{sealWrite=async()=>({note:''});crackReveal=async()=>false;deskUI()}");await p.click('.dst');await p.wait_for_function('()=>isKnown(C,NK)&&!CD().box.length');print('窓口 ok')
        # 長さの切りかえ: 条件とねだんが変わり、戻すと戻る
        async def st():return await p.evaluate("()=>{const n=nushiInfo(C);return[!!n.long,!!n.part,n.need,QS[3].c.i1,TOOL.pick.l[2][1].o]}")
        a=await st();await p.evaluate("()=>digHub(C)");await p.click('#gM');await p.click('#hL');await p.screenshot(path=OUT+'/long_menu.png');await p.click('[data-l="1"]');s=await st();await p.click('#gM');await p.click('#hL');await p.click('[data-l="0"]');z=await st();print(a,s,z);assert a[0] and s[1] and s[2]<=60 and s[3]==4 and s[4]==36 and z==a and a[3]>4,(a,s,z)
        # 前から遊んでいるキャラ: 1つの層は 100字まで
        await p.evaluate(MK,[6,5,{'old':1}]);t=await p.evaluate("()=>[C.mig,nushiInfo(C).need]");print('前からのキャラ',t);assert t==[1,100],t
        print(e);await b.close();assert not e
asyncio.run(main())
