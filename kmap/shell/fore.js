// ===== 固定在现在：未来 12 个月可能性层 =====
(function(){
const FD=__FORE__;
const CRE='#7fe3ff',CNEW='#c9a6ff',CPATH='#ffc94d',CFAR='#ffb3d9';
const ANCH=FD.anch||{};
const NAMEFIX=FD.namefix||{};
const nm=id=>NAMEFIX[id]||id;
const IDX=new Map();FD.items.forEach(x=>IDX.set(x.id,x));
const leafL=id=>{const n=byName.get(id);return n&&n.side==='L'?n:null};
const posOf=x=>{const n=leafL(x.id);if(n){if(n.twin)return {n:n.twin,p:n.twin.pos.clone(),off:false,L:n};return {n,p:n.pos.clone(),off:false,L:n,newL:true}}const a=ANCH[x.id]&&leafL(ANCH[x.id]);if(a){const b=a.twin||a;return {n:b,p:b.pos.clone().add(new THREE.Vector3(0,70,0)),off:true}}return null};
const SPf=()=>(window.kmSP?window.kmSP():1.7);const eB=u=>{const c=1.6;return 1+(c+1)*Math.pow(u-1,3)+c*Math.pow(u-1,2)},eO=u=>1-Math.pow(1-u,3);
const growR=(geo,e)=>{if(geo.index){geo.setDrawRange(0,Math.floor(geo.index.count*e/3)*3)}else geo.setDrawRange(0,Math.max(0,Math.floor(geo.attributes.position.count*e)))};
const FG=new THREE.Group();FG.visible=false;scene.add(FG);
const ringGeo=new THREE.RingGeometry(1,1.12,64);
const OV=[];// overlay objects for animation and labels
// frontier direction: from root toward leaves
const rootL=NODES.find(n=>n.side==='L'&&n.kind==='root');
const Ls=NODES.filter(n=>n.side==='L'&&n.kind==='leaf');
const lc=Ls.reduce((a,n)=>a.add(n.pos),new THREE.Vector3()).multiplyScalar(1/Ls.length);
const dirOut=new THREE.Vector3(0,-1,0);const RRn=NODES.find(n=>n.side==='R'&&n.kind==='root')||NODES.find(n=>n.side==='R');const Rs=NODES.filter(n=>n.side==='R');const topR=Math.max(...Rs.map(n=>n.pos.y));
const ext=Ls.reduce((m,n)=>Math.max(m,n.pos.clone().sub(rootL.pos).dot(dirOut)),0);
// 1. items
const byR=k=>FD.items.filter(x=>x.k===k).sort((a,b)=>b.r-a.r);const shown=byR('复发').slice(0,26).concat(byR('开新').slice(0,10)).concat(FD.items.filter(x=>x.id in ANCH));
const ST=[0,4200,8400,12600,16400];let nR=0,nN=0;
shown.forEach((x,i)=>{const P=posOf(x);if(!P)return;const c=new THREE.Color(x.k==='复发'?CRE:CNEW);
 const g=new THREE.Group();g.position.copy(P.p);FG.add(g);
 const r=10+16*x.p;
 const ring=new THREE.Mesh(ringGeo,new THREE.MeshBasicMaterial({color:c,transparent:true,opacity:.25+.6*x.p,side:THREE.DoubleSide,depthWrite:false}));ring.scale.setScalar(r);g.add(ring);
 if(x.k==='开新'){const core=new THREE.Mesh(new THREE.SphereGeometry(5,14,10),new THREE.MeshBasicMaterial({color:c,transparent:true,opacity:.7}));g.add(core)}
 if(P.off){const pts=[P.p.clone(),P.n.pos.clone()];const l=new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts),new THREE.LineDashedMaterial({color:c,dashSize:8,gapSize:6,transparent:true,opacity:.6}));l.computeLineDistances();FG.add(l)}
 let gh=null;if(P.newL){const m=P.p.clone().lerp(RRn.pos,.5);m.y+=220;gh=new THREE.Line(new THREE.BufferGeometry().setFromPoints(new THREE.QuadraticBezierCurve3(P.p.clone(),m,RRn.pos.clone()).getPoints(40)),new THREE.LineDashedMaterial({color:c,dashSize:12,gapSize:10,transparent:true,opacity:.28}));gh.computeLineDistances();FG.add(gh)}
 const isP=FD.path.nodes.includes(x.id);const st=x.k==='复发'?0:1;OV.push({x,g,ring,gh,st,isP,d0:(st?ST[1]:ST[0])+300+(st?nN++:nR++)*(st?70:35),base:.25+.6*x.p,ph:i*0.7,lab:i<10||x.id in ANCH,pri:x.p+x.r*.01+(x.id in ANCH?.5:0),pos:P.p,anchor:P.n})});
// 2. combos (Zwicky pairs that passed cross-consistency)
const arc=(a,b,h)=>{const m=a.clone().add(b).multiplyScalar(.5).add(dirOut.clone().multiplyScalar(h));return new THREE.QuadraticBezierCurve3(a,m,b)};
const CMB=[];FD.combos.forEach((c,i)=>{const A=posOf(IDX.get(c.a)||{id:c.a}),B=posOf(IDX.get(c.b)||{id:c.b});if(!A||!B)return;
 const cv=arc(A.p,B.p,160+40*i);const geo=new THREE.TubeGeometry(cv,40,1.6,6,false);
 const m=new THREE.Mesh(geo,new THREE.MeshBasicMaterial({color:CRE,transparent:true,opacity:.22+.4*c.p,depthWrite:false}));FG.add(m);
 const mid=cv.getPoint(.5);const s=new THREE.Mesh(new THREE.IcosahedronGeometry(9,0),new THREE.MeshBasicMaterial({color:CRE,wireframe:true,transparent:true,opacity:.8}));s.position.copy(mid);FG.add(s);
 CMB.push({c,mid,s,cv,m,d0:ST[2]+300+i*140})});
// 3. far layer: directions + dreams, beyond the frontier (uncalibrated)
const FAR=[];const nf=FD.far.length;
FD.far.forEach((f,i)=>{const side=new THREE.Vector3().crossVectors(dirOut,new THREE.Vector3(0,0,1)).normalize();
 const p=new THREE.Vector3(RRn.pos.x+(i-(nf-1)/2)*300,topR+320+(f.kind==="梦想"?200:0),RRn.pos.z+(i%2?1:-1)*160);const lines=[];
 const isPath=f.id===FD.path.dir;const c=new THREE.Color(isPath?CPATH:CFAR);
 const o=new THREE.Mesh(new THREE.OctahedronGeometry(isPath?30:22,0),new THREE.MeshBasicMaterial({color:c,wireframe:true,transparent:true,opacity:isPath?.95:.55}));o.position.copy(p);FG.add(o);
 (f.keys||[]).forEach(k=>{let n=leafL(k);if(!n)return;n=n.twin||n;const l=new THREE.Line(new THREE.BufferGeometry().setFromPoints(new THREE.LineCurve3(n.pos.clone(),p.clone()).getPoints(30)),new THREE.LineDashedMaterial({color:c,dashSize:14,gapSize:12,transparent:true,opacity:isPath?.55:.22}));l.computeLineDistances();FG.add(l);lines.push(l)});
 FAR.push({f,o,p,isPath,lines,d0:ST[3]+300+i*160})});
// 4. most likely path: combo a -> b -> direction
const PN=FD.path.nodes.map(id=>posOf(IDX.get(id)||{id})).filter(Boolean);const PD=FAR.find(z=>z.isPath);
let PT=null;if(PN.length===2&&PD){const mid=PN[0].p.clone().add(PN[1].p).multiplyScalar(.5).add(dirOut.clone().multiplyScalar(160));
 const cv=new THREE.CatmullRomCurve3([PN[0].p,mid,PN[1].p,RRn.pos.clone().add(new THREE.Vector3(0,40,0)),PD.p]);
 const t=PT=new THREE.Mesh(new THREE.TubeGeometry(cv,120,4.2,8,false),new THREE.MeshBasicMaterial({color:CPATH,transparent:true,opacity:.9}));FG.add(t);
 }
// labels
const LB=document.createElement('div');LB.id='foreLabs';LB.style.cssText='position:absolute;inset:0;pointer-events:none;z-index:3';LB.style.display='none';v3.appendChild(LB);
const mkLab=(html,cls)=>{const d=document.createElement('div');d.className='flab '+(cls||'');d.innerHTML=html;LB.appendChild(d);return d};
OV.forEach(o=>{if(o.lab)o.el=mkLab(`${esc(nm(o.x.id))} <b>${Math.round(o.x.p*100)}%</b>`,o.x.k==='复发'?'re':'nw')});
FAR.forEach(z=>{z.el=mkLab(`${esc(z.f.id)}<small>${z.f.kind==='梦想'?'梦想 · 没有数据校准':'远期方向 · 没有数据校准'}</small>`,z.isPath?'pth':'far')});

// panel
const box=document.createElement('div');box.className='pane fore';box.id='fore';v3.appendChild(box);
let TAB='复发';
const pc=p=>`${Math.round(p*100)}%`;
const brT=e=>e.brier==null?'':TX('brier',{n:e.test,b:e.brier,c:e.brier_base});
function row(x){return `<div class="frow" data-id="${esc(x.id)}"><span class="fn">${esc(nm(x.id))}<small>${esc(x.br||'')}${x.st?' · '+esc(x.st):''}</small></span><span class="fb"><i style="width:${x.p*100}%;background:${x.k==='复发'?CRE:CNEW}"></i></span><span class="fp">${pc(x.p)}</span></div>`}
function render(){const E=FD.ev;let h=`<div class="fh"><b>未来 12 个月</b><span>钉在 ${esc(FD.now||TNOW)}</span></div>`;if(!FD.ok){box.innerHTML=h+'<p class="fnote">'+TX(FD.ev&&(FD.ev.reengage.brier!=null||FD.ev.newstart.brier!=null)?'fore_bad':'fore_short')+'</p>';return}
 const pa=FD.path;if(pa.nodes.length===2)h+=`<div class="fpath"><small>最可能的一条</small>${esc(nm(pa.nodes[0]))} + ${esc(nm(pa.nodes[1]))} → <b>${esc(pa.dir)}</b><small>前两个是一年内最可能同时回来、而且一起出现过的话题；最后一个是远期方向，没有数据校准。</small></div>`;
 h+=`<div class="ftabs">${['复发','开新','组合','远期','隐藏'].map(t=>`<button class="${t===TAB?'on':''}" data-t="${t}">${t}</button>`).join('')}</div>`;
 if(TAB==='复发'){h+=`<p class="fnote">做过的话题一年内会不会回来。回测 ${E.reengage.n} 例，AUC ${E.reengage.auc}（0.5 等于瞎猜，1 是全对）。${brT(E.reengage)}百分比 = 历史上排在同样位置的话题，一年内真的回来的比例。</p>`;
  const L=FD.items.filter(x=>x.k==='复发');['很可能','有可能','可能性低'].forEach(z=>{const a=L.filter(x=>x.z===z);if(a.length)h+=`<div class="fz">${z} · ${a.length}</div>`+a.slice(0,z==='很可能'?40:20).map(row).join('')})}
 if(TAB==='开新'){h+=`<p class="fnote">还没碰过的叶子，一年内会不会第一次出现。回测 ${E.newstart.n} 例，AUC ${E.newstart.auc}。${brT(E.newstart)}最强的依据是同一大领域最近有多活跃、同一属类你碰过几项。${TX('fore_note')}</p>`;
  const L=FD.items.filter(x=>x.k==='开新');['很可能','有可能','可能性低'].forEach(z=>{const a=L.filter(x=>x.z===z);if(a.length)h+=`<div class="fz">${z} · ${a.length}</div>`+a.slice(0,25).map(row).join('')})}
 if(TAB==='组合')h+=`<p class="fnote">两个都可能回来、而且在至少 2 条记录里一起出现过的话题（形态分析 + 交叉一致性：从没一起出现过的组合剪掉，清单式记录不算）。概率按两者独立相乘，偏保守。</p>`+FD.combos.map(c=>`<div class="frow" data-id="${esc(c.a)}"><span class="fn">${esc(nm(c.a))} × ${esc(nm(c.b))}<small>一起出现 ${c.co} 次</small></span><span class="fb"><i style="width:${c.p*100}%;background:${CRE}"></i></span><span class="fp">${pc(c.p)}</span></div>`).join('');
 if(TAB==='远期')h+=`<p class="fnote">超过 12 个月的没有数据能校准，所以不给百分比。粉色是方向，更远的是梦想。和“最可能的一条”连上的是高亮的那个。</p>`+FD.far.map(f=>`<div class="ffar"><b>${esc(f.id)}</b><small>${f.kind}${f.fit?` · 合适度 ${(+f.fit).toFixed(2)}`:''}</small><p>${esc(f.note||'')}</p><small>关键技能：${(f.keys||[]).map(esc).join('、')}</small></div>`).join('');
 if(TAB==='隐藏'){h+=`<p class="fnote">分散型隐藏兴趣：大类在至少 6 个月份出现，但没有一个子话题超过 4 个月份。单看每个都很小，合起来一直在。</p>`;
  Object.entries(FD.fam).sort((a,b)=>b[1].m-a[1].m).forEach(([f,s])=>{const hid=FD.sc.includes(f);h+=`<div class="ffar ${hid?'hid':''}"><b>${esc(f)}</b><small>${s.m} 个月份 · 最大子话题 ${s.mm} 个月份 · ${esc(s.st)}${hid?' · 分散型隐藏':''}</small><p>${s.mem.map(esc).join('、')}</p></div>`})}
 box.innerHTML=h;
 box.querySelectorAll('.ftabs button').forEach(b=>b.onclick=()=>{TAB=b.dataset.t;render()});
 box.querySelectorAll('.frow').forEach(r=>r.onclick=()=>{const x=IDX.get(r.dataset.id);const P=x&&posOf(x);if(P){goNode(P.n);select(P.n)}});}
// detail in the info pane when a node is selected
const _sel=select;
window.select=select=function(n){_sel(n);if(!PIN||!n)return;const ids=[n.n,...Object.keys(ANCH).filter(k=>ANCH[k]===n.n)];
 let h='';ids.forEach(id=>{const x=IDX.get(id);if(!x)return;h+=`<div class="finfo"><div class="fz">${x.k==='复发'?'一年内会不会回来':'一年内会不会第一次出现'} · ${esc(nm(x.id))}</div><div class="row"><span>概率</span><span><b style="color:${x.k==='复发'?CRE:CNEW}">${pc(x.p)}</b> · ${esc(x.z)}</span></div><p>${esc(x.why)}</p>${x.pre?`<p style="color:#ffc58a">要先补：${esc(x.pre)}</p>`:''}${x.ev&&x.ev.length?'<p style="color:var(--mute)">最近的记录：</p>'+x.ev.map(([d,t])=>`<div class="row"><span>${esc(t)}</span><span>${esc(d)}</span></div>`).join(''):''}</div>`});
 if(h){info.insertAdjacentHTML('afterbegin',h);info.style.display='block'}box.style.display='none'};
// story caption: 5 steps, each one highlighted, the rest faded
const pa=FD.path;const CAP=[
 ['会回来的','你做过的话题里，一年内最可能再回来的。青色圈越大越可能。百分比是回测出来的：历史上排在同样位置的话题，一年内真的回来的比例。'],
 ['第一次出现','还没碰过、但一年内可能第一次出现的（紫色）。依据是同一个大领域最近有多活跃、同一类你碰过几项。'],
 ['组合','把前两步里两个都可能出现、而且以前在同一条记录里一起出现过的，连成一对。从没一起出现过的组合剪掉。'],
 ['远期方向','一年以后的方向（粉色八面体）。超过 12 个月没有数据能校准，所以不给百分比，只看和你哪些技能相连。'],
 ['最可能的一条',pa.nodes.length===2?`${nm(pa.nodes[0])} + ${nm(pa.nodes[1])} → ${pa.dir}。金色这条把前四步合起来：取一起回来概率最高的那一对，接到和它们最相配的远期方向。其他全部淡掉。`:'数据还不够，连不出这一条。']];
const SB=document.createElement('div');SB.id='foreStep';SB.innerHTML='<div class="fsd"></div><div class="fst"><b></b><p></p></div><div class="fsb"><button data-a="-1">‹</button><button data-a="r">重播</button><button data-a="1">›</button></div>';v3.appendChild(SB);SB.style.display='none';
const fcss=document.createElement('style');fcss.textContent=`#foreStep{position:absolute;left:50%;top:112px;transform:translateX(calc(-50% - 170px));z-index:6;width:min(600px,calc(100vw - 380px));display:grid;grid-template-columns:auto 1fr auto;gap:14px;align-items:center;padding:12px 16px;border-radius:16px;background:rgba(10,14,24,.9);border:1px solid rgba(246,174,53,.35);box-shadow:0 12px 34px rgba(0,0,0,.5);backdrop-filter:blur(6px)}
#foreStep .fsd{display:flex;flex-direction:column;gap:5px}#foreStep .fsd i{width:22px;height:22px;border-radius:50%;display:grid;place-items:center;font-style:normal;font-size:11px;font-weight:800;color:#8f9ab2;border:1.5px solid #3a4560;cursor:pointer;background:#0d1220}
#foreStep .fsd i.on{color:#1a0d06;background:linear-gradient(#ffe08a,#f6ae35);border-color:#fff1c8;box-shadow:0 0 10px rgba(246,174,53,.7)}#foreStep .fsd i.dn{color:#f6c766;border-color:#7a6232}
#foreStep .fsd{flex-direction:row}#foreStep b{display:block;font-size:15px;color:#ffe9b0;margin-bottom:2px}#foreStep p{margin:0;font-size:13px;line-height:1.5;color:#d6deec}
#foreStep .fst{animation:fsi .5s ease}@keyframes fsi{from{opacity:0;transform:translateY(6px)}}
#foreStep .fsb{display:flex;gap:6px}#foreStep .fsb button{all:unset;cursor:pointer;padding:6px 10px;border-radius:9px;border:1px solid rgba(160,180,220,.25);color:#dfe7f5;font-size:13px}#foreStep .fsb button:hover{border-color:#f6ae35}
@media(max-width:900px){#foreStep{grid-template-columns:1fr}}`;document.head.appendChild(fcss);
SB.querySelector('.fsd').innerHTML=CAP.map((_,i)=>`<i data-k="${i}">${i+1}</i>`).join('');
const jump=k=>{k=Math.max(0,Math.min(4,k));PS=performance.now()-ST[k]*SPf()-1;LK=-1};
SB.querySelectorAll('.fsd i').forEach(i=>i.onclick=()=>jump(+i.dataset.k));
SB.querySelectorAll('.fsb button').forEach(b=>b.onclick=()=>{const a=b.dataset.a;if(a==='r'){PS=performance.now();LK=-1}else jump(LK+(+a))});
const anc=n=>{const s=new Set();let q=n;while(q){s.add(q);q=q.parent}return s};
function stepUI(K){const t=SB.querySelector('.fst');t.innerHTML=`<b>第 ${K+1} 步 · ${esc(CAP[K][0])}</b><p>${esc(CAP[K][1])}</p>`;t.style.animation='none';void t.offsetWidth;t.style.animation='';
 SB.querySelectorAll('.fsd i').forEach((i,j)=>{i.classList.toggle('on',j===K);i.classList.toggle('dn',j<K)});
 const S=new Set();const add=n=>{if(n)anc(n).forEach(x=>S.add(x))};
 if(K===4){PN.forEach(p=>add(p.n));add(RRn)}else OV.forEach(o=>{if(o.st===K||K>=2)add(o.anchor)});
 REL=S;try{apply()}catch(e){}}
// pin button
let PIN=false;const bt=document.createElement('button');bt.id='tlPin';bt.className='tlm';bt.textContent='钉在现在';bt.title='钉在今天，同时看未来所有可能性';tlBox.appendChild(bt);
function setPin(on){PIN=on;{const sp=document.querySelector('.pane.side');if(sp)sp.style.visibility=on?'hidden':''}SB.style.display=on?'':'none';LK=-1;if(!on){REL=null;try{apply()}catch(e){}}FG.visible=on;LB.style.display=on?'':'none';box.style.display=on?'block':'none';bt.classList.toggle('on',on);if(on)PS=performance.now();bt.textContent=on?'取消钉住':'钉在现在';tlR.disabled=on;tlPlay.style.opacity=on?.35:1;tlPlay.style.pointerEvents=on?'none':'';
 document.querySelector('.leg').style.display=on?'none':'';const ky=document.querySelector('.keys');if(ky)ky.style.visibility=on?'hidden':'';if(on){tlR.value=nowIdx;setTime(TNOW);render();frameAll();document.getElementById('tlStat').textContent='现在 + 未来 12 个月的可能性（浅色）'}else{select(null);setTime(TNOW)}}
function frameAll(){const bb=new THREE.Box3();Rs.forEach(n=>n.a>.1&&bb.expandByPoint(n.pos));FAR.forEach(z=>bb.expandByPoint(z.p));const c=bb.getCenter(new THREE.Vector3());c.x+=bb.getSize(new THREE.Vector3()).x*.12;c.y+=bb.getSize(new THREE.Vector3()).y*.04;const d=fitD(bb)*1.2;VIEW='R';TW={p0:cam.position.clone(),t0:ctl.target.clone(),p1:c.clone().add(new THREE.Vector3(0,.2*d,d)),t1:c,s:performance.now(),d:1300}}
bt.onclick=()=>setPin(!PIN);
addEventListener('keydown',e=>{if(e.target.tagName==='INPUT')return;if(e.key==='f'||e.key==='F')setPin(!PIN)});
// animate + labels
const V=new THREE.Vector3();let t0=performance.now();
let RECTS=[];function place(el,p,a){if(!el)return;V.copy(p).project(cam);if(V.z>1||V.z<-1||a<.05){el.style.display='none';return}
 const x=(V.x+1)/2*innerWidth,y=(1-V.y)/2*innerHeight;if(!el._w){el.style.display='';el._w=el.offsetWidth||80;el._h=el.offsetHeight||18}
 const r=[x-el._w/2-3,y-el._h*1.4-3,x+el._w/2+3,y-el._h*.4+3];if(RECTS.some(q=>r[0]<q[2]&&r[2]>q[0]&&r[1]<q[3]&&r[3]>q[1])){el.style.display='none';return}
 RECTS.push(r);el.style.display='';el.style.transform=`translate(${x}px,${y}px) translate(-50%,-140%)`;el.style.opacity=a}
const OVS=()=>OV.filter(o=>o.el).sort((a,b)=>b.pri-a.pri);
let LK=-1;
const U=(d0,dur)=>{const sp=SPf(),t=performance.now()-PS;return Math.max(0,Math.min(1,(t-d0*sp)/(dur*sp)))};let PS=0;
(function loop(){requestAnimationFrame(loop);if(!PIN||v3.hidden)return;const T=(performance.now()-t0)/1000;
 const SPc=SPf(),el=(performance.now()-PS)/SPc;let K=0;ST.forEach((v,i)=>{if(el>=v)K=i});if(K!==LK){LK=K;stepUI(K)}
 const fm=(st,isP)=>K===4?(isP?1:.12):st===K?1:.3;
 RECTS=[];OV.forEach(o=>{const u=U(o.d0,520);const f=fm(o.st,o.isP);o.f=f;const pul=K===4&&o.isP?1+.25*Math.sin(T*5):1;o.g.scale.setScalar(Math.max(.001,eB(u))*pul);o.u=u;o.ring.quaternion.copy(cam.quaternion);o.ring.material.opacity=f*o.base*(.75+.25*Math.sin(T*2+o.ph));if(o.gh)o.gh.material.opacity=.28*f;if(o.gh)growR(o.gh.geometry,eO(U(400+o.d0,900)))});
 CMB.forEach(z=>{const u=U(z.d0,800);growR(z.m.geometry,eO(u));const f=fm(2,FD.path.nodes.includes(z.c.a)&&FD.path.nodes.includes(z.c.b));z.m.material.opacity=f*(.22+.4*z.c.p);z.s.material.opacity=.8*f;z.s.visible=u>.6;z.s.rotation.y+=.01});
 FAR.forEach(z=>{const u=U(z.d0,800);z.u=u;z.f=fm(3,z.isPath);z.o.material.opacity=z.f*(z.isPath?.95:.55);z.lines.forEach(l=>l.material.opacity=z.f*(z.isPath?.55:.22));z.o.position.copy(z.p).add(new THREE.Vector3(0,-220*(1-eO(u)),0));z.o.scale.setScalar(Math.max(.001,eO(u)));z.o.rotation.y+=.006;z.lines.forEach(l=>growR(l.geometry,eO(U(z.d0+300,900))))});
 if(PT)growR(PT.geometry,eO(U(ST[4]+400,1800)));
 FAR.filter(z=>z.isPath).concat(FAR.filter(z=>!z.isPath)).forEach(z=>place(z.el,z.p,z.u>.85&&z.f>.5?1:0));
 OVS().forEach(o=>place(o.el,o.pos,o.u>.85&&o.f>.5?1:0))})();
})();
