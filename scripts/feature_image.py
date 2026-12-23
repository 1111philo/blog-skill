#!/usr/bin/env python3
"""Finish a 1111 Blog featured image: category color on tape and starfield, cut-out title lettering.

python3 feature_image.py --image art.png --category Sermons --title "Testing What Lasts" \
    --subtitle "Why 1111 is becoming an AI Safety org" --out final.jpg [--byline "Claude"] [--no-recolor]
Put | in the title to choose where lines break. Each line, and the subtitle, is then sized to fill the same width:
"Open Sourcing | My AI | Blogging Skill"
Needs: pillow, numpy, opencv-python-headless. The left 42% of the art should be blank paper.
"""
import argparse, os, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
COLORS={'announcement':'#503AA8','ai leaders':'#F2B90F','noai':'#D6408F','sermons':'#1F4E9E',
        'manifestos':'#D3302F','art':'#17806D','psa':'#EE7219','whitepaper':'#59636E'}
A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets')
TITLE,TYPE=os.path.join(A,'Anton-Regular.ttf'),os.path.join(A,'CourierPrime-Bold.ttf')
INK,WHITE=(20,18,16),(255,253,248); W=1600
def rgb(x): return tuple(int(x[i:i+2],16) for i in (1,3,5))
def lum(c):
    f=[(x/255/12.92 if x/255<=.03928 else ((x/255+.055)/1.055)**2.4) for x in c]
    return .2126*f[0]+.7152*f[1]+.0722*f[2]
def contrast(a,b):
    a,b=sorted((lum(a),lum(b))); return (b+.05)/(a+.05)
def recolor(src,c):
    """Red tape becomes the full color; blue starfield becomes a dark shade. Paper stays cream."""
    h,s,v=cv2.split(cv2.cvtColor(src,cv2.COLOR_BGR2HSV)); K=np.ones((3,3),np.uint8)
    def mask(m,n): return (cv2.GaussianBlur(cv2.morphologyEx(m.astype(np.uint8)*255,cv2.MORPH_CLOSE,K,iterations=n),(3,3),0)/255.)[...,None]
    red=mask(((h<8)|(h>172))&(s>110)&(v>90),3); blue=mask((h>95)&(h<130)&(s>70),2)
    g=cv2.cvtColor(src,cv2.COLOR_BGR2GRAY).astype(np.float32)[...,None]/255; b=np.array(c[::-1],np.float32)
    o=src*(1-red)+np.clip(b*(.55+g*1.15),0,255)*red
    o=o*(1-blue)+np.clip(b*.42*(.55+g*2.2)+np.maximum(g-.45,0)*330,0,255)*blue
    return np.clip(o,0,255).astype(np.uint8)
def size(txt,font,px,p): 
    b=ImageFont.truetype(font,px).getbbox(txt); return b[2]-b[0]+2*int(px*p[0]),b[3]-b[1]+2*int(px*p[1])
def scrap(img,x,y,txt,font,px,bg,fg,p,ang,rng):
    f=ImageFont.truetype(font,px); b=f.getbbox(txt); w,h=size(txt,font,px,p); m=24
    L=Image.new('L',(w+2*m,h+2*m),0); j=lambda:int(rng.integers(-2,3)); r=range
    pts=[(m+i,m+j()) for i in r(0,w,9)]+[(m+w+j(),m+i) for i in r(0,h,9)]+[(m+i,m+h+j()) for i in r(w,0,-9)]+[(m+j(),m+i) for i in r(h,0,-9)]
    ImageDraw.Draw(L).polygon(pts,fill=255)
    c=Image.fromarray(np.clip(np.array(bg)+rng.normal(0,5,(h+2*m,w+2*m,1)),0,255).astype(np.uint8))
    ImageDraw.Draw(c).text((m+int(px*p[0])-b[0],m+int(px*p[1])-b[1]),txt,font=f,fill=fg)
    c,L=c.rotate(ang,Image.BICUBIC),L.rotate(ang,Image.BICUBIC)
    img.paste((40,30,20),(x-m+4,y-m+6),L.filter(ImageFilter.GaussianBlur(5)).point(lambda q:int(q*.5)))
    img.paste(c,(x-m,y-m),L)
def wrap(words,font,px,p,maxw,gap):
    rows=[[]]; cur=0
    for w in words:
        n=size(w,font,px,p)[0]
        if rows[-1] and cur+n>maxw: rows.append([]); cur=0
        rows[-1].append(w); cur+=n+gap
    return rows
def fill(line,p,width,gap):
    """Largest size at which these words fit the width on one line."""
    words=line.upper().split(); px=20
    while sum(size(w,TITLE,px+1,p)[0] for w in words)+gap*(len(words)-1)<=width: px+=1
    return words,px
def main():
    a=argparse.ArgumentParser(); add=a.add_argument
    add('--image',required=True); add('--category',default=''); add('--color',default='',help='hex from the guide page, e.g. #503AA8; overrides --category'); add('--title',required=True); add('--subtitle',default='')
    add('--byline',default='Blake Bertuccelli-Booth'); add('--out',required=True); add('--no-recolor',action='store_true'); add('--width',type=int,default=620,help='width of a title with chosen line breaks; wider only if the art leaves room'); o=a.parse_args()
    hx=o.color or COLORS.get(o.category.lower())
    if not hx: sys.exit('Give --color, or a category from: '+', '.join(COLORS))
    c=rgb(hx); src=cv2.imread(o.image)
    if src is None: sys.exit('Cannot read '+o.image)
    H=round(W*src.shape[0]/src.shape[1]); src=cv2.resize(src,(W,H),interpolation=cv2.INTER_AREA if src.shape[1]>W else cv2.INTER_CUBIC)
    if not o.no_recolor: src=recolor(src,c)
    im=Image.fromarray(cv2.cvtColor(src,cv2.COLOR_BGR2RGB)); rng=np.random.default_rng(1111)
    fg=WHITE if contrast(c,WHITE)>=4 else INK; X,maxw,p,q=85,590,(.16,.12),(.4,.4)
    rh=lambda f,z,pp:size('HX',f,z,pp)[1]
    if '|' in o.title:
        for width in range(o.width,300,-10):  # widest block that fits the height
            rows=[(*fill(l,p,width,14),c,fg,14) for l in o.title.split('|')]
            if o.subtitle: rows.append((*fill(o.subtitle.replace('|',' '),p,width,8),WHITE,INK,8))
            th=sum(rh(TITLE,r[1],p)+10 for r in rows)+(16 if o.subtitle else 0)+24+rh(TYPE,28,q)
            if th<=H*.8: break
    else:
        for px in range(124,43,-4):          # largest title that fits the blank side
            s=max(38,round(px*.46)); t=wrap(o.title.upper().split(),TITLE,px,p,maxw,14); u=wrap(o.subtitle.upper().split(),TITLE,s,p,maxw,8) if o.subtitle else []
            th=len(t)*(rh(TITLE,px,p)+10)+(16+len(u)*(rh(TITLE,s,p)+10) if u else 0)+24+rh(TYPE,28,q)
            if th<=H*.74 and all(size(w,TITLE,px,p)[0]<=maxw for w in o.title.upper().split()): break
        else: sys.exit('Title is too long for the image. Use a shorter one here.')
        rows=[(r,px,c,fg,14) for r in t]+[(r,s,WHITE,INK,8) for r in u]
    y=(H-th)//2; k=0; sub=False
    for row,z,bg,col,gap in rows:
        if bg==WHITE and not sub: y+=16; sub=True
        x=X
        for w in row: scrap(im,x,y,w,TITLE,z,bg,col,p,(1.1,-.8,.9,-.5)[k%4],rng); x+=size(w,TITLE,z,p)[0]+gap; k+=1
        y+=rh(TITLE,z,p)+10
    scrap(im,X,y+24,o.byline,TYPE,28,WHITE,INK,q,.4,rng); im.save(o.out,quality=90)
    print(f'{o.out}  {W}x{H}  title contrast {contrast(c,fg):.1f}:1')
main()
