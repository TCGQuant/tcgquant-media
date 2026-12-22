/* Everything after recording: cleaner sound, video rebuild, small copy for Claude */
import {enhance,best} from './enhance.js';
const MB=()=>import('mediabunny');
const open=async(m,b)=>new m.Input({formats:m.ALL_FORMATS,source:new m.BlobSource(b)});
/* collects the file in pieces so a long video doesn't need one huge block of memory */
function sink(m){let first=null,size=0;const rest=[];return{target:new m.StreamTarget(new WritableStream({write({data,position}){
    if(first&&position<first.length){const n=Math.min(data.length,first.length-position);first.set(data.subarray(0,n),position);if(n===data.length)return;data=data.subarray(n);position+=n}
    if(position<size)throw Error('late write');if(!first){first=data.slice();size=first.length}else{rest.push(new Blob([data]));size=position+data.length}}}),{chunked:true,chunkSize:8<<20}),
  blob:t=>new Blob([first,...rest],{type:t})}}
async function copyTrack(track,src,from=0){const m=await MB(),s=new m.EncodedPacketSink(track),cfg=await track.getDecoderConfig();let first=true;for await(const p of s.packets()){await src.add(from?p.clone({timestamp:p.timestamp-from}):p,first?{decoderConfig:cfg}:undefined);first=false}}
/* the sound only, decoded */
async function voice(blob,ac){
  const m=await MB(),inp=await open(m,blob),a=await inp.getPrimaryAudioTrack();if(!a)throw Error('no sound in the recording');
  const out=new m.Output({format:new m.Mp4OutputFormat({fastStart:'in-memory'}),target:new m.BufferTarget()}),src=new m.EncodedAudioPacketSource(await a.getCodec?.()??a.codec);
  out.addAudioTrack(src);await out.start();await copyTrack(a,src);await out.finalize();
  const buf=await ac.decodeAudioData(out.target.buffer),start=await a.getFirstTimestamp();return{buf,start}
}
export async function betterSound(blob,on=()=>{}){
  const m=await MB(),ac=new OfflineAudioContext(2,48000,48000);on(.02,'Reading the sound');
  const {buf,start}=await voice(blob,ac),x=best(Array.from({length:buf.numberOfChannels},(_,i)=>buf.getChannelData(i)));
  const {y,info}=await enhance(x,buf.sampleRate,p=>on(.05+p*.6,'Cleaning up your voice'));
  const nb=ac.createBuffer(2,y.length,buf.sampleRate);nb.copyToChannel(y,0);nb.copyToChannel(y,1);
  let codec='aac';if(!await m.canEncodeAudio('aac',{numberOfChannels:2,sampleRate:buf.sampleRate,bitrate:192e3})){const A=await import('./mp/aac.js');A.registerAacEncoder();if(!await m.canEncodeAudio('aac'))throw Error("this browser can't save the new sound")}
  on(.68,'Putting the video back together');
  const inp=await open(m,blob),v=await inp.getPrimaryVideoTrack(),S=sink(m),mp4=!/webm/.test(blob.type)||true;
  const out=new m.Output({format:new m.Mp4OutputFormat({fastStart:false}),target:S.target}),vs=new m.EncodedVideoPacketSource(await v.getCodec?.()??v.codec),as=new m.AudioBufferSource({codec,bitrate:192e3},{startTimestamp:Math.max(0,start)});
  out.addVideoTrack(vs,{rotation:v.rotation||0});out.addAudioTrack(as);await out.start();
  const step=buf.sampleRate*5;const sound=(async()=>{for(let i=0;i<y.length;i+=step){const n=Math.min(step,y.length-i),b=ac.createBuffer(2,n,buf.sampleRate);b.copyToChannel(y.subarray(i,i+n),0);b.copyToChannel(y.subarray(i,i+n),1);await as.add(b);on(.68+.3*i/y.length,'Putting the video back together')}as.close()})();
  await Promise.all([copyTrack(v,vs).then(()=>vs.close()),sound]);await out.finalize();on(1,'Done');
  return{blob:S.blob('video/mp4'),info}
}
/* a lighter copy with the original sound, in parts under the 32 MB upload limit */
export async function lightParts(blob,on=()=>{}){
  const m=await MB(),dur=await(await open(m,blob)).computeDuration(),part=48,n=Math.max(1,Math.ceil(dur/part)),res=[];
  for(let i=0;i<n;i++){const T=new m.BufferTarget(),out=new m.Output({format:new m.Mp4OutputFormat({fastStart:'in-memory'}),target:T});
    const c=await m.Conversion.init({input:await open(m,blob),output:out,trim:{start:i*part,end:Math.min(dur,(i+1)*part)},video:{codec:'avc',bitrate:4.2e6,forceTranscode:true,width:1080,height:1920,fit:'cover'}});
    if(!c.isValid)throw Error("this phone can't make the smaller copy");c.onProgress=p=>on((i+p)/n);await c.execute();res.push(new Blob([T.buffer],{type:'video/mp4'}))}
  return{parts:res,duration:dur}
}
/* cover: a real frame plus a white title label */
export async function cover(img,lines){
  const W=1080,H=1920,c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d');g.drawImage(img,0,0,W,H);lines=lines.map(s=>s.trim()).filter(Boolean);
  if(lines.length){await document.fonts.load('800 80px Montserrat','A');let z=84;g.textAlign='center';g.textBaseline='middle';const F=()=>g.font=`800 ${z}px Montserrat, Arial`;F();while(z>40&&Math.max(...lines.map(l=>g.measureText(l).width))>880){z-=2;F()}
    const lh=Math.round(z*1.42),top=245,px=z*.36,r=18,B=lines.map((l,i)=>{const w=g.measureText(l).width/2+px;return[W/2-w,top+i*lh,w*2,lh+(i<lines.length-1?r:0)]});
    g.fillStyle='rgba(247,247,247,.97)';g.beginPath();for(const b of B)g.roundRect(...b,r);g.fill('nonzero');g.fillStyle='#0c0c0e';lines.forEach((l,i)=>g.fillText(l,W/2,top+i*lh+lh/2+4))}
  return new Promise(q=>c.toBlob(q,'image/jpeg',.94))
}
