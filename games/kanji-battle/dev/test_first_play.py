"""キャラを作って、1回掘るまで。書いた字の保存も見る"""
from paths import *
import asyncio,json
from playwright.async_api import async_playwright
async def draw(p,sel,k,jit=0):
    pts=await p.evaluate("k=>refPts(k).map(s=>s.filter((_,i)=>i%3===0||i===s.length-1))",k)
    b=await p.locator(sel).bounding_box();S=b['width']/109
    for s in pts:
        await p.mouse.move(b['x']+s[0][0]*S,b['y']+s[0][1]*S);await p.mouse.down()
        for x,y in s[1:]:await p.mouse.move(b['x']+x*S,b['y']+y*S)
        await p.mouse.up()
async def walk(p,shots=None,name=''):
    out=[];n=0
    while await p.locator('.scn #sNx').count():
        t=(await p.inner_text('#sn'))+':'+(await p.inner_text('#st'));out.append(t)
        if shots and n in shots:await p.screenshot(path=f'{OUT}/{name}{n}.png')
        n+=1;await p.click('#sNx');(await p.click('#sNx')) if await p.locator('#sNx').count() else None;await p.wait_for_timeout(40)
    return out
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();c=await b.new_context(viewport={'width':375,'height':667},device_scale_factor=2);p=await c.new_page()
        errs=[];p.on('pageerror',lambda e:errs.append(str(e)));p.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
        await p.goto(U);await p.wait_for_timeout(500);print('ERR0',errs);await p.get_by_role('button',name='ほりびと').click(timeout=4000);await p.click('.slot >> nth=0');await p.fill('#nm','はな');await p.click('#bOK');await p.click('.slot >> nth=0')
        print('A1',await walk(p,[1],'a1_'));print('hub',await p.locator('#gD').count())
        hub="()=>digHub(DB.chars[0])"
        # 1回だけ本当に掘る
        await p.click('#gD');await p.wait_for_timeout(300);await p.screenshot(path=OUT+'/board.png')
        await p.evaluate("()=>tapG(6,3)");await p.click('[data-t="1"]');await p.wait_for_selector('#wP')
        t=await p.inner_text('.prm');k=await p.evaluate("t=>KDATA.find(r=>(SCEX[r[0]]||r[2]).replace(/[【】]/g,'')===t.trim())[0]",t);await draw(p,'#wP',k);await p.click('#wOK');await p.wait_for_function('()=>!busy',timeout=20000);await p.click('#xh');await p.wait_for_selector('#sNx,#gD')
        print('A2',await walk(p))
        print('dug',k,await p.evaluate("()=>{const o=inkOf(DB.chars[0]);return [o.n,o.f,o.l,o.x]}"),'runs',await p.evaluate("()=>DB.chars[0].dig.runs"))
        for r in [1,1,3,5,5,8,12]:
            await p.evaluate("r=>{DB.chars[0].dig.runs=r;DB.chars[0].dig.ask=r;digHub(DB.chars[0])}",r);print(r,await walk(p,[1,2] if r==3 else None,f'r{r}_'))
        # 進み50%
        await p.evaluate("()=>{const c=DB.chars[0];setKnown(c,BYG[1],true);storyProg(c,nushiInfo(c));c.dig.runs=26;c.dig.ask=26;BYG[1].slice(0,Math.ceil(c.ln.to*.6)).forEach(k=>{c.m[k]={n:1,v:1,d:1}});digHub(c)}")
        print('prog',await p.evaluate("()=>storyProg(DB.chars[0],nushiInfo(DB.chars[0]))"))
        while await p.locator('#sNx').count():await p.click('#sNx');await p.wait_for_timeout(20)
        await p.wait_for_selector('#wP');await p.screenshot(path=OUT+'/write.png');await draw(p,'#wP','大');await p.click('#wOK');await p.wait_for_selector('#wS',timeout=15000);await p.wait_for_timeout(100);await p.screenshot(path=OUT+'/confirm.png')
        await p.locator('#cc button').first.click();await p.wait_for_timeout(100);print('A7b',await walk(p,[0],'wall'))
        await p.evaluate("()=>deskUI()");await p.screenshot(path=OUT+'/guild.png')
        # ひとこと
        got=[]
        for r in range(27,75):
            await p.evaluate("r=>{const D=DB.chars[0].dig;D.runs=r;D.ask=r;['duel'].forEach(k=>D.seen[k]=1);digHub(DB.chars[0])}",r)
            if await p.locator('.hln').count():got.append((r,await p.inner_text('.hln')))
            if r==32:await p.screenshot(path=OUT+'/hub.png')
        for g in got:print(g)
        await p.evaluate("()=>{const c=DB.chars[0];c.dig.runs=80;c.dig.ask=80;BYG[1].forEach(k=>{c.m[k]={n:1,v:1,d:1}});digHub(c)}");print('A8',await walk(p));print('nushi btn',await p.inner_text('#gE'))
        await p.evaluate("()=>{const c=DB.chars[0];c.layer=1;c.rank=2;digHub(c)}");print('A9',await walk(p,[3],'a9_'));print('after',await p.locator('#gD').count());await p.evaluate("()=>{const c=DB.chars[0];c.layer=0;c.rank=1}")
        await p.evaluate("()=>storyList(DB.chars[0])");await p.screenshot(path=OUT+'/list.png');n=await p.locator('.so').count();await p.locator('.so').nth(2).click();await p.wait_for_timeout(100);print('reread',n,len(await walk(p)))
        # 日記
        await p.evaluate("()=>diaryScreen(DB.chars[0])");print('diary ok',await p.locator('#dS').count())
        # とばす（書く場面は残る）
        await p.evaluate("()=>{const c=DB.chars[0];c.layer=0;c.rank=1;c.ln={L:0,g:goalOf(c),to:46};delete c.dig.seen.a7;delete inkOf(c).w['大'];digHub(c)}");await p.click('#sSk');print('skip->write',await p.locator('#wP').count())
        # 途中の層の既存記録
        r=await p.evaluate("()=>{const mk=(l,run,rk)=>{const c={name:'x',color:1,rank:rk,m:{},layer:l,kn:''};digInit(c).runs=run;const s=storyNext(c);return s&&s.id};return [mk(2,40,3),mk(0,40,1),mk(0,0,6),mk(0,3,7)]}");print('existing',r)
        # 容量
        z=await p.evaluate("""()=>{const c={m:{}},ks=[];for(let g=1;g<=6;g++)ks.push(...BYG[g]);const j=()=>Math.random()*10-5;const mk=k=>inkEnc(refPts(k).map(s=>s.map(([x,y])=>[(x+j()*.4)*360/109,(y+j()*.4)*360/109])));const f={},l={},x=[];ks.forEach(k=>{f[k]=mk(k);l[k]=mk(k)});for(let i=0;i<300;i++)x.push([ks[i*3],mk(ks[i*3])]);const t=JSON.stringify({n:1,f,l,x,w:{}});let big=t;
          localStorage.clear();let n=0;try{for(;n<40;n++)localStorage.setItem(INK_KEY+'t'+n,t)}catch(e){}
          DB.chars[0].name='まもる';DB.pad='z'.repeat(300000);save();const ok=(localStorage.getItem(KEY)||'').includes('まもる');return{chars:t.length,perKanji:Object.values(f).join('').length/ks.length,fit:n,saveOK:ok}}""");print('size',z)
        # 見え方の比較
        await p.evaluate("""()=>{App.innerHTML='<canvas id="q" width="600" height="300"></canvas>';const g=$('#q').getContext('2d');g.fillStyle='#fffaf0';g.fillRect(0,0,600,300);[...'鉄龍議口飛'].filter(k=>KD[k]).forEach((k,i)=>{const s=refPts(k).map(s=>s.map(([x,y])=>[x*360/109,y*360/109]));inkDraw(g,inkEnc(s),10+i*145,10,135,'#222',6);g.strokeStyle='#a33';g.lineWidth=5;drawKPath(g,k,10+i*145,155,135)})}""");await p.locator('#q').screenshot(path=OUT+'/enc.png')
        print('ERR',errs);await b.close()
asyncio.run(main())
