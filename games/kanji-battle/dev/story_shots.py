"""物語の全場面を、動く絵の始まりと間もふくめて撮り、一覧の画像にする。引数で場面をしぼれる（例: b5,c3）"""
from paths import *
import asyncio,sys,os,glob
from playwright.async_api import async_playwright
from PIL import Image,ImageDraw,ImageFont
D=OUT+'/story';ONLY=sys.argv[1].split(',') if len(sys.argv)>1 else None
os.makedirs(D+'/x',exist_ok=True)
for f in glob.glob(D+'/x/*')+glob.glob(D+'/sheet*'):os.remove(f)
SET="""()=>{const c={name:'ホリ',color:2,rank:6,m:{},layer:5,sho:true,kn:[1,2,3,4,5,6].map(g=>BYG[g].join('')).join('')};DB.chars[0]=c;digInit(c);window.C=c;const o=inkOf(c),J=(k,a)=>inkEnc(refPts(k).map(s=>s.map(([x,y])=>[x*360/109+Math.sin(y/9+x)*a+(Math.random()-.5)*a,y*360/109+Math.cos(x/11)*a])));['大','水','門','米','主','鉄','来','魚','気','急','敵','高','閉','私','所','開'].forEach(k=>o.w[k]=J(k,5));[1,2,3,4,5,6].forEach(g=>BYG[g].slice(0,40).forEach((k,i)=>{o.f[k]=J(k,8);if(i%4===0)o.x.push([k,J(k,30)])}));o.n=1234}"""
async def one(b,ids,out):
    p=await b.new_page(viewport={'width':375,'height':667});e=[];p.on('pageerror',lambda x:e.append(str(x)));await p.goto(U);await p.evaluate(SET)
    for i in ids:
        await p.evaluate("i=>{const k=STORY.findIndex(s=>s.id===i);C.dig.seen={};STORY.slice(0,k).forEach((s,j)=>C.dig.seen[s.id]=j+1);window.dn=0;window.pk='';const S=STORY[k];playStory(C,{...S,S:S.S.filter(x=>!x.write&&!x.act)},true).then(()=>window.dn=1)}",i)
        n=0
        for _ in range(60):
            if await p.evaluate('window.dn'):break
            w=0
            while await p.evaluate("()=>{const q=document.querySelector('#sT');return !!q&&q.style.visibility==='hidden'}"):
                if w==0:await p.wait_for_timeout(300);await p.screenshot(path=f'{D}/x/{i}_{n:02d}w.png',clip=dict(x=0,y=0,width=375,height=375))
                await p.wait_for_timeout(50);w+=1
            pic=await p.evaluate("document.querySelector('#sP')?.dataset.p||''");new=pic and pic!=await p.evaluate('window.pk');await p.evaluate("v=>{window.pk=v}",pic)
            if new:await p.wait_for_timeout(350);await p.screenshot(path=f'{D}/x/{i}_{n:02d}a.png',clip=dict(x=0,y=0,width=375,height=375))
            for _ in range(120):
                if await p.evaluate("document.querySelector('#sT')?.classList.contains('end')"):break
                await p.wait_for_timeout(50)
            await p.wait_for_timeout(1500 if new else 120);await p.screenshot(path=f'{D}/x/{i}_{n:02d}b.png',clip=dict(x=0,y=0,width=375,height=375));n+=1
            await p.click('#sNx');await p.wait_for_timeout(60)
    out+=e;await p.close()
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();p=await b.new_page();await p.goto(U);ids=await p.evaluate("STORY.map(s=>[s.id,s.L,s.n])");await p.close();I=[x[0] for x in ids if not ONLY or x[0] in ONLY];err=[];await asyncio.gather(*[one(b,I[k::3],err) for k in range(3)]);print(err);await b.close()
    N={x[0]:(x[1],x[2]) for x in ids};F=ImageFont.truetype(glob.glob('/usr/share/fonts/**/*CJK*',recursive=True)[0],14);L=[]
    for i in I:L+=[(i,f) for f in sorted(glob.glob(f'{D}/x/{i}_[0-9]*.png'))]
    k=0
    for s in range(0,len(L),24):
        o=Image.new('RGB',(6*262,4*284),'#222');d=ImageDraw.Draw(o)
        for j,(i,f) in enumerate(L[s:s+24]):
            x,y=j%6*262,j//6*284;o.paste(Image.open(f).convert('RGB').resize((258,258)),(x,y+22));c=f[-5];num=f[-7:-5];d.text((x+4,y+2),f'{N[i][0]}層 {N[i][1]} {int(num)+1}'+{'a':'（絵が出た直後）','w':'（絵だけの間）','b':''}[c],font=F,fill='#ffe080')
        o.save(f'{D}/sheet{k:02d}.png');k+=1
    print(len(L),k)
asyncio.run(main())
