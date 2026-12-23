// ===== 我是谁 / 研究力：角色面板、进场动画、统一配色 =====
(function(){
const css=document.createElement('style');css.textContent=`
#vi,#vr{background:radial-gradient(1100px 560px at 15% -8%,rgba(246,174,53,.075),transparent 60%),radial-gradient(900px 620px at 105% 12%,rgba(110,140,210,.11),transparent 62%),radial-gradient(800px 500px at 50% 110%,rgba(80,100,160,.08),transparent 60%),#05070d}
#vi .card,#vr .card{background:linear-gradient(180deg,rgba(26,32,48,.86),rgba(12,16,26,.86));border:1px solid rgba(160,180,220,.13);box-shadow:0 14px 34px rgba(0,0,0,.38),inset 0 1px 0 rgba(255,255,255,.05);transition:border-color .25s,box-shadow .25s}
#vi .card:hover,#vr .card:hover{border-color:rgba(246,174,53,.32);box-shadow:0 16px 40px rgba(0,0,0,.45),0 0 0 1px rgba(246,174,53,.08),inset 0 1px 0 rgba(255,255,255,.06)}
#vi .card>h3,#vr .card>h3{position:relative;padding-left:12px}
#vi .card>h3::before,#vr .card>h3::before{content:'';position:absolute;left:0;top:.18em;bottom:.18em;width:3px;border-radius:2px;background:linear-gradient(#ffe08a,#f6ae35);box-shadow:0 0 8px rgba(246,174,53,.6)}
.rvo{opacity:0;transform:translateY(24px)}.rvo.in{opacity:1;transform:none;transition:opacity .6s ease,transform .7s cubic-bezier(.2,.8,.2,1)}
.ib i,.q i,.pbar i{transition:width 1.1s cubic-bezier(.2,.8,.2,1)}
.card.cc>.tl,.card.cc>.cl,.card.cc>.lvrow,.card.cc>.lvrow+.ib,.card.cc>.dist,.card.cc>.dist+.nt{display:none}
.pbar i:nth-child(4n+1){background:#f6ae35!important}.pbar i:nth-child(4n+2){background:#8eaee0!important}.pbar i:nth-child(4n+3){background:#d3ddef!important}.pbar i:nth-child(4n){background:#5b74b0!important}
#vr .big b{background:linear-gradient(180deg,#fff3cc,#f6ae35);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 0 18px rgba(246,174,53,.35))}
.hero{position:relative;display:grid;grid-template-columns:150px minmax(0,1fr) 440px;gap:22px;align-items:center;padding:22px 26px;margin:6px 0 18px;border-radius:22px;overflow:hidden;
 background:radial-gradient(500px 260px at 12% 50%,rgba(246,174,53,.16),transparent 70%),linear-gradient(135deg,rgba(30,38,58,.92),rgba(10,13,22,.92));border:1px solid rgba(246,174,53,.28);box-shadow:0 20px 50px rgba(0,0,0,.5),inset 0 1px 0 rgba(255,255,255,.07)}
.hero::after{content:'';position:absolute;inset:0;background:linear-gradient(110deg,transparent 35%,rgba(255,240,200,.07) 50%,transparent 65%);transform:translateX(-100%);animation:hsh 5.5s ease-in-out 1s infinite;pointer-events:none}
@keyframes hsh{0%{transform:translateX(-100%)}40%,100%{transform:translateX(100%)}}
.hx{position:relative;width:150px;height:150px}.hx svg{width:100%;height:100%;overflow:visible}
.hx .spin{transform-origin:75px 75px;animation:hsp 24s linear infinite}.hx .spin2{transform-origin:75px 75px;animation:hsp 40s linear infinite reverse}
@keyframes hsp{to{transform:rotate(360deg)}}
.hx .lv{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;pointer-events:none}
.hx .lv small{font-size:11px;letter-spacing:.2em;color:#c9b483}.hx .lv b{font-size:44px;line-height:1;font-weight:800;background:linear-gradient(180deg,#fff6d8,#f6ae35);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 0 12px rgba(246,174,53,.45))}
.hi .k{font-size:11px;letter-spacing:.18em;color:#9aa6c4}.hi h1{margin:2px 0 4px;font-size:34px;font-weight:800;letter-spacing:.04em;background:linear-gradient(90deg,#fff1c8,#f6ae35 70%);-webkit-background-clip:text;background-clip:text;color:transparent}
.hi .sub{display:flex;flex-wrap:wrap;gap:8px;margin:6px 0 12px}.hi .sub span{font-size:12px;padding:4px 10px;border-radius:999px;border:1px solid rgba(160,180,220,.22);color:#cfd8ea;background:rgba(255,255,255,.03)}.hi .sub span b{color:#fff;font-weight:700}
.xp{height:8px;border-radius:5px;background:rgba(255,255,255,.07);overflow:hidden;margin:4px 0 6px}.xp i{display:block;height:100%;width:0;border-radius:5px;background:linear-gradient(90deg,#8eaee0,#f6ae35);box-shadow:0 0 10px rgba(246,174,53,.6);transition:width 1.3s cubic-bezier(.2,.8,.2,1) .3s}
.xpl{display:flex;justify-content:space-between;font-size:11.5px;color:#9aa6c4}
.pips{display:flex;gap:14px;margin-top:12px;align-items:flex-end}.pips div{display:flex;flex-direction:column;align-items:center;gap:3px;font-size:11px;color:#9aa6c4}.pips i{width:30px;border-radius:6px 6px 2px 2px;transform-origin:bottom;transform:scaleY(0);transition:transform .9s cubic-bezier(.2,.8,.2,1)}.pips b{font-size:13px;color:#e8edf7}
.hero.in .pips i{transform:scaleY(1)}
.rad{width:440px;height:250px;overflow:visible}.rad .poly{transform-origin:150px 125px;transform:scale(0);transition:transform 1.2s cubic-bezier(.2,.9,.25,1.1) .25s}.hero.in .rad .poly{transform:scale(1)}
.rad text{font-size:11px;fill:#b7c1d6}.rad text.v{fill:#f6c766;font-weight:700;font-size:10.5px}

.pyear{position:relative;padding-left:22px}.pyear::before{content:'';position:absolute;left:8px;top:14px;bottom:14px;width:2px;background:linear-gradient(#f6ae35,#5b74b0 60%,rgba(91,116,176,.3))}
.pyear>div{position:relative}.pyear>div::before{content:'';position:absolute;left:-19px;top:50%;width:10px;height:10px;margin-top:-5px;border-radius:50%;background:#0b1020;border:2px solid #5b74b0}
.pyear>div.on::before{background:#f6ae35;border-color:#ffe08a;box-shadow:0 0 0 4px rgba(246,174,53,.18),0 0 12px rgba(246,174,53,.8)}.pyear>div b{color:#f6c766}
.rhero{position:relative;display:grid;grid-template-columns:auto minmax(0,1fr);gap:28px;align-items:center;padding:22px 26px;margin:0 0 18px;border-radius:22px;overflow:hidden;background:radial-gradient(420px 220px at 8% 50%,rgba(246,174,53,.16),transparent 70%),linear-gradient(135deg,rgba(30,38,58,.92),rgba(10,13,22,.92));border:1px solid rgba(246,174,53,.28);box-shadow:0 20px 50px rgba(0,0,0,.5),inset 0 1px 0 rgba(255,255,255,.07)}
.rhero .rp{display:flex;flex-direction:column;align-items:center}.rhero .rp small{font-size:11px;letter-spacing:.2em;color:#c9b483}.rhero .rp b{font-size:58px;line-height:1.05;font-weight:800;background:linear-gradient(180deg,#fff6d8,#f6ae35);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 0 14px rgba(246,174,53,.45))}.rhero .rp span{font-size:12px;color:#9aa6c4}
.rhero .k{font-size:11px;letter-spacing:.18em;color:#9aa6c4;margin-bottom:10px}
.road{position:relative;display:flex;justify-content:space-between;align-items:flex-start;padding-top:6px}
.road::before{content:'';position:absolute;left:22px;right:22px;top:24px;height:3px;border-radius:2px;background:rgba(255,255,255,.08)}
.road .fill{position:absolute;left:22px;top:24px;height:3px;border-radius:2px;width:0;background:linear-gradient(90deg,#8eaee0,#f6ae35);box-shadow:0 0 10px rgba(246,174,53,.6);transition:width 1.6s cubic-bezier(.2,.8,.2,1) .3s}
.road .st{position:relative;z-index:1;display:flex;flex-direction:column;align-items:center;gap:6px;width:20%;text-align:center;opacity:.35;transform:translateY(8px);transition:opacity .5s,transform .5s}
.rhero.in .road .st{opacity:1;transform:none}
.road .st i{width:38px;height:38px;border-radius:50%;display:grid;place-items:center;font-style:normal;font-size:12px;font-weight:800;color:#dfe7f5;background:#0e1424;border:2px solid #5b74b0}
.road .st.now i{color:#1a0d06;background:linear-gradient(180deg,#ffe08a,#f6ae35);border-color:#fff1c8;box-shadow:0 0 16px rgba(246,174,53,.7)}
.road .st.end i{border-color:#f6ae35;color:#f6c766}
.road .st span{font-size:12px;color:#cfd8ea}.road .st small{font-size:10.5px;color:#8f9ab2}

#vi .ach{padding:12px 14px;margin:8px 0;border:1px solid rgba(160,180,220,.12);border-radius:14px;background:linear-gradient(90deg,rgba(110,140,210,.07),transparent 65%);transition:transform .2s,border-color .2s}
#vi .ach:hover{transform:translateX(3px);border-color:rgba(246,174,53,.35)}
#vi .ach:first-of-type{border-color:rgba(246,174,53,.45);background:linear-gradient(90deg,rgba(246,174,53,.17),transparent 70%)}
#vi .ach .al{display:grid;place-items:center;width:54px;height:60px;clip-path:polygon(50% 0,100% 25%,100% 75%,50% 100%,0 75%,0 25%);background:linear-gradient(#34405f,#111728);color:#cfd8ea;letter-spacing:.05em}
#vi .ach:first-of-type .al{background:linear-gradient(#ffe08a,#f6ae35);color:#1a0d06}
#vi .ach:first-of-type b{color:#ffe9b0;text-shadow:0 0 12px rgba(246,174,53,.45)}
#vi .card.in .ach,#vi .card.in .sp,#vi .card.in .wg>div{animation:rowIn .55s both}
#vi .card.in .ach:nth-of-type(2),#vi .card.in .sp:nth-of-type(2),#vi .card.in .wg>div:nth-child(2){animation-delay:.12s}#vi .card.in .ach:nth-of-type(3),#vi .card.in .sp:nth-of-type(3),#vi .card.in .wg>div:nth-child(3){animation-delay:.24s}#vi .card.in .sp:nth-of-type(4),#vi .card.in .wg>div:nth-child(4){animation-delay:.36s}#vi .card.in .sp:nth-of-type(n+5),#vi .card.in .wg>div:nth-child(n+5){animation-delay:.48s}
@keyframes rowIn{from{opacity:0;transform:translateX(-14px)}}
#vi .spl i{background:radial-gradient(#fff6d8,#f6ae35)!important;box-shadow:0 0 0 4px rgba(246,174,53,.18),0 0 14px rgba(246,174,53,.8)!important}
#vi .wg>div{border-radius:14px;border:1px solid rgba(160,180,220,.14);background:linear-gradient(180deg,rgba(30,38,58,.7),rgba(14,18,30,.7));transition:transform .2s,border-color .2s}#vi .wg>div:hover{transform:translateY(-3px);border-color:rgba(246,174,53,.4)}
#vi .claim{border-left:3px solid #f6ae35;padding-left:12px}
@media(max-width:900px){.hero{grid-template-columns:1fr;justify-items:center;text-align:center}.hi .sub,.pips{justify-content:center}}
`;document.head.appendChild(css);

let T0=0;const live=()=>performance.now()-T0<1600;
const cu=(el)=>{const to=+el.dataset.cu,dec=+(el.dataset.d||0),t0=performance.now(),D=1100;(function f(){const k=Math.min(1,(performance.now()-t0)/D),e=1-Math.pow(1-k,3);el.textContent=(to*e).toFixed(dec);if(k<1)requestAnimationFrame(f)})()};
function growBars(root){root.querySelectorAll('.ib i,.q i,.pbar i').forEach(i=>{const w=i.style.width;if(!w)return;i.style.transition='none';i.style.width='0';void i.offsetWidth;i.style.transition='';requestAnimationFrame(()=>i.style.width=w)})}
const io=new IntersectionObserver(es=>es.forEach(e=>{if(!e.isIntersecting)return;const c=e.target;io.unobserve(c);setTimeout(()=>{c.classList.add('in');growBars(c);c.querySelectorAll('[data-cu]').forEach(cu)},+(c.dataset.dl||0))}),{threshold:.08});
function prep(root){if(!live())return;let k=0;root.querySelectorAll('.card,.hero').forEach(c=>{if(c._rv)return;c._rv=1;c.classList.add('rvo');c.dataset.dl=Math.min(k++,6)*90;io.observe(c)})}

function radar(attrs){const N=attrs.length,cx=150,cy=125,R=88;const P=(i,r)=>{const a=-Math.PI/2+i*2*Math.PI/N;return [cx+Math.cos(a)*r,cy+Math.sin(a)*r]};
 let g='';for(let k=1;k<=5;k++)g+=`<polygon points="${attrs.map((_,i)=>P(i,R*k/5).join(',')).join(' ')}" fill="none" stroke="rgba(160,180,220,${k===5?.25:.1})"/>`;
 attrs.forEach((_,i)=>{const [x,y]=P(i,R);g+=`<line x1="${cx}" y1="${cy}" x2="${x}" y2="${y}" stroke="rgba(160,180,220,.1)"/>`});
 const pts=attrs.map(([n,v],i)=>P(i,R*Math.max(.04,v/5)));
 g+=`<g class="poly"><polygon points="${pts.map(p=>p.join(',')).join(' ')}" fill="url(#rg)" stroke="#f6ae35" stroke-width="1.6" style="filter:drop-shadow(0 0 6px rgba(246,174,53,.55))"/>${pts.map(([x,y],i)=>`<circle cx="${x}" cy="${y}" r="3" fill="${gcolV(attrs[i][1])}"/>`).join('')}</g>`;
 attrs.forEach(([n,v],i)=>{const [x,y]=P(i,R+20);const anc=Math.abs(x-cx)<8?'middle':x>cx?'start':'end';g+=`<text x="${x}" y="${y}" text-anchor="${anc}" dominant-baseline="middle">${esc(n)} <tspan class="v">${v.toFixed(1)}</tspan></text>`});
 return `<svg class="rad" viewBox="-70 0 440 250"><defs><radialGradient id="rg"><stop offset="0" stop-color="#f6ae35" stop-opacity=".05"/><stop offset="1" stop-color="#f6ae35" stop-opacity=".32"/></radialGradient></defs>${g}</svg>`}

function hero(){const el=document.getElementById('idtop');if(!el||typeof idState!=='function')return;const S=idState(TT),L=S.ST,C=S.main;
 const hb=[...document.querySelectorAll('#archHud b')].map(b=>b.textContent.trim());const m1=hb[0]?[0,hb[0]]:null,m2=hb[1]?[0,hb[1]]:null;
 const core=m1?m1[1]:(C?C.p.cls:'未定');const maxD=Math.max(1,...['A','B','C','D','E'].map(g=>L.dist[g]||0));
 const hex=(r,o)=>{let p=[];for(let i=0;i<6;i++){const a=Math.PI/6+i*Math.PI/3;p.push((75+Math.cos(a)*r).toFixed(1)+','+(75+Math.sin(a)*r).toFixed(1))}return `<polygon points="${p.join(' ')}" ${o}/>`};
 const ring=2*Math.PI*58,xp=(L.xp%10)/10;
 const h=`<section class="hero"><div class="hx"><svg viewBox="0 0 150 150">
  <defs><linearGradient id="hg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a3350"/><stop offset="1" stop-color="#0c1020"/></linearGradient></defs>
  <g class="spin2">${hex(72,'fill="none" stroke="rgba(246,174,53,.25)" stroke-dasharray="3 6"')}</g>
  ${hex(64,'fill="url(#hg)" stroke="rgba(246,174,53,.55)" stroke-width="1.5"')}
  <circle cx="75" cy="75" r="58" fill="none" stroke="rgba(255,255,255,.07)" stroke-width="4"/>
  <circle class="xr" cx="75" cy="75" r="58" fill="none" stroke="#f6ae35" stroke-width="4" stroke-linecap="round" transform="rotate(-90 75 75)" stroke-dasharray="${ring}" stroke-dashoffset="${ring}" style="transition:stroke-dashoffset 1.4s cubic-bezier(.2,.8,.2,1) .35s;filter:drop-shadow(0 0 5px rgba(246,174,53,.8))" data-off="${ring*(1-xp)}"/>
  <g class="spin">${[0,1,2].map(i=>{const a=i*2*Math.PI/3;return `<circle cx="${75+Math.cos(a)*68}" cy="${75+Math.sin(a)*68}" r="2" fill="#ffe08a"/>`}).join('')}</g></svg>
  <div class="lv"><small>${TX('lv_k')}</small><b data-cu="${L.lv}">${L.lv}</b></div></div>
 <div class="hi"><div class="k">${TX('class_k')}</div><h1>${esc(core)}</h1>
  <div class="sub">${m2?`<span>当期主修 <b>${esc(m2[1])}</b></span>`:''}${C?`<span>作品方向 <b>${esc(C.p.cls)}</b></span>`:''}${S.sub?`<span>第二作品方向 <b>${esc(S.sub.p.cls)}</b></span>`:''}${S.title?`<span>称号 <b>${esc((KD.titleFix||{})[S.title]||S.title)}</b></span>`:''}</div>
  <div class="xpl"><span>经验 <b style="color:#fff" data-cu="${L.xp}">${L.xp}</b> · 下一级还差 ${10-L.xp%10}</span><span>阶位 ${L.rank} · 点亮 ${L.lit}/${L.tot}</span></div><div class="xp"><i data-w="${xp*100}"></i></div>
  <div class="pips">${['A','B','C','D','E'].map(g=>`<div><i style="height:${Math.max(4,(L.dist[g]||0)/maxD*46)}px;background:${GC[g]};box-shadow:0 0 10px ${GC[g]}66"></i><b>${L.dist[g]||0}</b>${g}</div>`).join('')}</div></div>
 ${radar(L.attrs)}</section>`;
 el.insertAdjacentHTML('afterbegin',h);const H=el.querySelector('.hero');
 const fin=()=>{H.classList.add('in');const x=H.querySelector('.xr');x.style.strokeDashoffset=x.dataset.off;const i=H.querySelector('.xp i');i.style.width=i.dataset.w+'%'};
 if(live()){H._rv=1;H.classList.add('rvo');io.observe(H);const o=new MutationObserver(()=>{if(H.classList.contains('in')){fin();o.disconnect()}});o.observe(H,{attributes:true})}else{H.querySelectorAll('[data-cu]').forEach(e=>e.textContent=e.dataset.cu);requestAnimationFrame(fin)}}


function rhero(){const box=document.getElementById('planBox');if(!box)return;const old=document.querySelector('#vr .rhero');if(old)old.remove();
 const rows=[...document.querySelectorAll('#vr .pyear>div')].map(d=>({n:d.querySelector('span').textContent,lv:+(d.querySelector('b').textContent.replace(/\D/g,'')),on:d.classList.contains('on'),s:(d.querySelector('small')||{}).textContent||''}));
 const pts=(document.querySelector('#vr .big b')||{}).textContent||'?';let now=null;try{now=levelAt(TNOW).lv}catch(e){}
 if(!rows.length)return;const last=rows[rows.length-1].lv;const k=Math.max(0,rows.findIndex(r=>r.on));
 const h=`<section class="rhero"><div class="rp"><small>今日研究点</small><b data-cu="${pts}">${pts}</b><span>按"今天"的输入</span></div>
 <div><div class="k">一年后的路线 · ${now!=null?`现在 Lv ${now} → `:''}一年后 Lv ${last}</div><div class="road"><div class="fill"></div>${rows.map((r,i)=>`<div class="st ${i===k?'now':''} ${i===rows.length-1?'end':''}" style="transition-delay:${.25+i*.18}s"><i>${r.lv}</i><span>${esc(r.n)}</span><small>${esc(r.s.split('·')[0])}</small></div>`).join('')}</div></div></section>`;
 box.insertAdjacentHTML('beforebegin',h);const H=document.querySelector('#vr .rhero');const f=H.querySelector('.fill');
 const fin=()=>{H.classList.add('in');f.style.width=`calc((100% - 44px) * ${rows.length>1?k/(rows.length-1):0})`};
 if(live()){H._rv=1;H.classList.add('rvo');io.observe(H);const o=new MutationObserver(()=>{if(H.classList.contains('in')){fin();o.disconnect()}});o.observe(H,{attributes:true})}else{H.querySelectorAll('[data-cu]').forEach(e=>e.textContent=e.dataset.cu);H.classList.add('in');f.style.transition='none';fin()}}

function exCard(){const el=document.getElementById('idtop');if(!el||!KD.idt||!KD.idt.ex)return;const T7=TT.slice(0,7);const Q={};
 const ALLQ=[...new Set(KD.idt.ex.map(([m])=>m.slice(0,4)+'-Q'+(Math.floor((+m.slice(5)-1)/3)+1)))].sort();KD.idt.ex.forEach(([m,n,dn,st,ai,self])=>{if(m>T7)return;const q=m.slice(0,4)+'-Q'+(Math.floor((+m.slice(5)-1)/3)+1);const o=Q[q]||(Q[q]={n:0,dn:0,st:0,ai:0,self:0});o.n+=n;o.dn+=dn;o.st+=st;o.ai+=ai;o.self+=self});
 const ks=Object.keys(Q).sort();if(!ks.length)return;const NQ=ALLQ.length;const W=Math.max(560,NQ*54),H=150,bw=Math.min(36,(W-40)/NQ-10);let svg='';
 ks.forEach((k,i)=>{const o=Q[k],x=30+ALLQ.indexOf(k)*((W-40)/NQ);const sr=o.self/o.n,ar=o.ai/o.n;const h1=sr*90,h2=ar*90;
  svg+=`<rect x="${x}" y="${110-h1}" width="${bw/2-1}" height="${h1}" rx="2" fill="#8eaee0"><title>${k} 自己学 ${Math.round(sr*100)}%</title></rect><rect x="${x+bw/2}" y="${110-h2}" width="${bw/2-1}" height="${h2}" rx="2" fill="#e07a6e"><title>${k} 交给 AI ${Math.round(ar*100)}%</title></rect>`;
  if(o.dn||o.st)svg+=`<text x="${x+bw/2}" y="${104-Math.max(h1,h2)}" text-anchor="middle" font-size="9.5" fill="#f6c766">${o.dn}✓${o.st?' '+o.st+'✗':''}</text>`;
  svg+=`<text x="${x+bw/2}" y="126" text-anchor="middle" font-size="9.5" fill="#8a93a8">${k.slice(2).replace('-',' ')}</text><text x="${x+bw/2}" y="140" text-anchor="middle" font-size="9" fill="#5f6c8c">${o.n}</text>`});
 const h=`<section class="card exq"><h3>学习与执行 <small>按季度，到 ${T7}；只算你自己参与的记录</small></h3><div style="overflow-x:auto"><svg viewBox="0 0 ${W} ${H}" style="width:100%;min-width:${W}px">${svg}</svg></div>
 <p class="nt"><span style="color:#8eaee0">■</span> 这一季记录里自己学（不是让 AI 代做）的比例　<span style="color:#e07a6e">■</span> 交给 AI 代写、代答的比例　<span style="color:#f6c766">✓✗</span> 记下"做完"和"卡住、放弃"的次数　${TX('ex_note')}</p></section>`;
 const hero=el.querySelector('.hero');(hero||el.firstChild)&&(hero?hero.insertAdjacentHTML('afterend',h):el.insertAdjacentHTML('afterbegin',h))}

function fullRadar(){const el=document.getElementById('idtop');if(!el)return;const t=TT;
 const LF=NODES.filter(n=>n.side==='L'&&n.kind==='leaf'&&n.parent);const B=new Map();LF.forEach(n=>{const p=n.parent;if(!B.has(p))B.set(p,[]);B.get(p).push(n)});
 const arr=[...B.entries()].map(([p,ls])=>{const v=ls.map(n=>GV(abilAt(n,t))).filter(x=>x>0).sort((a,b)=>b-a);const top=v.slice(0,3);return {p,reg:ls[0].reg,n:ls.length,lit:v.length,val:top.length?top.reduce((a,b)=>a+b,0)/top.length:0}});
 arr.sort((a,b)=>(a.reg??99)-(b.reg??99)||b.val-a.val);const N=arr.length;if(!N)return;
 const W=760,H=760,cx=W/2,cy=H/2,R0=70,R1=270;const ang=i=>-Math.PI/2+i*2*Math.PI/N;let g='';
 [1,2,3,4,5].forEach(k=>{g+=`<circle cx="${cx}" cy="${cy}" r="${R0+(R1-R0)*k/5}" fill="none" stroke="rgba(160,180,220,${k===5?.22:.08})"/>`;g+=`<text x="${cx+3}" y="${cy-(R0+(R1-R0)*k/5)+11}" font-size="9" fill="#5f6c8c">${'EDCBA'[k-1]}</text>`});
 let lastReg=null,regStart=0;const regs=[];arr.forEach((a,i)=>{if(a.reg!==lastReg){if(lastReg!==null)regs.push([lastReg,regStart,i-1]);lastReg=a.reg;regStart=i}});regs.push([lastReg,regStart,N-1]);
 const RN=(window.REGIONS||[]).map(r=>r[0]);
 regs.forEach(([r,a,b])=>{const a0=ang(a-.5),a1=ang(b+.5),rr=R1+16;const large=(a1-a0)>Math.PI?1:0;const col=(window.RC&&RC[r])?'#'+RC[r].getHexString():'#8a93a8';
  g+=`<path d="M ${cx+Math.cos(a0)*rr} ${cy+Math.sin(a0)*rr} A ${rr} ${rr} 0 ${large} 1 ${cx+Math.cos(a1)*rr} ${cy+Math.sin(a1)*rr}" fill="none" stroke="${col}" stroke-width="3" opacity=".7"/>`;
  const am=ang((a+b)/2),lr=R1+92;g+=`<text x="${cx+Math.cos(am)*lr}" y="${cy+Math.sin(am)*lr}" font-size="12.5" font-weight="700" fill="#eef1f6" text-anchor="middle" dominant-baseline="middle">${esc(RN[r]||'其他')}</text>`});
 arr.forEach((a,i)=>{const th=ang(i),w=Math.PI*2/N*.36;const r=a.val?R0+(R1-R0)*a.val/5:R0;const gv=Math.round(a.val);const col=a.val?GC['FEDCBA'[Math.max(1,Math.min(5,gv))]]:'#2a3142';
  const p=(rad,tt)=>`${cx+Math.cos(tt)*rad} ${cy+Math.sin(tt)*rad}`;
  g+=`<path class="rb" style="animation-delay:${i*12}ms" d="M ${p(R0,th-w)} L ${p(r,th-w)} A ${r} ${r} 0 0 1 ${p(r,th+w)} L ${p(R0,th+w)} Z" fill="${col}" opacity="${a.val?.92:.5}"><title>${a.p.n}：${a.lit}/${a.n} 点亮，最好三项平均 ${a.val.toFixed(1)}</title></path>`;
  if(!a.lit)g+=`<circle cx="${cx+Math.cos(th)*(R0+8)}" cy="${cy+Math.sin(th)*(R0+8)}" r="2" fill="none" stroke="#5f6c8c"/>`;
  const lr=R1+26,deg=th*180/Math.PI,flip=Math.cos(th)<0;g+=`<text transform="translate(${cx+Math.cos(th)*lr},${cy+Math.sin(th)*lr}) rotate(${flip?deg+180:deg})" font-size="9.5" fill="${a.lit?'#c4cede':'#5f6c8c'}" text-anchor="${flip?'end':'start'}" dominant-baseline="middle">${esc(a.p.n.length>7?a.p.n.slice(0,7)+'…':a.p.n)}</text>`});
 const lit=arr.filter(a=>a.lit).length;
 const h=`<section class="card fr"><h3>全学科雷达 <small>${N} 个分支，到 ${t.slice(0,7)}；点亮 ${lit} 个</small></h3><style>.fr .rb{transform-origin:${cx}px ${cy}px;animation:rbg .9s cubic-bezier(.2,.8,.2,1) both}@keyframes rbg{from{transform:scale(.3);opacity:0}}</style><div style="overflow-x:auto"><svg viewBox="0 0 ${W} ${H}" style="width:100%;max-width:760px;display:block;margin:0 auto;overflow:visible">${g}<text x="${cx}" y="${cy-6}" text-anchor="middle" font-size="22" font-weight="800" fill="#f6c766">${lit}/${N}</text><text x="${cx}" y="${cy+14}" text-anchor="middle" font-size="11" fill="#9aa6c4">分支点亮</text></svg></div>
 <p class="nt">每根柱子是通识树里的一个分支，长度是这个分支里最好三项技能的平均等级（E 到 A），颜色同等级色。没点亮的分支只剩一个空圈。外圈色带和大字是 ${(window.REGIONS||[]).length} 个领域。鼠标停在柱子上看分支名和数字。</p></section>`;
 const ex=el.querySelector('.exq')||el.querySelector('.hero');ex?ex.insertAdjacentHTML('afterend',h):el.insertAdjacentHTML('afterbegin',h)}
if(typeof renderTop==='function'){const _rt=renderTop;window.renderTop=renderTop=function(){_rt.apply(this,arguments);hero();exCard();fullRadar();prep(document.getElementById('vi'))}}
if(typeof drawR==='function'){const _dr=drawR;window.drawR=drawR=function(){_dr.apply(this,arguments);const b=document.querySelector('#vr .big b');if(b&&live()&&!b.dataset.cu){b.dataset.cu=b.textContent}rhero();prep(document.getElementById('vr'))}}
if(typeof renderPlan==='function'){const _rp=renderPlan;window.renderPlan=renderPlan=function(){_rp.apply(this,arguments);if(document.querySelector('#vr .rhero'))rhero()}}
document.querySelectorAll('.tabs button').forEach(b=>b.addEventListener('click',()=>{if(b.dataset.v==='vi'||b.dataset.v==='vr'){T0=performance.now();document.querySelectorAll('#'+b.dataset.v+' .card,#'+b.dataset.v+' .hero').forEach(c=>{c._rv=0;c.classList.remove('rvo','in')})}},true));
addEventListener('keydown',e=>{if(e.key==='3'){T0=performance.now()}},true);
})();
