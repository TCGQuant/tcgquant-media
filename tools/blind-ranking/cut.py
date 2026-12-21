import json,cv2,numpy as np,os,sys
from multiprocessing import Pool
LIB='/home/claude/tcgquant-media/library/sealed/'
sidx=json.load(open(LIB+'index.json'))
os.makedirs('img',exist_ok=True)
CONVEX={'185731','107600','107599','107597','107610','563755','193335','209437','208708','285314','98568','98584','98943','98532','98559','98528','98564','98556','98567','98583','98543','98518','634445','98588','98551','98544','691155','285674','245140','91594'}
DROP={'282401','622770','502005','704191','704190','120697','123447','123448','107106','107107','623628','147223'}
sr=None
def up(im):
    global sr
    if sr is None:
        sr=cv2.dnn_superres.DnnSuperResImpl_create(); sr.readModel('/tmp/sr/ESPCN_x4.pb'); sr.setModel('espcn',4)
    return sr.upsample(im)
def save(id,rgba,maxw,maxh):
    a=rgba[...,3]; ys,xs=np.where(a>8); rgba=rgba[ys.min():ys.max()+1,xs.min():xs.max()+1]
    h,w=rgba.shape[:2]; s=min(maxw/w,maxh/h,1)
    if s<1:
        p=rgba.astype(np.float32); p[...,:3]*=p[...,3:]/255; p=cv2.resize(p,(round(w*s),round(h*s)),interpolation=cv2.INTER_AREA)
        al=np.maximum(p[...,3:],1e-3); p[...,:3]=np.clip(p[...,:3]*255/al,0,255); rgba=p.astype(np.uint8)
    cv2.imwrite(f'img/{id}.webp',rgba,[cv2.IMWRITE_WEBP_QUALITY,80]); return rgba.shape[1],rgba.shape[0]
def card(it):
    im=cv2.imread(f"src/{it['id']}.jpg")
    g=im.min(2); ys=np.where((g<238).mean(1)>.5)[0]; xs=np.where((g<238).mean(0)>.5)[0]
    im=im[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]
    if im.shape[1]<430: im=up(im)
    i=max(1,round(im.shape[1]*.007)); im=im[i:-i,i:-i]
    w=420; h=round(im.shape[0]*w/im.shape[1]); im=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA)
    r=round(.046*w)*4; m=np.zeros((h*4,w*4),np.uint8); H,W=m.shape
    cv2.rectangle(m,(r,0),(W-r,H),255,-1); cv2.rectangle(m,(0,r),(W,H-r),255,-1)
    for x,y in((r,r),(W-r-1,r),(r,H-r-1),(W-r-1,H-r-1)): cv2.circle(m,(x,y),r,255,-1)
    m=cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA)
    im=cv2.inpaint(im,(m<250).astype(np.uint8)*255,5,cv2.INPAINT_TELEA)
    return save(it['id'],np.dstack([im,m]),420,620)
def box(it):
    id=it['id']
    if id in sidx:
        return save(id,cv2.imread(LIB+sidx[id]['file'],-1),560,560)
    im=cv2.imread(f'src/{id}.jpg')
    low=max(im.shape)<330
    if id=='181698': im=im[14:-14,14:-14]
    if max(im.shape)<520: im=up(im)
    im=cv2.copyMakeBorder(im,6,6,6,6,cv2.BORDER_CONSTANT,value=(255,255,255))
    h,w=im.shape[:2]; mn=im.min(2)
    bg=(mn>=(222 if low else 243)).astype(np.uint8)
    n,lab=cv2.connectedComponents(bg,connectivity=4)
    out=(lab==lab[0,0])
    fg=(~out).astype(np.uint8)
    # bridge 1-few px leaks: close, fill holes
    k=max(3,round(w*.012))|1; fg=cv2.morphologyEx(cv2.copyMakeBorder(fg,40,40,40,40,cv2.BORDER_CONSTANT),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))[40:-40,40:-40]
    fg=cv2.morphologyEx(fg,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
    cs,_=cv2.findContours(fg,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cs=[c for c in cs if cv2.contourArea(c)>.03*w*h]
    m=np.zeros((h,w),np.uint8); cv2.drawContours(m,cs,-1,255,-1)
    hull=np.zeros_like(m); cv2.fillConvexPoly(hull,cv2.convexHull(np.vstack(cs)),255)
    it['solid']=round(float((m>0).sum()/(hull>0).sum()),3)
    if (it['k'] in('Elite Trainer Box','Booster bundle') or id in CONVEX) and it['solid']>.8: m=hull
    elif low:
        # smooth jagged low-res outlines
        m=cv2.GaussianBlur(m,(0,0),7); m=((m>140)*255).astype(np.uint8)
    m=cv2.erode(m,np.ones((3,3),np.uint8),iterations=4 if low else 1)
    m=cv2.GaussianBlur(m,(0,0),2.2); m=np.clip((m.astype(np.float32)-128)*2.2+128,0,255).astype(np.uint8)
    core=cv2.erode((m>250).astype(np.uint8),np.ones((3,3),np.uint8),iterations=2)
    # bleed interior colour into the rim
    band=((core==0)&(m>0)).astype(np.uint8)*255
    im=cv2.inpaint(im,cv2.dilate(band,np.ones((3,3),np.uint8)),4,cv2.INPAINT_TELEA)
    return save(id,np.dstack([im,m]),560,560)
def go(it):
    try: it['w'],it['h']=(card if it['k']=='Card' else box)(it)
    except Exception as e: it['err']=repr(e)[:80]
    return it
if __name__=='__main__':
    cv2.setNumThreads(1)
    its=[i for i in json.load(open('items.json')) if i['id'] not in DROP and os.path.exists(f"src/{i['id']}.jpg")]
    if len(sys.argv)>1: its=[i for i in its if i['k']!='Card']
    with Pool(4) as p: r=p.map(go,its,chunksize=8)
    json.dump(r,open('done.json' if len(sys.argv)<2 else 'done_box.json','w'),ensure_ascii=False)
    print(len(r),[ (i['id'],i['n'],i['err']) for i in r if 'err' in i][:20])
