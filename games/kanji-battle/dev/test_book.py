"""じの ほん: ページと学年が完成したときの画面、ずかんの「じの ほん」。はみ出し、二重のお祝いがないか"""
from paths import *
import asyncio
from playwright.async_api import async_playwright
INIT="""n=>{const c={name:'ホリ',color:2,rank:1,m:{},layer:0,kn:BYG[1].join('')};DB.chars[0]=c;const D=digInit(c);D.vs=1;STORY.concat(SCENES).forEach(x=>D.seen[x.id]=1);delete D.seen.fin;pgOf(c);D.runs=30;D.ask=30;D.scr=29;window.C=c;window.add=n=>{BYG[1].filter(k=>!c.m[k]).slice(0,n).forEach(k=>c.m[k]={n:2,v:1,d:1})};add(n)}"""
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();bad=[]
        for w,h in[(320,568),(375,667)]:
            p=await b.new_page(viewport={'width':w,'height':h});p.on('pageerror',lambda x:bad.append(str(x)));await p.goto(U)
            async def fit(t):
                await p.wait_for_timeout(250);await p.screenshot(path=f'{OUT}/book_{w}_{t}.png');r=await p.evaluate("()=>[document.documentElement.scrollHeight,innerHeight,document.documentElement.scrollWidth,innerWidth]");print(w,t,r)
                if r[0]>r[1]+1 or r[2]>r[3]:bad.append([w,t,r])
            async def ck(t,v,want):
                print(w,t,v)
                if v!=want:bad.append([w,t,v,want])
            await p.evaluate(INIT,9);await p.evaluate("()=>digHub(C)");await ck('9字では出ない',await p.locator('#pD').count(),0)
            await p.evaluate("()=>{add(1);C.dig.scr=C.dig.runs;digHub(C)}");await ck('物語の直後は出さない',await p.locator('#pD').count(),0)
            await p.evaluate("()=>{C.dig.scr=-1;digHub(C)}");await p.wait_for_selector('.pgd.rw',timeout=6000);await fit('page');await p.click('#pN');await ck('1ページで1回だけ',[await p.locator('#hb').count(),await p.evaluate("()=>C.dig.pgs")],[1,1])
            await p.evaluate("()=>{add(3);kanjiBook(C)}");await fit('now');await ck('いまのページ',await p.locator('.pgc[data-k]').count(),3)
            await p.click('#kP');await p.locator('.pgc').nth(2).click();await fit('sel');await ck('字の説明',await p.locator('.pgi b').count(),1)
            await p.click('#xG');await p.wait_for_timeout(50);await p.click('#xK');await p.click('#bB');await p.wait_for_timeout(50);await ck('ギルドへ戻る',await p.locator('#hb').count(),1)
            await p.evaluate("()=>{add(99);digHub(C)}")
            n=0
            while await p.locator('#pD').count():await p.locator('#pD').click(position={'x':5,'y':5});await p.wait_for_selector('.pgd.rw');await p.click('#pN');n+=1;await p.wait_for_timeout(40)
            await ck('残りのページ',n,7);await ck('学年の本',await p.locator('.bkc').count(),1);await fit('grade');await p.click('#pN');await p.wait_for_timeout(50);await ck('終わり',await p.locator('#hb').count(),1)
            await p.evaluate("()=>{delete C.dig.pg;delete C.dig.bk;delete C.dig.pgs;digHub(C)}");await ck('前から遊ぶ子に、まとめて出さない',await p.locator('#pD,.bkc').count(),0)
        print('ERR');print(bad);await b.close()
asyncio.run(main())
