// Shared drawing helpers. Black and white = files the agent writes, blue = data, red pen = human decisions only.
const INK='#1d1d1b', GREY='#8a8984', LINE='#c9c7c0', RED='#c8321f', BLUE='#2b547e', PALE='#a9bccd';
const SERIF="'Times New Roman','Songti SC',serif", MONO="Menlo,monospace", HAND="'Bradley Hand','HanziPen SC',cursive";
let seed=7; const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647-.5};
const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;');
const g=(x,y,s,r=0)=>`<g transform="translate(${x} ${y}) rotate(${r})">${s}</g>`;
const T=(x,y,s,o={})=>`<text x="${x}" y="${y}" font-family="${o.f||SERIF}" font-size="${o.z||21}" font-weight="${o.w||400}" fill="${o.c||INK}" text-anchor="${o.a||'start'}" ${o.i?'font-style="italic"':''}>${esc(s)}</text>`;
const mono=(x,y,s,o={})=>T(x,y,s,{f:MONO,z:18,...o});
const hand=(x,y,s,o={})=>g(x,y,T(0,0,s,{f:HAND,z:34,w:700,c:RED,...o}),o.r??-5);
const L=(x1,y1,x2,y2,o={})=>`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${o.c||INK}" stroke-width="${o.w||1.4}" ${o.d?`stroke-dasharray="${o.d}"`:''}/>`;
const P=(pts,o={})=>`<polyline points="${pts.map(p=>p.join()).join(' ')}" fill="${o.fill||'none'}" stroke="${o.c||INK}" stroke-width="${o.w||1.4}" stroke-linejoin="round" stroke-linecap="round" ${o.d?`stroke-dasharray="${o.d}"`:''}/>`;
const R=(x,y,w,h,o={})=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${o.fill||'none'}" stroke="${o.c||'none'}" stroke-width="${o.w||1.4}"/>`;
// thin arrow
const arrow=(pts,o={})=>{const [a,b]=pts.slice(-2),t=Math.atan2(b[1]-a[1],b[0]-a[0]),h=o.h||11,c=o.c||INK;
  const e=[b[0]-Math.cos(t)*h*.8,b[1]-Math.sin(t)*h*.8],q=s=>[b[0]-Math.cos(t+s)*h,b[1]-Math.sin(t+s)*h];
  return P([...pts.slice(0,-1),e],o)+`<polygon points="${[b,q(.4),e,q(-.4)].map(p=>p.join()).join(' ')}" fill="${c}"/>`};
// red pen: Catmull-Rom path with varying stroke width
function pen(pts,w=5){const s=[];const p=[pts[0],...pts,pts.at(-1)];
  for(let i=1;i<p.length-2;i++)for(let k=0;k<14;k++){const t=k/14,[a,b,c,d]=[p[i-1],p[i],p[i+1],p[i+2]];
    s.push([0,1].map(j=>.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(3*b[j]-a[j]-3*c[j]+d[j])*t*t*t)))}
  s.push(pts.at(-1));const l=[],r=[];
  s.forEach((q,i)=>{const n=s[Math.min(i+1,s.length-1)],m=s[Math.max(i-1,0)],t=Math.atan2(n[1]-m[1],n[0]-m[0])+Math.PI/2,u=i/(s.length-1);
    const k=w/2*(.55+.45*Math.sin(Math.PI*Math.min(1,u*1.25+.12)))*(1+.16*rnd());l.push([q[0]+Math.cos(t)*k,q[1]+Math.sin(t)*k]);r.unshift([q[0]-Math.cos(t)*k,q[1]-Math.sin(t)*k])});
  return `<polygon points="${[...l,...r].map(q=>q.map(v=>v.toFixed(1)).join()).join(' ')}" fill="${RED}" stroke="${RED}" stroke-width=".6" stroke-linejoin="round"/>`}
const tick=(x,y,s=1)=>pen([[x,y],[x+7*s,y+9*s],[x+12*s,y+15*s],[x+22*s,y-6*s],[x+38*s,y-24*s]],5.5*Math.sqrt(s));
const ring=(x,y,a,b,t0=-2.2)=>pen([...Array(13)].map((_,i)=>{const t=t0+i/12*6.75,k=1+i*.008;return[x+Math.cos(t)*a*k,y+Math.sin(t)*b*k]}),4.6);
// a sheet of paper
const sheet=(w,h,body,o={})=>`<g>${R(5,6,w,h,{fill:'#e9e7e0'})}${R(0,0,w,h,{fill:'#fffefb',c:INK,w:1.5})}${body}</g>`;
const bars=(x,y,w,n,step=11,last=.6)=>[...Array(n)].map((_,i)=>L(x,y+i*step,x+w*(i==n-1?last:1-.05*((i*7)%3)),y+i*step,{c:LINE,w:4})).join('');
// the same curve travels from the pilot to Figure 1 of the paper
const curve=(x,y,w,h,o={})=>{const A=[],B=[];for(let i=0;i<=24;i++){const u=i/24;A.push([x+u*w,y+h*(.62-.06*u)]);B.push([x+u*w,y+h*(.62-.06*u-.5/(1+Math.exp(-11*(u-.55)))+.004)])}
  return P([[x,y],[x,y+h],[x+w,y+h]],{w:1.5})+P(A,{c:PALE,w:o.w||3.4})+P(B,{c:BLUE,w:o.w||3.4})};
function draw(w,h,s){document.body.innerHTML=`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${R(0,0,w,h,{fill:'#fff'})}${s}</svg>`}
