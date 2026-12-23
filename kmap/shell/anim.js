// ===== 生长与融合动画（Heer & Robertson 2007：分阶段、对象恒定、够长就好） =====
(function(){
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
let SP=1.7;try{SP=+(localStorage.getItem('km_sp')||1.7)}catch(e){}
const TG=new Map();NODES.forEach(n=>TG.set(n,n.pos.clone()));
const eOut=u=>1-Math.pow(1-u,3),eIO=u=>u<.5?4*u*u*u:1-Math.pow(-2*u+2,3)/2,eBack=u=>{const c=1.6;return 1+(c+1)*Math.pow(u-1,3)+c*Math.pow(u-1,2)};
let JOB=null;// {it:[{n,from,to,t0,d,mode}],start,end,on}
const FADE=[PG,LX];
let NOWT=0;const GROWMS=()=>450*SP;
function gp(n){if(!JOB||n._arr===undefined)return 1;return Math.max(0,Math.min(1,(NOWT-n._arr)/GROWMS()))}
function writeEdge(arr,e,pts,f){let o=e.vi*3;const n=pts.length-1;const cut=f*n;
 const P=k=>{if(k<=cut)return pts[k];const i=Math.floor(cut),r=cut-i;return i>=n?pts[n]:tmpV.copy(pts[i]).lerp(pts[i+1],r)};
 for(let k=0;k<n;k++){const p=P(k).clone?P(k).clone():P(k);const q=P(k+1);arr[o++]=p.x;arr[o++]=p.y;arr[o++]=p.z;arr[o++]=q.x;arr[o++]=q.y;arr[o++]=q.z}}
const tmpV=new THREE.Vector3();
function bcurve(A,B){const c1=A.clone().lerp(HUB,.75);c1.y=A.y*.3+HUB.y*.7;const c2=B.clone().lerp(HUB,.75);c2.y=B.y*.3+HUB.y*.7;return new THREE.CubicBezierCurve3(A.clone(),c1,c2,B.clone())}
function lineUpdate(){const a=LT.geometry.attributes.position.array;
 TREE_E.forEach(e=>{const [p,c]=e;const f=(p.side==='R'||c.side==='R')?Math.min(gp(p),gp(c)):1;const pts=treeC(e);writeEdge(a,e,pts.length===e.vn?pts:[p.pos,c.pos],f)});
 LT.geometry.attributes.position.needsUpdate=true;
 // bridges: trail grows behind the flying node
 const ab=LB.geometry.attributes.position.array;BR.forEach(e=>{const [L,R]=e;if(JOB&&R._fly){writeEdge(ab,e,R._fly.getPoints(e.vn-1),R._flyU||0)}else writeEdge(ab,e,bridge(e),1)});LB.geometry.attributes.position.needsUpdate=true;
 [[LC,CROSS_E,bow],[LI,ID_E,idCurve]].forEach(([L,E,fn])=>{const ar=L.geometry.attributes.position.array;E.forEach(e=>{const f=Math.min(gp(e[0]),gp(e[1]));const pts=fn(e);writeEdge(ar,e,Array.isArray(pts)?pts:[pts],f)});L.geometry.attributes.position.needsUpdate=true})}
function curveUpdate(){}
function finish(){if(!JOB)return;JOB.it.forEach(o=>{delete o.n._fly;delete o.n._arr;o.n.pos.copy(o.to);o.n.g3.position.copy(o.to);o.n._gs=1;if(o.n.lab)o.n.lab.style.visibility=''});const J=JOB;JOB=null;lineUpdate();JOB=J;FADE.forEach(m=>m&&(m.visible=true));PG.children.forEach(t=>{const [a,b]=t.userData.e;t.geometry.dispose();t.geometry=new THREE.TubeGeometry(new THREE.LineCurve3(a.pos,b.pos),1,2.4,8,false)});const cb=JOB.cb;JOB=null;if(cb)cb()}
function run(it,cb,hide,merge){if(merge&&JOB&&!RM&&it.length){const now=performance.now(),off=now-JOB.start;it.forEach(o=>{o.t0=o.t0*SP+off;o.d*=SP;o.n.pos.copy(o.from);o.n.g3.position.copy(o.from);o.n._gs=.001;o.n._arr=JOB.start+o.t0+o.d;if(o.fly){o.n._fly=bcurve(o.from,o.to);o.n._flyU=0}if(o.flash)setTimeout(()=>{if(o.n.a>.2)pulse(TG.get(o.n),o.n.kind==='dir'?'#e6f6ff':'#cfc6ff',true)},o.t0-off+o.d*.7)});JOB.it.push(...it);JOB.end=Math.max(JOB.end,JOB.start+Math.max(...it.map(o=>o.t0+o.d))+GROWMS());return}if(RM||!it.length){it.forEach(o=>{o.n.pos.copy(o.to);o.n.g3.position.copy(o.to)});cb&&cb();return}
 if(JOB)finish();it.forEach(o=>{o.t0*=SP;o.d*=SP});it.filter(o=>o.flash).forEach(o=>setTimeout(()=>{if(o.n.a>.2)pulse(TG.get(o.n),o.n.kind==='dir'?'#e6f6ff':'#cfc6ff',true)},o.t0+o.d*.7));const st=performance.now();it.forEach(o=>{o.n.pos.copy(o.from);o.n.g3.position.copy(o.from);o.n._gs=.001;o.n._arr=st+o.t0+o.d;if(o.fly){o.n._fly=bcurve(o.from,o.to);o.n._flyU=0}});
 JOB={it,start:st,end:st+Math.max(...it.map(o=>o.t0+o.d))+GROWMS(),cb};if(hide!==false)FADE.forEach(m=>m&&(m.visible=false))}
function step(){if(!JOB)return;NOWT=performance.now();const t=NOWT-JOB.start;
 JOB.it.forEach(o=>{const u=Math.max(0,Math.min(1,(t-o.t0)/o.d));const e=o.mode==='move'?eIO(u):eOut(u);if(o.n._fly){o.n._flyU=e;o.n.pos.copy(o.n._fly.getPoint(e))}else o.n.pos.lerpVectors(o.from,o.to,e);o.n.g3.position.copy(o.n.pos);
  o.n._gs=u<=0?.001:o.mode==='pop'?Math.max(.001,eBack(u)):Math.max(.001,Math.min(1,u*1.6));if(o.n.lab)o.n.lab.style.visibility=u<.75?'hidden':''});
 lineUpdate();if(NOWT>=JOB.end)finish()}
// scale hook: frame() sets g3 scale each frame; multiply after it via placeLabels wrapper
const _pl=placeLabels;window.placeLabels=placeLabels=function(){step();NODES.forEach(n=>{if(n._gs!==undefined&&n._gs<1)n.g3.scale.multiplyScalar(n._gs)});pulseStep();cometStep();_pl()};
// ---- pulses (level up / fusion flash) ----
const PZ=[];const ringG=new THREE.RingGeometry(1,1.18,48);
function pulse(p,col,big){const m=new THREE.Mesh(ringG,new THREE.MeshBasicMaterial({color:col,transparent:true,opacity:.6,side:THREE.DoubleSide,depthWrite:false}));m.position.copy(p);scene.add(m);PZ.push({m,s:performance.now(),d:(big?1000:750)*SP,r:big?38:26})}
function pulseStep(){const now=performance.now();for(let i=PZ.length-1;i>=0;i--){const z=PZ[i],u=(now-z.s)/z.d;if(u>=1){scene.remove(z.m);z.m.geometry!==ringG&&z.m.geometry.dispose();z.m.material.dispose();PZ.splice(i,1);continue}
 z.m.quaternion.copy(cam.quaternion);z.m.scale.setScalar(6+z.r*eOut(u));z.m.material.opacity=.6*(1-u)}}
// ---- comet: grade-up travels along the bridge into my tree ----
const CM=[];function comet(L){const R=L.twin;if(!R)return;const cv=bcurve(TG.get(L),TG.get(R));const sp=new THREE.Sprite(new THREE.SpriteMaterial({map:GLOW,color:GC[L.g]||'#fff',transparent:true,depthWrite:false,blending:THREE.AdditiveBlending}));sp.scale.setScalar(46);scene.add(sp);
 const tr=new THREE.Line(new THREE.BufferGeometry().setFromPoints(cv.getPoints(40)),new THREE.LineBasicMaterial({color:GC[L.g]||'#fff',transparent:true,opacity:0,blending:THREE.AdditiveBlending,depthWrite:false}));scene.add(tr);
 CM.push({sp,tr,cv,s:performance.now(),d:1100*SP,R,L})}
function cometStep(){const now=performance.now();for(let i=CM.length-1;i>=0;i--){const c=CM[i],u=(now-c.s)/c.d;if(u>=1){scene.remove(c.sp);scene.remove(c.tr);c.sp.material.dispose();c.tr.geometry.dispose();c.tr.material.dispose();pulse(TG.get(c.R),GC[c.L.g]||'#fff',GV(c.L.g)>=4);CM.splice(i,1);continue}
 const e=eIO(u);c.sp.position.copy(c.cv.getPoint(e));c.tr.geometry.setDrawRange(Math.max(0,Math.floor(e*40)-8),9);c.tr.material.opacity=.8*Math.sin(Math.PI*u)}}
// ---- 1. 通识树从一个点长出来（自上而下，按层分阶段） ----
function growL(cb){const L=NODES.filter(n=>n.side==='L');const md=Math.max(...L.map(n=>n.depth||0));
 const it=L.map(n=>{const d=n.depth||0;const par=n.parent?TG.get(n.parent):TG.get(n);return {n,from:par.clone(),to:TG.get(n),t0:d*330,d:n.kind==='leaf'?620:520,mode:n.kind==='leaf'?'pop':'grow'}});run(it,cb)}
// ---- 2. 我的树：最亮的点被拉出来，再逐层融合（自下而上） ----
function lvl(n){if(n._lv!==undefined)return n._lv;n._lv=n.kids.length?1+Math.max(...n.kids.map(lvl)):0;return n._lv}
function deriveR(cb){const R=NODES.filter(n=>n.side==='R'&&n.kind!=='id');R.forEach(n=>delete n._lv);
 const it=[];const MOVE=1300,GAP=480;
 R.forEach(n=>{const l=lvl(n);if(l===0){const src=n.twin?TG.get(n.twin):TG.get(n);const dly=n.twin?(5-GV(n.twin.g))*90:0;it.push({n,from:src.clone(),to:TG.get(n),t0:dly,d:MOVE,mode:'move',fly:!!n.twin});return}
  const ks=n.kids.length?n.kids.map(k=>TG.get(k)):[TG.get(n)];const c=ks.reduce((a,p)=>a.add(p),new THREE.Vector3()).multiplyScalar(1/ks.length);
  it.push({n,from:c,to:TG.get(n),t0:MOVE+200+(l-1)*GAP,d:560,mode:'pop',flash:1})});
 NODES.filter(n=>n.kind==='id').forEach(n=>{const T=TG.get(n);it.push({n,from:T.clone().add(new THREE.Vector3(0,-260,0)),to:T,t0:MOVE+200+4*GAP,d:700,mode:'grow'})});
 // bright source flashes at the start, fusion flashes when parents appear
 R.filter(n=>lvl(n)===0&&n.twin&&GV(n.twin.g)>=4).forEach(n=>pulse(TG.get(n.twin),'#ffd77a'));
 run(it,cb)}
// ---- 3. 时间轴：新点亮的从父节点长出来，升级的闪一圈 ----
let snap=null;const take=()=>{const m=new Map();NODES.forEach(n=>m.set(n,{v:n.ta>.5,g:n.g}));return m};
const _st=setTime;window.setTime=setTime=function(t){const before=snap||take();_st(t);const it=[];
 NODES.forEach(n=>{const b=before.get(n);if(!b)return;const now=n.ta>.5;
  if(now&&!b.v){
   if(n.side==='R'&&n.kind==='leaf'&&n.twin)it.push({n,from:TG.get(n.twin).clone(),to:TG.get(n),t0:0,d:950,mode:'move',fly:true});
   else if(n.side==='R'&&(n.kind==='syn'||n.kind==='dir'||n.kind==='mid')&&n.kids.length){const ks=n.kids.map(k=>TG.get(k));const c=ks.reduce((a,p)=>a.add(p),new THREE.Vector3()).multiplyScalar(1/ks.length);it.push({n,from:c,to:TG.get(n),t0:800+(n.kind==='dir'?350:0),d:520,mode:'pop',flash:1})}
   else if(n.kind==='id')it.push({n,from:TG.get(n).clone().add(new THREE.Vector3(0,-220,0)),to:TG.get(n),t0:1200,d:600,mode:'grow'});
   else if(n.parent)it.push({n,from:TG.get(n.parent).clone(),to:TG.get(n),t0:(n.depth||0)*40,d:480,mode:n.kind==='leaf'?'pop':'grow'})}
  if(now&&b.v&&n.g&&b.g&&GV(n.g)>GV(b.g))pulse(TG.get(n),GC[n.g]||'#fff',GV(n.g)>=4)});
 const ups=[];NODES.forEach(n=>{const b=before.get(n);if(b&&n.ta>.5&&b.v&&n.g&&b.g&&GV(n.g)>GV(b.g)&&n.side==='L'&&n.twin&&n.twin.ta>.5)ups.push(n)});ups.slice(0,40).forEach((n,i)=>setTimeout(()=>comet(n),i*60*SP));
 if(it.length&&it.length<400){run(it,null,false,true)}snap=take()};
// ---- 视图切换 ----
let introDone=false;const _go=go;window.go=go=function(k,inst){_go(k,inst);if(introDone&&!inst&&(k==='R'||k==='A'||k==='B'))deriveR()};
// skip on any input during the intro
const skip=()=>{if(JOB)finish()};addEventListener('keydown',e=>{if(e.key==='Escape'||e.key===' ')skip()});
// replay button
const sd=document.querySelector('.pane.side');if(sd){const b=document.createElement('button');b.className='rplay';b.innerHTML='▶ 重播生长<small>G</small>';sd.insertBefore(b,sd.querySelector('.rhbox'));b.onclick=replay}
// speed control
if(sd){const w=document.createElement('div');w.className='spd';w.innerHTML='<span>动画速度</span>'+[['慢',2.6],['中',1.7],['快',1]].map(([t,v])=>`<button data-v="${v}" class="${Math.abs(v-SP)<.01?'on':''}">${t}</button>`).join('');sd.insertBefore(w,sd.querySelector('.rhbox'));
 w.querySelectorAll('button').forEach(b=>b.onclick=()=>{SP=+b.dataset.v;try{localStorage.setItem('km_sp',SP)}catch(e){}w.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b))})}
// timeline playback follows the speed too
let PLY=null;const EVD=[...new Set(NODES.flatMap(n=>(n.tl||[]).map(e=>e[0].slice(0,10))))].sort();
const d2s=d=>d.toISOString().slice(0,10);
function stopPlay(){if(PLY){cancelAnimationFrame(PLY.raf);PLY=null}tlPlay.textContent='▶'}
tlPlay.onclick=()=>{if(PLY){stopPlay();return}
 const end=new Date(idxDate(MOS.length-1)+'T12:00:00');let cur=new Date((TT>=idxDate(MOS.length-1)?idxDate(0).slice(0,8)+'01':TT.slice(0,10))+'T12:00:00');if(TT>=idxDate(MOS.length-1))cur=new Date(idxDate(0).slice(0,7)+'-01T12:00:00');
 let ei=EVD.findIndex(d=>d>d2s(cur));if(ei<0)ei=EVD.length;tlPlay.textContent='❚❚';setTime(d2s(cur));
 PLY={raf:0,last:performance.now(),acc:0};
 (function tick(now){if(!PLY)return;const msDay=55*SP;PLY.acc+=Math.min(200,now-PLY.last);PLY.last=now;let moved=false;
  while(PLY.acc>=msDay){PLY.acc-=msDay;cur.setDate(cur.getDate()+1);moved=true;if(cur>=end)break}
  if(moved){const ds=d2s(cur);let hit=false;while(ei<EVD.length&&EVD[ei]<=ds){ei++;hit=true}
   const mi=(typeof MOS!=='undefined')?MOS.indexOf(ds.slice(0,7)):-1;if(mi>=0)tlR.value=mi;
   if(hit||cur.getDate()===1)setTime(ds);
   try{tlDate.textContent=ds+(ds>TNOW?(PST.mode==='plan'?' · 按规划推演':' · 按趋势推测'):'')}catch(e){}}
  if(cur>=end){setTime(idxDate(MOS.length-1));stopPlay();return}
  PLY.raf=requestAnimationFrame(tick)})(performance.now())};
tlR.addEventListener('input',()=>{if(PLY)stopPlay()});
// collapsible panels
function fold(el,key,dir,label){if(!el)return;const tab=document.createElement('button');tab.className='ftab ftab-'+dir;v3.appendChild(tab);
 const x=document.createElement('button');x.className='fx fx-'+dir;x.title='收起';x.textContent={l:'‹',r:'›',b:'⌄'}[dir];dir==='l'?el.prepend(x):el.appendChild(x);
 let c=false;try{c=localStorage.getItem('km_fold_'+key)==='1'}catch(e){}
 const set=v=>{c=v;el.classList.toggle('folded',v);el.classList.add('fold-'+dir);tab.style.display=v?'':'none';tab.innerHTML={l:`${label} ›`,r:`‹ ${label}`,b:`⌃ ${label}`}[dir];try{localStorage.setItem('km_fold_'+key,v?'1':'0')}catch(e){}};
 x.onclick=e=>{e.stopPropagation();set(true)};tab.onclick=()=>set(false);set(c);
 if(dir==='l'){const r=()=>{tab.style.top=(el.offsetTop+8)+'px'};r();addEventListener('resize',r)}}
fold(document.querySelector('.pane.side'),'side','l','面板');fold(document.querySelector('.pane.leg'),'leg','r','等级说明');fold(document.querySelector('.pane.keys'),'keys','b','快捷键');
function replay(){setTimeout(()=>growL(()=>deriveR()),250)}
addEventListener('keydown',e=>{if(e.target.tagName==='INPUT')return;if(e.key==='g'||e.key==='G')replay()});
// intro
setTimeout(()=>{snap=take();growL(()=>deriveR(()=>{introDone=true}));setTimeout(()=>{introDone=true},9000*SP)},350);
window.kmSP=()=>SP;window.__an={job:()=>JOB,gp,now:()=>NOWT};
})();
