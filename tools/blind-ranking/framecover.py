"""framecover.py in.mp4 seconds "LINE 1|LINE 2" out.jpg : real frame from the reel + white label like the Team Liquid covers"""
import sys,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter
src,t,txt,out=sys.argv[1:5]; top=int(sys.argv[5]) if len(sys.argv)>5 else 250
subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',t,'-i',src,'-frames:v','1','-q:v','1','/tmp/fr.png'],check=True)
im=Image.open('/tmp/fr.png').convert('RGB'); W=1080; lines=txt.split('|'); sz=84
def F(s):
    f=ImageFont.truetype(MF,s)
    try: f.set_variation_by_axes([800])
    except Exception: pass
    return f
MF=subprocess.run("fc-list | grep -i 'montserrat' | grep -vi 'italic\|alternates\|subrayada\|underline' | head -1 | cut -d: -f1",shell=True,capture_output=True,text=True).stdout.strip()
while max(F(sz).getlength(l) for l in lines)>880: sz-=2
f=F(sz); lh=round(sz*1.42); m=Image.new('L',im.size); d=ImageDraw.Draw(m); px=round(sz*.36)
for i,l in enumerate(lines):
    w=f.getlength(l)/2+px; d.rounded_rectangle((W/2-w,top+i*lh,W/2+w,top+(i+1)*lh+4),18,fill=255)
m=m.filter(ImageFilter.GaussianBlur(5)).point(lambda v:max(0,min(255,(v-118)*18)))   # soft inner corners where the lines meet
im.paste((247,247,247),(0,0),m.point(lambda v:round(v*.97))); d=ImageDraw.Draw(im)
for i,l in enumerate(lines): d.text((W/2,top+i*lh+lh/2+2),l,font=f,anchor='mm',fill=(12,12,14))
im.save(out,quality=95)
