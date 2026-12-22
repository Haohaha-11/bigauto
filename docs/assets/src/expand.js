const axis=(w,h)=>P([[0,0],[0,h],[w,h]],{w:1.3});
const cw=132,ch=84;
const bar=(v,cs)=>axis(cw,ch)+v.map((k,i)=>R(12+i*(cw-16)/v.length,ch-k*ch,(cw-16)/v.length-8,k*ch,{fill:cs?cs[i]:(i%2?BLUE:PALE)})).join('');
const line=(f,o={})=>{const p=[...Array(25)].map((_,i)=>[i/24*cw,ch-ch*f(i/24)]);return P(p,{c:BLUE,w:3,...o})};
let s='';
// left: re-certify
s+=T(30,46,'Re-certify',{z:32,w:700});
const names=['new seed','new seed','new seed','resample','resample','t-test','t-test','t-test'];
names.forEach((n,i)=>{const r=Math.floor(i/2),c=r%2?1-i%2:i%2,x=44+c*182,y=92+r*146;
  s+=g(x,y,bar([.42,.78]))+T(x+cw/2,y+ch+26,n,{z:19,c:GREY,a:'middle'});
  if(i%2==0)s+=arrow(r%2?[[x-12,y+46],[x-38,y+46]]:[[x+cw+10,y+46],[x+cw+40,y+46]],{c:GREY});
  else if(i<7)s+=arrow([[x+cw/2,y+ch+34],[x+cw/2,y+138]],{c:GREY});});
s+=L(30,682,392,682,{c:INK})+T(30,718,'Retrieval helps.',{z:23,w:700})+T(30,754,'8 experiments, 1 finding',{z:21,c:GREY});
s+=L(440,30,440,764,{c:LINE});
// right: expand
s+=T(480,46,'Expand',{z:32,w:700});
s+=g(492,330,bar([.42,.78]))+T(492+cw/2,330+ch+28,'pilot',{z:21,a:'middle'});
const rows=[
 ['Breadth',bar([.4,.74,.34,.66,.46,.82]),bar([.3,.62,.44,.7]),'The gap holds on three|models and two datasets.',['models','datasets']],
 ['Mechanism',bar([.8,.76,.3],[BLUE,BLUE,PALE]),axis(cw,ch)+line(u=>.8-.5*u)+line(()=>.3,{c:PALE}),'Remove timestamps and|the gain disappears.',['ablation','intervention']],
 ['Trend and boundary',axis(cw,ch)+line(u=>.3+.55*u)+line(()=>.3,{c:PALE}),axis(cw,ch)+line(u=>u<.6?.3+.8*u:.78-1.5*(u-.6))+line(()=>.3,{c:PALE})+L(cw*.6,0,cw*.6,ch,{c:GREY,d:'4 4'}),'Gain grows with length,|then breaks past two hours.',['length','longer still']],
 ['Consequence',bar([.72,.71]),bar([.78,.36],[PALE,BLUE]),'Turn retrieval off for short|video and halve the cost.',['accuracy','cost']]];
rows.forEach(([d,a,b,f,l],i)=>{const y=92+i*168,m=y+44;
  s+=arrow([[640,374],[664,374],[664,m],[690,m]]);
  s+=T(700,m-52,d,{z:23,w:700});
  s+=g(704,y+10,a)+g(870,y+10,b)+T(704+cw/2,y+ch+34,l[0],{z:18,c:GREY,a:'middle'})+T(870+cw/2,y+ch+34,l[1],{z:18,c:GREY,a:'middle'});
  s+=L(1026,m-30,1026,m+42,{c:BLUE,w:3});
  const [p,q]=f.split('|'); s+=T(1042,m-2,p,{z:24,w:700})+T(1042,m+30,q,{z:24,w:700});});
s+=T(480,754,'8 experiments, 4 findings',{z:21,c:GREY});
draw(1400,784,s);
