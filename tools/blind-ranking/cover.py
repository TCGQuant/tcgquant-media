"""cover.py: blind ranking covers. make(style, face_png, items[], title2, out) -> 1080x1920, key parts inside y 285-1635"""
import sys,math,numpy as np,cv2; sys.path.insert(0,'/home/claude/newreels')
from PIL import Image,ImageDraw,ImageFilter,ImageEnhance,ImageChops
from common import font
W,H=1080,1920; NAVY=(20,34,72); GREEN=(47,232,160); LIB='/home/claude/blind2/site/img/%s.webp'; SEALED='/home/claude/tcgquant-media/library/sealed/%s.png'
import os
from PIL import ImageFont
def F(sz): return ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf',sz)
def item(i,w):
    p=SEALED%i if os.path.exists(SEALED%i) else LIB%i
    im=Image.open(p).convert('RGBA'); im=im.crop(im.split()[3].point(lambda v:255*(v>8)).getbbox()); return im.resize((w,round(im.height*w/im.width)),Image.LANCZOS)
def rays(c1,c2,cx=540,cy=820,n=18):
    y,x=np.mgrid[0:H,0:W].astype(np.float32); a=np.arctan2(y-cy,x-cx); r=np.hypot(x-cx,y-cy)
    k=(np.sin(a*n)*r.clip(1)/n*1.2).clip(-1,1)*.5+.5; k=k[...,None]*.42; b=(1-(r/1250).clip(0,1))[...,None]
    c1,c2=np.array(c1,np.float32),np.array(c2,np.float32); base=c2+(c1-c2)*b; return Image.fromarray((base+(255-base)*k*.45).clip(0,255).astype(np.uint8)).convert('RGBA')
def put(bg,im,cx,cy,rot=0,sh=.5):
    if rot: im=im.rotate(rot,Image.BICUBIC,expand=True)
    x,y=round(cx-im.width/2),round(cy-im.height/2); s=Image.new('RGBA',(im.width+120,im.height+120)); m=Image.new('L',s.size); m.paste(im.split()[3],(60,60)); m=m.filter(ImageFilter.GaussianBlur(22)).point(lambda v:int(v*sh)); s.putalpha(m)
    bg.alpha_composite(s.crop((max(0,60-x),max(0,40-y),s.width,s.height)),(max(0,x-60),max(0,y-40))); 
    ox,oy=max(0,-x),max(0,-y); bg.alpha_composite(im.crop((ox,oy,im.width,im.height)),(max(0,x),max(0,y)))
def text(bg,s,cy,sz,fill,maxw=980,stroke=12,cx=540):
    f=F(sz)
    while f.getbbox(s)[2]>maxw: sz-=2; f=F(sz)
    L=Image.new('RGBA',bg.size); d=ImageDraw.Draw(L); d.text((cx,cy+10),s,font=f,anchor='mm',fill=(0,0,0,150),stroke_width=stroke,stroke_fill=(0,0,0,150)); L=L.filter(ImageFilter.GaussianBlur(9)); bg.alpha_composite(L)
    ImageDraw.Draw(bg).text((cx,cy),s,font=f,anchor='mm',fill=fill,stroke_width=stroke,stroke_fill=NAVY)
def face(png,scale,erase=()):
    im=Image.open(png).convert('RGBA'); a=np.array(im)
    for x0,y0,x1,y1 in erase: a[y0:y1,x0:x1,3]=0
    a[...,3]=np.where(a[...,3]<110,0,a[...,3]); n,l,st,_=cv2.connectedComponentsWithStats((a[...,3]>0).astype(np.uint8)); a[l!=1+st[1:,4].argmax()]=0
    m=cv2.erode(a[...,3],np.ones((3,3),np.uint8),iterations=2); a[...,3]=cv2.GaussianBlur(m,(0,0),1.3)
    im=Image.fromarray(a); al=im.split()[3]; rgb=ImageEnhance.Contrast(ImageEnhance.Brightness(im.convert('RGB')).enhance(1.28)).enhance(1.06); im=rgb.convert('RGBA'); im.putalpha(al)
    # white sticker outline so the person separates from the background
    big=im.resize((round(W*scale),round(H*scale)),Image.LANCZOS); al=np.pad(np.array(big.split()[3]),20); o=cv2.GaussianBlur(cv2.dilate(al,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17))),(0,0),1.2)
    out=Image.new('RGBA',(al.shape[1],al.shape[0]),(255,255,255,0)); out.putalpha(Image.fromarray(o)); out.alpha_composite(big,(20,20)); return out
def tile(n,s):
    t=Image.new('RGBA',(s,s)); d=ImageDraw.Draw(t); d.rounded_rectangle((0,0,s-1,s-1),s//14,fill=(28,43,80),outline=(255,255,255),width=s//24); d.text((s/2,s/2),str(n),font=font('Bold',int(s*.62)),anchor='mm',fill='white'); return t
def fade(bg,y0,col=NAVY,a=235):
    g=Image.new('L',(1,H)); g.putdata([0 if y<y0 else min(a,int((y-y0)/260*a)) for y in range(H)]); L=Image.new('RGBA',bg.size,col+(0,)); L.putalpha(g.resize(bg.size)); bg.alpha_composite(L)
def make(style,png,items,line2,out,erase=(),fs=.68):
    def person(top,cx=540):
        f=face(png,fs,erase); al=np.array(f.split()[3]); ys,xs=np.where(al>40); y0=ys.min(); hx=int(np.median(np.where(al[y0:y0+260]>40)[1])); f=f.crop((0,y0,f.width,f.height)); f=f.crop((0,0,f.width,min(f.height,H-top)))
        L=Image.new('RGBA',(W+800,H)); L.paste(f,(400+cx-hx,top),f); return L.crop((400,0,400+W,H))
    if style=='A':
        bg=rays((40,215,170),(16,96,150)); bg.alpha_composite(person(640)); put(bg,item(items[1],400),165,1085,8); put(bg,item(items[2],400),925,1085,-8)
        put(bg,item(items[0],500),540,455,3); fade(bg,1230); text(bg,'BLIND RANKING',1400,215,'white'); text(bg,line2,1570,130,GREEN)
    if style=='B':
        bg=rays((255,196,60),(226,70,60)); bg.alpha_composite(person(660)); put(bg,item(items[0],530),540,470,3)
        put(bg,tile(1,235),150,1010,8); put(bg,tile(10,235),930,1010,-8); fade(bg,1230); text(bg,'#1 OR #10?',1400,240,'white'); text(bg,'BLIND RANKING '+line2,1572,98,(255,214,80))
    if style=='C':
        bg=rays((120,150,255),(70,40,150)); put(bg,item(items[1],600),275,700,9); put(bg,item(items[2],560),810,700,-9); put(bg,item(items[0],760),540,900,0)
        put(bg,tile(1,200),130,1090,10); put(bg,tile(10,200),950,1090,-10); fade(bg,1200); text(bg,'BLIND RANKING',1405,215,'white'); text(bg,line2,1575,130,GREEN)
    bg.convert('RGB').save(out,quality=94)
if __name__=='__main__':
    E=[(928,0,1080,1290),(0,1175,305,1400)]
    make('A','frames/c1.png',['565606','644298','199261'],'BOOSTER BOXES','coverA.jpg',E)
    make('B','frames/c1.png',['565606'],'BOOSTER BOXES','coverB.jpg',E)
    make('C',None,['565606','536225','199261'],'BOOSTER BOXES','coverC.jpg')
    s=Image.new('RGB',(1640,970),'white')
    for i,k in enumerate('ABC'): s.paste(Image.open(f'cover{k}.jpg').resize((540,960)),(i*550,5))
    s.save('/tmp/cov.png')
