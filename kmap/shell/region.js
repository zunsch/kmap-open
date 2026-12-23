// ===== 区域体积：每个领域一层半透明外壳 + 按强弱发光（Bubble Sets / 脑区图谱式） =====
(function(){
const RG=window.REGIONS||[];
const L=NODES.filter(n=>n.side==='L');const byN=new Map();L.forEach(n=>{if(!byN.has(n.n))byN.set(n.n,n)});
const leavesOf=n=>{const o=[];(function w(x){if(x.kind==='leaf')o.push(x);x.kids.forEach(w)})(n);return o};
const G=new THREE.Group();scene.add(G);const LAB=document.createElement('div');LAB.style.cssText='position:absolute;inset:0;pointer-events:none;z-index:2';v3.appendChild(LAB);
const VS=`varying vec3 vN;varying vec3 vV;void main(){vec4 mv=modelViewMatrix*vec4(position,1.);vN=normalize(normalMatrix*normal);vV=normalize(-mv.xyz);gl_Position=projectionMatrix*mv;}`;
const FS=`uniform vec3 c;uniform float a;uniform float rim;varying vec3 vN;varying vec3 vV;void main(){float f=pow(1.-abs(dot(vN,vV)),2.2);gl_FragColor=vec4(c,a*(.35+rim*f));}`;
const R=[];const ico=new THREE.IcosahedronGeometry(1,0);const icoP=[];for(let i=0;i<ico.attributes.position.count;i++)icoP.push(new THREE.Vector3().fromBufferAttribute(ico.attributes.position,i));
RG.forEach(([name,roots],i)=>{const rs=roots.map(r=>byN.get(r)).filter(Boolean);if(!rs.length)return;const lv=[...new Set(rs.flatMap(leavesOf))];if(lv.length<2)return;
 const col=(window.RC&&RC[i])?RC[i].clone():new THREE.Color().setHSL(((i*360/RG.length+200)%360)/360,.62,.58);
 const pts=[];lv.forEach(n=>icoP.forEach(v=>pts.push(n.pos.clone().add(v.clone().multiplyScalar(30)))));
 let geo;try{geo=new THREE.ConvexGeometry(pts)}catch(e){return}
 const mat=new THREE.ShaderMaterial({uniforms:{c:{value:col},a:{value:.1},rim:{value:1.2}},vertexShader:VS,fragmentShader:FS,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,side:THREE.FrontSide});
 const hull=new THREE.Mesh(geo,mat);hull.visible=false;
 // activation glow per lit leaf
 const gl=new THREE.Group();G.add(gl);const sps=lv.map(n=>{const s=new THREE.Sprite(new THREE.SpriteMaterial({map:GLOW,color:col,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,opacity:0}));s.position.copy(n.pos);gl.add(s);return {s,n}});
 const c=new THREE.Vector3();lv.forEach(n=>c.add(n.pos));c.multiplyScalar(1/lv.length);const top=Math.max(...lv.map(n=>n.pos.y));
 const el=document.createElement('div');el.className='rlab';el.style.setProperty('--rc',`#${col.getHexString()}`);LAB.appendChild(el);
 rs.forEach(n=>n.lab&&(n._regRoot=1));(function hide(x){if(x.kind!=='leaf'){if(x.body)x.body.visible=false;if(x.edge)x.edge.visible=false;if(x.core)x.core.visible=false}x.kids.forEach(hide)})({kind:'x',kids:rs});const rad=Math.max(...lv.map(n=>n.pos.distanceTo(c)));const neb=new THREE.Sprite(new THREE.SpriteMaterial({map:GLOW,color:0xf0bd5e,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,opacity:0}));neb.position.copy(c);neb.scale.setScalar(rad*3.2);G.add(neb);R.push({neb,name,rs,lv,hull,mat,sps,col,c,anchor:new THREE.Vector3(c.x,c.y+(top-c.y)*.6,c.z),el})});
// trunks: structural branches as tapered tubes, so the hierarchy reads first
const GR=new THREE.Group();scene.add(GR);const TK=[];TREE_E.forEach(e=>{const [a,b]=e;if(b.kind==='leaf')return;const isR=a.side!=='L';const lv=leavesOf(b);if(!lv.length)return;
 const rad=.7+.3*Math.sqrt(lv.length);const cv=new THREE.CatmullRomCurve3((a.side==='L'?treeC(e):[a.pos,a.pos.clone().lerp(b.pos,.5),b.pos]).map(p=>p.clone()));
 const m=new THREE.MeshBasicMaterial({color:0x5a6684,transparent:true,opacity:.5,depthWrite:false});const t=new THREE.Mesh(new THREE.TubeGeometry(cv,16,rad*(isR?1.25:1),6,false),m);(isR?GR:G).add(t);TK.push({t,m,lv,b,isR})});
const SL=new THREE.Color('#5d6a8c'),HI=new THREE.Color('#f3dca8');
function tcol(){TK.forEach(o=>{const on=o.lv.filter(n=>n.g&&n.g!=='F'&&(o.isR?n.a>.3:n.ta>.5));const fr=on.length/o.lv.length;const av=on.length?on.reduce((s,n)=>s+GV(n.g),0)/on.length:0;const k=Math.min(1,fr*.6+av/5*.6);
 o.m.color.copy(SL).lerp(HI,k*k);o.op=.3+.35*k;o.m.opacity=o.op*(o.k||1)})}
function refresh(){tcol();R.forEach(r=>{const lit=r.lv.filter(n=>n.g&&n.g!=='F'&&n.ta>.5);const v=lit.map(n=>GV(n.g));const avg=v.length?v.reduce((a,b)=>a+b,0)/v.length:0;const best=lit.slice().sort((a,b)=>GV(b.g)-GV(a.g))[0];
 r.str=r.lv.length?lit.length/r.lv.length*.5+avg/5*.5:0;r.fr=r.lv.length?lit.length/r.lv.length:0;r.neb.material.color.set('#4a556f').lerp(new THREE.Color('#f0bd5e'),Math.min(1,r.str*1.4));r.nebT=r.fr<.25?0:.06+.5*r.str*r.str;r.mat.uniforms.a.value=.035+.16*r.str;r.mat.uniforms.rim.value=.8+2.2*r.str;
 r.sps.forEach(o=>{const g=o.n.g&&o.n.g!=='F'?GV(o.n.g):0;o.tgt=g>=3?[0,0,0,.05,.16,.28][g]:0;o.s.material.color.set(g>=4?'#f0bd5e':'#c4cede');o.s.scale.setScalar(70+30*g)});
 r.el.innerHTML=`<b>${esc(r.name)}</b><span>${lit.length}/${r.lv.length}</span>${best?`<small>最强：${esc(best.n)} ${best.g}</small>`:'<small>还是空的</small>'}`;r.el.style.opacity='';r.el.style.setProperty('--s',Math.min(1,r.str*1.6).toFixed(2));r.el.classList.toggle('dim',r.fr<.25);if(r.fr<.25)r.el.querySelector('small').textContent=`空白区 · ${r.lv.length-lit.length} 个未点亮`})}
refresh();
const _rf=refresh;refresh=function(){_rf();const rk=R.slice().sort((a,b)=>b.str-a.str);R.forEach(r=>r.el.classList.toggle('top',rk.indexOf(r)<3))};refresh();
let ON=true;try{ON=localStorage.getItem('km_reg')!=='0'}catch(e){}
const _st=setTime;window.setTime=setTime=function(t){_st(t);refresh()};
const V=new THREE.Vector3();let RECT=[];
(function loop(){requestAnimationFrame(loop);const show=ON&&!v3.hidden&&(VIEW==='L'||VIEW==='A'||VIEW==='B');G.visible=show;const jb=!!(window.__an&&__an.job());GR.visible=!v3.hidden&&(VIEW==='R'||VIEW==='A'||VIEW==='B')&&!jb;const rl=typeof REL!=='undefined'&&REL;TK.forEach(o=>{o.t.visible=!jb;const k=rl?(REL.has(o.b)?1:.08):1;if(o.k!==k){o.k=k;o.m.opacity=(o.op||o.m.opacity)*k}});LAB.style.display=show?'':'none';R.forEach(r=>r.rs.forEach(n=>n.lab&&n.lab.classList.toggle('regHide',show&&SEL!==n)));if(!show)return;RECT=[];
 R.slice().sort((a,b)=>b.str-a.str).forEach(r=>{r.neb.material.opacity+=((r.nebT||0)*(rl?.25:1)-r.neb.material.opacity)*.06;r.el.style.opacity=rl&&!r.lv.some(n=>REL.has(n))?.25:'';r.sps.forEach(o=>{const m=o.s.material;m.opacity+=((o.tgt||0)*(o.n.a||0)-m.opacity)*.08});
  V.copy(r.anchor).project(cam);if(V.z>1){r.el.style.display='none';return}const x=(V.x+1)/2*innerWidth,y=(1-V.y)/2*innerHeight;const far=cam.position.distanceTo(r.anchor)>3200;let ok=null;for(const cm of far?[1]:[0,1]){r.el.classList.toggle('cmp',!!cm);r.el.style.display='';const w=r.el.offsetWidth||90,h=r.el.offsetHeight||30;
   for(const [dx,dy] of [[0,0],[0,h+4],[0,-h-4],[w*.7,0],[-w*.7,0],[w*.7,h],[-w*.7,h]]){const q=[x+dx-w/2,y+dy-h,x+dx+w/2,y+dy];if(!RECT.some(z=>q[0]<z[2]&&q[2]>z[0]&&q[1]<z[3]&&q[3]>z[1])){ok=[x+dx,y+dy,q];break}}if(ok)break}
  if(!ok){r.el.style.display='none';return}RECT.push(ok[2]);r.el.style.transform=`translate(${ok[0]}px,${ok[1]}px) translate(-50%,-100%)`})})();
const sd=document.querySelector('.pane.side');if(sd){const b=document.createElement('button');b.className='b'+(ON?' on':'');b.innerHTML='<span>领域区域<kbd>V</kbd></span>';const f=sd.querySelector('.b');f.parentNode.insertBefore(b,f);
 const tog=()=>{ON=!ON;b.classList.toggle('on',ON);try{localStorage.setItem('km_reg',ON?'1':'0')}catch(e){}};b.onclick=tog;addEventListener('keydown',e=>{if(e.target.tagName==='INPUT')return;if(e.key==='v'||e.key==='V')tog()})}
})();
