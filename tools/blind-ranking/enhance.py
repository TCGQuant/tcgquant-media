"""enhance.py in.mp4 out.mp4 : clean the voice, even out the volume, both ears, picture untouched (ffmpeg only)"""
import subprocess,sys,tempfile,os,numpy as np,scipy.io.wavfile as w
src,out=sys.argv[1:3]; T=tempfile.mkdtemp()
def ff(*a): subprocess.run(['ffmpeg','-y','-loglevel','error',*a],check=True)
ff('-i',src,'-vn','-ar','48000',T+'/r.wav'); r,x=w.read(T+'/r.wav'); x=x.astype(float)/32768
x=x if x.ndim==1 else x[:,np.argmax((x**2).mean(0))]
w.write(T+'/m.wav',r,x.astype(np.float32))
ff('-i',T+'/m.wav','-af','highpass=f=85,highpass=f=85','-c:a','pcm_f32le',T+'/h.wav'); r,x=w.read(T+'/h.wav')
def lev(x): 
    n=4800; return 20*np.log10(np.sqrt((x[:len(x)//n*n].reshape(-1,n)**2).mean(1))+1e-9)
l=lev(x); sp=np.percentile(l,80); g=min(45,max(0,-22-sp)); print(f'speech {sp:.0f} dB, room {np.percentile(l,8):.0f} dB, gain +{g:.0f}')
x=np.clip(x*10**(g/20),-.7,.7); w.write(T+'/v.wav',r,x.astype(np.float32)); nf=max(-60,min(-25,np.percentile(lev(x),8)+2))
ff('-i',T+'/v.wav','-af',f"afftdn=nr=14:nf={nf:.0f}:tn=1,dynaudnorm=f=400:g=21:p=0.7:m=14:t=0.004,aresample=48000",'-ar','48000','-c:a','pcm_f32le',T+'/d.wav')
# un-muffle: compare the voice's tone with a natural speech balance and correct the difference (limited so hiss isn't boosted)
import scipy.signal as S
r,x=w.read(T+'/d.wav'); f,t,Z=S.stft(x,r,nperseg=2048); P=np.abs(Z)**2; b=P[(f>300)&(f<3000)].mean(0); L=P[:,b>np.percentile(b,60)].mean(1)
C=np.array([125,250,500,1000,2000,3000,4000,6000,8000]); tgt=np.array([-2,0,0,-7,-14,-18,-21,-27,-31.]); cur=np.array([10*np.log10(L[(f>c/1.19)&(f<c*1.19)].mean()+1e-15) for c in C]); cur-=cur[1:3].mean()
G=np.clip(tgt-cur,-6,[3,3,3,12,13,13,12,8,5])*float(os.environ.get('TONE',.85)); print('tone fix dB',dict(zip(C.tolist(),G.round(1).tolist())))
fr=np.r_[0,60,C,14000,r/2]; h=S.firwin2(2049,fr,10**(np.r_[-12,-3,G,0,-20]/20),fs=r); y=S.fftconvolve(x,h,'same'); w.write(T+'/e.wav',r,(y/max(1,abs(y).max()/.9)).astype(np.float32))
ff('-i',T+'/e.wav','-af',f"deesser=i=0.25,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=160:makeup=2,loudnorm=I=-15:TP=-1.2:LRA=7,aresample=48000,pan=stereo|c0=c0|c1=c0",T+'/f.wav')
ff('-i',src,'-i',T+'/f.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',out)
import shutil; shutil.copy(T+'/f.wav',out.rsplit('.',1)[0]+'.wav')
