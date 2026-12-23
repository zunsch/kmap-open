// ===== Why this level, the chosen goal, and where you stopped (data: kmap/guide.py). Texts: path.<lang>.json =====
(function(){
const P=__PATHTXT__,N=KD.now||{};
const t=(k,v)=>{let s=P[k]??k;if(v)s=s.replace(/\{(\w+)\}/g,(m,n)=>n in v?v[n]:m);return s};
const A=P.anchors||{};
const css=document.createElement('style');css.textContent=`
.gw{margin:10px 0 2px;padding:10px 12px;border-radius:12px;border:1px solid rgba(160,180,220,.18);background:rgba(20,27,44,.55);font-size:12.5px;line-height:1.5}
.gw summary{cursor:pointer;font-weight:650;color:#e8edf7;font-size:13px}.gw h5{margin:10px 0 3px;font-size:11.5px;font-weight:600;color:#9aa6c4}
.gw p{margin:2px 0!important;font-size:12.5px!important}.gw .r{display:flex;justify-content:space-between;gap:10px}.gw .r span:last-child{color:#cfd8ea;text-align:right}
.gw ul{margin:2px 0;padding-left:17px}.gw li{margin:2px 0}.gw a,#now a,.gls a{color:#bfe9ff}
.stg{display:flex;gap:4px;margin:4px 0}.stg i{flex:1;font-style:normal;text-align:center;font-size:11px;padding:3px 2px;border-radius:7px;border:1px solid rgba(160,180,220,.2);color:#7f8aa6}.stg i.on{color:#1a0d06;background:#ffe08a;border-color:#ffe08a;font-weight:650}
#now{right:16px;top:72px;width:340px;max-height:calc(100% - 330px);overflow:auto;font-size:13px;line-height:1.5}#now h4{margin:0 0 4px;font-size:12px;font-weight:600;color:#c9b483}#now h4+b{font-size:14.5px;display:block;line-height:1.35}
#now section+section{margin-top:12px;padding-top:10px;border-top:1px solid var(--line)}#now p{margin:4px 0;color:#cfd8ea}#now .m{color:var(--mute);font-size:12px}#now .x{all:unset;cursor:pointer;position:absolute;right:12px;top:10px;color:var(--mute);padding:2px 6px}
#now.min{width:auto;padding:8px 14px;cursor:pointer}#now.min .bd,#now.min .x{display:none}#now:not(.min) .mini{display:none}
#now .c{display:flex;gap:8px;align-items:baseline;cursor:pointer}#now .c:hover b{text-decoration:underline}#now .c time{color:var(--mute);font-size:11.5px;min-width:52px}
.gls select{background:#121a2c;color:#e8edf7;border:1px solid var(--line);border-radius:9px;padding:6px 9px;max-width:100%}.gls table{width:100%;border-collapse:collapse;margin:8px 0;font-size:13px}.gls td,.gls th{text-align:left;padding:6px 8px;border-bottom:1px solid rgba(160,180,220,.12);font-weight:400}.gls th{color:var(--mute);font-size:12px}
.gls .j{cursor:pointer}.gls .j:hover{text-decoration:underline}.st{padding:1px 8px;border-radius:999px;border:1px solid;font-size:11.5px;white-space:nowrap}.st.met{color:#9fe3b0}.st.below{color:#ffc58a}.st.untested,.st.split{color:#bfe9ff}.st.none{color:#8a93ad}
.pgx{display:none!important}#idnav{display:flex;flex-wrap:wrap;gap:8px;position:sticky;top:58px;z-index:4;margin:10px -10px 16px;padding:8px 10px;background:rgba(7,10,18,.94);border-radius:0 0 14px 14px}#idnav button,.gls .gx,.ob{font:inherit;font-size:14px;cursor:pointer;color:#e8edf7;background:#121a2c;border:1px solid var(--line);border-radius:999px;padding:8px 16px}#idnav button.on{background:#e8edf7;color:#0b0f18;font-weight:650}
.ob{background:#ffd76a;color:#1a0d06;border-color:#ffd76a;font-weight:650;font-size:13px;padding:7px 14px;margin-top:8px}.gls .gx{background:none;color:var(--mute);font-size:12.5px;padding:4px 10px;margin-top:8px}
.gc{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:10px;margin-top:10px}.gc button{font:inherit;text-align:left;cursor:pointer;color:#e8edf7;background:rgba(20,27,44,.6);border:1px solid var(--line);border-radius:14px;padding:12px 14px;display:flex;flex-direction:column;gap:6px}.gc button:hover{border-color:#ffd76a}.gc b{font-size:15px;line-height:1.35}.gc span{color:var(--mute);font-size:12.5px}.gc em{font-style:normal;font-size:13px;color:#ffd76a;margin-top:auto}.gc .on{border-color:#ffd76a;background:rgba(255,215,106,.12)}
.gsx{margin-top:18px;padding-top:14px;border-top:1px solid var(--line)}.gsx h4{display:flex;gap:9px;align-items:center;font-size:15px;margin:0 0 8px;color:#fff}.gsx h4 i{font-style:normal;width:22px;height:22px;border-radius:50%;background:#ffd76a;color:#1a0d06;display:grid;place-items:center;font-size:12.5px;font-weight:700}
.go3{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:10px}.go3>div{border:1px solid var(--line);border-radius:12px;padding:12px 14px}.go3>.on{border-color:#9fe3b0}.go3>.no{opacity:.55}.go3 p{font-size:13px;margin:5px 0}
#idtop .ig:has(>.pgx){grid-template-columns:1fr}@media(max-width:600px){#vi .nx{display:grid!important;grid-template-columns:26px minmax(0,1fr)!important}#vi .nx>div{grid-column:2}}.card.gob{padding:18px}@media(min-width:900px){#idtop .grow .gr{display:grid;grid-template-columns:1fr 1fr;gap:0 18px}}@media(min-width:900px){#idtop .ig:has(>.cc.pgx) .col>section:last-child{columns:2;column-gap:28px}.col .sp{break-inside:avoid}#idtop .ig:has(>.col.pgx) .cc{columns:2;column-gap:32px}.cc h4{break-after:avoid}.cc .ar,.cc p{break-inside:avoid}}
.trt{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:10px}.trt>div{border:1px solid rgba(160,180,220,.15);border-radius:12px;padding:10px 12px}.tb3{display:flex;height:6px;border-radius:4px;overflow:hidden;margin:7px 0;background:#1a2236}.tb3 i{display:block}
@media(max-width:900px){#now{left:12px;right:12px;width:auto;top:auto;bottom:86px;max-height:44%}#now.min{left:auto}}`;document.head.appendChild(css);
const TITLES=N.titles||{};const GOLDEN='EDCBAS';const esc2=s=>esc(s==null?'':s);
const link=(n,u)=>/^https?:\/\//.test(u||'')?`<a href="${esc2(u)}" target="_blank" rel="noopener">${esc2(n)}</a>`:esc2(n);
// what a letter means on the scale that measured it, and what the next one looks like
function ref(L,g){const own=(N.refs||{})[L.n]||[];const w0=L.w||{},w=w0.basis==='bench'?{...w0,rub:'bench'}:w0;const a=(A[w.rub]||{})[g];const o=own.filter(x=>x.level===g).map(x=>`${link(x.name,x.url)}${x.note?`: ${esc2(x.note)}`:''}`);
 return [a&&(w.n>=3||w.rub==='bench')?`${esc2(a.t)} ${a.u?link(t('src'),a.u):''}`:'',...o].filter(Boolean)}
const missT=(m,L)=>{const [k,a,b,c]=m;if(k==='score')return t('m_score',{g:a,c:b,v:c});return t('m_'+k,{n:a,b:esc2(a)})};
window.__why=function(L,g,T){const w=L.w;if(!w||g==='F'||T<TNOW.slice(0,10))return '';
 const nx=GOLDEN[GOLDEN.indexOf(g)+1];let h=`<details class="gw"><summary>${t('why',{g})}</summary>`;
 h+=`<p>${t('b_'+w.basis,{n:w.n||0,r:t('r_'+(w.rub||'value')),p:w.pr})}</p>`;
 if(w.basis==='rubric'||w.basis==='bench'){const o=['first','again','across'],k=o.indexOf(w.stage);h+=`<div class="stg">${o.map((x,i)=>`<i class="${i<=k?'on':''}">${t('s_'+x)}</i>`).join('')}</div>`}
 if(w.bench){h+=`<h5>${t('pos')}</h5>`+w.bench.slice(-3).reverse().map(b=>{const r=k=>{const x=b.beat&&b.beat[k];if(!x||!x[1])return '';const lo=Math.min(...x[0]),hi=Math.max(...x[0]);return t(k==='school'?'pos_s':'pos_u',{a:lo===x[1]?t('all',{n:lo}):lo===hi?lo:lo+' – '+hi,s:x[1]})};return `<p><b>${esc2(TITLES[b.id]||b.id)}</b> (${esc2(b.d)}, ${b.g}) ${r('school')} ${r('senior')}${b.co?' '+t('pos_co'):''}</p>`}).join('')+`<p class="m">${t('pos_lim')} ${t('pos_src')} ${link('ASAP 2.0','https://github.com/scrosseye/ASAP_2.0')} · ${link('MICUSP','https://elicorpora.info/')}</p>`}
 if(w.differ)h+=`<h5>${t('differ')}</h5>`+w.differ.map(d=>`<p>${t('df_'+d[0],{g:d[1],b:esc2(d[1])})}</p>`).join('')+`<p>${t(w.held?'df_why_held':'df_why_'+w.basis)}</p>`;
 if(w.last){h+=`<div class="r"><span>${t('last')}</span><span>${esc2(w.last.d)} · ${w.last.v} (${w.last.g})</span></div><div class="r"><span>${t('best')}</span><span>${esc2(w.best.d)} · ${w.best.v} (${w.best.g})</span></div>`;if(w.last.raw!=null)h+=`<p class="m">${t('raw',{a:w.last.raw})}${w.best.raw!=null&&w.best.id!==w.last.id?' '+t('raw2',{a:w.best.raw}):''}</p>`}
 h+=`<div class="r"><span>${t('pr')}</span><span>${w.pr}</span></div>`;
 const say=s=>`<p>${esc2(s.by)} (${esc2(s.date)}): ${t('v_'+s.verdict)}${s.verdict==='meets'?' · '+t('stage_'+s.stage):''}</p>`;
 if(w.said)h+=`<h5>${t('said')}</h5>`+say(w.said)+(w.said2?say(w.said2):'');
 if(!['pending','ai','course'].includes(w.basis)||w.n){const r=ref(L,g);if(r.length)h+=`<h5>${t('means',{g})}</h5>`+r.map(x=>`<p>${x}</p>`).join('');if(nx&&nx!=='S'){const q=ref(L,nx);if(q.length)h+=`<h5>${t('means',{g:nx})}</h5>`+q.map(x=>`<p>${x}</p>`).join('')}}
 if((w.miss||[]).length)h+=`<h5>${t('miss')}</h5><ul>${w.miss.map(m=>`<li>${missT(m,L)}</li>`).join('')}</ul>`;
 if(w.fix)h+=`<h5>${t('fix')}</h5>`+w.fix.map(f=>`<p>${esc2(f.d)}: ${esc2(f.why)}${f.out?' '+t('fix_out'):''}</p>`).join('');
 return h+'</details>'};
// ---- the goal is the person's choice; switching it changes the question, never the evidence ----
const GL=N.goals||[],TH=N.threads||[];let cur=store.get('km_goal',null);if(!GL.find(g=>g.id===cur))cur=N.current||null;
const goal=()=>GL.find(g=>g.id===cur)||null;
function stepHTML(g){const s=g.step;const auto=g.gap?t('a_'+g.act,{s:esc2(g.gap.skill),g:g.gap.want}):t(g.act==='met'?'a_met':'a_'+g.act,{s:'',g:''});
 let h='';if(g.last)h+=`<p class="m">${t('tried',{d:esc2(g.last.date),r:t('res_'+(g.last.result||'none'))})}${g.last.note?' '+esc2(g.last.note):''}</p>`;
 if(g.last){[['changed','fb_changed'],['new','fb_new'],['self_view','fb_self']].forEach(([k,l])=>{if(g.last[k])h+=`<p class="m">${t(l)} ${esc2(g.last[k])}</p>`});if((g.ask||[]).length)h+=`<p class="m">${t('fb')}</p><ul>${g.ask.map(k=>`<li>${t('q_'+k)}</li>`).join('')}</ul>`}
 (g.last&&g.last.measures||[]).forEach(m=>{const up=(m.after-m.before)/Math.abs(m.before||1)*100;h+=`<p class="m">${esc2(m.name)}: ${esc2(m.before)} → ${esc2(m.after)}${m.unit?' '+esc2(m.unit):''} ${m.before?`(${up>=0?'+':''}${up.toFixed(0)}%)`:''}</p>`});
 // a step written before the latest result is out of date: say what kind of step the result calls for
 const fresh=s&&(!g.last||(s.date||'')>=g.last.date);
 const open=(g.ops||[]).length&&!g.ops.some(o=>o.on)&&!g.last;const way=(g.ops||[]).find(o=>o.on);h+=open&&!fresh?`<p>${t('a_pick',{n:g.ops.length})}</p>`:way&&!g.last&&!fresh?`<p><b>${esc2(way.do)}</b></p><p>${t('a_go')}</p>`:fresh?`<p><b>${esc2(s.do)}</b></p><p>${esc2(s.why)}</p><p class="m">${t('if_yes')} ${esc2(s.if_yes)}<br>${t('if_no')} ${esc2(s.if_no)}${s.stop?`<br>${t('stop')} ${esc2(s.stop)}`:''}</p>`:`<p>${auto}</p>`;return h}
// why each gap is there, and the kind of action that answers that cause (one line per cause, not per skill)
function gapHTML(g){const by={};g.needs.filter(n=>n.cause).forEach(n=>(by[n.cause]=by[n.cause]||[]).push(n));const k=Object.keys(by);if(!k.length)return '';
 return `<h4>${t('causes')}</h4><ul>${k.map(c=>`<li><b>${t('c_'+c)}</b> (${by[c].map(n=>esc2(n.skill)).join(', ')}). ${t('d_'+c)}${by[c].filter(n=>n.cwhy).map(n=>` <span class="m">${esc2(n.cwhy)}</span>`).join('')}</li>`).join('')}</ul>`}
function ops(g){if(!(g.ops||[]).length)return '';return `<h4>${t('ops')}</h4><ul>${g.ops.map(o=>`<li><b>${esc2(o.do)}</b>${o.on?` <span class="st met">${t('op_on')}</span>`:o.failed?` <span class="st none">${t('op_fail')}</span>`:''}<br>${t('op_good')} ${esc2(o.good)}<br>${t('op_bad')} ${esc2(o.bad)}${o.src?`<br>${link(o.src.n,o.src.u)}`:''}</li>`).join('')}</ul>${g.ops.some(o=>o.on)?(g.cwhy?`<p>${esc2(g.cwhy)}</p>`:''):`<p class="nt">${t('op_none')}</p>`}`}
const nowEl=document.createElement('div');nowEl.id='now';nowEl.className='pane';v3.appendChild(nowEl);
let MIN=innerWidth<=900||store.get('km_nowmin',!(GL.length||TH.length));
function drawNow(){const g=goal(),th=TH.find(x=>g&&x.goal===g.id)||(g?null:TH[0])||null,ch=N.changes||[];if(!g&&!th&&!ch.length&&!GL.length){nowEl.style.display='none';return}
 let h=`<span class="mini">${t('now')}${th?' · '+esc2(th.title):g?' · '+esc2(g.n):''}</span><button class="x" aria-label="${t('close')}">–</button><div class="bd">`;
 if(th)h+=`<section><h4>${t('resume',{d:esc2(th.last)})}</h4><b>${esc2(th.title)}</b><p>${esc2(th.question)}</p>${th.tried?`<p class="m">${t('had')} ${esc2(th.tried)}</p>`:''}${(th.links||[]).length?`<p class="m">${t('use')} ${th.links.map(l=>link(l.n,l.u)).join(' · ')}</p>`:''}<p><b>${t('next')}</b> ${esc2(th.next)}</p></section>`;
 if(g)h+=`<section><h4>${t('goal')}</h4><b>${esc2(g.n)}</b>${g.gap?`<p>${t('gap',{s:esc2(g.gap.skill),h:g.gap.have==='F'?t('unlit'):g.gap.have,w:g.gap.want})} <span class="st ${g.gap.state}">${t('st_'+g.gap.state)}</span></p>${g.gap.cause&&g.gap.cause!=='evidence'?`<p class="m">${t('causes')}: ${t('c_'+g.gap.cause)}</p>`:''}`:`<p>${t('allmet')}</p>`}${stepHTML(g)}<button class="ob">${t('g_open')}</button></section>`;
 else if(GL.length)h+=`<section><h4>${t('goal')}</h4><p>${t('nogoal',{n:GL.length})}</p><button class="ob">${t('g_pick')}</button></section>`;
 if(ch.length)h+=`<section><h4>${t('changes')}</h4>${ch.slice(0,g||th?3:5).map(c=>`<div class="c" data-n="${esc2(c[1])}"><time>${esc2(c[0])}</time><b>${esc2(c[1])}</b><span class="m">${c[4]?t('firstm',{g:c[3]}):(c[2]==='F'?'':c[2]+' → ')+c[3]}</span></div>`).join('')}</section>`;
 nowEl.innerHTML=h+'</div>';nowEl.classList.toggle('min',MIN);nowEl.style.display=(window.__sel||TT<TNOW)?'none':'';
 nowEl.querySelector('.x').onclick=e=>{e.stopPropagation();MIN=true;store.set('km_nowmin',true);drawNow()};
 nowEl.onclick=MIN?()=>{MIN=false;store.set('km_nowmin',false);drawNow()}:null;
 {const o=nowEl.querySelector('.ob');if(o)o.onclick=ev=>{ev.stopPropagation();window.__idpage('next')}}
 nowEl.querySelectorAll('.c').forEach(e=>e.onclick=ev=>{ev.stopPropagation();const n=byName.get(e.dataset.n);if(n){goNode(n);select(n)}})}
// on a short window the two right-hand panels share the height instead of covering each other
function fitNow(){const lg=document.querySelector('.leg');if(!lg)return;lg.style.maxHeight='';nowEl.style.maxHeight='';if(innerWidth<=900||MIN||nowEl.style.display==='none'||!lg.offsetHeight)return;
 const top=nowEl.offsetTop,end=lg.offsetTop+lg.offsetHeight,free=end-top-12,a=nowEl.offsetHeight,b=lg.offsetHeight;if(a+b<=free)return;const na=Math.min(a,Math.max(free*.55,free-b));nowEl.style.maxHeight=na+'px';lg.style.maxHeight=(free-na)+'px';lg.style.overflow='auto'}
addEventListener('resize',fitNow);document.addEventListener('click',()=>setTimeout(fitNow,60));setTimeout(fitNow,300);setTimeout(fitNow,2500);
const _s=select;window.select=select=function(n){window.__sel=n||null;_s(n);nowEl.style.display=n||TT<TNOW?'none':''};
const _t=setTime;window.setTime=setTime=function(x){_t(x);nowEl.style.display=window.__sel||x<TNOW?'none':''};
// ---- Who I am: goals and gaps, labels with their evidence ----
const host=document.createElement('div');host.id='idpath';document.getElementById('idtop').before(host);
function goLeaf(nm){const n=byName.get(nm);if(!n)return;document.querySelector('.tabs button[data-v=L]').click();setTimeout(()=>{goNode(n);select(n)},60)}
function drawPath(){let h='';const g=goal();
 if(GL.length){h+=`<section class="card gls"><h3>${t('gg')}</h3><p class="nt">${t('gg_note')}</p><div class="gc" role="radiogroup" aria-label="${t('gg')}">${GL.map(x=>{const on=g&&x.id===g.id,met=x.needs.filter(n=>n.state==='met').length;return `<button role="radio" aria-checked="${!!on}" class="${on?'on':''}" data-g="${esc2(x.id)}"><b>${esc2(x.n)}</b><span>${t('g_met',{a:met,b:x.needs.length})}</span><em>${t(on?'g_on':'g_choose')}</em></button>`}).join('')}</div>${g?`<button class="gx">${t('g_drop')}</button>`:''}`;
  if(g){const chosen=(g.ops||[]).some(o=>o.on);
   h+=`<div class="gsx"><h4><i>1</i>${t('g1')}</h4>${g.why?`<p>${esc2(g.why)}</p>`:''}${g.done?`<p><b>${t('done_when')}</b> ${esc2(g.done)}</p>`:''}${g.cost?`<p class="nt">${t('cost')}: ${esc2(g.cost)}</p>`:''}${(g.asks||[]).length||(g.rel||[]).length?`<details><summary>${t('g_more')}</summary>${(g.asks||[]).length?`<h4>${t('asks')}</h4><ul>${g.asks.map(a=>`<li>${link(a.n,a.u)}</li>`).join('')}</ul>`:''}${(g.rel||[]).length?`<h4>${t('rel')}</h4><ul>${g.rel.map(r=>`<li><b>${esc2((GL.find(x=>x.id===r.id)||{}).n||r.id)}</b>: ${esc2(r.how)}</li>`).join('')}</ul>`:''}</details>`:''}</div>
   <div class="gsx"><h4><i>2</i>${t('g2')}</h4><table><tr><th>${t('need')}</th><th>${t('want')}</th><th>${t('have')}</th><th></th></tr>${g.needs.map(n=>`<tr><td class="j" data-n="${esc2(n.skill)}">${esc2(n.skill)}</td><td>${n.want}</td><td>${n.have==='F'?'–':n.have}</td><td><span class="st ${n.state}">${t('st_'+n.state)}</span></td></tr>`).join('')}</table>${gapHTML(g)}</div>
   ${(g.ops||[]).length?`<div class="gsx"><h4><i>3</i>${t('g3')}</h4><div class="go3">${g.ops.map(o=>`<div class="${o.on?'on':o.failed?'no':''}"><b>${esc2(o.do)}</b><p>${t('op_good')} ${esc2(o.good)}</p><p>${t('op_bad')} ${esc2(o.bad)}</p>${o.src?`<p>${link(o.src.n,o.src.u)}</p>`:''}${o.on?`<span class="st met">${t('op_on')}</span>`:o.failed?`<span class="st none">${t('op_fail')}</span>`:window.KAPP?`<button class="ob" data-o="${esc2(o.id)}">${t('g_way')}</button>`:''}</div>`).join('')}</div>${chosen&&g.cwhy?`<p class="nt">${esc2(g.cwhy)}</p>`:''}</div>`:''}
   <div class="gsx"><h4><i>4</i>${t('next')}</h4>${stepHTML(g)}</div>`}
  h+='</section>'}
 if((N.traits||[]).length)h+=`<section class="card"><h3>${t('traits')}</h3><p class="nt">${t('traits_note')}</p><div class="trt">${N.traits.map(x=>{const n=x.f+x.a+x.u;return `<div><b>${esc2(x.n)}</b><p class="nt">${esc2(x.scope)}</p><div class="tb3"><i style="width:${x.f/n*100}%;background:#9fe3b0"></i><i style="width:${x.a/n*100}%;background:#ff9a8a"></i></div><p class="nt">${t('tr',{f:x.f,a:x.a,u:x.u})} ${x.u&&x.f+x.a?t('tr2',{lo:Math.round(x.lo*100),hi:Math.round(x.hi*100)}):''}</p>${x.test?`<p class="nt">${t('test')} ${esc2(x.test)}</p>`:''}</div>`}).join('')}</div></section>`;
 host.innerHTML=h;const setG=v=>{cur=v;store.set('km_goal',cur);drawPath();drawNow();page()};host.querySelectorAll('.gc button').forEach(b=>b.onclick=()=>setG(b.dataset.g));const gx=host.querySelector('.gx');if(gx)gx.onclick=()=>setG(null);host.querySelectorAll('.ob').forEach(b=>b.onclick=()=>window.__kap&&window.__kap(cur,b.dataset.o));
 host.querySelectorAll('.j').forEach(e=>e.onclick=()=>goLeaf(e.dataset.n))}
// ---- "Who I am" in pages, so nothing needs a long scroll ----
const PG=['ov','next','ab','mind','trait'];let pg='ov';try{pg=sessionStorage.getItem('km_idp')||'ov'}catch(e){}if(!PG.includes(pg))pg='ov';
const nav=document.createElement('div');nav.id='idnav';nav.setAttribute('role','tablist');nav.innerHTML=PG.map(p=>`<button role="tab" data-p="${p}">${t('pg_'+p)}</button>`).join('');host.before(nav);
const pageOf=c=>c.classList.contains('hero')||c.classList.contains('gob')||c.classList.contains('who')||c.classList.contains('tlhead')?'ov':c.classList.contains('nxt')?'next':c.matches('.exq,.fr,.lvl')?'ab':c.classList.contains('grow')?'mind':'trait';
function page(p){if(p){pg=p;try{sessionStorage.setItem('km_idp',p)}catch(e){}}
 const put=(e,k)=>{if(e)e.classList.toggle('pgx',k!==pg)};
 [...document.getElementById('idtop').children].forEach(c=>{if(c.classList.contains('ig')){const a=c.querySelector('.cc'),b=c.querySelector('.col');put(a,'ab');put(b,'mind');c.classList.toggle('pgx',pg!=='ab'&&pg!=='mind')}else if(c.tagName!=='STYLE')put(c,pageOf(c))});
 [...host.children].forEach(c=>put(c,c.classList.contains('gls')?'next':'trait'));put(document.getElementById('idriv'),'next');
 nav.querySelectorAll('button').forEach(b=>{b.classList.toggle('on',b.dataset.p===pg);b.setAttribute('aria-selected',b.dataset.p===pg)});if(p){document.getElementById('vi').scrollTo(0,0);setTimeout(()=>dispatchEvent(new Event('resize')),30)}}
nav.querySelectorAll('button').forEach(b=>b.onclick=()=>page(b.dataset.p));
window.__idpage=p=>{document.querySelector('.tabs button[data-v=vi]').click();page(p)};
const _rt=renderTop;window.renderTop=renderTop=function(){_rt();const g=goal(),w=document.querySelector('#idtop .who');if(w&&!document.querySelector('#idtop .gob')){const d=document.createElement('section');d.className='card gob';d.innerHTML=`<h3>${t('next')}</h3>${g?`<p><b>${esc2(g.n)}</b></p>${stepHTML(g)}`:`<p>${t('nogoal',{n:GL.length})}</p>`}<button class="ob">${t(g?'g_open':'g_pick')}</button>`;d.querySelector('.ob').onclick=()=>page('next');if(GL.length)w.after(d)}page();setTimeout(()=>page(),0)};
drawPath();drawNow();page();
// ---- the language link keeps the selected skill, the month and the goal ----
const lng=document.querySelector('.top .lng');
if(lng)lng.addEventListener('click',()=>{const n=window.__sel;const L=n&&(n.side==='R'&&n.twin?n.twin:n);const h=new URLSearchParams();if(L&&L.lid)h.set('s',L.lid);if(TT!==TNOW)h.set('t',tlR.value);if(cur)h.set('g',cur);const v=(document.querySelector('.tabs button.on')||{}).dataset;if(v)h.set('v',v.v);const wk=window.__workId&&window.__workId();if(wk)h.set('w',wk);lng.href=lng.getAttribute('href').split('#')[0]+'#'+h});
if(location.hash.length>1){const h=new URLSearchParams(location.hash.slice(1));if(h.get('g')&&GL.find(x=>x.id===h.get('g'))){cur=h.get('g');drawPath();drawNow()}
 if(h.get('t')){tlR.value=h.get('t');tlR.oninput()}const n=h.get('s')&&NODES.find(x=>x.side==='L'&&x.lid===h.get('s'));const v=h.get('v');const b=v&&document.querySelector(`.tabs button[data-v="${v.replace(/\W/g,'')}"]`);if(b)b.click();if(h.get('w'))setTimeout(()=>window.__work&&window.__work(h.get('w')),0);if(n)setTimeout(()=>{if(v==='L'||v==='R')goNode(n);select(n)},300)}
})();
