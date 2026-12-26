"""てほんちょうと、いしの ずかん: 自分の字が増える、新しい字の印、くらべる画面、学年のお祝い。はみ出し、まとめて出ないか"""
from paths import *
import asyncio
from playwright.async_api import async_playwright
INIT="""n=>{const c={name:'ホリ',color:2,rank:1,m:{},layer:0,kn:BYG[1].join('')};DB.chars[0]=c;const D=digInit(c);D.vs=1;STORY.concat(SCENES).forEach(x=>D.seen[x.id]=1);delete D.seen.fin;pgOf(c);D.runs=30;D.ask=30;D.scr=29;C=c;window.add=n=>{BYG[1].filter(k=>!c.m[k]).slice(0,n).forEach(k=>c.m[k]={n:2,v:1,d:1})};add(n)}"""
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
            await p.evaluate(INIT,9);await p.evaluate("()=>{const o=inkOf(C);BYG[1].slice(0,30).forEach(k=>o.f[k]=o.l[k]=inkEnc(refPts(k).map(s=>s.map(([x,y])=>[x*3.3,y*3.3]))));C.dig.bs=9;digHub(C)}")
            await p.evaluate("()=>{add(1);C.dig.scr=-1;digHub(C)}");await ck('10字で、ごほうびや割り込みは出ない',[await p.locator('.pgd').count(),await p.locator('#hb').count()],[0,1]);await ck('増えた数がわかる',await p.inner_text('#gK'),'てほんちょう +1')
            await p.click('#gK');await ck('新しい字が入る',await p.locator('.thc.nw').count(),1);await fit('new');await p.click('#bB');await ck('見たら消える',await p.inner_text('#gK'),'てほんちょう')
            await p.evaluate("()=>{add(3);C.dig.bs=13;kanjiBook(C)}");await fit('now');await ck('いまのページ',await p.locator('.thc[data-k]').count(),3)
            await p.click('#kP');await p.locator('.thc').nth(2).click();await fit('sel');await ck('てほんと、はじめてと、いま',await p.locator('.thi>div').count(),3)
            await p.click('#bB');await p.evaluate("()=>{P.g.shelf=1;C.dig.gems.kokuyo={n:3,k:3,p:0};gemDex(C)}");await fit('dex');await ck('石の数',await p.locator('.zkc').count(),6);await p.evaluate("()=>{C.layer=3;C.rank=4;gemDex(C)}");await p.click('#kP');await ck('層でめくる',await p.inner_text('.zkh b'),await p.evaluate('DLAYER[2]'));await fit('dex3')
            await p.evaluate("()=>{C.layer=0;C.rank=1;add(99);digHub(C)}");await ck('学年のお祝い',await p.locator('.bkc').count(),1);await fit('grade');await p.click('#pN');await p.wait_for_timeout(50);await ck('終わり',await p.locator('#hb').count(),1)
            await p.evaluate("()=>{kanjiBook(C)}");await ck('金のしおり',await p.locator('.tbs .au').count(),1)
            await p.evaluate("()=>{delete C.dig.pg;delete C.dig.bk;delete C.dig.bs;digHub(C)}");await ck('前から遊ぶ子に、まとめて出さない',[await p.locator('.bkc').count(),await p.inner_text('#gK')],[0,'てほんちょう'])
        print('ERR');print(bad);await b.close()
asyncio.run(main())
