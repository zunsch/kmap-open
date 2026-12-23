// ================= the person's finished works (kmap/works.py) =================
(function(){
const D=__WORKS__,T=__WORKSTXT__,el=document.getElementById('vw');if(!el)return;
const E=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const src=p=>E(p.split('/').map(encodeURIComponent).join('/'));
const f=(k,o)=>T[k].replace(/\{(\w+)\}/g,(_,x)=>o[x]);
let W=[],G=[],GONE=[];const take=d=>{G=d.groups||[];GONE=(d.works||[]).filter(w=>w.dropped);W=(d.works||[]).filter(w=>!w.dropped)};take(D);const has=k=>W.some(w=>w.kind===k);
const S={kind:has('object')||!has('text')?'object':'text',group:'',own:'',old:false,id:'',top:0};
const css=document.createElement('style');css.textContent=`
#vw .kww{max-width:1180px;margin:0 auto;padding:92px 24px 80px}#vw h2{margin:0 0 4px;font-size:28px}#vw .khint{color:var(--mute);font-size:13px;margin:0 0 18px}
#vw button{font:inherit;cursor:pointer;color:inherit}#vw button:focus-visible{outline:2px solid #7fe3ff;outline-offset:2px}
#vw .kkd{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:14px;max-width:560px}#vw .kkd button{text-align:left;padding:12px 16px;border-radius:12px;border:1px solid var(--line);background:rgba(255,255,255,.03)}#vw .kkd button.on{background:#e8ecf6;color:#0a0f1e}#vw .kkd b{font-size:18px;display:block}#vw .kkd span{font-size:12.5px;opacity:.75}
#vw .kfl{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:12px}#vw .kfl button{padding:6px 13px;border-radius:999px;border:1px solid var(--line);background:none;font-size:13px;color:#c6cfe2}#vw .kfl button.on{border-color:#ffd77a;color:#ffd77a}#vw .kfl i{flex:1}
#vw .kgn{font-size:13px;color:#c6cfe2;margin:0 0 16px;line-height:1.6;max-width:80ch}
#vw .kgd{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:18px}
#vw .kwc{display:flex;flex-direction:column;text-align:left;padding:0;border:1px solid var(--line);border-radius:12px;background:rgba(255,255,255,.03);overflow:hidden}#vw .kwc:hover,#vw .kwr:hover{border-color:#7fe3ff}
#vw .kwc .kim{height:200px;background:#070a13;display:grid;place-items:center;overflow:hidden;width:100%}#vw .kwc img{width:100%;height:200px;object-fit:contain;display:block}
#vw .kwc .kbd{padding:12px 14px 14px;display:flex;flex-direction:column;gap:3px;width:100%;box-sizing:border-box}#vw .ktt{font-size:16px;font-weight:650;line-height:1.3}#vw .kmt{font-size:12.5px;color:var(--mute);line-height:1.5}
#vw .ksc{font-size:13px;color:#ffd77a;margin-top:4px;line-height:1.45}#vw .ksc small{color:var(--mute);font-size:12px}#vw .ksc.no{color:var(--mute)}
#vw .kwr{display:grid;grid-template-columns:104px minmax(0,1fr) minmax(0,210px);gap:16px;width:100%;box-sizing:border-box;text-align:left;padding:14px 16px;border:1px solid var(--line);border-radius:12px;background:rgba(255,255,255,.03);margin-bottom:10px;align-items:start}#vw .kwr time{font-size:13px;color:#c6cfe2;font-variant-numeric:tabular-nums}
#vw .kbar{display:flex;gap:8px;align-items:center;margin-bottom:18px}#vw .kbar button{padding:7px 13px;border-radius:999px;border:1px solid var(--line);background:rgba(255,255,255,.03);font-size:13px}#vw .kbar button:disabled{opacity:.35;cursor:default}#vw .kbar span{margin-left:auto;color:var(--mute);font-size:13px}
#vw .kdt{display:grid;grid-template-columns:minmax(0,1.65fr) minmax(260px,1fr);gap:28px;align-items:start}#vw .kdt.ktx{grid-template-columns:minmax(0,1fr) 270px}#vw .kpic{display:block;width:100%;height:auto;max-height:78vh;object-fit:contain;background:#070a13;border-radius:10px}#vw .kth{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}#vw .kth button{padding:0;border:2px solid transparent;border-radius:8px;overflow:hidden;background:#070a13;width:74px;height:74px}#vw .kth button.on{border-color:#ffd77a}#vw .kth img{width:100%;height:100%;object-fit:cover;display:block}
#vw dl{margin:0;display:grid;grid-template-columns:74px 1fr;gap:9px 12px;font-size:14px;line-height:1.5}#vw dt{color:var(--mute);font-size:13px}#vw dd{margin:0}#vw dd small{display:block;color:var(--mute);font-size:12.5px}#vw dd .ksk{border:1px solid var(--line);background:none;border-radius:999px;padding:2px 10px;margin:0 5px 5px 0;font-size:12.5px}#vw dd .ksk:hover{border-color:#7fe3ff}
#vw h3.kmn{font-size:18px;margin:34px 0 14px}#vw h3{font-size:15px;margin:24px 0 8px}#vw .kab{white-space:pre-wrap;font-size:14.5px;line-height:1.7;max-width:70ch}#vw .kcm{border-left:2px solid #ffd77a;padding:2px 0 2px 14px;margin:0 0 12px;font-size:14px;line-height:1.65;max-width:70ch}#vw .kcm small{display:block;color:var(--mute)}
#vw .kfull{white-space:pre-wrap;overflow-wrap:anywhere;font-size:16.5px;line-height:1.85;max-width:68ch}#vw .kfl.v{margin:0 0 16px}
.wk{margin-top:12px}.wk button{all:unset;cursor:pointer;display:flex;gap:8px;align-items:center;padding:5px 0;font-size:12.5px;width:100%}.wk button:hover{color:#7fe3ff}.wk img{width:34px;height:34px;object-fit:cover;border-radius:5px}.wk small{color:var(--mute);margin-left:auto}
@media(max-width:820px){#vw .kww{padding:120px 16px 90px}#vw .kdt,#vw .kdt.ktx{grid-template-columns:1fr}#vw .kdt.ktx aside{order:-1}#vw .kwr{grid-template-columns:1fr;gap:4px}#vw .kgd{grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px}#vw .kwc .kim,#vw .kwc img{height:140px}}`;document.head.appendChild(css);
const key=w=>w.date||'0000';
const list=()=>W.map((w,i)=>[w,i]).filter(([w])=>w.kind===S.kind&&(!S.group||w.group===S.group)&&(!S.own||(w.own||'?')===S.own)).sort((a,b)=>(!a[0].date-!b[0].date)||(key(a[0])<key(b[0])?1:key(a[0])>key(b[0])?-1:0)*(S.old?-1:1)||a[1]-b[1]).map(x=>x[0]).sort((a,b)=>a.minor-b.minor);
const own=w=>w.own==='own'?(w.kind==='text'?T.own_t:T.own):w.own==='co'?T.co:w.own==='ai'?T.ai:T.own_;
const len=w=>{const t=w.texts[0];return t?f(/[\u3400-\u9fff]/.test(t.t.slice(0,400))?'words':'words_en',{n:t.n.toLocaleString('en')}):''};
const score=w=>w.scores.length?`<div class="ksc">${E(w.scores[0].v)} <small>${E(w.scores[0].by)}</small></div>`:`<div class="ksc no">${T.noscore}</div>`;
function grid(){const L=list(),A=W.filter(w=>w.kind===S.kind),gs=G.filter(g=>A.some(w=>w.group===g.id)),os=['own','co','ai','?'].filter(o=>A.some(w=>(w.own||'?')===o)),on=(a,b)=>a===b?'on" aria-pressed="true':'" aria-pressed="false';
 const g=G.find(x=>x.id===S.group);
 let h=`<h2>${T.h}</h2><p class="khint">${T.hint}</p>`;
 if(!W.length)return h+`<p class="kgn">${T.empty}</p>`;
 h+=`<div class="kkd">${['object','text'].map(k=>`<button data-k="${k}" class="${on(S.kind,k)}"><b>${T[k]} ${W.filter(w=>w.kind===k).length}</b><span>${T[k+'_s']}</span></button>`).join('')}</div>`;
 if(!A.length)return h+`<p class="kgn">${T.empty_k}</p>`;
 h+=`<div class="kfl">${gs.length>1?`<button data-g="" class="${on(S.group,'')}">${T.all} ${A.length}</button>`+gs.map(x=>`<button data-g="${E(x.id)}" class="${on(S.group,x.id)}">${E(x.name)} ${A.filter(w=>w.group===x.id).length}</button>`).join(''):''}<i></i>${os.length>1?os.map(o=>`<button data-o="${o}" class="${on(S.own,o)}">${o==='own'?(S.kind==='text'?T.own_t:T.own):T[o==='?'?'own_':o]}</button>`).join(''):''}<button data-s="1">${S.old?T.old:T.new}</button></div>`;
 if(g&&g.note)h+=`<p class="kgn">${E(g.note)}</p>`;
 const show=L=>S.kind==='object'?`<div class="kgd">${L.map(w=>`<button class="kwc" data-w="${E(w.id)}"><span class="kim">${w.images[0]?`<img loading="lazy" alt="" src="${src(w.images[0])}">`:''}</span><span class="kbd"><span class="ktt">${E(w.title)}</span><span class="kmt">${E(w.date||T.nodate)}${w.form?' · '+E(w.form):''}</span><span class="kmt">${E([w.material,w.size].filter(Boolean).join(' · '))}</span>${score(w)}</span></button>`).join('')}</div>`
  :L.map(w=>`<button class="kwr" data-w="${E(w.id)}"><time>${E(w.date||T.nodate)}</time><span><span class="ktt">${E(w.title)}</span><br><span class="kmt">${E([w.form,len(w),own(w),w.made_for].filter(Boolean).join(' · '))}</span></span>${score(w)}</button>`).join('');
 const M=L.filter(w=>!w.minor),m=L.filter(w=>w.minor);return h+show(M)+(m.length?`<h3 class="kmn">${T.minor} ${m.length}</h3>`+show(m):'')}
function one(w){const L=list(),i=L.indexOf(w),tx=w.kind==='text',row=(k,v)=>`<dt>${T[k]}</dt><dd>${v||`<small style="display:inline">${T.none}</small>`}</dd>`;
 const meta=`<dl>${row('k_date',E(w.date||T.nodate)+(w.date_note?`<small>${E(w.date_note)}</small>`:''))}${row('k_form',E(w.form))}${tx?row('k_words',len(w)):row('k_material',E(w.material))+row('k_size',E(w.size))}${row('k_score',w.scores.length?w.scores.map(s=>`${E(s.v)}<small>${E(s.by)}</small>`).join(''):T.noscore)}${row('k_own',own(w))}${w.made_for?row('k_for',E(w.made_for)):''}${w.skills.length?row('k_skill',w.skills.map(s=>`<button class="ksk" data-sk="${E(s)}">${E(s.replace(/#\d+$/,''))}</button>`).join('')):''}</dl>`;
 const more=(w.about?`<h3>${T.about}</h3><div class="kab">${E(w.about)}</div>`:'')+(w.note?`<p class="khint" style="margin-top:14px">${E(w.note)}</p>`:'')+(w.comments.length?`<h3>${T.comments}</h3>`+w.comments.map(c=>`<div class="kcm">${E(c.text)}<small>${E(c.by)}</small></div>`).join(''):'');
 const full=w.texts.length?`${tx?'':`<h3>${T.full}</h3>`}${w.texts.length>1?`<div class="kfl v">${w.texts.map((t,k)=>`<button data-t="${k}" class="${k?'':'on'}">${E(t.name||k+1)}</button>`).join('')}</div>`:''}<div class="kfull">${E(w.texts[0].t)}</div>`:'';
 return `<div class="kbar"><button data-b="1">${T.back}</button><button data-n="-1" ${i<1?'disabled':''}>${T.prev}</button><button data-n="1" ${i<0||i>L.length-2?'disabled':''}>${T.next}</button><span>${i<0?'':f('of',{i:i+1,n:L.length})}</span></div><h2 style="margin-bottom:18px">${E(w.title)}</h2>`+
  (tx?`<div class="kdt ktx"><div>${full}</div><aside>${meta}${more}</aside></div>`:`<div class="kdt"><div>${w.images[0]?`<img class="kpic" alt="${E(w.title)}" src="${src(w.images[0])}">`:''}${w.images.length>1?`<div class="kth">${w.images.map((x,k)=>`<button data-p="${k}" class="${k?'':'on'}" aria-label="${k+1}"><img loading="lazy" alt="" src="${src(x)}"></button>`).join('')}</div>`:''}${full}</div><aside>${meta}${more}</aside></div>`)}
function draw(top){const w=W.find(x=>x.id===S.id);el.innerHTML=`<div class="kww">${w?one(w):grid()}</div>`;el.scrollTop=top||0
 const on=(q,fn)=>el.querySelectorAll(q).forEach(b=>b.onclick=()=>fn(b));
 on('[data-k]',b=>{S.kind=b.dataset.k;S.group=S.own='';draw()});on('[data-g]',b=>{S.group=b.dataset.g;draw()});on('[data-o]',b=>{S.own=S.own===b.dataset.o?'':b.dataset.o;draw()});on('[data-s]',()=>{S.old=!S.old;draw()});
 on('[data-w]',b=>{S.top=el.scrollTop;S.id=b.dataset.w;draw()});on('[data-b]',back);on('[data-n]',b=>step(+b.dataset.n));
 on('[data-p]',b=>{el.querySelector('.kpic').src=b.querySelector('img').src;el.querySelectorAll('[data-p]').forEach(x=>x.classList.toggle('on',x===b))});
 on('[data-t]',b=>{el.querySelector('.kfull').textContent=w.texts[+b.dataset.t].t;el.querySelectorAll('[data-t]').forEach(x=>x.classList.toggle('on',x===b))});
 on('[data-sk]',b=>{const n=byName.get(b.dataset.sk);if(!n)return;document.querySelector('.tabs button[data-v=L]').click();setTimeout(()=>{goNode(n);select(n)},60)});
 if(window.__worksDrawn)window.__worksDrawn(w)}
const back=()=>{const i=S.id;S.id='';draw(S.top);const b=[...el.querySelectorAll('[data-w]')].find(x=>x.dataset.w===i);if(b)b.focus({preventScroll:true})};
const step=d=>{const L=list(),w=L[L.findIndex(x=>x.id===S.id)+d];if(w){S.id=w.id;draw()}};
window.drawW=()=>{if(!window.__kapBusy)draw(S.id?0:S.top)};
// for the desktop app (workedit.js): it adds its buttons after each drawing
window.__wx={name:k=>T[k],S,el,E,src,css,own,get W(){return W},get G(){return G},get GONE(){return GONE},set:d=>{take(d);if(S.id&&!W.some(w=>w.id===S.id))S.id='';if(S.group&&!G.some(g=>g.id===S.group))S.group=''},draw,back};
window.__work=id=>{const w=W.find(x=>x.id===id);if(!w)return;S.kind=w.kind;S.group=S.own='';S.id=id;document.querySelector('.tabs button[data-v=vw]').click()};
window.__workId=()=>el.hidden?'':S.id;
addEventListener('keydown',e=>{if(el.hidden||!S.id||window.__kapBusy||e.ctrlKey||e.metaKey||e.altKey||/INPUT|TEXTAREA|SELECT/.test(e.target.tagName))return;if(e.key==='Escape')back();else if(e.key==='ArrowLeft')step(-1);else if(e.key==='ArrowRight')step(1)});
// on a skill's card: the works that use it
const _s=select;window.select=select=function(n){_s(n);if(!n||n.kind!=='leaf')return;const L=W.filter(w=>w.skills.includes(n.n)).sort((a,b)=>key(a)<key(b)?1:-1),raw=info.querySelector('.gc-raw');if(!L.length||!raw)return;
 const d=document.createElement('div');d.className='wk';const put=k=>{d.innerHTML=`<div class="gc-sec">${T.in_card} <small>${L.length}</small></div>`+L.slice(0,k).map(w=>`<button data-w="${E(w.id)}">${w.images[0]?`<img alt="" src="${src(w.images[0])}">`:''}<span>${E(w.title)}</span><small>${E(w.date)}</small></button>`).join('')+(L.length>k?`<button data-m="1">${f('more',{n:L.length-k})}</button>`:'');
  d.querySelectorAll('[data-w]').forEach(b=>b.onclick=()=>window.__work(b.dataset.w));const m=d.querySelector('[data-m]');if(m)m.onclick=()=>put(L.length)};put(4);raw.before(d)};
})();
