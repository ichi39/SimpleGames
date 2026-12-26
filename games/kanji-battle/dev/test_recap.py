"""「これまでの おはなし」が出る条件と、全種類の画面"""
from paths import *
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();p=await b.new_page(viewport={'width':375,'height':667});e=[];p.on('pageerror',lambda x:e.append(str(x)));await p.goto(U)
        async def st(seen,ld,rc,runs=30,extra=''):
            await p.evaluate("([s,ld,rc,runs])=>{const c={name:'ホリ',color:2,rank:4,m:{},layer:3,kn:[1,2,3,4].map(g=>BYG[g].join('')).join('')};DB.chars[0]=c;const D=digInit(c);window.C=c;const k=STORY.findIndex(x=>x.id===s);STORY.slice(0,k+1).forEach((x,j)=>D.seen[x.id]=j+1);SCENES.forEach(x=>D.seen[x.id]=1);D.runs=runs;D.scr=runs-1;D.ask=runs;const d=dayNo();if(ld!==null)D.ld=d-ld;if(rc!==null)D.rc=d-rc;digHub(c)}",[seen,ld,rc,runs]);await p.wait_for_timeout(150)
            r=await p.evaluate("document.querySelector('#rB')?'あらすじ':document.querySelector('#sNx')?'ばめん':'ギルド'");o=r
            if r=='あらすじ':
                await p.wait_for_timeout(900);await p.screenshot(path=OUT+'/rc.png');await p.click('#rB');await p.wait_for_timeout(200);o+='→'+await p.evaluate("document.querySelector('#rB')?'あらすじ':document.querySelector('#sNx')?'ばめん':'ギルド'")
            return o
        print('まえの ばめんから 4にち・つぎの ばめん あり',await st('d3',0,4));print('きのうも ばめん',await st('d3',1,1));print('ひさしぶり',await st('d5',5,5));print('ふるい きろく（ひづけ なし）',await st('d3',None,None));print('ほぼ はじめ',await st('a1',9,9,1));print('おわった あと',await st('fin',9,9))
        # ぜんぶの あらすじ
        await p.evaluate("()=>{const o=inkOf(C);['大','水','門','米','主','鉄','来','魚','気','急','敵','高','閉','私','所'].forEach(k=>o.w[k]=inkEnc(refPts(k).map(s=>s.map(([x,y])=>[x*360/109,y*360/109]))))}")
        n=await p.evaluate("RECAP.length")
        for i in range(n):
            await p.evaluate("i=>{recapScreen(C,RECAP[i])}",i);await p.wait_for_timeout(1700 if i in(5,8) else 500);await p.screenshot(path=f'{OUT}/rc{i}.png')
        print(n,e);await b.close()
    from PIL import Image
    o=Image.new('RGB',(8*250,2*340))
    for i in range(16):o.paste(Image.open(f'{OUT}/rc{i}.png').convert('RGB').resize((248,441)).crop((0,0,248,338)),(i%8*250,i//8*340))
    o.save(OUT+'/rcm.png')
asyncio.run(main())
