# usage: slice.py sheet.png rows "name1|name2|..."  (names in reading order)
import sys,numpy as np
from PIL import Image
from scipy import ndimage
sheet,rows,names=sys.argv[1],int(sys.argv[2]),sys.argv[3].split("|")
im=Image.open(sheet).convert("RGBA"); a=np.array(im)[:,:,3]
mask=ndimage.binary_dilation(a>16,iterations=int(sys.argv[4]) if len(sys.argv)>4 else 6)
lab,n=ndimage.label(mask)
objs=[s for s in ndimage.find_objects(lab) if (s[0].stop-s[0].start)*(s[1].stop-s[1].start)>3000]
if len(objs)!=len(names): print("WARN found",len(objs),"expected",len(names))
H=im.size[1]
objs.sort(key=lambda s:(int(((s[0].start+s[0].stop)/2)/(H/rows)), s[1].start))
for s,nm in zip(objs,names):
    y0,y1,x0,x1=max(s[0].start-2,0),min(s[0].stop+2,H),max(s[1].start-2,0),min(s[1].stop+2,im.size[0])
    crop=im.crop((x0,y0,x1,y1))
    # clear stray pixels of other components
    sub=lab[y0:y1,x0:x1]; lid=np.bincount(sub[sub>0]).argmax()
    arr=np.array(crop); arr[sub!=lid,3]=0
    Image.fromarray(arr).save(f"parts/{nm}.png"); print(nm,crop.size)
