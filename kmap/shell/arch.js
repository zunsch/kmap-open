// ===== 职业链：按时间重算 =====
(function(){
const AD=__ARCH__;
const CL=AD.CL||{};
const ser=m=>{let s=AD.series[0];AD.series.forEach(x=>{if(x.m<=m)s=x});return s};
function spark(k,m){const L=AD.from?AD.series.filter(x=>x.m>=AD.from):AD.series.slice(-18);if(L.length<2)return '';const W=150,H=26,mx=Math.max(...L.map(x=>Math.max(...AD.K.map(q=>x.tb[q]))),1);
 const pts=L.map((x,i)=>`${(i/(L.length-1)*W).toFixed(1)},${(H-2-x.tb[k]/mx*(H-4)).toFixed(1)}`).join(' ');const ci=L.findIndex(x=>x.m===m);
 return `<svg width="${W}" height="${H}" style="vertical-align:middle"><polyline points="${pts}" fill="none" stroke="#7fe3ff" stroke-width="1.4" opacity=".85"/>${ci>=0?`<line x1="${ci/(L.length-1)*W}" x2="${ci/(L.length-1)*W}" y1="0" y2="${H}" stroke="#fff" stroke-width="1" opacity=".5"/>`:''}</svg>`}
function card(t){const m=t.slice(0,7),fut=t>TNOW,s=ser(m>TNOW.slice(0,7)?TNOW.slice(0,7):m);
 if(!s||s.n<10)return `<section class="card arch"><h3>职业链</h3><p>到 ${m} 为止记录不到 10 条，推不出来。</p></section>`;
 const subk=AD.K.filter(k=>k!==s.core&&k!==s.cur).sort((x,y)=>s.cb[y]-s.cb[x])[0];s.sub=subk;const c=CL[s.core],u=CL[s.cur],b=CL[s.sub];const cites=Math.round(s.cite*100),ai=s.aiw==null?null:Math.round(s.aiw*100);
 const row=(lab,k,x,note)=>`<div class="ach"><span class="al">${lab}</span><div><b>${x[0]}</b><small> · 技能：${x[1]}</small><div class="ad">${x[2]}</div>${note?`<div class="ad">${note}</div>`:''}</div><div class="asp">${spark(k,m)}<small>近 6 个月跨 ${s.tb[k]} 个领域</small></div></div>`;
 let h=`<section class="card arch"><h3>职业链 <small>${fut?'未来按现在的数据显示，没有预测':'到 '+m+' 为止'}</small></h3>`;
 h+=row('本职',s.core,c,`累计跨 ${s.cb[s.core]} 个领域，是全部记录里覆盖最广的动作`);
 h+=row('当期主修',s.cur,u,s.cur===s.core?'这段时间也是它最突出':`这 6 个月最突出的是它，本职排在后面`);
 h+=row('副技能',s.sub,b,`累计跨 ${s.cb[s.sub]} 个领域`);
 h+=`<h4>负面状态</h4><div class="dbf"><span>${TX('cite_lbl')}</span><div class="ib"><i style="width:${cites*2}%;background:${cites<15&&(s.n12===undefined||s.n12>=20)?'#ff8a8a':'#7fe3ff'}"></i></div><b>${cites}%</b></div><p class="nt">${TX('cite_note')}低于 15% 记为负面状态"读得少"。</p>`;
 if(ai!=null)h+=`<div class="dbf"><span>${TX('ai_lbl')}</span><div class="ib"><i style="width:${ai}%;background:${ai>=20?'#ff8a8a':'#7fe3ff'}"></i></div><b>${ai}%</b></div><p class="nt">${TX('ai_note',{nw:s.nw})}到 20% 记为负面状态"靠 AI 展开"。</p>`;
 const st=[];if(cites<15&&(s.n12===undefined||s.n12>=20))st.push('读得少');if(ai!=null&&ai>=20)st.push('靠 AI 展开');h+=`<p>当前负面状态：<b style="color:${st.length?'#ff9f9f':'#9fe3b0'}">${st.length?st.join('、'):'无'}</b></p>`;
 const B=AD.backtest;h+=`<details><summary>回测：这个职业链靠不靠得住</summary><p class="nt">${TX('arch_how')}</p>`+`<p class="nt">${TX('arch_core',{core:s.core,title:(CL[s.core]||[s.core])[0],counts:Object.entries(AD.tab).map(([p,x])=>`${p} ${(x[s.core]||{}).n||0} 条`).join('，'),span:(Object.values(AD.series).slice(-1)[0]||{cb:{}}).cb[s.core]||0})}</p>`+(B.length?`<p class="nt">${TX('arch_bt',{picks:B.map(x=>`${x.cut.slice(0,7)} 选 ${x.pred}，之后排第 ${x.actual_rank}`).join('；')})}</p>`:`<p class="nt">${TX('arch_bt_none')}</p>`)+`</details></section>`;
 return h}

const NEXT=AD.next||[];const LATER=AD.later||'';
function nextCard(t){let done={};try{done=JSON.parse(localStorage.getItem('km_next')||'{}')}catch(e){}
 let h=`<section class="card nxt"><h3>${TX('nx_h')} <small>${TX('nx_s')}</small></h3>`;
 NEXT.slice().sort((a,b)=>!!done[a.k]-!!done[b.k]).forEach(x=>{h+=`<label class="nx ${done[x.k]?'dn':''}"><input type="checkbox" data-k="${x.k}" ${done[x.k]?'checked':''}><span class="nw">${esc(x.w)}</span><div><b>${esc(x.t)}</b><p>${esc(x.d)}</p><small>会改变：${esc(x.m)}</small></div></label>`});
 h+=`<p class="nt">${LATER}</p><p class="nt">${TX('next_why')}</p></section>`;return h}
function wireNext(el){el.querySelectorAll('.nxt input').forEach(i=>i.onchange=()=>{let d={};try{d=JSON.parse(localStorage.getItem('km_next')||'{}')}catch(e){}d[i.dataset.k]=i.checked;try{localStorage.setItem('km_next',JSON.stringify(d))}catch(e){}i.closest('.nx').classList.toggle('dn',i.checked);updHud()})}

const HUD=document.createElement('div');HUD.id='archHud';v3.appendChild(HUD);
function updHud(){const m=TT.slice(0,7);const s=ser(m>TNOW.slice(0,7)?TNOW.slice(0,7):m);if(!s||s.n<10){HUD.innerHTML='<span>职业链：记录太少</span>';return}
 const st=[];if(s.cite*100<15&&(s.n12===undefined||s.n12>=20))st.push('读得少');if(s.aiw!=null&&s.aiw*100>=20)st.push('靠 AI 展开');let dn={};try{dn=JSON.parse(localStorage.getItem('km_next')||'{}')}catch(e){}const left=NEXT.filter(x=>!dn[x.k]).length;
 HUD.innerHTML=`<span class="hk">本职</span><b>${CL[s.core][0]}</b><span class="hk">当期</span><b>${CL[s.cur][0]}</b><span class="hk">负面状态</span><b style="color:${st.length?'#ff9f9f':'#9fe3b0'}">${st.length?st.join('、'):'无'}</b><span class="hk">下一步</span><b style="color:#ffd77a">${left} 项未完成 →</b>`}
HUD.onclick=()=>{document.querySelector('.tabs button[data-v=vi]').click();if(window.__idpage)window.__idpage('next')};
const _st=setTime;window.setTime=setTime=function(t){_st(t);updHud()};updHud();
const _r=renderTop;window.renderTop=renderTop=function(){_r();const el=document.getElementById('idtop');if(!el)return;const w=el.querySelector('.card.who');const div=document.createElement('div');div.innerHTML=card(TT);const ac=div.firstElementChild;(w?w.after(ac):el.prepend(ac));const d2=document.createElement('div');d2.innerHTML=nextCard(TT);ac.after(d2.firstElementChild);wireNext(el);const cl=el.querySelector('.card.cc .cl');if(cl&&!cl.dataset.lb){cl.dataset.lb=1;cl.insertAdjacentHTML('afterbegin','<small style="display:block;font-size:11px;color:var(--mute);font-weight:500;letter-spacing:.08em">作品方向（按跨领域作品组合算，和上面的职业链不同）</small>')}};
})();
