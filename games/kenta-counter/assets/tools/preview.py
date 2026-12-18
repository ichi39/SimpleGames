# preview.py out.png part1.png part2.png ... -> on checker bg
import sys
from PIL import Image,ImageDraw
fs=sys.argv[2:]; ims=[Image.open(f) for f in fs]
cell=200; cols=min(len(ims),5); rows=(len(ims)+cols-1)//cols
bg=Image.new("RGB",(cols*cell,rows*cell),(60,90,120))
for i,im in enumerate(ims):
    im.thumbnail((cell-16,cell-16)); x=(i%cols)*cell+(cell-im.size[0])//2; y=(i//cols)*cell+(cell-im.size[1])//2
    bg.paste(im,(x,y),im)
bg.save(sys.argv[1])
