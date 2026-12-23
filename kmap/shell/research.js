// ---------- research power ----------
const Q=store.get('km_queue',[]),LOG=store.get('km_log',[]);
function addQueue(n){if(!Q.some(q=>q.n===n)){const d=byName.get(n);Q.push({n,g:d?d.g:'F',t0:LOG.reduce((a,x)=>a+x.p,0)});store.set('km_queue',Q)}if(!document.getElementById('vr').hidden)drawR()}
const COST={F:20,E:60,D:150,C:300,B:600};const NEXT={F:'E',E:'D',D:'C',C:'B',B:'A'};
const IN=store.get('km_in',{sleep:7.5,bed:'00:30',ex:20,en:6,focus:3,phone:true});
function calc(v){const sl=v.sleep>=7&&v.sleep<=9.5?1:v.sleep<7?Math.max(.5,1-.12*(7-v.sleep)):.95;const ex=1+Math.min(v.ex,40)/40*.1;const en=.6+.06*v.en;const env=v.phone?1.15:1;return {sl,ex,en,env,p:Math.round(v.focus*10*sl*ex*en*env)}}
function hm(s){const [h,m]=s.split(':').map(Number);return h+m/60}
function drawR(){const el=document.getElementById('vr');const c=calc(IN);const total=LOG.reduce((a,x)=>a+x.p,0);const today=new Date();const ds=`${today.getFullYear()}-${String(today.getMonth()+1).padStart(2,'0')}-${String(today.getDate()).padStart(2,'0')}`;
 const bar=(lab,v,max,col,txt)=>`<div class="rb"><span>${lab}</span><div><i style="width:${Math.min(100,v/max*100)}%;background:${col};box-shadow:0 0 10px ${col}"></i></div><b>${txt}</b></div>`;
 const b0=hm(IN.bed),wake=(b0+IN.sleep)%24;const seg=(a,len,col,lab)=>{const out=[];let s=a%24,l=len;while(l>0){const e=Math.min(24,s+l);out.push(`<i title="${lab}" style="left:${s/24*100}%;width:${(e-s)/24*100}%;background:${col}"></i>`);l-=e-s;s=0}return out.join('')};
 const last7=LOG.slice(-7);
 el.innerHTML=`<style>
 .rw{max-width:1180px;margin:0 auto;padding:84px 20px 40px}.rgrid{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:18px}
 .card{background:var(--panel);border:1px solid var(--line);border-radius:18px;padding:18px}
 .big{display:flex;align-items:baseline;gap:10px}.big b{font-size:64px;line-height:1;color:var(--acc);text-shadow:0 0 24px #7cc4ff88}.big span{color:var(--mute)}
 .rb{display:grid;grid-template-columns:7em minmax(0,1fr) 5.5em;align-items:center;gap:10px;margin:10px 0;font-size:14px}.rb div{height:10px;background:rgba(255,255,255,.07);border-radius:5px;overflow:hidden}.rb i{display:block;height:100%;border-radius:5px}.rb b{text-align:right;font-weight:600}
 .inp{display:grid;grid-template-columns:7em minmax(0,1fr) 4em;align-items:center;gap:10px;margin:12px 0;font-size:14px}.inp input[type=range]{width:100%;accent-color:var(--acc);height:28px}
 .day{position:relative;height:30px;border-radius:8px;background:rgba(255,255,255,.06);overflow:hidden;margin:8px 0 4px}.day i{position:absolute;top:0;bottom:0}
 .ticks{display:flex;justify-content:space-between;font-size:11px;color:var(--mute)}
 .q{display:grid;grid-template-columns:minmax(0,1fr) 9em;gap:10px;align-items:center;padding:10px 0;border-bottom:1px solid var(--line);font-size:14px}.q div{height:8px;background:rgba(255,255,255,.07);border-radius:4px;overflow:hidden}.q i{display:block;height:100%}
 .btn{all:unset;cursor:pointer;padding:10px 16px;border-radius:12px;background:var(--acc);color:#081020;font-weight:800}
 .hist{display:flex;gap:6px;align-items:flex-end;height:80px;margin-top:10px}.hist i{flex:1;background:var(--acc);border-radius:4px 4px 0 0;opacity:.8;min-height:2px}
 details{margin-top:14px;font-size:13px;color:var(--mute)}summary{cursor:pointer;color:var(--ink)}
 @media(max-width:860px){.rgrid{grid-template-columns:1fr}}</style>
 <div class="rw"><h2 style="font-size:30px;margin:0 0 4px">研究力</h2><p style="color:var(--mute);margin:0 0 18px">参考《Rise of Nations》：科技靠"知识"资源推进，图书馆和学者越多，研究越快。这里的资源是你的一天：专注时间是产量，睡眠、运动、能量、环境是加成。</p>
 <div id="planBox"></div>
 <h3 style="font-size:16px;margin:8px 0 10px">今天</h3><div class="rgrid"><div class="card"><div class="big"><b>${c.p}</b><span>研究点 / 天（按今天的输入）</span></div>
 ${bar('专注时间',IN.focus,8,'#f6ae35',IN.focus+' 小时')}${bar('睡眠加成',c.sl,1.05,c.sl<.9?'#e07a6e':'#8eaee0','×'+c.sl.toFixed(2))}${bar('运动加成',c.ex-1,.1,'#c3d3f0','×'+c.ex.toFixed(2))}${bar('能量加成',c.en,1.2,'#a3b8e0','×'+c.en.toFixed(2))}${bar('环境加成',c.env-1,.15,'#6f8fc8','×'+c.env.toFixed(2))}
 <p style="font-size:12.5px;color:var(--mute)">算法：专注小时 × 10 × 睡眠 × 运动 × 能量 × 环境。全部写在下面"依据"里，可以改。</p>
 <h3 style="font-size:15px;margin:16px 0 4px">今天的一天</h3><div class="day">${seg(b0,IN.sleep,'#34477a','睡眠')}${seg(wake+1,IN.focus,'#f6ae35','专注')}${seg(wake+1+IN.focus+1,IN.ex/60,'#c3d3f0','运动')}</div><div class="ticks"><span>0:00</span><span>6:00</span><span>12:00</span><span>18:00</span><span>24:00</span></div>
 <p style="font-size:12.5px;color:var(--mute)">深蓝睡眠（${IN.bed} 睡，约 ${String(Math.floor(wake)).padStart(2,'0')}:${String(Math.round(wake%1*60)).padStart(2,'0')} 起），金色专注，浅蓝运动。位置是示意，时长是真的。</p></div>
 <div class="card"><h3 style="font-size:15px;margin:0 0 6px">输入今天</h3>
 <div class="inp"><span>睡眠</span><input type="range" min="3" max="11" step=".5" id="iS" value="${IN.sleep}"><b>${IN.sleep} 时</b></div>
 <div class="inp"><span>入睡时间</span><input type="time" id="iB" value="${IN.bed}" style="font-size:16px;background:transparent;color:var(--ink);border:1px solid var(--line);border-radius:8px;padding:6px"><b></b></div>
 <div class="inp"><span>运动</span><input type="range" min="0" max="120" step="5" id="iE" value="${IN.ex}"><b>${IN.ex} 分</b></div>
 <div class="inp"><span>能量 / 动力</span><input type="range" min="1" max="10" step="1" id="iN" value="${IN.en}"><b>${IN.en} / 10</b></div>
 <div class="inp"><span>专注时间</span><input type="range" min="0" max="10" step=".5" id="iF" value="${IN.focus}"><b>${IN.focus} 时</b></div>
 <label style="display:flex;gap:8px;align-items:center;font-size:14px;margin:6px 0 14px"><input type="checkbox" id="iP" ${IN.phone?'checked':''} style="width:20px;height:20px;accent-color:var(--acc)">${TX('phone')}</label>
 <button class="btn" id="log">记录今天 +${c.p}</button> <span style="font-size:13px;color:var(--mute);margin-left:8px">累计 ${total} 点 · ${LOG.length} 天</span>
 <div class="hist">${last7.map(x=>`<i title="${x.d}: ${x.p}" style="height:${Math.max(4,x.p/Math.max(...last7.map(y=>y.p),1)*100)}%"></i>`).join('')||'<span style="font-size:12.5px;color:var(--mute)">还没有记录</span>'}</div></div></div>
 <div class="card" style="margin-top:18px"><h3 style="font-size:15px;margin:0 0 4px">研究队列</h3><p style="font-size:12.5px;color:var(--mute);margin:0 0 6px">在 3D 树里点一个未点亮或低等级的细项，按"加入研究队列"。研究点累计到下一级的门槛就算这一轮完成。这只记录投入，<b>不改技能树的等级</b>，等级只看证据。</p>
 ${Q.length?Q.map((q,i)=>{const got=total-q.t0,need=COST[q.g]||600;return `<div class="q"><span><b>${esc(q.n)}</b> ${q.g} → ${NEXT[q.g]||'A'} <button data-rm="${i}" style="all:unset;cursor:pointer;color:var(--mute);margin-left:8px">移除</button></span><span><div><i style="width:${Math.min(100,got/need*100)}%;background:${GC[NEXT[q.g]||'A']};box-shadow:0 0 8px ${GC[NEXT[q.g]||'A']}"></i></div><small style="color:var(--mute)">${Math.min(got,need)} / ${need}</small></span></div>`}).join(''):'<p style="font-size:13px;color:var(--mute)">队列是空的。</p>'}
 <details><summary>依据和可以调的地方</summary><p>睡眠：低于 7 小时每少 1 小时减 12%，最低 ×0.5；这是一个简化。方向来自睡眠剥夺损害注意力和工作记忆的研究（Lim &amp; Dinges, 2010, Psychological Bulletin 的元分析），${TX('r_sleep')}</p><p>运动：当天中等强度运动到 40 分钟，最多 +10%。方向来自运动改善执行功能的综述（Hillman, Erickson &amp; Kramer, 2008, Nature Reviews Neuroscience），${TX('r_ex')}</p><p>能量：1 到 10 分线性对应 ×0.66 到 ×1.2，是自评。${TX('r_env')}</p><p>记录只存在这个浏览器里，换设备或清缓存会没有。</p></details></div></div>`;
 const UNIT={sleep:' 时',ex:' 分',en:' / 10',focus:' 时'};const bind=(id,k,f=Number)=>{const i=document.getElementById(id);i.oninput=()=>{IN[k]=i.type==='checkbox'?i.checked:f(i.value);store.set('km_in',IN);const b=i.parentNode.querySelector('b');if(b&&UNIT[k])b.textContent=IN[k]+UNIT[k];if(i.type==='checkbox')drawR()};i.onchange=()=>{drawR();const n=document.getElementById(id);n&&n.focus()}};
 bind('iS','sleep');bind('iE','ex');bind('iN','en');bind('iF','focus');bind('iP','phone');const ib=document.getElementById('iB');ib.onchange=()=>{IN.bed=ib.value||'00:30';store.set('km_in',IN);drawR()};
 document.getElementById('log').onclick=()=>{const i=LOG.findIndex(x=>x.d===ds);if(i>=0)LOG[i].p=c.p;else LOG.push({d:ds,p:c.p});store.set('km_log',LOG);drawR()};
 el.querySelectorAll('[data-rm]').forEach(b=>b.onclick=()=>{Q.splice(+b.dataset.rm,1);store.set('km_queue',Q);drawR()});renderPlan()}

