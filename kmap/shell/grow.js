// ===== 成长路径、水平对照、思想评、推荐书 =====
(function(){
const GROW=KD.grow||[];
const VAL=KD.val||[];
const TH=KD.th||{};
const BK=KD.bk||{};
// --- node card additions ---
const _s=select;window.select=select=function(n){_s(n);if(!n||n.kind!=='leaf')return;const th=TH[n.n],bk=BK[n.n];if(!th&&!bk)return;const raw=info.querySelector('.gc-raw');if(!raw)return;
 let h='';if(th){const g=th[0]>=2.5?'B':th[0]>=1.5?'C':'D';h+=`<div class="gc-sec">思想评 <small>VALUE 批判性思维量表 · ${th[1].startsWith('盲评')?'两人盲评':'我评的，不是盲评，可信度最低'}</small></div><div class="gc-th"><b>${th[0]}</b><span>${g} 级水平</span><p>${esc(th[1].replace(/^盲评：/,''))}</p></div>`}
 if(bk)h+=`<div class="gc-sec">推荐读</div><div class="gc-bk">📖 ${esc(bk)}</div>`;
 raw.insertAdjacentHTML('beforebegin',h)};
// --- who-am-I cards ---
function growCard(t){const m=t.slice(0,7);const on=GROW.filter(g=>g.a<=m);
 let h=`<section class="card grow"><h3>成长路径 <small>到 ${m} 为止；${TX('grow_sub')}</small></h3>`;
 if(!on.length)return h+`<p>这时还没有记录。</p></section>`;
 h+=`<div class="gr">`+on.map((g,i)=>`<div class="gs ${g.b>=m&&g.a<=m?'now':''}"><div class="gd">${g.a} → ${g.b}</div><div class="gn">${i+1}. ${esc(g.n)}</div><p>${esc(g.me)}</p><p class="gw">${g.gap?'':'最接近：'}${esc(g.who)}</p></div>`).join('')+`</div>`;
 h+=(TX('grow_shape')?`<p class="nt">${TX('grow_shape')}</p>`:'')+`</section>`;return h}
function levelCard(t){const m=t.slice(0,7);const P=VAL.filter(v=>v.d<=m);const W=560,H=170,x0=40,x1=W-10;const tA=new Date(KD.valStart||(((KD.months&&KD.months[0])||TNOW.slice(0,7))+'-01')),tB=new Date(TNOW.slice(0,4)+'-12-31');
 const X=d=>x0+(new Date(d+'-15')-tA)/(tB-tA)*(x1-x0),Y=s=>H-24-(s-1)/3*(H-40);
 let svg=`<svg viewBox="0 0 ${W} ${H}" style="width:100%;max-width:${W}px">`;
 [1,2,3,4].forEach(s=>svg+=`<line x1="${x0}" x2="${x1}" y1="${Y(s)}" y2="${Y(s)}" stroke="rgba(255,255,255,.07)"/><text x="${x0-6}" y="${Y(s)+4}" text-anchor="end" fill="#8a93a8" font-size="10">${s}</text>`);
 [[2.0,'大学低年级作业常见 ≈2',.7,''],[2.35,'大学临近毕业平均 ≈2.35',.45,'stroke-dasharray="5 4"']].forEach(([v,l,o,da])=>svg+=`<line x1="${x0}" x2="${x1}" y1="${Y(v)}" y2="${Y(v)}" stroke="rgba(255,224,138,${o})" ${da}/><text x="${x1-4}" y="${Y(v)-4}" text-anchor="end" fill="#ffe08a" font-size="10" opacity=".85">${l}</text>`);
 P.forEach(v=>svg+=v.b?`<circle cx="${X(v.d)}" cy="${Y(v.s)}" r="5.5" fill="#ffd77a" stroke="#ffd77a" stroke-width="1.6"><title>${v.d} ${v.n} ${v.s}${TX('val_b')}</title></circle>`:`<circle cx="${X(v.d)}" cy="${Y(v.s)}" r="3.5" fill="none" stroke="rgba(160,170,190,.55)" stroke-width="1.2"><title>${v.d} ${v.n} ${v.s}（单个评分者，不是盲评，不计入）</title></circle>`);
 (()=>{const o=[];for(let y=tA.getFullYear();y<=tB.getFullYear();y++)['01','07'].forEach(mm=>{const m=y+'-'+mm;if(new Date(m+'-15')>=tA&&m<=TNOW.slice(0,7))o.push(m)});return o})().forEach(d=>svg+=`<text x="${X(d)}" y="${H-6}" text-anchor="middle" fill="#8a93a8" font-size="10">${d}</text>`);svg+='</svg>';
 const best=P.filter(v=>v.b).sort((a,b)=>b.s-a.s)[0];
 return `<section class="card lvl"><h3>水平对照 <small>VALUE 量表，满分 4</small></h3>${svg}<p class="nt">${TX('val_note')}${best?`到 ${m} 为止盲评最高的是《${esc(best.n)}》${best.s} 分。`:''}</p>
 <p class="nt">两条参考线来自大学的实测：低年级作业多数是 2 分（Toledo 大学 VALUE Institute），临近毕业平均约 2.3 到 2.4（马萨诸塞州公立四年制院校 2017、2019 年）。那些分数是受过训练的大学老师给的，这里是 AI 给的，两者没有做过对照，所以只能粗看高还是低，不能说"已经到某个年级的水平"。量表分数是等级，不能换算成百分位。</p></section>`}
const _r=renderTop;window.renderTop=renderTop=function(){_r();const el=document.getElementById('idtop');if(!el)return;const nx=el.querySelector('.card.nxt')||el.querySelector('.card.arch');const d=document.createElement('div');d.innerHTML=growCard(TT)+levelCard(TT);[...d.children].reverse().forEach(c=>nx?nx.after(c):el.appendChild(c))};
})();
