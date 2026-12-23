// ===== 游戏风格节点卡片 + rabbit hole 分支 =====
(function(){
const CD=__CARD__;const EVX=__EVX__;const TYN={'th:ct':'论证','th:q':'提问','th:rf':'元认知','th:rj':'反思判断','th:ps':'系统建构','th:cr':'创造性联结','th:bi':'偏误比例',arg:'论证',read:'读文本',create:'创作',self:'反思',do:'实务',ask:'提问',work:'完成的文章',art2d:'平面作品',art3d:'立体作品'};
const SK='km_self_v1';const selfGet=()=>{try{return JSON.parse(localStorage.getItem(SK)||'{}')}catch(e){return {}}};const selfSet=o=>{try{localStorage.setItem(SK,JSON.stringify(o))}catch(e){}};
window.__selfPick=(nm,v)=>{const o=selfGet();if(v)o[nm]=v;else delete o[nm];selfSet(o);const el=document.getElementById('gcSelf');if(el)el.innerHTML=selfLine(nm)};
document.addEventListener('change',e=>{const k=e.target&&e.target.dataset&&e.target.dataset.self;if(k!==undefined)window.__selfPick(k,e.target.value)});
const ORD=['F','E','D','C','B','A','S'];
function selfLine(nm){const o=selfGet(),me=o[nm];const nd=(typeof NODES!=='undefined')?NODES.find(x=>x.kind==='leaf'&&x.n===nm&&x.side==='L'):null;const ev=nd?(nd.g0||nd.g):'F';let t='';if(me){const d=ORD.indexOf(me)-ORD.indexOf(ev);t=d===0?'和证据一致':d>0?`比证据高 ${d} 级`:`比证据低 ${-d} 级`}
 const all=Object.entries(o).map(([k,v])=>{const x=(typeof NODES!=='undefined')?NODES.find(y=>y.kind==='leaf'&&y.n===k&&y.side==='L'):null;return x?ORD.indexOf(v)-ORD.indexOf(x.g0||x.g):null}).filter(v=>v!=null);const avg=all.length?all.reduce((a,b)=>a+b,0)/all.length:null;
 return `<span>你的自评</span><select data-self="${esc(nm)}"><option value="">未评</option>${['E','D','C','B','A'].map(g=>`<option ${me===g?'selected':''}>${g}</option>`).join('')}</select><em>${t}</em>`+(all.length?`<div class="gc-tag sub">校准：已自评 ${all.length} 项，平均${avg>0?'高估':'低估'} ${Math.abs(avg).toFixed(2)} 级（自评减证据）</div>`:'')}
const RN={F:'未入门',E:'新手',D:'学徒',C:'熟手',B:'精英',A:'大师'};
const MONTHS=(typeof KD!=='undefined'&&KD.months)?KD.months.slice():[];
const TNOW7=()=>((typeof TT!=='undefined'?TT:TNOW)).slice(0,10);const pjAt=nm=>((CD[nm]||{}).pj||[]).filter(p=>!p[2]||p[2]<=TNOW7());
const seg=(v,c,n=10)=>{let h='';for(let i=0;i<n;i++)h+=`<i class="${i<Math.round(v*n)?'on':''}" style="${i<Math.round(v*n)?`background:${c};box-shadow:0 0 6px ${c}`:''}"></i>`;return `<span class="seg">${h}</span>`};
function cardHTML(n){const L=n.side==='R'&&n.twin?n.twin:n;const c0=CD[n.n]||{};const T=(typeof TT!=='undefined'?TT:TNOW).slice(0,10),past=T<TNOW.slice(0,10),T7=T.slice(0,7);const c=Object.assign({},c0,{m:Object.fromEntries(Object.entries(c0.m||{}).filter(([k])=>k<=T7)),d:(c0.d||[]).filter(x=>x[0]<=T),w:(c0.w||[]).filter(x=>x[0]<=T)});const g=n.g||'F',col=GC[g]||'#3a4258';const ab=GV(g)/5,it0=c0.i||0,mAll=Object.keys(c0.m||{}).length,it=mAll?it0*Object.keys(c.m||{}).length/mAll:it0;
 const path=pathTxt(n).split(' › ').slice(-3).join(' › ');
 let h=`<div class="gc" style="--gc:${col}"><div class="gc-hd"><div class="gc-em"><b>${g==='F'?'–':g}</b></div><div class="gc-tt"><small>${esc(path)}</small><div class="gc-nm">${esc(n.n)}</div><span class="gc-rk">${RN[g]||''}${L.src&&(g==='B'||g==='A')?`（${L.src}）`:''}${L.noev?' · 无证据':''}${L.nq&&L.nq.est!=null&&!past?` · 质量 ${L.nq.est}，${L.nq.n} 条证据`:''}</span>${L.nq&&L.nq.note&&!past?`<div class="gc-tag sub">${esc(L.nq.note)}</div>`:''}</div></div>`;
 h+=`<div class="gc-st"><div><span>兴趣</span>${seg(it,'#7fe3ff')}<em>${c.m?Object.keys(c.m).length+' 个月份':'—'}</em></div><div><span>能力</span>${seg(ab,col)}<em>${g==='F'?'未点亮':g+' 级'}</em></div></div>`;
 if(window.__why)h+=window.__why(L,g,T);
 h+=(()=>{const I=L.info||{};if(!I.std||TT<TNOW||g==='F')return '';return `<div class="gc-tag"><b>${g}</b> · ${esc(TX('std',{s:I.std.name,r:I.std.result||''}))}</div>`})();h+=(()=>{const I=L.info||{},J=I.judge;if(!J||I.placed||TT<TNOW||g==='F')return '';return `<div class="gc-tag"><b>${g}</b> · ${esc(TX('judge',{b:J.by||'—',d:J.date}))}</div>`})();h+=(()=>{const I=L.info||{};if(I.qs!=='pending'||TT<TNOW||g==='F')return '';return `<div class="gc-tag"><b>${g}</b> · ${TX('qpend',{g})}</div>`})();h+=(()=>{const I=L.info||{};if(!I.plus||TT<TNOW||g==='F'||GV(I.q||'F')<=GV(g))return '';const why=I.plus==='ext'?'几件作品到了，还缺能连成整体的一批，所以先给 '+g:I.plus==='time'?'但只在很短的时间里做过；相隔 45 天以上再做一次，上限就到 C':'但还只问过，没有做过';return `<div class="gc-tag"><b>${g}+</b> · 实测 ${I.q}，${why}</div>`})();
 if(g!=='F'&&n.kind==='leaf'&&L.last){const [y,m]=L.last.split('-').map(Number);const [ty,tm]=T7.split('-').map(Number);const gap=(ty-y)*12+(tm-m);const lim=['身体','艺术','其他技能'].includes(L.dom)?11:6.5;if(gap>=0)h+=`<div class="gc-tag sub" style="${gap>lim?'color:#ffc58a;border-color:#ffc58a66':''}">最近一次证据 ${esc(L.last)}（${gap} 个月前）${gap>lim?` · 久未使用：不练的技能大约 ${lim===11?'11':'6.5'} 个月退掉一半的进步（2025 年元分析）`:''}</div>`}
 if(n.kind==='leaf'&&!past)h+=`<div class="gc-st" id="gcSelf" style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">${selfLine(n.n)}</div>`;
 if(g==='F'&&n.kind==='leaf'){const f=L.why0||(L.e1?[L.e1[0].slice(0,7),'旧证据']:null);h+=`<div class="gc-tag sub" style="color:#bfe9ff;border-color:#bfe9ff55">没亮的原因：${f?(f[0]>T7?`找到的最早证据在 ${esc(f[0])}（${esc(f[1])}），${esc(T7)} 时还没有做过或问过它的记录`:`最早的证据是 ${esc(f[0])}（${esc(f[1])}），但到 ${esc(T7)} 为止材料还不够一个等级`):''+TX('unlit_none2')+''}</div>`}
 if(it>=.45&&ab<=.4)h+=`<div class="gc-tag">很想要 · 能力还没跟上</div>`;
 if(c.gap)h+=`<div class="gc-tag sub">${esc(c.gap)}</div>`;
 // activity strip
 const mx=Math.max(1,...Object.values(c.m||{}));let s='';MONTHS.forEach(m=>{const v=(c.m||{})[m]||0;s+=`<i title="${m}${v?' · '+v+' 条':''}" style="${v?`background:#7fe3ff;opacity:${.35+.65*v/mx}`:m>T7?'opacity:.25':''}${m===T7?';outline:1.5px solid #f6ae35':''}"></i>`});
 if(c.p!=null&&!past)for(let k=0;k<12;k++)s+=`<i class="fu" style="opacity:${.15+.6*c.p}"></i>`;
 h+=`<div class="gc-sec">活动 <small>${esc(MONTHS[0]||'')} → ${past?'当时（'+T7+'）':'现在'}${c.p!=null&&!past?' → 未来 12 个月':''}</small></div><div class="gc-tl">${s}</div>`;
 if(c.p!=null&&!past)h+=`<div class="gc-pb"><b>${Math.round(c.p*100)}%</b><span>${c.k==='复发'?'一年内会再回来':'一年内会第一次碰到'}${c.st?' · 现在'+esc(c.st):''}</span></div>`;
 const PJ=pjAt(n.n);if(PJ.length){h+=`<div class="gc-sec">任务 <small>实心做过 · 空心想做${past?' · 到 '+T7+' 为止':''}</small></div><div class="gc-q">`+PJ.map(([t,d])=>`<span class="${d?'dn':'wn'}">${d?'◆':'◇'} ${esc(t)}</span>`).join('')+'</div>'}
 const lst=(a,t)=>a&&a.length?`<div class="gc-sec">${t}</div>`+a.slice().reverse().map(([d,x])=>`<div class="gc-ev"><time>${esc(d.slice(0,7))}</time>${esc(x)}</div>`).join(''):'';
 const ALL=(c.d||[]).concat(c.w||[]).sort((a,b)=>a[0]<b[0]?-1:1),all=ALL.slice(-5);h+=all.length?lst(all,past?`到 ${T7} 为止的记录`:'最近的记录')+(ALL.length>5?`<details class="gc-raw"><summary>全部 ${ALL.length} 条记录</summary>`+ALL.slice().reverse().map(([d,x])=>`<div class="gc-ev"><time>${esc((d||'').slice(0,7))}</time>${esc(x)}</div>`).join('')+'</details>':''):`<div class="gc-sec">${past?'到 '+T7+' 为止':''}还没有记录</div>`;
 if(L.ev3&&L.ev3.length){const E=L.ev3.filter(e=>e[0]<=T);if(E.length)h+=`<details class="gc-raw"><summary>评分用到的材料 ${L.ev3n||E.length} 件（盲评分数${(L.ev3n||0)>E.length?'，显示最近 '+E.length+' 件':''}）</summary>`+E.map(([d,ty,sc,id,cg])=>`<div class="gc-ev"><time>${esc(d.slice(0,7))}</time><b style="color:#bfe9ff">${esc(TYN[ty]||ty)} ${cg==='作品'?TX('work_prefix'):''}${sc}</b> ${esc(EVX[id]||id)}</div>`).join('')+'</details>'}
 if(c.pre)h+=`<div class="gc-nx">下一步 · ${esc(c.pre)}</div>`;
 h+=`<details class="gc-raw"><summary>原始数据</summary><div id="gcRaw"></div></details></div>`;return h}
function leavesUnder(n){const o=[];(function w(x){if(x.kind==='leaf')o.push(x);x.kids.forEach(w);(x.cross||[]).forEach(y=>{if(y&&y.kind==='leaf')o.push(y)})})(n);return [...new Set(o)]}
function groupHTML(n){const lv=leavesUnder(n);const lit=lv.filter(l=>l.g!=='F');const abl=l=>GV(abilAt(l,TT));const top=lit.slice().sort((a,b)=>abl(b)-abl(a)||GV(b.g)-GV(a.g)).slice(0,8);
 const g=n.kind==='syn'||n.kind==='dir'?(n.g||'F'):(top[0]?top[0].g:'F');const col=n.kind==='dir'?'#e6f6ff':n.kind==='syn'?'#cfc6ff':n.kind==='id'?'#f6ecd2':(GC[g]||'#3a4258');
 const ic=n.kind==='dir'?'◈':n.kind==='syn'?'✦':n.kind==='id'?'✧':n.kind==='root'?'◉':'▣';
 const kindN={root:'根',box:'领域',mid:'分支',syn:'综合',dir:'方向',id:'我是谁'}[n.kind]||'';
 const path=pathTxt(n).split(' › ').slice(-3).join(' › ');
 let h=`<div class="gc" style="--gc:${col}"><div class="gc-hd"><div class="gc-em"><b style="font-size:24px">${ic}</b></div><div class="gc-tt"><small>${esc(path)||(n.side==='L'?'通识树':'我的树')}</small><div class="gc-nm">${esc(n.n)}</div><span class="gc-rk">${kindN}</span></div></div>`;
 if(lv.length){h+=`<div class="gc-st"><div><span>点亮</span>${seg(lit.length/lv.length,col,12)}<em>${lit.length} / ${lv.length}</em></div>`;
  if(n.kind==='dir'&&n.D)h+=`<div><span>合适</span>${seg(n.D.fit/5,col,12)}<em>${n.D.fit.toFixed(2)}</em></div>`;
  if(n.kind==='syn'&&n.S)h+=`<div><span>作品</span>${seg(Math.min(1,n.S.works/10),col,12)}<em>${n.S.works} 件</em></div>`;h+='</div>'}
 if(top.length)h+=`<div class="gc-sec">最强的几项 <small>点一下跳过去</small></div><div class="gc-q">`+top.map(l=>`<span class="dn jmp" data-n="${esc(l.n)}" style="border-color:${GC[l.g]};background:transparent;color:#fff"><b style="color:${GC[l.g]}">${l.g}</b> ${esc(l.n)}${GV(l.g)>2&&pendAt(l,TT)?' '+TX('untested'):''}</span>`).join('')+'</div>';
 const rh=lv.filter(l=>CD[l.n]&&CD[l.n].pj);if(rh.length)h+=`<div class="gc-sec">${TX('rh_in')}</div><div class="gc-q">`+rh.map(l=>`<span class="wn jmp" data-n="${esc(l.n)}">◆ ${esc(l.n)} · ${CD[l.n].pj.length}</span>`).join('')+'</div>';
 const un=lv.filter(l=>l.g==='F').slice(0,10);if(un.length&&n.side==='L')h+=`<div class="gc-sec">还没点亮的 <small>${lv.length-lit.length} 项</small></div><div class="gc-q">`+un.map(l=>`<span class="wn jmp" data-n="${esc(l.n)}" style="opacity:.7">${esc(l.n)}</span>`).join('')+'</div>';
 h+=`<details class="gc-raw" open><summary>说明</summary><div id="gcRaw"></div></details></div>`;return h}

function timeFilterRaw(){const r=document.getElementById('gcRaw');if(!r)return;const T7=((typeof TT!=='undefined'?TT:TNOW)).slice(0,7);r.querySelectorAll('*').forEach(e=>{if(e.children.length>2)return;const m=(e.textContent||'').match(/20\d\d-\d\d/g);if(m&&m.every(d=>d>T7))e.style.display='none';else if(m)e.style.display=''})}
function wireJmp(){timeFilterRaw();info.querySelectorAll('.jmp').forEach(e=>e.onclick=()=>{const m=byName.get(e.dataset.n);if(m){goNode(m);select(m)}})}
const _s=select;
window.select=select=function(n){_s(n);if(!n)return;const raw=info.innerHTML;info.innerHTML=n.kind==='leaf'?cardHTML(n):groupHTML(n);const r=document.getElementById('gcRaw');if(r){r.innerHTML=raw;const gt=r.querySelector('#gT');if(gt)gt.onclick=()=>goNode(n.twin);const gq=r.querySelector('#gQ');if(gq)gq.onclick=()=>{addQueue(n.n);gq.textContent='已加入（看研究力）'}}
 if(n.kind!=='leaf'){const r2=document.getElementById('gcRaw');r2.querySelectorAll('.path,.nm').forEach(e=>e.remove());const gi=r2.querySelector('#gI');if(gi)gi.onclick=()=>document.querySelector('.tabs button[data-v=vi]').click();const gt=r2.querySelector('#gT');if(gt)gt.onclick=()=>goNode(n.twin)}wireJmp();info.classList.remove('pop');void info.offsetWidth;info.classList.add('pop');spawnFan(n)};
// ---- rabbit hole fan: projects grow out of the node ----
const FAN=new THREE.Group();scene.add(FAN);let FANS=[];const FL=document.createElement('div');FL.style.cssText='position:absolute;inset:0;pointer-events:none;z-index:3';v3.appendChild(FL);
function clearFan(){while(FAN.children.length)FAN.remove(FAN.children[0]);FL.innerHTML='';FANS=[]}
function spawnFan(n,keep){if(!keep)clearFan();const c0=CD[n.n];if(!c0||!c0.pj||n.side!=='L')return;const c={pj:pjAt(n.n)};if(!c.pj.length)return;const P=n.pos.clone();const k=c.pj.length;
 const up=n.parent?P.clone().sub(n.parent.pos).normalize():new THREE.Vector3(0,-1,0);const a1=new THREE.Vector3().crossVectors(up,new THREE.Vector3(0,0,1)).normalize(),a2=new THREE.Vector3().crossVectors(up,a1).normalize();
 const fan={items:[],t0:performance.now(),n};FANS.push(fan);
 c.pj.forEach(([t,d],i)=>{const ang=(i/k)*Math.PI*2;const end=P.clone().add(up.clone().multiplyScalar(120)).add(a1.clone().multiplyScalar(Math.cos(ang)*150)).add(a2.clone().multiplyScalar(Math.sin(ang)*150));
  const col=new THREE.Color(d?'#ffd77a':'#c9a6ff');
  const line=new THREE.Line(new THREE.BufferGeometry().setFromPoints([P,end]),d?new THREE.LineBasicMaterial({color:col,transparent:true,opacity:.8}):new THREE.LineDashedMaterial({color:col,dashSize:8,gapSize:6,transparent:true,opacity:.8}));if(!d)line.computeLineDistances();FAN.add(line);
  const m=d?new THREE.Mesh(new THREE.OctahedronGeometry(9,0),new THREE.MeshBasicMaterial({color:col})):new THREE.Mesh(new THREE.OctahedronGeometry(9,0),new THREE.MeshBasicMaterial({color:col,wireframe:true}));m.position.copy(P);FAN.add(m);
  const el=document.createElement('div');el.className='fanlab '+(d?'dn':'wn');el.textContent=t;FL.appendChild(el);
  fan.items.push({P,end,m,line,el,i})})}
const RHN=Object.keys(CD).filter(k=>CD[k].pj).map(k=>byName.get(k)).filter(n=>n&&n.side==='L');
const MK=new THREE.Group();scene.add(MK);const MKS=[];
RHN.forEach(n=>{const m=new THREE.Mesh(new THREE.OctahedronGeometry(7,0),new THREE.MeshBasicMaterial({color:'#ffd77a'}));m.position.copy(n.pos).add(new THREE.Vector3(0,26,0));MK.add(m);
 const r=new THREE.Mesh(new THREE.TorusGeometry(15,1.2,6,32),new THREE.MeshBasicMaterial({color:'#ffd77a',transparent:true,opacity:.7}));r.position.copy(n.pos);MK.add(r);MKS.push({m,r,n});
 n.lab.dataset.rh=1;n.pri=Math.min(n.pri,1.5)});
const _sl=setLeafLabel;window.setLeafLabel=setLeafLabel=function(n){_sl(n);if(n.lab.dataset.rh){n.lab.innerHTML+='<small style="color:#ffd77a">◆ rabbit hole</small>';n.lab._w=0}};RHN.forEach(n=>setLeafLabel(n));
// ---- rabbit hole 档案：先全部强调，再单选或多选 ----
const anc=n=>{const o=[];let q=n;while(q){o.push(q);q=q.parent}return o};
const RHC=document.createElement('style');RHC.textContent=`
#rhArc{position:absolute;left:16px;top:116px;bottom:100px;z-index:6;width:330px;display:none;flex-direction:column;border-radius:18px;background:rgba(9,12,22,.93);border:1px solid rgba(246,174,53,.35);box-shadow:0 16px 40px rgba(0,0,0,.55);backdrop-filter:blur(6px);overflow:hidden}
#rhArc.on{display:flex;animation:rhIn .45s cubic-bezier(.2,.8,.2,1)}@keyframes rhIn{from{opacity:0;transform:translateX(-24px)}}
#rhArc .hd{padding:14px 16px 8px;border-bottom:1px solid rgba(160,180,220,.12)}#rhArc .hd b{font-size:16px;color:#ffe9b0}#rhArc .hd p{margin:4px 0 0;font-size:12px;color:#9aa6c4;line-height:1.45}
#rhArc .tb{display:flex;gap:6px;padding:8px 16px}#rhArc .tb button{all:unset;cursor:pointer;font-size:12px;padding:4px 10px;border-radius:8px;border:1px solid rgba(160,180,220,.25);color:#cfd8ea}#rhArc .tb button:hover{border-color:#f6ae35}
#rhArc .gr{flex:1;overflow:auto;display:grid;grid-template-columns:1fr 1fr;gap:8px;padding:6px 16px 16px;align-content:start}
.rht{all:unset;cursor:pointer;position:relative;display:flex;flex-direction:column;gap:3px;padding:10px 10px 9px;border-radius:12px;background:linear-gradient(180deg,rgba(30,38,58,.9),rgba(14,18,30,.9));border:1px solid rgba(160,180,220,.14);transition:transform .2s,border-color .2s,box-shadow .2s;animation:rhT .4s both}
@keyframes rhT{from{opacity:0;transform:translateY(10px) scale(.96)}}
.rht:hover{transform:translateY(-2px);border-color:rgba(246,174,53,.45)}
.rht b{font-size:13px;color:#e8edf7;line-height:1.25}.rht small{font-size:11px;color:#8f9ab2}.rht .rpp{display:flex;gap:3px;margin-top:3px}.rht .rpp i{width:7px;height:7px;transform:rotate(45deg);border:1px solid #f6ae35}.rht .rpp i.d{background:#f6ae35}
.rht .gl{position:absolute;right:8px;top:8px;font-size:10px;font-weight:800;padding:1px 6px;border-radius:6px;color:#1a0d06}
.rht.sel{border-color:#f6ae35;background:linear-gradient(180deg,rgba(80,58,20,.75),rgba(30,22,10,.85));box-shadow:0 0 0 1px rgba(246,174,53,.4),0 0 18px rgba(246,174,53,.35)}
.rht .no{position:absolute;left:-6px;top:-6px;width:18px;height:18px;border-radius:50%;display:none;place-items:center;font-size:10px;font-weight:800;color:#1a0d06;background:#ffe08a}.rht.sel .no{display:grid}
.rhopen{all:unset;cursor:pointer;display:block;margin:10px 0 4px;padding:10px 12px;border-radius:12px;text-align:center;font-weight:700;color:#ffe9b0;background:linear-gradient(180deg,rgba(80,58,20,.6),rgba(30,22,10,.7));border:1px solid rgba(246,174,53,.45)}.rhopen:hover{box-shadow:0 0 14px rgba(246,174,53,.35)}`;document.head.appendChild(RHC);
const ARC=document.createElement('div');ARC.id='rhArc';v3.appendChild(ARC);let RHON=false,PICK=[];
const total=n=>pjAt(n.n).length,doneN=n=>pjAt(n.n).filter(p=>p[1]).length;const RHT=()=>RHN.filter(n=>total(n)>0);
function arcHTML(){ARC.innerHTML=`<div class="hd"><b>${TX('rh_file')}${RHT().length}${TNOW7()<TNOW.slice(0,10)?` <small style="color:#9aa6c4;font-weight:400">到 ${TNOW7().slice(0,7)}</small>`:''}</b><p>你钻进去过、长出过一串项目的话题。现在全部强调，其他淡掉。点格子选一个；再点别的就叠加，选几个就同时看几个。实心菱形是做过的，空心是想做的。</p></div>
 <div class="tb"><button data-a="all">全部</button><button data-a="clr">清空选择</button><button data-a="x">关闭 H</button></div>
 <div class="gr">${RHT().sort((a,b)=>total(b)-total(a)).map((n,i)=>{const k=PICK.indexOf(n);return `<button class="rht ${k>=0?'sel':''}" data-n="${esc(n.n)}" style="animation-delay:${i*35}ms"><span class="no">${k+1}</span><span class="gl" style="background:${GC[n.g]||GC.F}">${n.g}</span><b>${esc(n.n)}</b><small>${total(n)} 个项目 · 做过 ${doneN(n)}</small><span class="rpp">${pjAt(n.n).map(p=>`<i class="${p[1]?'d':''}"></i>`).join('')}</span></button>`}).join('')}</div>`;
 ARC.querySelectorAll('.rht').forEach(b=>b.onclick=()=>{const n=byName.get(b.dataset.n);const k=PICK.indexOf(n);if(k>=0)PICK.splice(k,1);else PICK.push(n);focus()});
 ARC.querySelectorAll('.tb button').forEach(b=>b.onclick=()=>{const a=b.dataset.a;if(a==='x')setRH(false);else{PICK=[];focus()}})}
function frame(ns){const bb=new THREE.Box3();ns.forEach(n=>{bb.expandByPoint(n.pos);bb.expandByPoint(n.pos.clone().add(new THREE.Vector3(0,160,0)))});const c=bb.getCenter(new THREE.Vector3());const d=Math.max(700,fitD(bb)*1.25);
 TW={p0:cam.position.clone(),t0:ctl.target.clone(),p1:c.clone().add(new THREE.Vector3(-d*.18,.25*d,d)),t1:c,s:performance.now(),d:1200}}
function focus(){PICK=PICK.filter(n=>total(n)>0);const list=PICK.length?PICK:RHT();const S=new Set();list.forEach(n=>anc(n).forEach(x=>S.add(x)));REL=S;try{apply()}catch(e){}
 clearFan();if(PICK.length)PICK.forEach(n=>spawnFan(n,true));
 MKS.forEach(o=>{const on=list.includes(o.n);o.hi=on});frame(list);arcHTML()}
function setRH(on){RHON=on;const ky=document.querySelector('.keys'),lg=document.querySelector('.leg');if(ky)ky.style.visibility=on?'hidden':'';if(lg)lg.style.visibility=on?'hidden':'';ARC.classList.toggle('on',on);rb&&rb.classList.toggle('on',on);if(on){if(VIEW!=='L'&&VIEW!=='A'){VIEW='L'}PICK=[];focus()}else{PICK=[];clearFan();REL=null;MKS.forEach(o=>o.hi=false);try{apply()}catch(e){}}}
let rb=null;const sd=document.querySelector('.pane.side');if(sd){const box=document.createElement('div');box.className='rhbox';box.innerHTML='<h3>'+TX('rh')+'</h3>';rb=document.createElement('button');rb.className='rhopen';rb.innerHTML=`◆ 打开档案 · ${RHN.length} 个 <kbd>H</kbd>`;rb.onclick=()=>setRH(!RHON);box.appendChild(rb);if(RHN.length)sd.appendChild(box)}
addEventListener('keydown',e=>{if(e.target.tagName==='INPUT')return;if(e.key==='h'||e.key==='H')setRH(!RHON);if(e.key==='Escape'&&RHON)setRH(false)});
(function spin(){requestAnimationFrame(spin);const t=performance.now()/1000;MKS.forEach((o,i)=>{o.m.rotation.y=t*1.5+i;const sc=o.hi?1.6+.25*Math.sin(t*4+i):1;o.m.scale.setScalar(sc);o.r.scale.setScalar(sc);o.r.material.opacity=o.hi?.95:.7;o.m.position.y=o.n.pos.y+26+4*Math.sin(t*2+i);o.r.quaternion.copy(cam.quaternion);o.m.visible=o.r.visible=o.n.a>.2&&pjAt(o.n.n).length>0})})();
const V=new THREE.Vector3();
(function loop(){requestAnimationFrame(loop);if(!FANS.length||v3.hidden)return;FANS.forEach(fan=>{const t=(performance.now()-fan.t0)/1000;
 fan.items.forEach(o=>{const u=Math.min(1,Math.max(0,(t-o.i*.07)/.6)),e=1-Math.pow(1-u,3);o.m.position.lerpVectors(o.P,o.end,e);o.m.rotation.y+=.02;o.m.scale.setScalar(.3+.7*e);
  o.line.geometry.setFromPoints([o.P,o.m.position]);if(o.line.computeLineDistances)o.line.computeLineDistances();
  V.copy(o.m.position).project(cam);if(V.z>1||u<.3){o.el.style.display='none';return}o.el.style.display='';o.el.style.opacity=e;o.el.style.transform=`translate(${(V.x+1)/2*innerWidth}px,${(1-V.y)/2*innerHeight}px) translate(-50%,-150%)`})})})();
let _rt=0;const _st2=setTime;window.setTime=setTime=function(t){_st2(t);clearTimeout(_rt);_rt=setTimeout(()=>{if(RHON){PICK=PICK.filter(n=>total(n)>0);arcHTML();const S=new Set();(PICK.length?PICK:RHT()).forEach(n=>anc(n).forEach(x=>S.add(x)));REL=S;try{apply()}catch(e){}clearFan();PICK.forEach(n=>spawnFan(n,true))}else if(FANS.length){const ns=FANS.map(f=>f.n);clearFan();ns.forEach(n=>spawnFan(n,true))}if(typeof SEL!=='undefined'&&SEL&&SEL.kind==='leaf'&&info.style.display!=='none'&&!(typeof PLAY!=='undefined'&&PLAY)){const st=info.scrollTop;const raw=document.getElementById('gcRaw');const keep=raw?raw.innerHTML:'';info.innerHTML=cardHTML(SEL);const r=document.getElementById('gcRaw');if(r)r.innerHTML=keep;info.scrollTop=st;wireJmp()}},120)};
const _c=select;window.select=select=function(n){if(!n)clearFan();_c(n)};
})();
