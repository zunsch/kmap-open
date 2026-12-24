// ===== 成绩轴 =====
(function(){
const GS=__GSCHOOL__, GA=__GABIL__;
const CSS=`
#vg{background:radial-gradient(1100px 560px at 12% -8%,rgba(246,174,53,.07),transparent 60%),radial-gradient(900px 620px at 105% 12%,rgba(110,140,210,.11),transparent 62%),#05070d;color:var(--ink)}
#vg .gw{max-width:1180px;margin:0 auto;padding:78px 24px 60px}
#vg h2{font-weight:600;letter-spacing:.04em;margin:0 0 4px}
#vg .sub{color:var(--mute);font-size:13px;margin-bottom:16px;line-height:1.6}
#vg .bar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:8px 0}
#vg .seg{display:inline-flex;border:1px solid var(--line);border-radius:9px;overflow:hidden}
#vg .seg button,#vg .btn{background:rgba(255,255,255,.03);color:var(--ink);border:0;padding:6px 12px;font-size:13px;cursor:pointer;transition:background .2s,color .2s}
#vg .btn{border:1px solid var(--line);border-radius:9px}
#vg .seg button+button{border-left:1px solid var(--line)}
#vg .seg button.on,#vg .btn.on{background:linear-gradient(180deg,#ffe08a,#f6ae35);color:#1a1205;font-weight:600}
#vg .chips{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}
#vg .chip{display:inline-flex;align-items:center;gap:6px;padding:4px 10px;border-radius:999px;border:1px solid var(--line);font-size:12.5px;cursor:pointer;user-select:none;opacity:.42;transition:opacity .2s,transform .15s,border-color .2s}
#vg .chip.on{opacity:1;border-color:rgba(255,255,255,.28)}
#vg .chip:hover{transform:translateY(-1px)}
#vg .chip i{width:10px;height:10px;border-radius:50%;display:inline-block}
#vg .chip i.dash{border-radius:2px;height:3px;width:14px}
#vg .ctl.off{display:none!important}#vg details.note summary{cursor:pointer;color:#cfd8ea;font-size:12.5px}
#vg .rd{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:22px}#vg .rd h4{margin:0 0 8px;font-size:14px}#vg .rd p{margin:6px 0;font-size:13.5px;line-height:1.6;color:#d6deee}#vg .r5{display:grid;grid-template-columns:9em minmax(0,1fr) 3em;gap:10px;align-items:center;font-size:13px;margin:7px 0}#vg .r5 div{height:9px;border-radius:5px;background:rgba(255,255,255,.07);overflow:hidden}#vg .r5 i{display:block;height:100%;border-radius:5px;background:#8eaee0}#vg .r5.lo{color:#ffd98a}#vg .r5.lo i{background:#f6ae35}
@media(max-width:760px){#vg .rd{grid-template-columns:1fr}}
#vg .lab{color:var(--mute);font-size:12px;margin-right:4px}
#vg .card{background:linear-gradient(180deg,rgba(26,32,48,.86),rgba(12,16,26,.86));border:1px solid rgba(160,180,220,.13);border-radius:14px;padding:14px 16px;margin-top:12px;box-shadow:0 14px 34px rgba(0,0,0,.38)}
#vg svg text{fill:var(--mute);font-size:11px}
#vg .tip{position:absolute;pointer-events:none;background:rgba(8,11,20,.95);border:1px solid rgba(246,174,53,.35);border-radius:10px;padding:8px 10px;font-size:12px;line-height:1.55;max-width:300px;opacity:0;transition:opacity .15s;z-index:5}
#vg .kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px}
#vg .kpi{padding:10px 12px;border-radius:12px;border:1px solid var(--line);background:rgba(255,255,255,.02);opacity:0;transform:translateY(8px);transition:opacity .5s,transform .5s}
#vg .kpi.in{opacity:1;transform:none}
#vg .kpi b{font-size:22px;display:block;margin-top:2px}
#vg .kpi small{color:var(--mute)}
#vg .up{color:#9be29b}#vg .dn{color:#ff9a8a}
#vg input[type=range]{accent-color:#f6ae35;width:260px}
#vg .note{color:var(--mute);font-size:11.5px;margin-top:8px;line-height:1.6}
`;
const PALC=['#7cc4ff','#f6ae35','#c8a2ff','#5fd0b8','#9be29b','#ff9a8a','#e7c873','#ff7eb6','#ffd98a','#8eaee0','#a7e3ff','#7fe0c4','#ffb35c','#d6b4ff'];const GOPT=window.GOPT=__GOPT__;const PAL=Object.assign({},GOPT.pal||{});
const SRCS=(GOPT.srcs&&GOPT.srcs.length)?GOPT.srcs:[...new Set(GS.map(r=>r.src).concat(GA.curves.map(r=>r.src)))];
const toV=a=>a,DD=d=>new Date(+d.slice(0,4),+d.slice(5,7)-1,+(d.slice(8,10)||15));
// build series
const SER={};
GS.forEach(r=>{const k=r.sub;(SER[k]=SER[k]||{key:k,kind:'school',pts:[]}).pts.push({d:DD(r.d),v:r.v,raw:r.raw,course:r.course,src:r.src,prof:r.prof,gr:r.gr,lv:r.lv,sys:r.sys,letter:r.letter,task:r.task||''})});
GA.curves.forEach(r=>{const k=r.sub==='艺术'?'艺术能力':r.sub;(SER[k]=SER[k]||{key:k,kind:'abil',pts:[]}).pts.push({d:DD(r.d),v:toV(r.v),a:r.v,course:r.course,src:r.src,n:r.n,se:r.se})});
Object.values(SER).forEach(s=>s.pts.sort((a,b)=>a.d-b.d));
const NORM={early:2.0,late:2.35};
const LVN=(GOPT.levels&&GOPT.levels.length)?GOPT.levels:[...new Set(GS.slice().sort((a,b)=>a.d<b.d?-1:1).map(r=>r.lv||r.gr||''))];
function levelOf(p){const q=p.items?p.items[0]:p;return LVN.indexOf(q.lv||q.gr||'')}
function lastPt(s,t){const P=aggByDate(s);let r=null;for(const p of P){if(p.d<=t)r=p;else break}return r}function sysOf(p){const q=p.items?p.items[0]:p;return q.sys||'x'}function sysOfDate(d){let s='x';(GOPT.sysDates||[]).forEach(([t,k])=>{if(d>=new Date(t))s=k});return s}function splitBy(P,f){const out=[];let cur=null,key=null;P.forEach(p=>{const kk=f(p);if(kk!==key){cur=[];out.push(cur);key=kk}cur.push(p)});return out}
const KEYS=Object.keys(SER).sort((a,b)=>(SER[a].kind>SER[b].kind?1:-1)||SER[b].pts.length-SER[a].pts.length);
KEYS.forEach((k,i)=>{if(!PAL[k])PAL[k]=PALC[i%PALC.length]});const ST={mode:'ov',on:new Set(KEYS),src:new Set(SRCS),avg:false,smooth:true,t:null,playing:false};
const GR=__GRANGE__;const T0=new Date((GR[0]||TNOW.slice(0,7))+'-01'),T1=new Date(+(GR[1]||TNOW).slice(0,4),+(GR[1]||TNOW).slice(5,7),0);
function visPts(s){return ST.mode==='ov'?s.pts:s.pts.filter(p=>ST.src.has(p.src))}
function valAt(s,t){const P=visPts(s);if(!P.length||t<P[0].d)return null;let last=P[0];for(const p of P){if(p.d<=t)last=p;else break}
  // linear interpolate within same kind
  const i=P.indexOf(last),n=P[i+1];if(ST.smooth&&n&&t>last.d&&(n.gr||'')===(last.gr||'')){const f=(t-last.d)/(n.d-last.d);return last.v+(n.v-last.v)*f}return last.v}
function aggByDate(s){const m=new Map();visPts(s).forEach(p=>{const k=+p.d+'|'+(p.task||'');if(!m.has(k))m.set(k,{d:p.d,vs:[],items:[]});m.get(k).vs.push(p.v);m.get(k).items.push(p)});return[...m.values()].map(o=>({d:o.d,v:d3.mean(o.vs),items:o.items})).sort((a,b)=>a.d-b.d)}
let NAR=false,built=false,svg,gx,gy,x,y,y2,W,H,M={l:44,r:120,t:16,b:30},tip,cur,clip;
function build(){const el=document.getElementById('vg');if(!document.getElementById('gcss')){const st=document.createElement('style');st.id='gcss';st.textContent=CSS;document.head.appendChild(st)}
 el.innerHTML=`<div class="gw"><h2>成绩轴</h2><div class="sub">${TX('g_sub')}</div>
 <div class="bar"><span class="lab">视图</span><div class="seg" id="gMode"><button data-m="ov" class="on">总览</button><button data-m="line">细节</button><button data-m="bars">学科对比</button><button data-m="growth">成长幅度</button></div>
 <span class="ctl" data-in="ov line bars"><span class="lab" style="margin-left:8px">时间</span><input type="range" id="gT" min="0" max="1000" value="1000"><b id="gTl" style="font-size:13px;min-width:70px"></b><button class="btn" id="gPlay">▶ 播放</button></span></div>
 <div class="bar ctl" data-in="line bars growth"><span class="lab">来源</span><div class="chips" id="gSrc"></div></div>
 <div class="bar ctl" data-in="line bars growth"><span class="lab">学科</span><div class="chips" id="gSub"></div><button class="btn" id="gAll">全选</button><button class="btn" id="gNone">清空</button></div>
 <div class="card" style="position:relative"><div id="gChart"></div><div class="tip" id="gTip"></div>
 <details class="note"><summary>${TX('g_how')}</summary><b>上面：能力估计。</b>AAC&U VALUE 量表，1 到 4 分，左边写着每一分是什么意思。这把尺子对所有时间、所有领域都一样，所以线往上走就是真的进步。浅色带是大学的参考：低年级作业多数是 2 分（Toledo 大学 VALUE Institute），临近毕业平均约 2.35（马萨诸塞州公立四年制院校 2017、2019 年）。那些是大学老师给的分，这里是 AI 给的，两者没有对照过，所以只能粗看高还是低。只用认真写、自己写的原文；随口一句、残句、情绪发泄不计入。<b>下面：学校成绩。</b>${TX('school_note')}</details></div><div class="card" id="gRead"></div>
 <div class="card ctl" data-in="ov line"><div style="font-size:13px;margin:2px 0 6px">${TX('art_title')}</div><div id="gArt"></div>
 <div class="note">${TX('art_note')}</div></div>
 <div class="card"><div class="kpis" id="gKpi"></div></div></div>`;
 tip=document.getElementById('gTip');
 const sc=document.getElementById('gSrc');SRCS.forEach(s=>{const c=document.createElement('span');c.className='chip on';c.textContent=s;c.onclick=()=>{ST.src.has(s)?ST.src.delete(s):ST.src.add(s);c.classList.toggle('on');render(true)};sc.appendChild(c)});
 const sb=document.getElementById('gSub');KEYS.forEach(k=>{const s=SER[k];const c=document.createElement('span');c.className='chip'+(ST.on.has(k)?' on':'');c.innerHTML=`<i class="${s.kind==='abil'?'dash':''}" style="background:${PAL[k]||'#ccc'}"></i>${esc(k)}${s.kind==='abil'?'·能力':''}`;c.dataset.k=k;
  let tm;c.onclick=()=>{clearTimeout(tm);tm=setTimeout(()=>{ST.on.has(k)?ST.on.delete(k):ST.on.add(k);syncChips();render(true)},220)};
  c.ondblclick=()=>{clearTimeout(tm);ST.on=new Set([k]);syncChips();render(true)};sb.appendChild(c)});
 document.getElementById('gAll').onclick=()=>{ST.on=new Set(KEYS);syncChips();render(true)};
 document.getElementById('gNone').onclick=()=>{ST.on=new Set();syncChips();render(true)};
 document.querySelectorAll('#gMode button').forEach(b=>b.onclick=()=>{ST.mode=b.dataset.m;document.querySelectorAll('#gMode button').forEach(x=>x.classList.toggle('on',x===b));render(true)});
 const tr=document.getElementById('gT');tr.oninput=()=>{stop();ST.t=new Date(+T0+(T1-T0)*tr.value/1000);render(false)};
 document.getElementById('gPlay').onclick=()=>ST.playing?stop():play();
 window.addEventListener('resize',()=>{if(!document.getElementById('vg').hidden)render(true)});
 built=true}
function syncChips(){document.querySelectorAll('#gSub .chip').forEach(c=>c.classList.toggle('on',ST.on.has(c.dataset.k)))}
let raf=null;function play(){ST.playing=true;document.getElementById('gPlay').textContent='❚❚ 暂停';const tr=document.getElementById('gT');let v=+tr.value>=990?0:+tr.value;let last=performance.now();
 const step=n=>{const dt=n-last;last=n;v+=dt*0.07;if(v>=1000){v=1000;stop()}tr.value=v;ST.t=new Date(+T0+(T1-T0)*v/1000);render(false);if(ST.playing)raf=requestAnimationFrame(step)};raf=requestAnimationFrame(step)}
function stop(){ST.playing=false;cancelAnimationFrame(raf);const b=document.getElementById('gPlay');if(b)b.textContent='▶ 播放'}
function fmt(d){return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')}
function render(full){const t=ST.t||T1;document.getElementById('gTl').textContent=fmt(t);
 const box=document.getElementById('gChart');W=box.clientWidth||900;NAR=W<600;M.r=NAR?28:120;M.l=NAR?32:44;H=Math.max(380,Math.min(520,window.innerHeight*0.52));
 if(full||!svg||ST.mode!==render.lastMode||ST.mode==='line'||ST.mode==='ov'){box.innerHTML='';render.lastMode=ST.mode;svg=d3.select(box).append('svg').attr('width',W).attr('height',H)}
 document.querySelectorAll('#vg .ctl').forEach(e=>e.classList.toggle('off',!e.dataset.in.split(' ').includes(ST.mode)));drawRead();
 try{drawArt(t)}catch(e){console.log(e)}
 if(ST.mode==='ov')drawOverview(t);else if(ST.mode==='line')drawLine(t,full);else if(ST.mode==='bars')drawBars(t,full);else drawGrowth(full);
 kpis(t)}
const GSC=GOPT.scale||[];function letterOf(p){if(p.letter)return p.letter;const v=p.v;for(const s of GSC)if(v>=s[1])return s[0];return (GSC[GSC.length-1]||['?'])[0]}
const LPAL=['#3fbf7f','#8fcf6a','#e6c75a','#e8a24a','#e0704f','#b9505a','#8a4a5a'];const LCOL={};GSC.forEach((s,i)=>LCOL[s[0]]=LPAL[Math.min(i,LPAL.length-1)]);
const LDEF={};GSC.forEach(s=>LDEF[s[0]]=s[3]||s[0]);
const GPA={};GSC.forEach(s=>GPA[s[0]]=s[2]);const GPAT=GSC.filter(s=>s[2]>0&&Number.isInteger(s[2])).map(s=>[s[2],s[0]]);const GPAX=GSC.length?d3.extent(GSC,s=>s[2]):[0,4];
function drawOverview(t){svg.selectAll('*').remove();const tt=t;const g=svg.append('g');
 const LVL=GOPT.lvl||{};
 const sch=GS.filter(r=>!(GOPT.noOverview||[]).includes(r.src)&&DD(r.d)<=tt);
 const cols=[...new Set(sch.map(r=>r.gr+'|'+r.d.slice(0,7)))].sort((a,b)=>a.split('|')[1]<b.split('|')[1]?-1:1);
 const S=cols.map(c=>{const [gr,m]=c.split('|');const all=sch.filter(x=>x.gr===gr&&x.d.slice(0,7)===m),fin=all.filter(x=>x.final),cs=fin.length?fin:all;return{gr,d:DD(m+'-15'),v:d3.mean(cs,x=>x.gp??GPA[letterOf(x)]),n:cs.length,fin:fin.length}});   // a month with final course grades shows those, not the assignments that went into them
 const yearAvg=k=>{const q=S.filter(q=>q.gr===k),f=q.filter(q=>q.fin);return d3.mean(f.length?f:q,q=>q.v)};
 const a0=d3.min(KEYS.filter(k=>SER[k].kind==='abil'&&SER[k].pts.length),k=>+SER[k].pts[0].d),ak=KEYS.filter(k=>SER[k].kind==='abil'&&SER[k].pts.length&&SER[k].pts[0].d-a0<92*864e5);const A=[];   // the same subjects from start to end, so the line cannot move because a new subject joined
 for(let d=new Date(T0);d<=tt;d=new Date(d.getFullYear(),d.getMonth()+1,15)){const vs=ak.map(k=>valAt(SER[k],d)).filter(v=>v!=null);if(vs.length)A.push({d,v:d3.mean(vs),n:vs.length})}
 const PW=NAR?W-20:(W-60)/2,PH=300,px=[10,NAR?10:PW+50],py=[60,NAR?60+PH+70:60];
 const sFirst=S[0],sLast=S[S.length-1],aFirst=A[0],aLast=A[A.length-1];
 g.append('text').attr('x',10).attr('y',22).style('fill','#fff').style('font-size','16px').style('font-weight',700).text(TX('ov_head')||(!S.length&&!A.length?'':TX('ov_one')+[S.length?(q=>TX('ov_s',{a:q[0].v.toFixed(1),b:sLast.v.toFixed(1)}))(S.filter(x=>x.gr===sLast.gr)):'',A.length?TX('ov_a',{a:aFirst.v.toFixed(2),b:aLast.v.toFixed(2)}):''].filter(Boolean).join('；')+'。'));
 // panel 1: school
 function panel(i,title,sub,yd,ticks,data,col,endTxt,band){const X=px[i],Y=py[i];const x=d3.scaleTime().domain(d3.extent(data,d=>d.d)).range([X+56,X+PW-70]);const y=d3.scaleLinear().domain(yd).range([Y+PH-58,Y+66]);
  g.append('rect').attr('x',X).attr('y',Y).attr('width',PW).attr('height',PH).attr('rx',14).attr('fill','rgba(255,255,255,.03)').attr('stroke','rgba(255,255,255,.08)');
  g.append('text').attr('x',X+16).attr('y',Y+22).style('fill',col).style('font-size','14px').style('font-weight',700).text(title);
  g.append('text').attr('x',X+16).attr('y',Y+40).style('fill','#8a93a8').style('font-size','11.5px').text(sub);
  if(band)band(g,x,y,X,Y);
  ticks.forEach(([v,l])=>{g.append('line').attr('x1',X+56).attr('x2',X+PW-70).attr('y1',y(v)).attr('y2',y(v)).attr('stroke','rgba(255,255,255,.07)');g.append('text').attr('x',X+48).attr('y',y(v)+4).attr('text-anchor','end').style('fill','#b7c1d6').style('font-size','12px').text(l)});
  const runs=[];data.forEach((d,q)=>{if(!q||(d.gr||'')!==(data[q-1].gr||''))runs.push([]);runs[runs.length-1].push(d)});runs.filter(r=>r.length>1).forEach(r=>g.append('path').datum(r).attr('fill','none').attr('stroke',col).attr('stroke-width',4).attr('stroke-linecap','round').attr('d',d3.line().x(d=>x(d.d)).y(d=>y(d.v)).curve(d3.curveMonotoneX)).attr('filter',`drop-shadow(0 0 8px ${col}88)`));
  data.forEach(d=>g.append('circle').attr('cx',x(d.d)).attr('cy',y(d.v)).attr('r',3.5).attr('fill',col).append('title').text(`${fmt(d.d)} ${d.v.toFixed(2)}`));
  const e=data[data.length-1];g.append('circle').attr('cx',x(e.d)).attr('cy',y(e.v)).attr('r',7).attr('fill',col).attr('stroke','#fff').attr('stroke-width',2);
  g.append('text').attr('x',x(e.d)+12).attr('y',y(e.v)+6).style('fill','#fff').style('font-size','20px').style('font-weight',800).text(e.v.toFixed(e.v>=3.95?1:2));
  g.append('text').attr('x',X+16).attr('y',Y+PH-8).style('fill','#e9edf7').style('font-size','12.5px').text(endTxt);
  return {x,y}}
 if(S.length)panel(0,'学校成绩：平均等级',TX('ov_school_sub',{scale:GSC.filter(s=>s[2]>0).map(s=>s[0]+'='+s[2]).join('，')}),[Math.max(0,GPAX[0]+.8),GPAX[1]+.2],GPAT,S,'#3fbf7f',
   [...new Set(S.map(q=>q.gr))].map(k=>`${(LVL[k]||k||'')} ${yearAvg(k).toFixed(1)}`).join('  →  '),
   (g,x,y,X,Y)=>{let prev=null;S.forEach((d,i)=>{if(d.gr!==prev){g.append('line').attr('x1',x(d.d)-4).attr('x2',x(d.d)-4).attr('y1',y(4.2)).attr('y2',Y+PH-48).attr('stroke','rgba(255,255,255,.12)');g.append('text').attr('x',x(d.d)-1).attr('y',Y+PH-36).style('fill','#ffe08a').style('font-size','10.5px').text(LVL[d.gr]||d.gr);prev=d.gr}})});
 if(A.length)panel(1,TX('ov_ab',{k:ak.slice(0,3).join(', ')+(ak.length>3?' …':'')}),'AAC&U VALUE 量表 1 到 4。2 = 能做但有缺口，3 = 基本完整、有依据',[1,3.5],[[1,'1 基准'],[2,'2'],[3,'3'],[3.5,'']].filter(x=>x[1]!==''),A,'#ffe08a',
   `${fmt(aFirst.d).slice(0,4)} 年 ${aFirst.v.toFixed(2)} → 现在 ${aLast.v.toFixed(2)}；浅色带是大学参考（2 到 2.35）`,
   (g,x,y,X)=>{g.append('rect').attr('x',X+56).attr('width',PW-126).attr('y',y(2.35)).attr('height',y(2.0)-y(2.35)).attr('fill','rgba(255,224,138,.13)');g.append('text').attr('x',X+60).attr('y',y(2.35)-5).style('fill','rgba(255,224,138,.8)').style('font-size','10.5px').text('大学低年级 2 ～ 临近毕业 2.35（老师评分，只能粗比）')});
 svg.attr('height',(NAR?py[1]:60)+PH+10);
}
function drawLine(t,full){svg.selectAll('*').remove();const tt=t;
 // ---------- top: ability (one ruler, can compare over time) ----------
 const ak=KEYS.filter(k=>SER[k].kind==='abil'&&ST.on.has(k)&&visPts(SER[k]).length);
 const AH=250,top=26;const xa=d3.scaleTime().domain([T0,T1]).range([M.l+70,W-M.r]);const ya=d3.scaleLinear().domain([1,4]).range([top+AH-24,top+8]);
 const g=svg.append('g');
 g.append('text').attr('x',10).attr('y',16).style('fill','#ffe08a').style('font-size','13.5px').style('font-weight',600).text('能力估计：同一把尺子（AAC&U VALUE 量表），可以前后比');
 g.append('rect').attr('x',M.l+70).attr('width',W-M.r-M.l-70).attr('y',ya(2.35)).attr('height',ya(2.0)-ya(2.35)).attr('fill','rgba(255,224,138,.10)');
 g.append('text').attr('x',M.l+76).attr('y',ya(2.35)-5).style('fill','rgba(255,224,138,.8)').style('font-size','11px').text('大学参考区间：低年级作业常见 2 分，临近毕业平均 2.35（教师评分）');
 [[1,'1 基准','刚开始，只做到最基本的'],[2,'2 里程碑','能做，但有明显缺口'],[3,'3 里程碑','基本完整、有依据'],[4,'4 顶点','大学毕业时期望的最好水平']].forEach(([v,a,b])=>{g.append('line').attr('x1',M.l+70).attr('x2',W-M.r).attr('y1',ya(v)).attr('y2',ya(v)).attr('stroke','rgba(255,255,255,.08)');g.append('text').attr('x',10).attr('y',ya(v)+4).style('font-size','12px').style('fill','#e9edf7').text(a);if(!NAR)g.append('text').attr('x',10).attr('y',ya(v)+17).style('font-size','10px').style('fill','#8a93a8').text(b)});
 g.append('g').attr('transform',`translate(0,${top+AH-24})`).call(d3.axisBottom(xa).ticks(NAR?d3.timeYear.every(1):d3.timeMonth.every(6)).tickFormat(d3.timeFormat(NAR?'%Y':'%Y-%m'))).call(a=>a.select('.domain').attr('stroke','rgba(255,255,255,.2)'));
 const labs=[];
 ak.forEach((k,i)=>{const P=visPts(SER[k]).filter(p=>p.d<=tt);if(!P.length)return;const col=PAL[k]||'#ccc';
  g.append('path').datum(P).attr('fill','none').attr('stroke',col).attr('stroke-width',2.6).attr('d',d3.line().x(d=>xa(d.d)).y(d=>ya(d.v)).curve(d3.curveMonotoneX));
  const e=P[P.length-1];g.append('circle').attr('cx',xa(e.d)).attr('cy',ya(e.v)).attr('r',4.5).attr('fill',col).attr('stroke','#fff').attr('stroke-width',1.2);
  labs.push({y:ya(e.v),x:xa(e.d),t:`${k.replace('·能力','')} ${e.v.toFixed(2)}`,col})});
 labs.sort((a,b)=>a.y-b.y);for(let i=1;i<labs.length;i++)if(labs[i].y-labs[i-1].y<14)labs[i].y=labs[i-1].y+14;
 labs.forEach(l=>g.append('text').attr('x',l.x+8).attr('y',l.y+4).style('fill',l.col).style('font-size','12px').style('font-weight',600).text(l.t));
 // ---------- bottom: school transcript as a grid ----------
 const sch=GS.filter(r=>ST.src.has(r.src)&&!(GOPT.noOverview||[]).includes(r.src)&&DD(r.d)<=tt&&ST.on.has(r.sub));
 const y0=top+AH+30;
 g.append('text').attr('x',10).attr('y',y0).style('fill','var(--ink)').style('font-size','13.5px').style('font-weight',600).text('学校成绩：每门课相对它自己的标准打分，所以看颜色（等级），不看百分比的高低');
 if(!sch.length){g.append('text').attr('x',10).attr('y',y0+24).style('fill','#8a93a8').text('这个时间点之前没有学校成绩。');svg.attr('height',y0+40);return}
 const LVL=GOPT.lvl||{};
 const cols=[...new Set(sch.map(r=>r.gr+'|'+r.d.slice(0,7)))].sort((a,b)=>a.split('|')[1]<b.split('|')[1]?-1:1);
 const rows=[...new Set(sch.map(r=>r.sub))].sort((a,b)=>sch.filter(r=>r.sub===b).length-sch.filter(r=>r.sub===a).length);
 const cw=Math.max(34,Math.min(64,(W-150-20)/cols.length)),rh=24,x0=140,yh=y0+46;
 let prev=null;cols.forEach((c,i)=>{const [gr,m]=c.split('|');if(gr!==prev){g.append('line').attr('x1',x0+i*cw-2).attr('x2',x0+i*cw-2).attr('y1',y0+14).attr('y2',yh+rows.length*rh+4).attr('stroke','rgba(255,255,255,.25)');g.append('text').attr('x',x0+i*cw+2).attr('y',y0+26).style('fill','#ffe08a').style('font-size','11.5px').style('font-weight',600).text(LVL[gr]||gr);prev=gr}
  g.append('text').attr('x',x0+i*cw+cw/2).attr('y',yh-6).attr('text-anchor','middle').style('fill','#8a93a8').style('font-size','10px').text(m.slice(2).replace('-','/'))});
 rows.forEach((r,j)=>{g.append('text').attr('x',x0-8).attr('y',yh+j*rh+rh*.65).attr('text-anchor','end').style('fill','var(--ink)').style('font-size','12px').text(r);
  cols.forEach((c,i)=>{const [gr,m]=c.split('|');const cell=sch.filter(x=>x.sub===r&&x.gr===gr&&x.d.slice(0,7)===m);if(!cell.length)return;
   const ls=cell.map(letterOf);const L=ls.sort((a,b)=>Object.keys(LCOL).indexOf(a)-Object.keys(LCOL).indexOf(b))[0];
   const gg=g.append('g').style('cursor','pointer').on('mouseenter',e=>showTip(e,cell.map(x=>`<b>${esc(x.course)}</b><br>${esc(x.raw)} → ${esc(letterOf(x))}：${esc(LDEF[letterOf(x)])}<br><small>${esc(x.src)} · ${esc(LVL[x.gr]||x.gr)} · ${x.d.slice(0,7)}</small>`).join('<hr style="border:0;border-top:1px solid #333">'))).on('mouseleave',hideTip);
   gg.append('rect').attr('x',x0+i*cw+1).attr('y',yh+j*rh+1).attr('width',cw-3).attr('height',rh-3).attr('rx',4).attr('fill',LCOL[L]).attr('opacity',.85);
   gg.append('text').attr('x',x0+i*cw+cw/2).attr('y',yh+j*rh+rh*.66).attr('text-anchor','middle').style('fill','#0b0f18').style('font-size','11px').style('font-weight',700).text(L)})});
 const ya2=yh+rows.length*rh;
 const lg=ya2+24;Object.keys(LCOL).forEach((L,i)=>{const lx=10+i*(NAR?60:165);g.append('rect').attr('x',lx).attr('y',lg-10).attr('width',14).attr('height',14).attr('rx',3).attr('fill',LCOL[L]);g.append('text').attr('x',lx+20).attr('y',lg+2).style('font-size','11px').style('fill','#b7c1d6').text(NAR?L:L+' '+LDEF[L].split('（')[0])});
 svg.attr('height',lg+16);
}
function drawBars(t,full){svg.selectAll('*').remove();const keys=KEYS.filter(k=>ST.on.has(k));
 const sec=[['school','学校成绩（%）',d3.scaleLinear().domain([0,100]),v=>v.toFixed(0)+'%'],['abil','能力估计（VALUE 1 到 4）',d3.scaleLinear().domain([1,4]),v=>v.toFixed(2)]];
 let yo=10;const bh=24;
 sec.forEach(([kd,ttl,sc,f])=>{const rows=keys.filter(k=>SER[k].kind===kd).map(k=>({k,v:valAt(SER[k],t)})).filter(r=>r.v!=null).sort((a,b)=>b.v-a.v);if(!rows.length)return;
  sc.range([170,W-80]);svg.append('text').attr('x',10).attr('y',yo+12).style('fill',kd==='abil'?'#ffe08a':'var(--ink)').style('font-size','13px').text(ttl);yo+=22;
  if(kd==='abil'){[[2,2.4,'大学生常见区间：低年级≈2，临近毕业平均≈2.3 到 2.4']].forEach(([p,q,l])=>{svg.append('rect').attr('x',sc(p)).attr('width',sc(q)-sc(p)).attr('y',yo-4).attr('height',rows.length*bh+4).attr('fill','rgba(255,224,138,.10)').attr('stroke','rgba(255,224,138,.35)').attr('stroke-dasharray','3 3');svg.append('text').attr('x',sc(q)).attr('y',yo-6).attr('text-anchor','end').style('fill','rgba(255,224,138,.7)').text(l)})}
  rows.forEach((r,i)=>{const g=svg.append('g').attr('transform',`translate(0,${yo+i*bh})`);
   g.append('text').attr('x',160).attr('y',bh*.62).attr('text-anchor','end').style('fill','var(--ink)').style('font-size','12.5px').text(r.k);
   g.append('rect').attr('x',sc.range()[0]).attr('height',bh*.68).attr('rx',5).attr('fill',PAL[r.k]).attr('opacity',kd==='abil'?.8:.95).attr('width',ST.playing?sc(r.v)-sc.range()[0]:0).transition().duration(ST.playing?0:700).delay(ST.playing?0:i*50).attr('width',sc(r.v)-sc.range()[0]);
   g.append('text').attr('x',sc(r.v)+6).attr('y',bh*.62).style('font-size','12px').text(f(r.v))});
  yo+=rows.length*bh+18});
 svg.attr('height',Math.max(H,yo+10));
 
}
// Growth. School marks: courses get harder, so a mark is never subtracted from a mark of another level; each level shows its own letter.
// Ability: one ruler, so first and last can be subtracted; a change inside the margin of error is not called growth or decline.
function drawGrowth(full){svg.selectAll('*').remove();const keys=KEYS.filter(k=>ST.on.has(k));let yo=10;const bh=27,x0=NAR?92:170;
 const head=(t,c)=>{svg.append('text').attr('x',10).attr('y',yo+12).style('fill',c).style('font-size','13.5px').style('font-weight',600).text(t);yo+=24};
 const ab=keys.filter(k=>SER[k].kind==='abil').map(k=>{const P=visPts(SER[k]);if(P.length<2)return null;const a=P[0],b=P[P.length-1],d=b.v-a.v,e=a.se!=null&&b.se!=null?1.96*Math.hypot(a.se,b.se):null;return{k,a,b,d,e,flat:e!=null&&Math.abs(d)<e}}).filter(Boolean).sort((a,b)=>b.d-a.d);
 if(ab.length){head(TX('gr_a'),'#ffe08a');const m=Math.max(d3.max(ab,r=>Math.abs(r.d)+(r.e||0)),.25),X=d3.scaleLinear().domain([-m,m]).range([x0+8,W-(NAR?70:250)]);
  svg.append('line').attr('x1',X(0)).attr('x2',X(0)).attr('y1',yo-4).attr('y2',yo+ab.length*bh).attr('stroke','rgba(255,255,255,.25)');
  ab.forEach((r,i)=>{const g=svg.append('g').attr('transform',`translate(0,${yo+i*bh})`),c=r.flat?'#8a93a8':r.d>=0?'#9be29b':'#ff9a8a';
   g.append('text').attr('x',x0).attr('y',bh*.6).attr('text-anchor','end').style('fill','var(--ink)').style('font-size','12.5px').text(r.k);
   g.append('rect').attr('x',Math.min(X(0),X(r.d))).attr('height',bh*.6).attr('rx',5).attr('fill',c).attr('opacity',.85).attr('width',Math.abs(X(r.d)-X(0)));
   if(r.e!=null)g.append('line').attr('x1',X(r.d-r.e)).attr('x2',X(r.d+r.e)).attr('y1',bh*.3).attr('y2',bh*.3).attr('stroke','#e9edf7').attr('stroke-opacity',.55);
   g.append('text').attr('x',W-(NAR?64:242)).attr('y',bh*.6).style('font-size','12px').style('fill',c).text((r.d>=0?'+':'')+r.d.toFixed(2)+' '+(NAR?'':TX(r.flat?'gr_flat':r.d>=0?'gr_up':'gr_down')))
    .append('title').text(`${fmt(r.a.d)} ${r.a.v.toFixed(2)} (${r.a.n}) → ${fmt(r.b.d)} ${r.b.v.toFixed(2)} (${r.b.n})`)});
  yo+=ab.length*bh+4;svg.append('text').attr('x',10).attr('y',yo+10).style('font-size','11.5px').text(TX('gr_err'));yo+=34}
 const sc=keys.filter(k=>SER[k].kind==='school').map(k=>({k,P:visPts(SER[k])})).filter(r=>r.P.length);
 if(sc.length){head(TX('gr_s'),'var(--ink)');const Ls=LVN.map((n,i)=>[n,i]).filter(([n,i])=>sc.some(r=>r.P.some(p=>levelOf(p)===i))),cw=Math.min(150,(W-x0-20)/Ls.length);
  Ls.forEach(([n],i)=>{const w=n.split(/[（(]/)[0];svg.append('text').attr('x',x0+14+i*cw+cw/2-4).attr('y',yo+8).attr('text-anchor','middle').style('fill','#ffe08a').style('font-size',NAR?'9px':'11.5px').text(NAR?w.replace(/[^\dA-Z]/g,'')||w.slice(0,3):w)});yo+=16;
  sc.sort((a,b)=>new Set(b.P.map(levelOf)).size-new Set(a.P.map(levelOf)).size).forEach((r,j)=>{const g=svg.append('g').attr('transform',`translate(0,${yo+j*bh})`);
   g.append('text').attr('x',x0).attr('y',bh*.62).attr('text-anchor','end').style('fill','var(--ink)').style('font-size','12.5px').text(r.k);
   Ls.forEach(([n,li],i)=>{const c=r.P.filter(p=>levelOf(p)===li);if(!c.length)return;const v=d3.mean(c,p=>GPA[letterOf(p)]),L=GSC.reduce((a,s)=>Math.abs(s[2]-v)<Math.abs(a[2]-v)?s:a,GSC[0])[0],q=g.append('g').style('cursor','pointer')
     .on('mouseenter',e=>showTip(e,`<b>${esc(r.k)} · ${esc(n)}</b><br>`+c.map(p=>`${fmt(p.d)} ${esc(p.course)}: ${esc(p.raw)}`).join('<br>'))).on('mouseleave',hideTip);
    q.append('rect').attr('x',x0+14+i*cw).attr('y',2).attr('width',cw-8).attr('height',bh-6).attr('rx',5).attr('fill',LCOL[L]).attr('opacity',.85);
    q.append('text').attr('x',x0+14+i*cw+cw/2-4).attr('y',bh*.62).attr('text-anchor','middle').style('fill','#0b0f18').style('font-weight',700).text(L)})});
  yo+=sc.length*bh+4;svg.append('text').attr('x',10).attr('y',yo+10).style('font-size','11.5px').text(TX('gr_sn'))}
 svg.attr('height',yo+24)}
// What the numbers say, and what to do about it: the weakest of the five rows of argument names the next exercise.
function drawRead(){const el=document.getElementById('gRead');if(!el)return;const R=(GA.rows||[]).slice().sort((a,b)=>b.v-a.v),ab=KEYS.filter(k=>SER[k].kind==='abil').map(k=>({k,p:SER[k].pts[SER[k].pts.length-1]})).filter(r=>r.p).sort((a,b)=>b.p.v-a.p.v);
 if(!R.length&&!ab.length){el.style.display='none';return}const lo=R[R.length-1];
 let same='';if(ab.length>1){const a=ab[0],b=ab[ab.length-1],e=a.p.se!=null&&b.p.se!=null?1.96*Math.hypot(a.p.se,b.p.se):null;same=TX(e!=null&&a.p.v-b.p.v<e?'rd_same':'rd_diff',{a:a.k,av:a.p.v.toFixed(2),b:b.k,bv:b.p.v.toFixed(2)})}
 el.innerHTML=`<div class="rd"><div>${R.length?`<h4>${TX('rd_rows')}</h4>${R.map(r=>`<div class="r5${r===lo?' lo':''}"><span>${TX('row_'+r.k)}</span><div><i style="width:${(r.v-1)/3*100}%"></i></div><b>${r.v.toFixed(2)}</b></div>`).join('')}<p style="font-size:12px;color:var(--mute)">${TX('rd_rows_n',{n:lo.n})}</p>`:''}</div><div>${lo?`<h4>${TX('rd_next')}</h4><p><b>${TX('rd_low',{r:TX('row_'+lo.k),v:lo.v.toFixed(2)})}</b></p><p>${TX('do_'+lo.k)}</p>`:''}<p>${same}</p>${window.__idpage?`<button class="btn" id="gGo">${TX('rd_go')}</button>`:''}</div></div>`;
 const b=document.getElementById('gGo');if(b)b.onclick=()=>window.__idpage('next')}
function kpis(t){const el=document.getElementById('gKpi');const keys=ST.mode==='ov'?KEYS:KEYS.filter(k=>ST.on.has(k));
 const now=keys.map(k=>({k,v:valAt(SER[k],t)})).filter(r=>r.v!=null);
 const sch=now.filter(r=>SER[r.k].kind==='school').sort((a,b)=>b.v-a.v),ab=now.filter(r=>SER[r.k].kind==='abil').sort((a,b)=>b.v-a.v);
 const avgS=sch.length?d3.mean(sch,r=>r.v):null,avgA=ab.length?d3.mean(ab,r=>r.v):null;
 const items=[['学校成绩平均',avgS!=null?avgS.toFixed(0)+'%':'–',`${sch.length} 门在 ${fmt(t)} 有记录`],['能力估计平均',avgA!=null?avgA.toFixed(2)+' / 4':'–',`${ab.length} 个领域`],['学校成绩最高',sch[0]?sch[0].k:'–',sch[0]?sch[0].v.toFixed(0)+'%':''],['学校成绩最低',sch.length?sch[sch.length-1].k:'–',sch.length?sch[sch.length-1].v.toFixed(0)+'%':''],['能力最高',ab[0]?ab[0].k:'–',ab[0]?ab[0].v.toFixed(2)+' / 4':''],['能力最低',ab.length?ab[ab.length-1].k:'–',ab.length?ab[ab.length-1].v.toFixed(2)+' / 4':'']];
 el.innerHTML=items.map(([a,b,c])=>`<div class="kpi"><small>${esc(a)}</small><b>${esc(b)}</b><small>${esc(c)}</small></div>`).join('');
 [...el.children].forEach((c,i)=>setTimeout(()=>c.classList.add('in'),40+i*70))}
function showTip(e,h){const box=document.getElementById('gChart').getBoundingClientRect();tip.innerHTML=h;tip.style.opacity=1;let lx=e.clientX-box.left+14,ly=e.clientY-box.top+10;if(lx>box.width-300)lx-=320;tip.style.left=lx+'px';tip.style.top=ly+'px'}
function hideTip(){if(tip)tip.style.opacity=0}
window.drawG=function(){if(!built)build();if(TT<TNOW){ST.t=new Date(TT);render.fromMap=1}else if(render.fromMap){ST.t=T1;render.fromMap=0}ST.t=ST.t||T1;render(true)};
})();

function drawArt(t){const A=__GART__,box=document.getElementById('gArt');if(!box)return;if(!A.pts.length&&!A.curve.length){box.innerHTML=(A.off||[]).map(p=>`<p style="margin:4px 0;font-size:14px">★ <b>${esc(p.v)}</b> · ${esc(p.n)}</p>`).join('');if(!(A.off||[]).length)box.parentNode.style.display='none';return}const w=box.clientWidth||900,h=230,nar=w<600,m={l:nar?30:44,r:nar?12:120,t:12,b:26};
 const sv=d3.select(box).selectAll('svg').data([0]).join('svg').attr('width',w).attr('height',h);sv.selectAll('*').remove();
 const P=d=>new Date(d.slice(0,7)+'-15');const x=d3.scaleTime().domain([new Date((GOPT.artFrom||(A.pts.map(p=>p.d).sort()[0]||TNOW).slice(0,7))+'-01'),new Date(TNOW.slice(0,4)+'-12-31')]).range([m.l,w-m.r]),y=d3.scaleLinear().domain([1,5]).range([h-m.b,m.t]);
 sv.append('g').attr('transform',`translate(0,${h-m.b})`).call(d3.axisBottom(x).ticks(nar?d3.timeYear.every(1):d3.timeMonth.every(6)).tickFormat(d3.timeFormat(nar?'%Y':'%Y-%m'))).call(a=>a.select('.domain').attr('stroke','rgba(255,255,255,.2)'));
 sv.append('g').attr('transform',`translate(${m.l},0)`).call(d3.axisLeft(y).tickValues([1,2,3,4,5])).call(a=>a.select('.domain').remove()).call(a=>a.selectAll('.tick line').attr('x2',w-m.l-m.r).attr('stroke','rgba(255,255,255,.06)'));
 if(!nar)sv.append('g').attr('transform',`translate(${w-m.r},0)`).call(d3.axisRight(y).tickValues([2.5,3.5,4.5]).tickFormat(v=>({2.5:'D 起',3.5:'C 起',4.5:'B 起'})[v])).call(a=>a.selectAll('text').style('fill','#f0b45a')).call(a=>a.select('.domain').remove());
 const tt=+t;const C=A.curve.filter(c=>+P(c[0])<=tt);
 sv.append('path').datum(C).attr('fill','none').attr('stroke','#f0b45a').attr('stroke-width',2.4).attr('d',d3.line().x(c=>x(P(c[0]))).y(c=>y(c[1])).curve(d3.curveMonotoneX));
 sv.selectAll('.ex').data(A.ex.filter(p=>+P(p.d)<=tt)).join('circle').attr('cx',p=>x(P(p.d))+((p.id.length*7)%9-4)).attr('cy',p=>y(p.v)).attr('r',4.5).attr('fill','none').attr('stroke','rgba(200,200,200,.6)')
  .append('title').text(p=>`${p.n||p.id} ${p.d.slice(0,7)} AP ${p.v}，不计入：${p.why}`);
 sv.selectAll('.pt').data(A.pts.filter(p=>+P(p.d)<=tt)).join('circle').attr('cx',p=>x(P(p.d))+((p.id.length*5)%9-4)).attr('cy',p=>y(p.v)).attr('r',4.5).attr('fill','#f0b45a').attr('stroke','#05070d')
  .append('title').text(p=>`${p.n||p.id} ${p.d.slice(0,7)} AP ${p.v}，成品，计入`);
 (A.off||[]).filter(p=>+P(p.d)<=tt).forEach(p=>{sv.append('path').attr('d',d3.symbol(d3.symbolStar,160)()).attr('transform',`translate(${x(P(p.d))},${y(p.v)})`).attr('fill','#fff').attr('stroke','#f0b45a').append('title').text(p.n);sv.append('text').attr('x',x(P(p.d))-8).attr('y',y(p.v)+4).attr('text-anchor','end').style('fill','#fff').style('font-size','11.5px').text(nar?TX('off_s',{v:p.v}):TX('off_l',{v:p.v}))});
 const last=C[C.length-1];if(last)sv.append('text').attr('x',x(P(last[0]))-4).attr('y',y(last[1])+18).attr('text-anchor','end').style('fill','#f0b45a').style('font-size','12px').text('估计 '+last[1].toFixed(2));
}
