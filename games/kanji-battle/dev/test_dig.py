"""全部の層を、自動で遊ぶ（層ごとに同時）。建物が全部直り、ぬしの扉が開いて次の層へ進めるか。何回目に何が直ったかも出す。引数で層をしぼれる（1〜7）"""
from paths import *
import asyncio,sys
from playwright.async_api import async_playwright
async def one(b,L):
    p=await b.new_page(viewport={'width':320 if L%2 else 375,'height':568 if L%2 else 667});e=[];p.on('pageerror',lambda x:e.append(str(x)))
    await p.goto(U);await p.evaluate(open(HERE+'/dig_player.js',encoding='utf8').read());await p.evaluate('L=>{window.TZT=L>0;window.MAXR=L===6?12:110;INIT(L)}',L);out=await p.evaluate('RUNALL(110000)');end=bool(out) and (out[-1][:5]=='nushi' or out[-1]=='end' and L==6)
    if not end:await p.screenshot(path=f'{OUT}/dig_stuck{L}.png')
    print(f'{L+1}層','まで進んだ' if end else 'おわらない',await p.evaluate("()=>`${CD().runs-R0}回 ふっこう${bCnt()} こいし${IV.o} ふういん${window.SQ||0} とくべつ${window.RR||0} 新しい穴${window.NH||0} たからもの${Object.keys(P.tz||{}).length} 1回に${(CELL.reduce((a,b)=>a+b,0)/CELL.length).toFixed(1)}マス もちかえり${(HS.reduce((a,b)=>a+b,0)/HS.length).toFixed(1)} おねがい${JSON.stringify(window.RD||{})}`"),'|',' | '.join(out),flush=True);await p.close();return e+([] if end else [f'{L+1}層がおわらない'])
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();S=[int(a)-1 for a in sys.argv[1:]] or range(7);q=asyncio.Semaphore(4)
        async def go(L):
            async with q:return await one(b,L)
        r=await asyncio.gather(*[go(L) for L in S]);print(sum(r,[]));await b.close()
asyncio.run(main())
