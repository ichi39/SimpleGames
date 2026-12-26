"""1層を、最初から、3つの建物が直って22回掘るまで自動で遊ぶ（4通り同時）。何回目に何が直ったかも出す"""
from paths import *
import asyncio,re,time
from playwright.async_api import async_playwright
async def one(b,i):
    p=await b.new_page(viewport={'width':320 if i%2 else 375,'height':568 if i%2 else 667});e=[];p.on('pageerror',lambda x:e.append(str(x)));out=[];end=False
    await p.goto(U);await p.evaluate(open(HERE+'/dig_player.js',encoding='utf8').read());await p.evaluate('INIT()');t=time.time()
    while time.time()-t<100:
        r=await p.evaluate('STEP()') or ''
        if re.search('fix|up|quest|stuck|end',r):out.append(r)
        if r=='end':end=True;break
        await p.wait_for_timeout(20)
    print(i,'まで進んだ' if end else '時間切れ',await p.evaluate("()=>CD().runs+'回 ふっこう'+bCnt()+' こいし'+IV.o+' ふういん'+(window.SQ||0)+' ものがたり'+Object.keys(CD().seen).length"),' | '.join(out));return e+([] if end else ['おわらない'])
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();r=await asyncio.gather(*[one(b,i) for i in range(4)]);print(sum(r,[]));await b.close()
asyncio.run(main())
