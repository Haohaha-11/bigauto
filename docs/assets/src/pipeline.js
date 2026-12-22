const pw=104,ph=132,X=i=>64+i*170,Y=[92,350,622];
const page=b=>`${R(3,4,pw,ph,{fill:'#e9e7e0'})}${R(0,0,pw,ph,{fill:'#fffefb',c:INK})}${b}`;
const list=[0,1,2,3,4].map(i=>R(14,20+i*21,9,9,{c:INK,w:1.2})+L(32,25+i*21,[88,78,90,70,84][i],25+i*21,{c:LINE,w:4})).join('');
const conv=[0,1,2,3,4].map(i=>L(14,24+i*21,[88,78,90,70,84][i],24+i*21,{c:i==0||i==2?INK:LINE,w:4})+(i==0||i==2?'':L(10,24+i*21,92,24+i*21,{c:INK,w:1.3}))).join('');
const table=(c=3,r=5)=>L(12,18,92,18,{w:2})+L(12,36,92,36,{w:1})+L(12,114,92,114,{w:2})+[...Array(r*c)].map((_,k)=>{const i=k%c,j=Math.floor(k/c);return L(14+i*80/c,27+j*19.5,14+i*80/c+80/c-10,27+j*19.5,{c:j?LINE:GREY,w:4})}).join('');
const text=bars(14,22,76,9,11.6);
const pil=bars(14,20,76,3,11)+g(16,56,curve(0,0,72,58,{w:2.6}));
const exp=g(16,18,P([[0,0],[0,36],[72,36]],{w:1.2})+[.4,.75,.35,.68].map((v,i)=>R(8+i*16,36-v*36,11,v*36,{fill:i%2?BLUE:PALE})).join(''))+g(16,72,P([[0,0],[0,40],[72,40]],{w:1.2})+P([[2,32],[20,26],[40,12],[52,8],[70,28]],{c:BLUE,w:2.6}));
const find=[0,1,2].map(i=>T(12,31+i*36,'F'+(i+1),{z:16,w:700})+L(38,25+i*36,90,25+i*36,{c:INK,w:4})+L(38,37+i*36,78,37+i*36,{c:LINE,w:4})).join('');
const figs=g(14,18,curve(0,0,74,44,{w:2.6}))+R(14,78,30,36,{c:INK,w:1.2})+R(58,78,30,36,{c:INK,w:1.2})+arrow([[45,96],[57,96]],{h:7});
const paper=L(26,18,78,18,{w:4})+R(14,30,76,34,{fill:'#f1f0ea'})+g(24,34,curve(0,0,56,26,{w:2}))+bars(14,76,34,5,10)+bars(56,76,34,5,10);
const N=[ // row, column, file, content
 [0,0,'topic-board.md',list],[0,1,'convergence.md',conv],[0,2,'deepread.md',table()],[0,3,'proposal.md',text],
 [1,3,'PILOT.md',pil],[1,4,'EXP_CARD.md',exp],[1,5.45,'FINDINGS.md',find],[1,7,'REBUTTAL_MATRIX',table(2)],
 [2,4,'STORYLINE.md',text],[2,5,'figures/',figs],[2,6,'tables/',table()],[2,7,'paper/',paper]];
let s='';
const band=(r,x,name)=>mono(x,Y[r]-44,name,{z:23,w:700});
s+=band(0,64,'Research/')+mono(X(3)-24,Y[1]+ph/2+8,'Experiment/',{z:23,w:700,a:'end'})+mono(X(3)+34,Y[2]+ph/2+8,'Writing/',{z:23,w:700,a:'end'});
const mid=r=>Y[r]+ph/2, right=c=>X(c)+pw+8;
const hop=(r,a,b)=>{const m=(right(a)+X(b)-8)/2;return arrow([[right(a),mid(r)],[X(b)-8,mid(r)]])};
s+=hop(0,0,1)+hop(0,1,2)+hop(0,2,3)+hop(2,4,5)+hop(2,5,6)+hop(2,6,7);
s+=arrow([[right(4)+16,mid(1)],[X(5.45)-8,mid(1)]])+hop(1,5.45,7);
s+=hop(1,3,4);
const dn=(r,c)=>arrow([[X(c)+pw/2,Y[r]+ph+40],[X(c)+pw/2,Y[r+1]-10]]);
s+=dn(0,3)+dn(1,7);
s+=arrow([[X(3)+pw/2,Y[1]+ph+40],[X(3)+pw/2,mid(2)],[X(4)-8,mid(2)]]);
s+=arrow([[X(5.45)+pw/2,Y[1]+ph+40],[X(5.45)+pw/2,Y[2]-76],[X(6)+pw/2,Y[2]-76],[X(6)+pw/2,Y[2]-10]]);
N.forEach(([r,c,f,b])=>{const stack=f=='EXP_CARD.md'?g(16,-14,page(''))+g(8,-7,page('')):'';
  s+=g(X(c),Y[r],stack+page(b))+mono(X(c)+pw/2,Y[r]+ph+27,f,{z:15.5,a:'middle'});});
// red pen: the nine decisions
s+=tick(X(0)+6,Y[0]+26,.62)+tick(X(0)+6,Y[0]+68,.62)+hand(X(0)+62,Y[0]+4,'pick',{z:32});
s+=hand(X(1)+58,Y[0]+4,'keep 2',{z:30});
s+=hand(X(3)+58,Y[0]+4,'approve',{z:30});
s+=ring(X(3)+62,Y[1]+88,20,17)+hand(X(3)+72,Y[1]+18,'go!',{z:38});
s+=hand(X(4)+74,Y[1]-6,'tests: OK',{z:28});
s+=hand(X(5.45)+62,Y[1]+4,'main text',{z:30});
s+=hand(X(4)+48,Y[2]+4,'this story',{z:29});
s+=hand(X(5)+54,Y[2]+4,'this style',{z:29});
// rollback
{const x1=X(4)+34,x0=X(3)+pw-14,y=Y[1]+ph+38;
 s+=pen([[x1,y],[x1-22,y+24],[x1-66,y+32],[x0+10,y+20],[x0,y+4]],4.4)+pen([[x0-11,y+17],[x0-1,y+1],[x0+16,y+12]],4.4)+hand(X(4)-42,y+68,'roll back',{z:30});}
// top right: legend
s+=T(X(5),Y[0]+26,'Black and white: files the agent writes',{z:25})+T(X(5),Y[0]+66,'Red pen: your nine decisions',{z:25,c:RED});
s+=T(X(5),Y[0]+106,'Each step reads files, not chat history',{z:25});
// bottom left: wiki
{const x=64,y=Y[1]+70,n=[[20,40],[92,8],[150,64],[80,104],[210,20],[226,100],[290,58]],e=[[0,1],[1,2],[0,3],[2,3],[1,4],[2,5],[4,6],[5,6],[2,4]];
 s+=e.map(([a,b])=>L(x+n[a][0],y+n[a][1],x+n[b][0],y+n[b][1],{c:GREY,w:1.3})).join('')+n.map(([a,b],i)=>R(x+a-11,y+b-14,22,28,{fill:'#fffefb',c:INK})+L(x+a-6,y+b-5,x+a+6,y+b-5,{c:LINE,w:3})+L(x+a-6,y+b+3,x+a+4,y+b+3,{c:LINE,w:3})).join('');
 s+=mono(x,y+170,'research-wiki/',{z:21,w:700})+T(x,y+206,'Every paper read, from start to end.',{z:22})+T(x,y+238,'Related work is drawn only from here.',{z:22});}
draw(1400,812,s);
