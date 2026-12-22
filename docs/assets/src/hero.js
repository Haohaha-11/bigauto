const W=330,H=470;
const head=(f,t)=>mono(22,34,f,{c:GREY,z:17})+L(22,46,W-22,46,{c:LINE})+T(22,84,t,{z:27,w:700});
const row=(y,k,s)=>mono(24,y,k,{z:18,c:GREY})+T(66,y,s,{z:22});
const s1=sheet(W,H,head('Research/topic-board.md','Topic board')
 +row(136,'T1','When retrieval hurts')+row(190,'T2','Memory compression')+row(244,'T3','Cross-clip grounding')+row(298,'T4','A bigger index')+row(352,'T5','Query rewriting')
 +tick(268,132,1.05)+tick(270,240,.95)+pen([[60,294],[120,289],[190,293],[262,287]],4.6)
 +hand(120,424,'these two'));
const s2=sheet(W,H,head('Experiment/pilot/PILOT.md','Pilot')
 +T(22,126,'Expect',{w:700})+T(92,126,'longer video, larger gain')
 +T(22,160,'Reject',{w:700})+T(92,160,'if the curves never split')
 +mono(22,190,'frozen before the run',{c:GREY,z:15})
 +curve(40,216,250,180)+T(166,424,'video length',{z:18,c:GREY,a:'middle'})
 +T(292,212,'with retrieval',{z:18,c:BLUE,a:'end'})+T(292,352,'without',{z:18,c:'#7d93a8',a:'end'})
 +ring(168,314,34,30)+hand(54,286,'go!',{z:46,r:-7}));
const F=(y,k,a,b,c)=>mono(22,y,k,{z:18,c:GREY})+T(58,y,a,{z:22,w:700})+T(58,y+32,'evidence',{z:18,c:GREY})+T(128,y+32,b,{z:19})+T(58,y+60,'scope',{z:18,c:GREY})+T(128,y+60,c,{z:19});
const s3=sheet(W,H,head('Experiment/FINDINGS.md','Findings')
 +F(136,'F1','Only long video needs it','exp-03, exp-07','over 10 min')
 +F(256,'F2','Timestamps carry it','exp-05','two models')
 +F(376,'F3','Index size is minor','exp-09','up to 100k clips')
 +pen([[262,148],[276,152],[276,166],[285,172],[276,178],[277,196],[261,201]],4.4)+hand(190,236,'main text',{z:29})
 +hand(202,414,'appendix',{z:29}));
const col=x=>bars(x,330,130,11,12.4);
const s4=sheet(W,H,`${T(W/2,46,'Only Long Video Needs Retrieval',{z:20,w:700,a:'middle'})}${T(W/2,74,'Anonymous Authors',{z:16,c:GREY,a:'middle'})}`
 +R(22,94,W-44,190,{fill:'#f6f5f1'})+curve(48,112,234,144)
 +T(22,308,'Figure 1.',{z:18,w:700})+T(98,308,'The gap opens at 10 min.',{z:18})
 +col(22)+col(178));
const xs=[22,366,708,1046],ys=[40,26,42,24],rs=[-1.3,.8,-.7,1];
draw(1400,540,[s1,s2,s3,s4].map((s,i)=>g(xs[i],ys[i],s,rs[i])).join(''));
