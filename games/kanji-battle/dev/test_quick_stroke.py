"""さっと払った線、点、指が重なった線が、書く画面4つで消えずに見えるか"""
from paths import *
import asyncio
from playwright.async_api import async_playwright
OPEN={
 'battle':("()=>{App.innerHTML='<div id=\"tq\"></div>';writeKanji($('#tq'),'三',{},{})}",'#wP'),
 'dig':("()=>{App.innerHTML='<div class=\"dg\"><div id=\"dgb\"></div></div>';digPad($('.dg'),{view(){}},'三',DB.chars[0],1,false)}",'#wP'),
 'seal':("()=>{sealWrite(DB.chars[0],{k:'三',L:0})}",'#slP'),
 'door':("()=>{lastDoor(DB.chars[0])}",'#ldP')}
# 指の動きを、同じ1コマの中で送る。[種類, 指の番号, x, y]（x・y は 0〜1）
CASES={
 'flick':([['down',1,.2,.3],['up',1,.8,.3]],[[.5,.3]]),                 # move が1つも来ない
 'cancel':([['down',1,.2,.3],['move',1,.8,.3],['cancel',1,0,0]],[[.5,.3]]),
 'dot':([['down',1,.5,.3],['up',1,.5,.3]],[[.5,.3]]),
 'palm':([['down',1,.2,.3],['move',1,.4,.3],['down',2,.2,.7],['up',2,.2,.7],['move',1,.7,.3],['up',1,.8,.3]],[[.3,.3],[.65,.3]]),      # 途中で別の指がさわっても、線が切れない
 'lost_up':([['down',1,.2,.3],['move',1,.8,.3],['down',1,.2,.7],['up',1,.8,.7]],[[.5,.3],[.5,.7]]),      # 離した知らせが来ない
 'overlap':([['down',1,.2,.3],['move',1,.8,.3],['down',2,.2,.7],['up',1,.8,.3],['move',2,.8,.7],['up',2,.8,.7]],[[.5,.3],[.5,.7]])}
FIRE="""([sel,ev,stub])=>{const c=document.querySelector(sel),r=c.getBoundingClientRect();if(stub)c.setPointerCapture=()=>{};
  ev.forEach(([t,id,x,y])=>c.dispatchEvent(new PointerEvent('pointer'+t,{pointerId:id,pointerType:'touch',isPrimary:id===1,bubbles:true,cancelable:true,clientX:r.left+x*r.width,clientY:r.top+y*r.height})))}"""
SNAP="""([sel,x,y])=>{const c=document.querySelector(sel),w=Math.round(c.width*.02);return [...c.getContext('2d').getImageData(Math.round(c.width*x-w/2),Math.round(c.height*y-w/2),w,w).data]}"""
async def one(b,pad,js,sel,bad):
    p=await b.new_page(viewport={'width':375,'height':667},has_touch=True);p.on('pageerror',lambda e:bad.append(str(e)))
    await p.goto(U);await p.wait_for_timeout(400)
    await p.evaluate("()=>{const c={name:'テ',color:1,rank:1,m:{},layer:0,kn:''};DB.chars[0]=c;digInit(c);C=c}")
    lim=25 if pad=='door' else 12      # 何もない所どうしの差: 門は もとの字が うすく見えるので17、ほかは5くらい
    for name,(ev,at) in list(CASES.items())+[('released',CASES['flick'])]:
        if pad=='seal' and name=='dot':continue      # 封印の石は、軽くさわっただけの点を わざと数えない
        await p.evaluate(js);await p.wait_for_selector(sel);await p.wait_for_timeout(2300 if pad=='seal' else 900 if pad=='door' else 150)
        if pad=='seal':z={.3:.22,.7:.5,0:0};ev=[[t,i,x,z[y]] for t,i,x,y in ev];at=[[x,z[y]] for x,y in at]   # 「三」の1画目・2画目の高さ
        await p.evaluate(FIRE,[sel,ev,name!='released'])      # released: もう離れた指なので、capture が失敗する
        await p.wait_for_timeout(900)                         # 書いた直後の光が消えたあと
        for x,y in at:                                        # 線の上と、少し下（何もない所）の明るさをくらべる
            on=await p.evaluate(SNAP,[sel,x,y]);off=await p.evaluate(SNAP,[sel,x,y+.12])
            d=abs(sum(on)-sum(off))/len(on);ok=d>lim
            print(pad,name,(x,y),round(d),'OK' if ok else 'NG')
            if not ok:bad.append(f'{pad} {name} {(x,y)}')
        if name in('flick','dot'):await p.locator(sel).screenshot(path=f'{OUT}/quick_{pad}_{name}.png')
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();bad=[]
        await asyncio.gather(*(one(b,pad,js,sel,bad) for pad,(js,sel) in OPEN.items()))
        print(bad);await b.close()
asyncio.run(main())
