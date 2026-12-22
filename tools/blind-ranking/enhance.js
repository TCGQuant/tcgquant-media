/* Voice clean-up that runs on the phone. enhance(Float32Array mono-or-best-channel, sampleRate, onProgress) -> Float32Array, about -14 LUFS */
export function fft(re,im,inv){const n=re.length;for(let i=1,j=0;i<n;i++){let b=n>>1;for(;j&b;b>>=1)j^=b;j^=b;if(i<j){let t=re[i];re[i]=re[j];re[j]=t;t=im[i];im[i]=im[j];im[j]=t}}
  for(let L=2;L<=n;L<<=1){const h=L>>1,s=n/L;const T=tw(n);for(let i=0;i<n;i+=L)for(let k=0;k<h;k++){const c=T.c[k*s],d=inv?T.s[k*s]:-T.s[k*s],a=i+k,b=a+h,x=re[b]*c-im[b]*d,y=re[b]*d+im[b]*c;re[b]=re[a]-x;im[b]=im[a]-y;re[a]+=x;im[a]+=y}}
  if(inv)for(let i=0;i<n;i++){re[i]/=n;im[i]/=n}}
const TW={};function tw(n){return TW[n]??=(()=>{const c=new Float64Array(n/2),s=new Float64Array(n/2);for(let i=0;i<n/2;i++){c[i]=Math.cos(2*Math.PI*i/n);s[i]=Math.sin(2*Math.PI*i/n)}return{c,s}})()}
const db=v=>10*Math.log10(v+1e-12),pct=(a,p)=>{const b=Float64Array.from(a).sort();return b[Math.min(b.length-1,Math.floor(b.length*p))]};
const tick=()=>new Promise(r=>setTimeout(r));
export async function enhance(x,sr,on=()=>{}){
  const N=2048,HOP=512,B=N/2+1,F=Math.max(1,Math.ceil(x.length/HOP)+3),win=new Float64Array(N);for(let i=0;i<N;i++)win[i]=Math.sin(Math.PI*(i+.5)/N);
  const f=k=>k*sr/N,MAG=new Float32Array(F*B),lvl=new Float64Array(F);const re=new Float64Array(N),im=new Float64Array(N);
  const load=t=>{const o=(t-3)*HOP;for(let i=0;i<N;i++){const v=x[o+i];re[i]=(v===undefined?0:v)*win[i];im[i]=0}fft(re,im,false)};
  for(let t=0;t<F;t++){load(t);let q=0;for(let k=0;k<B;k++){const m=re[k]*re[k]+im[k]*im[k];MAG[t*B+k]=m;if(f(k)>250&&f(k)<3500)q+=m}lvl[t]=db(q);if(t%400===0){on(t/F*.35);await tick()}}
  const real=Array.from(lvl).filter(v=>v>-100),loud=pct(real,.7),quiet=pct(real,.12);
  /* room noise per frequency, from the quietest moments */
  const noise=new Float64Array(B),talk=new Float64Array(B);let nq=0,nt=0;
  for(let t=0;t<F;t++){if(lvl[t]<=-100)continue;const q=lvl[t]<quiet+3,s=lvl[t]>loud;if(!q&&!s)continue;if(q)nq++;else nt++;const T=q?noise:talk;for(let k=0;k<B;k++)T[k]+=MAG[t*B+k]}
  for(let k=0;k<B;k++){noise[k]/=nq||1;talk[k]/=nt||1}
  const clean=loud-quiet>8;   /* only treat it as noise when there really are pauses */
  /* tone: move the voice toward a natural speech balance, with limits so hiss isn't boosted */
  const C=[125,250,500,1000,2000,3000,4000,6000,8000],WANT=[-2,0,0,-7,-14,-18,-21,-27,-31],MAX=[3,3,3,11,12,12,11,8,5];
  const cur=C.map(c=>{let s=0,n=0;for(let k=0;k<B;k++)if(f(k)>c/1.19&&f(k)<c*1.19){s+=talk[k];n++}return db(s/(n||1))}),ref=(cur[1]+cur[2])/2;
  const G=C.map((c,i)=>Math.max(-6,Math.min(MAX[i],WANT[i]-(cur[i]-ref)))*.85),tone=new Float64Array(B);
  for(let k=0;k<B;k++){const h=f(k);let g;if(h<=C[0])g=G[0]-(h<80?24*(1-h/80)+6:0);else if(h>=8000)g=G[8]*Math.max(0,1-(h-8000)/6000);else{let i=0;while(h>C[i+1])i++;const u=Math.log(h/C[i])/Math.log(C[i+1]/C[i]);g=G[i]+(G[i+1]-G[i])*u}tone[k]=10**(g/20)}
  const y=new Float32Array(x.length),old=new Float64Array(B).fill(1),g=new Float64Array(B);
  for(let t=0;t<F;t++){load(t);
    for(let k=0;k<B;k++){let v=1;if(clean){const s=MAG[t*B+k]/(noise[k]*1.6+1e-14);v=Math.max(.2,Math.sqrt(Math.max(0,1-1/Math.max(s,1e-6))))}g[k]=v}
    for(let k=0;k<B;k++){const a=(g[Math.max(0,k-1)]+2*g[k]+g[Math.min(B-1,k+1)])/4;old[k]=a>old[k]?a*.7+old[k]*.3:a*.25+old[k]*.75;const m=old[k]*tone[k];re[k]*=m;im[k]*=m;if(k&&k<N/2){re[N-k]=re[k];im[N-k]=-im[k]}}
    fft(re,im,true);const o=(t-3)*HOP;for(let i=0;i<N;i++){const j=o+i;if(j>=0&&j<y.length)y[j]+=re[i]*win[i]*.5}
    if(t%300===0){on(.35+t/F*.5);await tick()}}
  /* even out the volume: slow ride, then gentle compression */
  const R=Math.round(sr*.05),n=Math.ceil(y.length/R),e=new Float64Array(n);for(let i=0;i<n;i++){let s=0,c=0;for(let j=i*R;j<Math.min(y.length,(i+1)*R);j++){s+=y[j]*y[j];c++}e[i]=db(s/(c||1))}
  const top=pct(e,.8),ride=new Float64Array(n);let last=0;const near=[];
  for(let i=0;i<n;i++){let s=0,c=0;for(let j=Math.max(0,i-30);j<Math.min(n,i+31);j++)if(e[j]>top-26&&e[j]>-75){s+=10**(e[j]/10);c++}last=c>3?Math.max(-12,Math.min(24,top-db(s/c))):last;ride[i]=last}
  for(let p=0;p<2;p++){const q=ride.slice();for(let i=0;i<n;i++){let s=0,c=0;for(let j=Math.max(0,i-8);j<=Math.min(n-1,i+8);j++){s+=q[j];c++}ride[i]=s/c}}
  const at=i=>{const p=i/R-.5,a=Math.max(0,Math.floor(p)),b=Math.min(n-1,a+1),u=Math.max(0,p-a);return ride[a]+(ride[b]-ride[a])*u};
  let env=0;const up=1-Math.exp(-1/(sr*.006)),dn=1-Math.exp(-1/(sr*.16)),th=top+2;
  for(let i=0;i<y.length;i++){const v=y[i]*10**(at(i)/20),a=v*v;env+=(a-env)*(a>env?up:dn);const o=db(env)-th;y[i]=v*(o>0?10**(-o*.6/20):1);if(i%480000===0){on(.85+i/y.length*.12);await tick()}}
  /* loudness, then a look-ahead limiter */
  const m=[];for(let i=0;i+sr*.4<y.length;i+=Math.round(sr*.2)){let s=0;for(let j=i;j<i+sr*.4;j++)s+=y[j]*y[j];m.push(db(s/(sr*.4)))}
  const hi=m.filter(v=>v>pct(m.length?m:[0],.95)-14),avg=db(hi.reduce((s,v)=>s+10**(v/10),0)/(hi.length||1)),mk=10**((-16.5-avg)/20);
  const LA=Math.round(sr*.004),pk=.87;let lg=1;for(let i=0;i<y.length;i++)y[i]*=mk;
  const need=new Float32Array(y.length);for(let i=0;i<y.length;i++){const a=Math.abs(y[i]);need[i]=a>pk?pk/a:1}
  const q=[];let hd=0;for(let i=0,j=0;i<y.length;i++){for(;j<Math.min(y.length,i+LA);j++){while(q.length>hd&&need[q[q.length-1]]>=need[j])q.pop();q.push(j)}while(q[hd]<i)hd++;const w=need[q[hd]]??1;lg=w<lg?lg+(w-lg)*.04:lg+(w-lg)*.0004;y[i]=Math.max(-.92,Math.min(.92,y[i]*Math.min(lg,1)));if(hd>50000){q.splice(0,hd);hd=0}}
  on(1);return{y,info:{loud:+loud.toFixed(1),quiet:+quiet.toFixed(1),tone:G.map(v=>+v.toFixed(1))}}
}
export const best=chs=>{let b=chs[0],m=-1;for(const c of chs){let s=0;for(let i=0;i<c.length;i+=7)s+=c[i]*c[i];if(s>m){m=s;b=c}}return b};
