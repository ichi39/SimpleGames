"""一覧ページの絵 ../thumb.png を、ゲームの絵と書き順データから作る"""
from paths import *
import asyncio,base64
from playwright.async_api import async_playwright
JS="""()=>{const cv=document.createElement('canvas');cv.width=640;cv.height=360;const g=cv.getContext('2d');g.imageSmoothingEnabled=false;g.save();g.scale(2,2);drawBG(g,320,180,'cave');g.restore();
const R=(x,y,w,h,c)=>{g.fillStyle=c;g.fillRect(x,y,w,h)};
g.fillStyle='#0a0612';g.globalAlpha=.5;g.fillRect(0,0,640,360);g.globalAlpha=1;
const glow=(x,y,r,c)=>{const q=g.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,c);q.addColorStop(1,'#0000');g.fillStyle=q;g.fillRect(0,0,640,360)};
glow(215,250,260,'#ffb84a88');glow(470,215,180,'#ffe27a77');
// 岩の中で光る字
g.save();g.translate(385,128);g.scale(1.6,1.6);g.lineCap='round';g.lineJoin='round';for(const[c,w]of[['#2b1b2e',15],['#d89a20',10],['#fff3b0',5]]){g.strokeStyle=c;g.lineWidth=w;KD['石'].d.forEach(d=>g.stroke(new Path2D(d)))}g.restore();
[[345,170,'#7ad0ff'],[590,190,'#ff9ad0'],[352,280,'#a8f08a'],[600,290,'#ffd84a']].forEach(([x,y,c])=>{R(x-14,y-14,28,28,'#2b1b2e');R(x-10,y-10,20,20,c);R(x-7,y-7,6,6,'#fff')});
const im=heroSprite(0,11);const by=338;g.drawImage(im,120,by-im.height);
g.save();g.translate(286,244);g.rotate(.5);R(-7,-46,14,98,'#2b1b2e');R(-4,-43,8,92,'#8a5a2a');[['#2b1b2e',22],['#c8d0dc',12]].forEach(([c,w])=>{g.strokeStyle=c;g.lineWidth=w;g.beginPath();g.moveTo(-50,-22);g.quadraticCurveTo(0,-62,50,-22);g.stroke()});g.restore();
// ランタン
{const x=74,y=286;R(x-9,y-22,18,6,'#2b1b2e');R(x-16,y-16,32,44,'#2b1b2e');R(x-11,y-10,22,30,'#ffb84a');R(x-6,y-4,12,20,'#fff3b0')}
g.font='900 66px "Noto Sans CJK JP","Noto Sans JP",sans-serif';g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';g.strokeStyle='#2b1b2e';g.lineWidth=18;g.strokeText('かんじほりびと',320,64);g.fillStyle='#8a5a10';g.fillText('かんじほりびと',320,69);g.fillStyle='#ffd84a';g.fillText('かんじほりびと',320,64);
return cv.toDataURL()}"""
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();p=await b.new_page();await p.goto('file://'+HERE+'/../index.html');d=await p.evaluate(JS);open(HERE+'/../thumb.png','wb').write(base64.b64decode(d.split(',')[1]));await b.close()
asyncio.run(main())
