import sys,os,glob
from PIL import Image,ImageDraw
pat,out=sys.argv[1],sys.argv[2]; W=int(sys.argv[3]) if len(sys.argv)>3 else 1600
fs=sorted(glob.glob(pat))
x=y=rowh=0; items=[]
for f in fs:
    im=Image.open(f).convert('RGBA')
    s=min(1.0,380/max(im.size)); 
    if max(im.size)<64: s=2
    im=im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))))
    if x+im.width>W: x=0;y+=rowh+14;rowh=0
    items.append((x,y,im,os.path.basename(f).split('_')[-3])); x+=im.width+6; rowh=max(rowh,im.height)
H=y+rowh+14
bg=Image.new('RGBA',(W,H),(60,90,120,255)); d=ImageDraw.Draw(bg)
for x,y,im,lab in items:
    bg.alpha_composite(im,(x,y+12)); d.text((x,y),lab,fill=(255,255,0,255))
bg.convert('RGB').save(out); print(out,len(fs),bg.size)
