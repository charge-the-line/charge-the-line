/* Build my setup (2.25.0, milestone B1): the field tool's numbers and its rules.
   Rule 7: nothing here is checked against the app's own tables. This file has its own copy of every coefficient and its own arithmetic. */
const fs=require('fs'),path=require('path');
module.exports=function(report){
const {boot}=require('./qa_mock.js');const html=fs.readFileSync(path.join(__dirname,'..','index.html'),'utf8');
const T=(name,ok,detail)=>report('tool',name,!!ok,detail||'');
const txt=h=>String(h).replace(/<[^>]+>/g,' ').replace(/\s+/g,' ').trim();
const pk=a=>a[Math.floor(Math.random()*a.length)],r5=x=>Math.round(x/5)*5;

/* ---- the test's own model ---- */
const COEF={'1.5':24,'1.75':15.5,'2':8,'2.5':2,'3':0.8,'4':0.2,'5':0.08};
const TIPS={s78:[7/8,50],s1516:[15/16,50],s1:[1,50],s118:[9/8,50],s114:[5/4,50],m138:[11/8,80],m112:[3/2,80],m134:[7/4,80],m2:[2,80]};
const RIG={e102:{rated:1250,tank:800,ttp:500,fog:75,max:300,suct:0.05},gen:null};
const CAP={blue:[1500,2500],green:[1000,1499],orange:[500,999],red:[250,499]},FILL={off:0,crack:40,open:150},LIFTCAP={5:1,10:1,15:0.7,20:0.6};
const fl=(d,q,len)=>COEF[String(d)]*q*q*len/1e6;
function noz(key,np,fog){if(key.slice(0,2)==='mf')return [+key.slice(2),100];if(key[0]==='f')return [+key.slice(1),np||fog];const [d,p]=TIPS[key];return [Math.round(29.7*d*d*Math.sqrt(p)/5)*5,p];}
function rigOf(s){return s.rig==='e102'?RIG.e102:{rated:s.rated,tank:s.tank,ttp:500,fog:100,max:0,suct:s.rated<1000?0.1:0.05};}
function lineOf(L,rig){let q,p,pdp=0;
  if(L.t==='fdc')return {gpm:L.gpm,pdp:L.posted};
  [q,p]=noz(L.noz,L.np,rig.fog);
  if(L.t==='hand')pdp=p+fl(L.dia,q,L.len)+(L.floor-1)*5+L.grade/2;
  if(L.t==='deck')pdp=p+25;
  if(L.t==='mon')pdp=p+25+fl(L.dia,q/L.n,L.len)+(L.n===2&&q>=350?10:0)+L.grade/2;
  if(L.t==='wye'){pdp=p+fl(L.dia,q,L.len)+fl(L.sdia,2*q,L.slen)+(2*q>=350?10:0)+(L.floor-1)*5+L.grade/2;q=2*q;}
  if(L.t==='stand')pdp=p+fl(L.dia,q,L.len)+25+(L.floor-1)*5+fl(L.sdia,q/L.sn,L.slen)+(L.sn===2&&q>=350?10:0);
  return {gpm:q,pdp};}
const share=n=>n<=150?1:n<=200?1-0.3*(n-150)/50:n<=250?0.7-0.2*(n-200)/50:0.5;
function expect(s){const rig=rigOf(s),ls=s.lines.map(L=>lineOf(L,rig)),E={lines:ls,flags:new Set()};
  E.pump=ls.length?Math.max(...ls.map(l=>l.pdp)):0;E.flow=ls.reduce((a,l)=>a+l.gpm,0);E.keep=s.cond.cold?FILL[s.recirc]:0;E.pumpFlow=E.flow+E.keep;let net=E.pump,lift=1;
  if(s.src.t==='hyd'){const [a,b]=CAP[s.src.cap],S=s.src.stat,Q=E.pumpFlow,h=fl(s.src.dia,Q/s.src.n,s.src.len),g=s.src.grade/2;
    E.lo=S-(S-20)*Math.pow(Q/a,1.85)-h-g;E.hi=S-(S-20)*Math.pow(Q/b,1.85)-h-g;net=E.pump-Math.max(0,E.lo);if(E.hi<20)E.flags.add('short');else if(E.lo<20)E.flags.add('tight');}
  else if(s.src.t==='tank'){E.min=E.flow?rig.tank/E.flow:0;if(E.flow>rig.ttp)E.flags.add('ttp');}
  else{lift=LIFTCAP[s.src.lift];const lossFt=2*rig.suct*Math.pow(E.pumpFlow/100,2)*0.2/0.433;E.vac=(s.src.lift+lossFt)/1.13;if(E.vac>22)E.flags.add('vac');if(E.pumpFlow>rig.rated*lift)E.flags.add('lift');}
  E.pct=Math.round(E.pumpFlow/(rig.rated*share(net)*lift)*100);if(ls.length&&E.pct>100&&!E.flags.has('lift'))E.flags.add('rating');
  if(rig.max&&r5(E.pump)>rig.max)E.flags.add('max');if(s.lines.some((L,i)=>L.t==='mon'&&L.dia>=4&&r5(ls[i].pdp)>185))E.flags.add('ldh');return E;}
const HAND=['f95','f125','f150','f185','f200','f250','s78','s1516','s1','s118','s114'],MAST=['m138','m112','m134','m2','mf500','mf750','mf1000','mf1250'],GR=[-50,-25,-10,0,10,25,50];
const lens=(a,b)=>{const o=[];for(let v=a;v<=b;v+=50)o.push(v);return o;};
function hn(fog){const n=pk(HAND);return n[0]==='f'?{noz:n,np:pk([100,75,50])}:{noz:n,np:undefined};}
function rndLine(){const t=pk(['hand','hand','hand','deck','mon','wye','fdc','stand']);
  if(t==='hand')return Object.assign({t,dia:pk([1.5,1.75,2,2.5,3]),len:pk(lens(50,600))},hn(),{floor:pk([1,1,1,2,3,6]),grade:pk(GR)});
  if(t==='deck')return {t,noz:pk(MAST)};
  if(t==='mon')return {t,dia:pk([2.5,3,4,5]),len:pk(lens(50,600)),n:pk([1,2]),noz:pk(MAST),grade:pk(GR)};
  if(t==='wye')return Object.assign({t,sdia:pk([2.5,3]),slen:pk(lens(50,400)),dia:pk([1.5,1.75,2]),len:pk(lens(50,200))},hn(),{floor:pk([1,2,4]),grade:pk(GR)});
  if(t==='fdc')return {t,posted:pk([100,125,150,175,200]),gpm:pk([250,500,750,1000])};
  return Object.assign({t,floor:pk([2,5,12,22]),dia:pk([1.75,2,2.5]),len:pk(lens(50,200))},hn(),{sdia:pk([2.5,3]),sn:pk([1,2]),slen:pk(lens(50,300))});}
function rndSetup(){return {rig:pk(['e102','gen']),rated:pk([750,1000,1250,1500,2000]),tank:pk([500,750,1000,1500]),
  src:{t:pk(['hyd','hyd','draft','tank']),cap:pk(['blue','green','orange','red']),stat:pk([40,55,60,75,90,120]),statSet:Math.random()<0.5,dia:pk([2.5,3,4,5]),len:pk([25,50,100,300,600,1000]),n:pk([1,2]),grade:pk(GR),lift:pk([5,10,15,20])},
  lines:Array.from({length:pk([1,1,2,2,3,4,6])},rndLine),cond:{cold:Math.random()<0.5,heat:Math.random()<0.3,wind:pk([0,1,2])},recirc:pk(['off','crack','open'])};}

const {api,els}=boot();
{// 1. every expected number against the separate calculation, on 800 random setups
 let bad=[],n=0;const near=(a,b)=>Math.abs(a-b)<1e-6;
 for(let k=0;k<800&&bad.length<4;k++){const s=rndSetup(),clean=JSON.parse(JSON.stringify(s)),f=api.bmsFix(JSON.parse(JSON.stringify(s)));
   if(JSON.stringify(f)!==JSON.stringify(clean)){bad.push('a valid setup was changed by bmsFix: '+JSON.stringify(clean).slice(0,160)+' → '+JSON.stringify(f).slice(0,160));continue;}
   const R=api.bmsCalc(f),E=expect(clean);n++;const why=[];
   R.lines.forEach((l,i)=>{if(l.gpm!==E.lines[i].gpm)why.push(`line ${i} gpm ${l.gpm} vs ${E.lines[i].gpm}`);if(!near(l.pdp,E.lines[i].pdp))why.push(`line ${i} pdp ${l.pdp} vs ${E.lines[i].pdp}`);if(l.set!==r5(E.lines[i].pdp))why.push(`line ${i} set`);
     if(!near(l.parts.reduce((a,p)=>a+p[1],0),l.pdp))why.push(`line ${i}: its parts do not add up to its pressure`);if(l.gated!==(r5(E.lines[i].pdp)<r5(E.pump)))why.push(`line ${i} gated`);});
   if(!near(R.pump,E.pump)||R.pumpSet!==r5(E.pump))why.push('pump');if(R.flow!==E.flow||R.keep!==E.keep||R.pumpFlow!==E.pumpFlow)why.push('flow');if(R.pct!==E.pct)why.push(`pct ${R.pct} vs ${E.pct}`);
   if(clean.src.t==='hyd'&&(!near(R.src.lo,E.lo)||!near(R.src.hi,E.hi)||R.src.loSet!==Math.max(0,r5(E.lo))||R.src.hiSet!==Math.max(0,r5(E.hi))))why.push(`intake ${R.src.lo}..${R.src.hi} vs ${E.lo}..${E.hi}`);
   if(clean.src.t==='tank'&&!near(R.src.min,E.min))why.push('tank minutes');if(clean.src.t==='draft'&&!near(R.src.vac,E.vac))why.push(`vacuum ${R.src.vac} vs ${E.vac}`);
   const got=R.flags.map(x=>x.id).sort().join(),want=[...E.flags].sort().join();if(got!==want)why.push(`flags ${got} vs ${want}`);
   for(const v of [R.pump,R.pct,R.net,R.cap])if(!Number.isFinite(v))why.push('non-finite');
   if(why.length)bad.push(why.join('; ')+' :: '+JSON.stringify(clean).slice(0,220));}
 T('every expected number (each line\'s flow and pressure, the pump, the intake range, vacuum, tank minutes, share of rating, every warning) equals a separate calculation on 800 random setups',!bad.length&&n>=780,bad[0]||`${n} setups`);}
{// 2. worked examples typed as plain numbers
 const one=(L,rig)=>api.bmsLine(L,api.bmsRig({rig:rig||'gen',rated:1250,tank:750}));const near=(a,b)=>Math.abs(a-b)<0.01;
 const a=one({t:'hand',dia:1.75,len:200,noz:'f150',np:75,floor:1,grade:0},'e102'),b=one({t:'hand',dia:2.5,len:200,noz:'s118',floor:1,grade:0}),c=one({t:'deck',noz:'m112'}),
   d=one({t:'mon',dia:3,len:150,n:1,noz:'m112',grade:0}),d2=one({t:'mon',dia:3,len:150,n:2,noz:'m112',grade:0}),e=one({t:'wye',sdia:2.5,slen:150,dia:1.75,len:100,noz:'f150',np:100,floor:1,grade:0}),
   f=one({t:'stand',floor:5,dia:1.75,len:150,noz:'f150',np:100,sdia:2.5,sn:1,slen:100}),g=one({t:'fdc',posted:150,gpm:500}),w=one({t:'wye',sdia:3,slen:100,dia:1.75,len:100,noz:'f185',np:100,floor:1,grade:0});
 T('worked examples: Engine 10-2 crosslay 144.75 → 145; 2½" 200 ft 1⅛" tip 78.1 → 80; deck gun 1½" tip 105; monitor on 150 ft of 3" 148.2, on two 3" lines 125.8 with the siamese; wyed 1¾" lines 161.9 with no wye loss under 350 gpm and 10 psi at 370; standpipe floor 5 201.8; FDC 150',
   near(a.pdp,144.75)&&a.set===145&&a.gpm===150&&near(b.pdp,78.09)&&b.set===80&&b.gpm===265&&c.pdp===105&&c.gpm===600&&near(d.pdp,148.2)&&near(d2.pdp,125.8)&&near(e.pdp,161.875)&&e.gpm===300&&near(f.pdp,201.8125)&&g.pdp===150&&g.gpm===500&&near(w.pdp,100+15.5*3.4225+10+0.8*13.69),
   [a.pdp,b.pdp,c.pdp,d.pdp,d2.pdp,e.pdp,f.pdp,w.pdp].map(x=>Math.round(x*100)/100).join(' '));}
{// 3. nozzles: tip flows come from the 29.7 formula; fog starts at 100 psi, 75 on Engine 10-2, and the chip always shows the pressure
 const N=api.BMS_NOZ;let bad=[];for(const k in TIPS){const [d,p]=TIPS[k];const want=Math.round(29.7*d*d*Math.sqrt(p)/5)*5;if(N[k].gpm!==want||N[k].np!==p)bad.push(k);}
 const said={s1516:185,s1:210,s118:265,m138:500,m112:600};for(const k in said)if(N[k].gpm!==said[k])bad.push(k+' is not the figure crews say');
 const gen=api.bmsFix({rig:'gen',lines:[{t:'hand',noz:'f150'}]}),e=api.bmsFix({rig:'e102',lines:[{t:'hand',noz:'f150'}]});
 const b3=boot();b3.api.showMenu();b3.els['b-tool'].onclick();b3.api.bmsAct({t:'set',o:'rig',f:'rig',v:'gen'});b3.api.bmsAct({t:'preset',k:'hyd2'});const g1=txt(b3.els['tool-body'].innerHTML);b3.api.bmsAct({t:'edit',w:'line',i:0});const chips=b3.els['tool-body'].innerHTML;
 b3.api.bmsAct({t:'set',o:'rig',f:'rig',v:'e102'});const back=b3.api.BMS().s.lines[0].np;b3.api.toolClose();
 T('nozzles: smooth-bore flows come from 29.7 × d² × √pressure; fog starts at 100 psi on a generic rig and 75 on Engine 10-2; every fog chip and card shows its pressure; changing the rig brings its fog pressure',
   !bad.length&&gen.lines[0].np===100&&e.lines[0].np===75&&/fog 150 @ 100/.test(g1)&&/Fog 150 @ 100</.test(chips)&&/Fog 95 @ 100</.test(chips)&&!/>Fog \d+</.test(chips)&&back===75,bad.join(', ')||`${gen.lines[0].np}/${e.lines[0].np}/${back}`);}
{// 4. one grade figure everywhere: 5 psi per 10 ft; 5 psi per floor
 const base={rig:'gen',rated:1250,tank:750,src:{t:'hyd',cap:'blue',stat:80,statSet:true,dia:5,len:100,n:1,grade:0,lift:10},lines:[{t:'hand',dia:2.5,len:100,noz:'s118',floor:1,grade:0}],cond:{cold:false,heat:false,wind:0},recirc:'off'};
 const c=o=>api.bmsCalc(api.bmsFix(JSON.parse(JSON.stringify(o))));const A=c(base);const up=JSON.parse(JSON.stringify(base));up.lines[0].grade=10;up.src.grade=10;const B=c(up);const dn=JSON.parse(JSON.stringify(base));dn.lines[0].grade=-50;dn.src.grade=-25;const D=c(dn);
 const fl2=JSON.parse(JSON.stringify(base));fl2.lines[0].floor=4;const F=c(fl2);const near=(a,b)=>Math.abs(a-b)<1e-9;
 T('grade: 10 ft up adds 5 psi to a line and takes 5 psi off the intake; 50 ft down takes 25 off a line; three floors up adds 15; "How figured" names the 0.434 psi per foot behind it',
   near(B.pump-A.pump,5)&&near(A.src.hi-B.src.hi,5)&&near(A.pump-D.pump,25)&&near(D.src.lo-A.src.lo,12.5)&&near(F.pump-A.pump,15)&&(()=>{const b=boot();b.api.showMenu();b.els['b-tool'].onclick();b.api.bmsAct({t:'edit',w:'src'});const e=b.els['tool-body'].innerHTML;b.api.bmsAct({t:'scr',s:'see'});const v=b.els['tool-body'].innerHTML;b.api.bmsAct({t:'scr',s:'how'});const h=b.els['tool-body'].innerHTML;return /0\.434 psi per foot/.test(h)&&/5 psi per 10 feet/.test(h)&&/5 psi for every 10 feet/.test(e)&&!/0\.434/.test(e+v);})(),`${B.pump-A.pump} ${A.src.hi-B.src.hi} ${A.pump-D.pump} ${F.pump-A.pump}`);}
{// 5. conditions
 const mk=(src,cond,recirc,lines)=>api.bmsCalc(api.bmsFix({rig:'e102',src:{t:src,cap:'green',stat:60,dia:5,len:100,n:1,grade:0,lift:10},lines:lines||[{t:'hand',dia:1.75,len:200,noz:'f150',np:75,floor:1,grade:0}],cond,recirc}));
 const warm=mk('hyd',{cold:false},'open'),cr=mk('hyd',{cold:true},'crack'),op=mk('hyd',{cold:true},'open'),off=mk('hyd',{cold:true},'off'),tk=mk('tank',{cold:true},'open'),tk0=mk('tank',{cold:false},'off');
 const heat=mk('draft',{heat:true},'off'),wind=mk('hyd',{wind:1},'off',[{t:'deck',noz:'m112'}]),windHand=mk('hyd',{wind:2},'off'),wc=mk('hyd',{wind:2,cold:true},'crack');
 const note=(R,id)=>(R.notes.find(n=>n.id===id)||{}).txt||'';
 const b5=boot();b5.api.showMenu();b5.els['b-tool'].onclick();b5.api.bmsAct({t:'preset',k:'hyd2'});b5.api.bmsAct({t:'cond',k:'cold'});const build=b5.els['tool-body'].innerHTML;b5.api.bmsAct({t:'scr',s:'see'});const see=b5.els['tool-body'].innerHTML;b5.api.toolClose();
 T('below freezing: water kept moving is counted (cracked 40 gpm, wide open 150, none 0) in the pump flow and the intake, never in the tank minutes, and only when Freezing is on; the strip says keep water moving, do not fully shut down, drain afterward, and is marked per department SOP',
   warm.keep===0&&cr.keep===40&&op.keep===150&&off.keep===0&&op.pumpFlow===300&&op.src.hi<cr.src.hi&&cr.src.hi<warm.src.hi&&tk.src.min===tk0.src.min&&/Keep water moving/.test(note(cr,'cold'))&&/Do not fully shut down/.test(note(cr,'cold'))&&/drain the pump/.test(note(cr,'cold'))&&/about 40 gpm/.test(note(cr,'cold'))&&/Nothing is counted/.test(note(off,'cold'))
   &&/Water kept moving <span class="pc-tag">per department SOP/.test(build)&&/Below freezing<\/b> <span class="pc-tag">per department SOP/.test(see)&&!note(warm,'cold'),`${warm.keep} ${cr.keep} ${op.keep} ${off.keep}`);
 T('hot day: the pump-heats-with-no-flow reminder (and warm water at a draft); wind: a note only where a master stream is flowing, and it never changes a number; wind with cold adds the icing line',
   /crack the tank fill/.test(note(heat,'heat'))&&/Warm water/.test(note(heat,'heat'))&&/More pressure does not fix it/.test(note(wind,'wind'))&&!note(windHand,'wind')&&windHand.pump===mk('hyd',{},'off').pump&&/ices everything downwind/.test(note(wc,'windcold')));}
{// 6. limits flagged
 const mk=o=>api.bmsCalc(api.bmsFix(o));const ids=R=>R.flags.map(f=>f.id).join();
 const short=mk({rig:'e102',src:{t:'hyd',cap:'red',stat:50,dia:3,len:600},lines:[{t:'deck',noz:'m2'}]}),tight=mk({rig:'e102',src:{t:'hyd',cap:'green',stat:60,dia:5,len:100},lines:[{t:'deck',noz:'m2'}]}),
   ttp=mk({rig:'e102',src:{t:'tank'},lines:[{t:'deck',noz:'m112'}]}),lift=mk({rig:'e102',src:{t:'draft',lift:20},lines:[{t:'deck',noz:'m2'}]}),
   rating=mk({rig:'gen',rated:750,src:{t:'hyd',cap:'blue',stat:100,dia:5,len:50},lines:[{t:'deck',noz:'m2'}]}),max=mk({rig:'e102',src:{t:'hyd',cap:'blue',stat:80},lines:[{t:'stand',floor:30,dia:1.75,len:200,noz:'f150',np:100,sdia:2.5,sn:1,slen:100}]}),
   ldh=mk({rig:'gen',rated:2000,src:{t:'hyd',cap:'blue',stat:100},lines:[{t:'mon',dia:5,len:1000,n:1,noz:'mf1250',grade:50}]}),fine=mk({rig:'e102',src:{t:'hyd',cap:'blue',stat:80},lines:[{t:'hand',dia:1.75,len:200,noz:'f150',np:75}]});
 T('limits: a hydrant that cannot carry the flow, a tight hydrant, more than the tank-to-pump line passes, more than the pump lifts at a draft, past the pump rating, past the governor, large-diameter hose over 185 psi; a plain setup raises nothing',
   /short/.test(ids(short))&&/tight/.test(ids(tight))&&/ttp/.test(ids(ttp))&&/lift/.test(ids(lift))&&/rating/.test(ids(rating))&&/max/.test(ids(max))&&/ldh/.test(ids(ldh))&&ids(fine)==='',[short,tight,ttp,lift,rating,max,ldh,fine].map(ids).join(' | '));}
{// 7. the path a person takes: home → tool → preset → What should I see? is two taps in the tool, nothing typed, every number labeled an estimate, the framing line on every screen
 const B=boot();const ev=[];global.window.PCA={ev:p=>ev.push(p),begin(){},end(){},abandon(){},bkt:()=>''};let req=0,rel=0;const lock={addEventListener(){},release(){rel++;return Promise.resolve();}};navigator.wakeLock={request(){req++;return {then(f){f(lock);return {catch(){}};}};}};
 B.api.showMenu();const before=JSON.stringify(B.api.readiness());B.els['b-tool'].onclick();const open=!B.els.toolov.classList.contains('hidden')&&B.els.menu.classList.contains('hidden')&&req===1;const build=B.els['tool-body'].innerHTML;
 B.api.bmsAct({t:'preset',k:'hyd2'});B.api.bmsAct({t:'scr',s:'see'});const see=B.els['tool-body'].innerHTML,st=txt(see);B.api.bmsAct({t:'scr',s:'how'});const how=B.els['tool-body'].innerHTML;
 B.api.bmsAct({t:'scr',s:'see'});B.api.bmsAct({t:'scr',s:'build'});B.api.bmsAct({t:'edit',w:'src'});const eSrc=B.els['tool-body'].innerHTML;B.api.bmsAct({t:'scr',s:'build'});B.api.bmsAct({t:'edit',w:'add'});const eAdd=B.els['tool-body'].innerHTML;B.api.bmsAct({t:'add',k:'stand'});B.api.bmsAct({t:'edit',w:'line',i:2});const eLine=B.els['tool-body'].innerHTML;
 const all=[build,see,how,eSrc,eAdd,eLine];const frame=B.api.BMS_FRAME;const tool=html.split('id="toolov"')[1].split('id="progov"')[0];
 T('home → Build my setup → a preset → What should I see? is two taps inside the tool; the readings show intake, pump pressure and flow, each line with its sum, and "Gate this line down"',
   open&&/Start from/.test(build)&&/What should I see\?/.test(build)&&/50–55 Intake psi est\./.test(st)&&/145 Pump psi est\./.test(st)&&/415 gpm est\./.test(st)&&/75 nozzle \+ 70 hose/.test(st)&&/50 tip \+ 28 hose/.test(st)&&/Gate this line down to 80/.test(st)&&/This line sets the pump/.test(st),st.slice(0,200));
 T('taps only: no text field anywhere in the tool (chips and steppers), on any screen',!/<input|<textarea|<select|contenteditable/i.test(tool)&&all.every(h=>!/<input|<textarea|<select/i.test(h))&&!/<input|<textarea|<select/.test(html.split('const BMS_FRAME')[1].split('/* ===== boot ===== */')[0]));
 T('the framing line (an aid for a trained operator, never a substitute for your gauges, your SOPs or your officer) is on the build, readings and How figured screens; the readings say they are estimates from standard friction-loss formulas',
   frame==='An aid for a trained operator. Never a substitute for your gauges, your SOPs or your officer.'&&[build,see,how].every(h=>h.includes(frame))&&/Estimates from standard friction-loss formulas\./.test(see)&&/Your gauges are the truth/.test(how));
 {const nums=[...see.matchAll(/<div class="btile">.*?<\/div><\/div>/g)].map(m=>m[0]);const lines=[...see.matchAll(/<div class="bline">.*?<\/div>/g)].map(m=>m[0]);
  T('every number on the readings is labeled an estimate: each tile, each line, the intake range',nums.length===3&&nums.every(x=>/est\./.test(x))&&lines.length===3&&lines.every(x=>/est\./.test(x)),`${nums.length} tiles, ${lines.length} cards`);}
 T('"How figured" lists every formula and coefficient for review: the friction-loss formula and C for every hose, the 29.7 formula, nozzle pressures, height, appliances, hydrant caps, tank fill, draft, the hydrant sum with this setup\'s numbers, and a feedback link',
   /C × \(gpm ÷ 100\)² × \(feet ÷ 100\)/.test(how)&&['1½" 24','1¾" 15.5','2" 8','2½" 2','3" 0.8','4" 0.2','5" 0.08'].every(x=>how.includes(x))&&/29\.7 × d² × √pressure/.test(how)&&/master stream device 25 psi/.test(how)&&/wye or siamese 10 psi at 350 gpm or more/.test(how)&&/green 1,000 to 1,499/.test(how)&&/cracked about 40 gpm/.test(how)&&/\(modeled\)/.test(how)&&/\(to confirm\)/.test(how)&&/15\.5 × \(150 ÷ 100\)² × \(200 ÷ 100\)/.test(how)&&/with 60 static, 415 gpm/.test(how)&&/feedback\.html\?from=ctl/.test(how)&&!/NFPA \d{2,4}[^,. ]*\s*(§|section|\d+\.\d+)/i.test(how));
 // way back from every screen; wake lock; nothing recorded as an activity; statistics carry no setup
 const stored=JSON.parse(B.store['e102-pump-trainer']||'{}');B.els['tool-close'].onclick();const closed=B.els.toolov.classList.contains('hidden')&&!B.els.menu.classList.contains('hidden')&&rel===1&&B.api.BMS()===null;
 let back=true;for(const go of [[],[{t:'scr',s:'see'}],[{t:'scr',s:'see'},{t:'scr',s:'how'}],[{t:'edit',w:'src'}],[{t:'edit',w:'rig'}],[{t:'edit',w:'add'}],[{t:'edit',w:'line',i:0}]]){B.els['b-tool'].onclick();go.forEach(a=>B.api.bmsAct(a));const h=B.els['tool-body'].innerHTML;if(go.length&&!/data-t="scr"/.test(h))back=false;B.els['tool-close'].onclick();if(!B.els.toolov.classList.contains('hidden')||B.els.menu.classList.contains('hidden'))back=false;}
 T('every screen of the tool has a way back (Done, Back, Change the setup, Close) and Close returns to the home list; the screen stays awake while the tool is open',closed&&back&&/id="tool-close">Close</.test(html)&&/data-pc-set/.test(tool),`closed ${closed}, back ${back}, wake ${req}/${rel}`);
 T('a tool, not an activity: Charge the Line still counts 20, readiness does not move, nothing lands in the scenario log or the lesson and drill records; the last setup is kept on the phone and comes back',
   B.api.ACTS().length===20&&JSON.stringify(B.api.readiness())===before&&!stored.log&&!stored.extra&&Object.keys(stored.scen||{}).length===0&&stored.tool&&stored.tool.setup.lines.length===3&&(()=>{B.els['b-tool'].onclick();const n=B.api.BMS().s.lines.length;B.els['tool-close'].onclick();return n===3;})(),`${B.api.ACTS().length} activities`);
 T('statistics: only that the tool was opened and which kind of water supply the readings were for; never a setup, a reading or a name',ev.length>=3&&ev.every(p=>/^ctl\/tool\/setup-(open|see\/(hyd|tank|draft))$/.test(p))&&ev.includes('ctl/tool/setup-open')&&ev.includes('ctl/tool/setup-see/hyd'),[...new Set(ev)].join(' '));
 delete global.window.PCA;}
{// 8. controls: steppers clamp, six lines at most, remove works, the static becomes "your reading"
 const B=boot();B.api.showMenu();B.els['b-tool'].onclick();const s=()=>B.api.BMS().s;B.api.bmsAct({t:'preset',k:'tank'});B.api.bmsAct({t:'edit',w:'line',i:0});
 for(let i=0;i<9;i++)B.api.bmsAct({t:'step',o:'line',f:'len',d:'-50'});const minHand=s().lines[0].len;for(let i=0;i<40;i++)B.api.bmsAct({t:'step',o:'line',f:'len',d:'50'});const maxHand=s().lines[0].len;
 for(let i=0;i<3;i++)B.api.bmsAct({t:'step',o:'line',f:'floor',d:'-1'});const f0=s().lines[0].floor;B.api.bmsAct({t:'step',o:'line',f:'floor',d:'1'});const f1=s().lines[0].floor;
 B.api.bmsAct({t:'scr',s:'build'});B.api.bmsAct({t:'set',o:'src',f:'t',v:'hyd'});const est=/Static 60 psi est\./.test(txt(B.els['tool-body'].innerHTML));for(let i=0;i<5;i++)B.api.bmsAct({t:'step',o:'src',f:'len',d:'-50'});const minSup=s().src.len;B.api.bmsAct({t:'step',o:'src',f:'len',d:'50'});const up=s().src.len;
 B.api.bmsAct({t:'edit',w:'src'});B.api.bmsAct({t:'step',o:'src',f:'stat',d:'5'});const set=s().src.stat===65&&s().src.statSet&&/Your reading/.test(B.els['tool-body'].innerHTML);B.api.bmsAct({t:'scr',s:'build'});const shown=/Static 65 psi · tap/.test(txt(B.els['tool-body'].innerHTML));
 for(let i=0;i<9;i++){B.api.bmsAct({t:'edit',w:'add'});B.api.bmsAct({t:'add',k:'deck'});}const six=s().lines.length;const noAdd=!/Add a line/.test(B.els['tool-body'].innerHTML);B.api.bmsAct({t:'edit',w:'line',i:5});B.api.bmsAct({t:'del',i:5});const five=s().lines.length;
 B.api.bmsAct({t:'edit',w:'add'});B.api.bmsAct({t:'add',p:1});const pre=s().lines[5];
 T('controls: a handline stops at 50 and 1,000 ft, a supply line goes down to 25 ft, floors stop at the ground floor, the static you set is marked as your reading, six lines at most, a line can be removed, and Engine 10-2\'s own lines can be added in one tap',
   minHand===50&&maxHand===1000&&f0===1&&f1===2&&est&&minSup===25&&up===50&&set&&shown&&six===6&&noAdd&&five===5&&pre&&pre.dia===2.5&&pre.noz==='s118',`${minHand} ${maxHand} ${f0} ${f1} ${minSup} ${up} ${six} ${five}`);}
{// 9. wrong-shape saved data and random taps never break the tool
 let ok=true,why='';for(const bad of ['{"tool":5}','{"tool":[]}','{"tool":{"setup":"x"}}','{"tool":{"setup":{"lines":[null,{"t":"zzz"},{"t":"hand","dia":99,"len":-4,"noz":"nope","floor":"a"}],"src":7,"cond":3,"rig":"x","recirc":9}}}','{"tool":{"setup":{"src":{"t":"hyd","stat":"NaN","len":1e9,"cap":null},"lines":"all"}}}']){
   try{const b=boot({'e102-pump-trainer':bad});b.api.showMenu();b.els['b-tool'].onclick();b.api.bmsAct({t:'scr',s:'see'});b.api.bmsAct({t:'scr',s:'how'});const R=b.api.bmsCalc(b.api.BMS().s);if(!Number.isFinite(R.pump)||!Number.isFinite(R.pct))throw new Error('non-finite');b.els['tool-close'].onclick();b.api.recordX('drill','friction',80);if(!(b.api.load().extra||[]).length)throw new Error('a run was not recorded afterwards');}catch(e){ok=false;why=bad+' → '+e.message;}}
 T('wrong-shape saved data (a number, a list, text, unknown lines and values) opens the tool on a valid setup and never blocks a later run from saving',ok,why);
 const B=boot();B.api.showMenu();B.els['b-tool'].onclick();let crash='';const vals=['hyd','draft','tank','green','x','5','2.5','-50','50','1','0','f150','m2','s118','e102','gen','see','how','build','src','rig','add','line','cold','heat','wind','open','crack','lines','cond','__proto__','999999','NaN',''];const keys=['t','s','k','w','i','o','f','v','d','p'];const ts=['scr','preset','edit','add','del','cond','recirc','set','step','close','zzz'];const fs2=['t','cap','stat','dia','len','n','grade','lift','noz','np','floor','sdia','slen','sn','posted','gpm','rig','rated','tank','lines','src','cond'];
 try{for(let i=0;i<6000;i++){if(!B.api.BMS())B.els['b-tool'].onclick();const d={t:pk(ts)};for(const k of keys)if(k!=='t'&&Math.random()<0.6)d[k]=k==='f'?pk(fs2):k==='o'?pk(['src','rig','line','cond','x']):k==='k'&&d.t==='add'?pk(['hand','deck','mon','wye','fdc','stand','zzz']):pk(vals);B.api.bmsAct(d);
   if(B.api.BMS()){const s=B.api.BMS().s;if(JSON.stringify(B.api.bmsFix(JSON.parse(JSON.stringify(s))))!==JSON.stringify(Object.assign({},s,{preset:undefined})))throw new Error('the setup left the allowed values: '+JSON.stringify(s).slice(0,200));const R=B.api.bmsCalc(s);for(const v of [R.pump,R.pct,R.flow,R.pumpFlow])if(!Number.isFinite(v))throw new Error('non-finite after '+JSON.stringify(d));if(s.lines.length>6)throw new Error('more than six lines');}}}catch(e){crash=e.message;}
 T('6,000 random taps with random values never crash the tool, never leave the allowed values and never produce a number that is not finite',!crash,crash);}
{// 10. rule 3: nothing in the tool is rebuilt on a timer
 const B=boot();B.api.showMenu();B.els['b-tool'].onclick();B.api.bmsAct({t:'scr',s:'see'});const el=B.els['tool-body'];let writes=0,v=el.innerHTML;Object.defineProperty(el,'innerHTML',{get:()=>v,set:x=>{v=x;writes++;},configurable:true});for(let i=0;i<60;i++){B.api.tick(0.25);B.api.render();}
 T('nothing in the tool is rebuilt on a timer: sixty ticks write nothing to it (rule 3)',writes===0&&!/setInterval|setTimeout|requestAnimationFrame/.test(html.split('const BMS_FRAME')[1].split('/* ===== boot ===== */')[0]),`${writes} writes`);}
{// 11. deep link and the home card
 global.__loc={search:'?tool=setup'};const a=boot();global.__loc={search:'?tool=zzz'};const b=boot();global.__loc=undefined;
 T('?tool=setup opens the tool directly (for the hub\'s shortcut) and an unknown value is ignored; the home list has a Build my setup card that says it is a field tool and not scored',
   !a.els.toolov.classList.contains('hidden')&&a.els.intro.classList.contains('hidden')&&!!a.api.BMS()&&b.els.toolov.classList.contains('hidden')&&!b.api.BMS()&&/id="b-tool"[^>]*><b>Build my setup<\/b><span>Field tool:[^<]*Not scored\.<\/span>/.test(html)&&html.indexOf('id="b-tool"')>html.indexOf('id="b-howto"')&&html.indexOf('id="b-tool"')<html.indexOf('class="sec">Difficulty<'));}
{// 12. look: Daylight whatever the setting, glove-sized controls, the text floor
 const css=(html.match(/#toolov button\{[^}]*\}/)||[''])[0];const sizes=[...html.split('/* Build my setup (2.25.0)')[1].split('.scen{display:block')[0].matchAll(/font-size:(\d+)px/g)].map(m=>+m[1]);
 T('look: white on black with bold edges whatever the contrast setting, every control at least 56 px, no text under 14 px',/#toolov\{background:#000/.test(html)&&/min-height:56px;min-width:56px/.test(css)&&/border:2px solid #fff/.test(css)&&sizes.length>10&&Math.min(...sizes)>=14,`smallest ${Math.min(...sizes)} px`);}
};
