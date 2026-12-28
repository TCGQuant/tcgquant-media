import cv2, numpy as np
from PIL import Image, ImageDraw
D="/tmp/claude-tool-results/aece8590-bdce-5562-8331-1b7cc0e78e06/mcp-remote-devices-blob-"
J=[("gengar","1798403337319-uojp2a-747dfded.jpg",True,(42,10,885,1191),"pink"),
   ("snorlax","1798403352705-xiqw2h-959698f8.jpg",False,(312,52,882,847),"pink"),
   ("eevee","1798403360218-pzxf7g-fdd27509.jpg",False,(306,52,881,850),"pink"),
   ("pikachu","1798403360218-2cwobd-60709582.jpg",False,(305,45,890,858),"dark"),
   ("dragonite","1798403337320-n70hen-c5ff9152.jpg",False,(608,32,1206,868),"dark")]
def bgness(rgb,kind):
    r,g,b=[rgb[...,i].astype(np.int16) for i in range(3)]
    if kind=="pink": return ((r>175)&(b>155)&(r-g>28)&(b-g>16)).astype(np.float32)
    mx=np.maximum(np.maximum(r,g),b); mn=np.minimum(np.minimum(r,g),b)
    return ((mx<105)|((mx-mn<22)&(mx<200))).astype(np.float32)   # dark slab or grey rail
def refine(bg,box,win=18):
    x0,y0,x1,y1=box; H,W=bg.shape; my0,my1=y0+(y1-y0)//5,y1-(y1-y0)//5; mx0,mx1=x0+(x1-x0)//5,x1-(x1-x0)//5
    col=bg[my0:my1].mean(axis=0); row=bg[:,mx0:mx1].mean(axis=1)
    def edge(p,a,inward):
        lo,hi=max(1,a-win),min(len(p)-2,a+win); best=a; bv=-1
        for i in range(lo,hi+1):
            v=(p[i-1]-p[i+1])*inward
            if v>bv: bv=v; best=i
        return best
    return edge(col,x0,1),edge(row,y0,1),edge(col,x1,-1),edge(row,y1,-1)
for name,f,rot,box,kind in J:
    im=cv2.imread(D+f)
    if rot: im=cv2.rotate(im,cv2.ROTATE_90_COUNTERCLOCKWISE)
    rgb=cv2.cvtColor(im,cv2.COLOR_BGR2RGB); bg=bgness(rgb,kind)
    x0,y0,x1,y1=refine(bg,box); print(name,box,'->',(x0,y0,x1,y1),round((x1-x0)/(y1-y0),4))
    c=rgb[y0:y1+1,x0:x1+1]; h,w=c.shape[:2]
    S=4; m=Image.new('L',(w*S,h*S),0); ImageDraw.Draw(m).rounded_rectangle((1.5*S,1.5*S,(w-1.5)*S-1,(h-1.5)*S-1),0.045*w*S,fill=255)
    al=np.array(m.resize((w,h),Image.LANCZOS))
    b2=(bgness(c,kind)*255).astype(np.uint8); k=int(0.08*w); z=np.zeros_like(b2)
    pad=np.pad((b2>0).astype(np.uint8),1,constant_values=1); n,lab=cv2.connectedComponents(pad,connectivity=4); out=(lab==lab[0,0])[1:-1,1:-1].astype(np.uint8)*255
    for (a0,a1,b0,b1) in ((0,k,0,k),(0,k,w-k,w),(h-k,h,0,k),(h-k,h,w-k,w)): z[a0:a1,b0:b1]=out[a0:a1,b0:b1]
    z=cv2.dilate(z,np.ones((3,3),np.uint8)); al=np.minimum(al,255-cv2.GaussianBlur(z,(0,0),0.8))
    o=Image.fromarray(c).convert('RGBA'); o.putalpha(Image.fromarray(al.astype(np.uint8))); o.save(f'reel/src/{name}.png')
names=[j[0] for j in J]; T=Image.new('RGB',(5*300,420+2*154),(20,150,60))
for i,n in enumerate(names):
    c=Image.open(f'reel/src/{n}.png'); t=c.resize((290,round(290*c.height/c.width))); T.paste(t,(i*300+5,5),t)
    w,h=c.size; q=int(w*0.12)
    for j,bx in enumerate([(0,0,q,q),(w-q,h-q,w,h)]):
        t=c.crop(bx).resize((146,146),Image.LANCZOS); T.paste(t,(i*300+5+j*150,425),t)
    for j,bx in enumerate([(w-q,0,w,q),(0,h-q,q,h)]):
        t=c.crop(bx).resize((146,146),Image.LANCZOS); T.paste(t,(i*300+5+j*150,425+154),t)
T.save('/tmp/lc.jpg',quality=90)
