/* After recording: small copy for Claude, and the cover label */
const MB=()=>import('mediabunny');
const open=async(m,b)=>new m.Input({formats:m.ALL_FORMATS,source:new m.BlobSource(b)});
export const length=async b=>{const m=await MB();return(await open(m,b)).computeDuration()};
/* a lighter copy with the original sound, in parts under the 32 MB upload limit */
export async function lightParts(blob,on=()=>{},part=30){
  const m=await MB(),dur=await(await open(m,blob)).computeDuration(),n=Math.max(1,Math.ceil(dur/part)),res=[];
  for(let i=0;i<n;i++){const T=new m.BufferTarget(),out=new m.Output({format:new m.Mp4OutputFormat({fastStart:'in-memory'}),target:T});
    const c=await m.Conversion.init({input:await open(m,blob),output:out,trim:{start:i*part,end:Math.min(dur,(i+1)*part)},video:{codec:'avc',bitrate:11e6,forceTranscode:true,width:1080,height:1920,fit:'cover'}});
    if(!c.isValid)throw Error("this phone can't make the smaller copy");c.onProgress=p=>on((i+p)/n);await c.execute();res.push(new Blob([T.buffer],{type:'video/mp4'}))}
  return part>12&&res.some(p=>p.size>31e6)?lightParts(blob,on,part/2):{parts:res,duration:dur}
}
/* reads frames straight out of the recording, so it doesn't depend on a video element (iPhones don't refresh hidden ones) */
export async function frames(blob){
  const m=await MB(),inp=await open(m,blob),v=await inp.getPrimaryVideoTrack();if(!v||!await v.canDecode())throw Error('cannot read frames');
  const first=await v.getFirstTimestamp(),duration=await inp.computeDuration(),big=new m.CanvasSink(v,{width:1080,height:1920,fit:'cover',poolSize:2}),tiny=new m.CanvasSink(v,{width:80,height:142,fit:'cover'});
  return{duration,first,at:async t=>(await big.getCanvas(Math.max(first,t)))?.canvas,strip:ts=>tiny.canvasesAtTimestamps(ts.map(t=>Math.max(first,t)))}
}
/* white title label, drawn over whatever is on the canvas */
export const font=()=>document.fonts.load('800 80px Montserrat','A');
export function label(g,lines){
  const W=1080;lines=lines.map(s=>s.trim()).filter(Boolean);if(!lines.length)return;
  let z=84;g.save();g.textAlign='center';g.textBaseline='middle';const F=()=>g.font=`800 ${z}px Montserrat, Arial`;F();while(z>40&&Math.max(...lines.map(l=>g.measureText(l).width))>880){z-=2;F()}
  const lh=Math.round(z*1.42),top=245,px=z*.36,r=18,B=lines.map((l,i)=>{const w=g.measureText(l).width/2+px;return[W/2-w,top+i*lh,w*2,lh+(i<lines.length-1?r:0)]});
  g.fillStyle='rgba(247,247,247,.97)';g.beginPath();for(const b of B)g.roundRect(...b,r);g.fill('nonzero');g.fillStyle='#0c0c0e';lines.forEach((l,i)=>g.fillText(l,W/2,top+i*lh+lh/2+4));g.restore()
}
