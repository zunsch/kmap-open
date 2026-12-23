// ================= 规划：按目标推演（拉杆分配） =================
const PLAN=KD.plan;
const DEFDAY={};PLAN.periods.forEach(p=>DEFDAY[p.id]=p.day||2);
const PST=(()=>{const s=store.get('km_plan3',null)||{day:{},alloc:{},done:70,mode:'plan',cur:(PLAN.periods[0]||{}).id,w:{}};PLAN.periods.forEach(p=>{if(s.day[p.id]===undefined)s.day[p.id]=DEFDAY[p.id];if(!s.alloc[p.id])s.alloc[p.id]=null});PLAN.lines.forEach(l=>{if(s.w[l.id]===undefined)s.w[l.id]=l.w});return s})();
let PROJ=new Map(),PLANRES=null;
const capOf=pid=>PST.day[pid]*7;
const topH=l=>l.tiers[l.tiers.length-1].h;
const tierOf=(l,h)=>{let k=-1;l.tiers.forEach((t,i)=>{if(h>=t.h-1e-6)k=i});return k};
const addDays=(d,n)=>{const x=new Date(d);x.setDate(x.getDate()+Math.round(n));return x.getFullYear()+'-'+String(x.getMonth()+1).padStart(2,'0')+'-'+String(x.getDate()).padStart(2,'0')};
function gNow(nm){const n=byName.get(nm);return n?gradeAt(n,TNOW):'F'}
// automatic allocation for one period: 保底 first by weight, then best value per hour (diminishing returns)
function autoAlloc(pid){const H=capOf(pid);const act=PLAN.lines.filter(l=>PST.w[l.id]>0).sort((a,b)=>PST.w[b.id]-PST.w[a.id]);const A={};PLAN.lines.forEach(l=>A[l.id]=0);let used=0;
 act.forEach(l=>{const h=l.tiers[0].h;if(used+h<=H){A[l.id]=h;used+=h}});
 for(let g=0;g<40;g++){let best=null,bv=0;act.forEach(l=>{const k=tierOf(l,A[l.id]);const nk=k+1;if(nk>=l.tiers.length)return;const dh=l.tiers[nk].h-A[l.id];if(used+dh>H)return;const gain=l.tiers[nk].ms.reduce((a,[nm,gg])=>a+Math.max(0,GV(gg)-GV(nm.startsWith('SYN:')?'C':gNow(nm)))+(nm.startsWith('SYN:')?1:0),0)+.3;const v=PST.w[l.id]*gain*Math.pow(.75,nk)/dh;if(v>bv){bv=v;best=[l,l.tiers[nk].h,dh]}});
  if(!best)break;A[best[0].id]=best[1];used+=best[2]}
 return A}
function allocOf(pid){if(!PST.alloc[pid])PST.alloc[pid]=autoAlloc(pid);return PST.alloc[pid]}
function runPlan(){PLAN.lines.forEach(l=>{l._u=0});const cur=new Map();const cum={};const hits=[];const per=[];const factor=PST.done/100;
 const g0=nm=>cur.has(nm)?cur.get(nm):(nm.startsWith('SYN:')?((KD.syn.find(s=>s.n===nm.slice(4))||{}).g||'C'):gNow(nm));
 PLAN.periods.forEach(p=>{const A=allocOf(p.id);const lvl={};let used=0;PLAN.lines.forEach(l=>{const h=A[l.id]||0;used+=h;const k=tierOf(l,h);if(k>=0)lvl[l.id]=k});
  per.push({p,lvl,used,H:capOf(p.id),ideal:PLAN.lines.filter(l=>PST.w[l.id]>0||A[l.id]>0).reduce((a,l)=>a+topH(l),0),A});
  PLAN.lines.forEach(l=>{const k=lvl[l.id];if(k===undefined)return;const MS=new Map();for(let i=0;i<=k;i++)l.tiers[i].ms.forEach(([nm,g,wk])=>{const kk=nm+'|'+g;if(!MS.has(kk)||wk<MS.get(kk)[2])MS.set(kk,[nm,g,wk])});[...MS.values()].forEach(([nm,g,wk])=>{const key=l.id+'|'+nm+'|'+g;const before=cum[key]||0;const add=p.weeks*factor;cum[key]=before+add;
    if(before<wk&&before+add>=wk&&GV(g)>GV(g0(nm))){hits.push({nm,g,date:addDays(p.from,(wk-before)/factor*7),line:l.n,pid:p.id});cur.set(nm,g)}})});
  PLAN.lines.forEach(l=>{l._u=(l._u||0)+(A[l.id]||0)*p.weeks*factor})});
 hits.sort((a,b)=>a.date<b.date?-1:1);PROJ=new Map();hits.forEach(h=>{if(h.nm.startsWith('SYN:'))return;if(!PROJ.has(h.nm))PROJ.set(h.nm,[]);PROJ.get(h.nm).push([h.date,h.g])});
 PLANRES={per,hits};store.set('km_plan3',PST);return PLANRES}
function lvAtFuture(t){const LL=NODES.filter(n=>n.side==='L'&&n.kind==='leaf');return Math.floor(LL.reduce((a,n)=>a+GV(gradeAt(n,t)),0)/10)}
function renderPlan(){const box=document.getElementById('planBox');if(!box)return;const R=runPlan();const TN=['保底','目标','理想'];const pid=PST.cur;const P=PLAN.periods.find(p=>p.id===pid);const A=allocOf(pid);const H=capOf(pid);const used=PLAN.lines.reduce((a,l)=>a+(A[l.id]||0),0);
 const curPer=R.per.find(x=>x.p.id===pid);const pHits=R.hits.filter(x=>x.pid===pid);
 const lat=KD.latent&&KD.latent[0];
 let h=`<div class="card plan"><div class="plh"><h3>规划：接下来一年怎么走</h3><div class="ptabs">${PLAN.periods.map(p=>`<button data-pt="${p.id}" class="${p.id===pid?'on':''}">${esc(p.n)}<small>${p.from.slice(5)} 到 ${p.to.slice(5)}</small></button>`).join('')}</div></div>
 <div class="pday"><span>${esc(P.n)}：每天最多学习</span><input type="range" id="pDay" min="0" max="10" step="0.5" value="${PST.day[pid]}"><b id="pDayV">${PST.day[pid]} 小时</b><span class="pn2">= 每周 ${H.toFixed(1)} 小时，约 ${P.weeks} 周。${esc(P.note)}</span></div>
 <div class="pbudget"><div class="pbar">${PLAN.lines.filter(l=>(A[l.id]||0)>0).map(l=>`<i style="width:${(A[l.id]/Math.max(H,used))*100}%" title="${esc(l.n)} ${A[l.id].toFixed(1)} 时"></i>`).join('')}</div><span>已分配 <b>${used.toFixed(1)}</b> / ${H.toFixed(1)} 小时每周 · 剩 <b>${Math.max(0,H-used).toFixed(1)}</b></span>
  <button class="pb" id="pAuto">自动分配这一段</button><button class="pb" id="pAutoAll">每一段都自动分配</button><button class="pb" id="pClear">清空</button></div>
 <div class="plines">${PLAN.lines.map(l=>{const v=A[l.id]||0,k=tierOf(l,v);const isLat=l.id==='make';return `<div class="pl ${isLat?'lat':''}"><div class="pln"><b>${esc(l.n)}</b>${isLat?'<span class="ltag">隐性兴趣</span>':''}<span class="tg t${k<0?'x':k}">${k<0?(v>0?'不够保底':'没分配'):TN[k]}</span></div>
   <div class="pls"><input type="range" min="0" max="${topH(l)}" step="0.25" value="${v}" data-al="${l.id}"><b data-alv="${l.id}">${v.toFixed(2).replace(/\.?0+$/,'')} 时/周</b><button class="pb sm" data-max="${l.id}">MAX</button></div>
   <div class="plt">${l.tiers.map((t,i)=>`<span class="${i<=k?'on':''}" title="${esc(t.task)}">${TN[i]} ${t.h}h</span>`).join('')}</div>
   <p class="pn">${k>=0?esc(l.tiers[k].task):esc(l.why)}${isLat&&lat?` 推出来的依据：${esc(lat.n)}在你的证据里出现了 ${lat.rows} 次、跨 ${lat.months} 个月，但你从来没直接说过想学。`:''}</p></div>`}).join('')}</div>
 <div class="pgrid2"><div><h4>这一段的目标（按 ${PST.done}% 完成度）</h4>${pHits.length?`<div class="phits">${pHits.map(x=>`<div><span>${esc(x.date.slice(5))}</span><b>${esc(x.nm.replace('SYN:','综合 '))}</b><span class="gl" style="background:${GC[x.g]};color:${GV(x.g)<=2?'#fff':'#1a0d06'}">${x.g}</span><small>做完、评过才算</small></div>`).join('')}</div>`:'<p class="pn">这一段没有新的目标。</p>'}</div>
  <div><h4>一年的走向</h4><div class="pyear">${R.per.map(x=>{const n=R.hits.filter(h=>h.pid===x.p.id).length;return `<div class="${x.p.id===pid?'on':''}"><span>${esc(x.p.n)}</span><b>${Math.round(x.used*x.p.weeks*PST.done/100)} 时</b><small>${n} 个目标 · 每周 ${x.used.toFixed(0)}/${x.H.toFixed(0)} 时</small></div>`}).join('')}</div>
  <div class="pday" style="margin-top:10px"><span>预计完成度</span><input type="range" id="pDone" min="30" max="100" step="5" value="${PST.done}"><b>${PST.done}%</b></div><p class="pn">${TX('plan_note')}</p>
  <button class="btn" id="pGo">在树上看这个未来 →</button></div></div>
 <details class="pmeth"><summary>方法和依据</summary><p>${esc(PLAN.method)}</p><p>${esc(PLAN.msNote)}</p><p>拉杆规则：所有线加起来不能超过这一段每周的总时间。把一条线往上拉、超过剩余时间时，其他线会按比例自动减少；MAX 会把这条线加到它最高一档需要的时间，或者用光剩下的时间。</p></details></div>`;
 box.innerHTML=h;
 box.querySelectorAll('[data-pt]').forEach(b=>b.onclick=()=>{PST.cur=b.dataset.pt;renderPlan()});
 const pd=document.getElementById('pDay');pd.oninput=()=>{document.getElementById('pDayV').textContent=pd.value+' 小时'};pd.onchange=()=>{PST.day[pid]=+pd.value;squeeze(pid,null);renderPlan()};
 box.querySelectorAll('[data-al]').forEach(i=>{i.oninput=()=>{setAlloc(pid,i.dataset.al,+i.value,true)};i.onchange=()=>{setAlloc(pid,i.dataset.al,+i.value,false);renderPlan()}});
 box.querySelectorAll('[data-max]').forEach(b=>b.onclick=()=>{const l=PLAN.lines.find(x=>x.id===b.dataset.max);const A=allocOf(pid);const used=PLAN.lines.reduce((a,x)=>a+(A[x.id]||0),0);const free=Math.max(0,capOf(pid)-used);A[l.id]=Math.min(topH(l),(A[l.id]||0)+free);renderPlan()});
 document.getElementById('pAuto').onclick=()=>{PST.alloc[pid]=autoAlloc(pid);renderPlan()};
 document.getElementById('pAutoAll').onclick=()=>{PLAN.periods.forEach(p=>PST.alloc[p.id]=autoAlloc(p.id));renderPlan()};
 document.getElementById('pClear').onclick=()=>{const A=allocOf(pid);PLAN.lines.forEach(l=>A[l.id]=0);renderPlan()};
 const pdn=document.getElementById('pDone');pdn.oninput=()=>{pdn.parentNode.querySelector('b').textContent=pdn.value+'%'};pdn.onchange=()=>{PST.done=+pdn.value;renderPlan()};
 document.getElementById('pGo').onclick=()=>{PST.mode='plan';store.set('km_plan3',PST);tlMode.textContent='未来：按规划';document.querySelector('.tabs button[data-v=L]').click();tlR.value=tlR.max;tlR.oninput()};
 if(TT>TNOW)setTime(TT)}
// linked sliders: raising one line squeezes the others proportionally
function setAlloc(pid,id,v,live){const A=allocOf(pid);A[id]=v;squeeze(pid,id);if(live){PLAN.lines.forEach(l=>{const b=document.querySelector(`[data-alv="${l.id}"]`),i=document.querySelector(`[data-al="${l.id}"]`);if(b)b.textContent=(A[l.id]||0).toFixed(2).replace(/\.?0+$/,'')+' 时/周';if(i&&l.id!==id)i.value=A[l.id]||0})}}
function squeeze(pid,keep){const A=allocOf(pid);const H=capOf(pid);let used=PLAN.lines.reduce((a,l)=>a+(A[l.id]||0),0);if(used<=H+1e-6)return;
 if(keep){const kl=PLAN.lines.find(l=>l.id===keep);A[keep]=Math.min(A[keep],H,topH(kl))}used=PLAN.lines.reduce((a,l)=>a+(A[l.id]||0),0);const others=PLAN.lines.filter(l=>l.id!==keep&&(A[l.id]||0)>0);const os=others.reduce((a,l)=>a+A[l.id],0);const over=used-H;
 if(os>0)others.forEach(l=>{A[l.id]=Math.max(0,Math.round((A[l.id]-over*A[l.id]/os)*4)/4)})}
runPlan();
