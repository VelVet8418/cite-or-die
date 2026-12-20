/* Original miniature for cite-or-die. Coordinates in pressroom units, +Z faces the reader. */
(()=>{
'use strict';
const mount=document.getElementById('studio'), canvas=document.getElementById('building');
let paused=mount?.dataset.paused==='true';
if(!mount||!canvas||!window.T) return;
let renderer;
try {
  const config={alpha:true,antialias:true,powerPreference:'low-power'};
  const context=canvas.getContext('webgl2',config);
  if(!context)return;
  renderer=new T.WebGLRenderer({canvas,context,...config});
} catch { return; }
const scene=new T.Scene(),cam=new T.OrthographicCamera(-7,7,6,-6,.2,80);
renderer.outputColorSpace=T.SRGBColorSpace;
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=T.PCFSoftShadowMap;
let seed=2629;
function ran(){seed=seed*16807%2147483647;return seed/2147483647}
const pi=Math.PI,tau=2*pi;
const paint=new Map(), shapes=new Map();
const ink=0x142235,metal=0x344758,steel=0x789399,cream=0xf8e9c3,oak=0xb26c40,wood=0x72422c,brass=0xd49343,teal=0x146266,mint=0x4fa097,red=0xb53b2c,paper=0xffefcf;
function color(c,lit=false){
 if(typeof c==='object')return c;
 const key=c+' '+lit;
 if(!paint.has(key))paint.set(key,lit?new T.MeshBasicMaterial({color:c}):new T.MeshLambertMaterial({color:c}));
 return paint.get(key);
}
const neon=c=>color(c,true);
function group(parent,x=0,y=0,z=0){
 const g=new T.Group();parent.add(g);g.position.set(x,y,z);return g;
}
const building=group(scene),fixed=group(building);
function add(parent,shape,c,x,y,z){
 const o=new T.Mesh(shape,color(c)); o.position.set(x,y,z);
 o.receiveShadow=true;o.castShadow=!o.material.isMeshBasicMaterial;parent.add(o);return o;
}
function geo(id,fn){if(!shapes.has(id))shapes.set(id,fn());return shapes.get(id)}
function box(g,c,x,y,z,w,h,d,bevel=0){
 const s=bevel?geo([w,h,d,bevel].join(),()=>new T.RoundedBoxGeometry(w,h,d,1,bevel)):geo('cube',()=>new T.BoxGeometry());
 const o=add(g,s,c,x,y,z);
 if(!bevel)o.scale.set(w,h,d);
 return o;
}
function cyl(g,c,x,y,z,r,h,axis='y',r2=r,n=20){
 const s=geo('c'+[n,r2/r].join(),()=>new T.CylinderGeometry(r2/r,1,1,n));
 const o=add(g,s,c,x,y,z);o.scale.set(r,h,r);
 if(axis==='x')o.rotation.z=pi/2;
 if(axis==='z')o.rotation.x=pi/2;
 return o;
}
function ball(g,c,x,y,z,a,b=a,d=a){
 const o=add(g,geo('ball',()=>new T.SphereGeometry(1,16,10)),c,x,y,z);o.scale.set(a,b,d);return o;
}
function ring(g,c,x,y,z,r,t){
 return add(g,geo('ring'+[r,t].join(),()=>new T.TorusGeometry(r,t,10,36)),c,x,y,z);
}
function line(g,c,a,b,r){
 const v=new T.Vector3(...a),end=new T.Vector3(...b),diff=end.sub(v);
 const o=cyl(g,c,0,0,0,r,diff.length(),'y',r,9);
 o.position.copy(v.addScaledVector(diff,.5));o.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),diff.normalize());return o;
}
function painted(w,h,draw,lit=true){
 const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'),w,h);
 const map=new T.CanvasTexture(c);map.colorSpace=T.SRGBColorSpace;map.anisotropy=4;
 return lit?new T.MeshBasicMaterial({map,transparent:true,depthWrite:false,side:T.DoubleSide}):new T.MeshLambertMaterial({map,side:T.DoubleSide});
}
function flat(g,c,x,y,z,w,h){
 const o=add(g,geo('plane',()=>new T.PlaneGeometry()),c,x,y,z);o.scale.set(w,h,1);o.castShadow=false;return o;
}
const shadow=painted(128,128,(x)=>{
 const grad=x.createRadialGradient(64,64,0,64,64,64);grad.addColorStop(0,'#130b0ad6');grad.addColorStop(.57,'#18101780');grad.addColorStop(1,'#170f0f00');x.fillStyle=grad;x.fillRect(0,0,128,128);
});
function shade(g,x,y,z,w,d){const s=flat(g,shadow,x,y,z,w,d);s.rotation.x=-pi/2;return s}
const halo=painted(128,128,(c)=>{
 const grad=c.createRadialGradient(64,64,0,64,64,64);grad.addColorStop(0,'#fff5cded');grad.addColorStop(.17,'#ffd27778');grad.addColorStop(.5,'#ff92352c');grad.addColorStop(1,'#ffc67800');c.fillStyle=grad;c.fillRect(0,0,128,128);
});
function glow(g,x,y,z,size,intensity=.5){
 const light=new T.Sprite(new T.SpriteMaterial({map:halo.map,blending:T.AdditiveBlending,opacity:intensity,transparent:true,depthWrite:false}));
 g.add(light);light.position.set(x,y,z);light.scale.set(size,size,1);return light;
}
function point(g,x,y,z,power,distance,c=0xffaf56){
 const o=new T.PointLight(c,power,distance,1.65);g.add(o);o.position.set(x,y,z);return o;
}
const form=painted(384,500,(c,w,h)=>{
 c.fillStyle='#fff2d5';c.fillRect(0,0,w,h);
 c.fillStyle='#232939';c.textAlign='center';c.font='900 55px Georgia';c.fillText('Cite or Die',w/2,67);
 c.fillRect(18,82,w-36,6);c.fillRect(18,93,w-36,2);
 c.font='bold 29px Georgia';c.fillText('THE NIGHT EDITION',w/2,135);
 c.fillStyle='#46616a';c.fillRect(22,158,216,120);c.fillStyle='#dcc29b';c.beginPath();c.arc(90,198,24,0,tau);c.fill();
 c.fillStyle='#25323b';for(let j=0;j<12;j++)c.fillRect(22+j*18,222+ran()*20,19,53);
 for(let i=0;i<3;i++)for(let j=i===2?0:12;j<28;j++){c.fillRect(22+116*i,157+j*11,65+ran()*38,5)}
 c.strokeStyle='#cc3126';c.lineWidth=6;c.beginPath();c.ellipse(269,323,70,31,-.27,0,tau);c.stroke();
},false);
function sheet(g,x,y,z,w=.6,d=.75,angle=0,printed=true){
 const p=group(g,x,y,z);p.rotation.y=angle;
 box(p,paper,0,0,0,w,.018,d);
 if(printed)flat(p,form,0,.011,0,w*.98,d*.98).rotation.x=-pi/2;
 return p;
}
function stack(g,x,y,z,n=6,w=.64,d=.83){
 shade(g,x,y+.012,z,w*1.6,d*1.6);
 const p=group(g,x,y,z);p.rotation.y=ran()*.23-.1;
 for(let j=0;j<n;j++) box(p,[paper,0xc5aa83,0xf0e4c9][j%3],0,.021+.037*j,0,w,.038,d).rotation.y=(ran()-.5)*.09;
 sheet(p,0,.037*n+.015,0,w,d,.025);
}
function sign(g,text,x,y,z,w,h,fg='#ffdfac',bg='',face='Georgia'){
 const mat=painted(text.length===1?192:1024,192,(c,W,H)=>{
  if(bg){c.fillStyle=bg;c.fillRect(0,0,W,H)}
  c.fillStyle=fg;c.textAlign='center';c.textBaseline='middle';c.font='900 150px '+face;
  c.fillText(text,W/2,H*.54,W*.95);
 });
 return flat(g,mat,x,y,z,w,h);
}
// The two floors share continuous brickwork, front lintels and a copper downpipe.
for (const [y,h] of [[-.31,.6],[3.29,.28],[6.81,.24]]) {
 box(fixed,ink,0,y,0,9.85,h,5.62,.065);
 box(fixed,metal,0,y+h*.48,0,9.98,.105,5.76,.035);
 box(fixed,brass,0,y+h*.48-.112,2.831,9.81,.033,.035);
}
const floors=[.046,3.484];
for(let level=0;level<2;level++){
 const y=floors[level],wall=level?0x456569:0x425461;
 for(let i=0;i<18;i++)box(fixed,level?[0x995d36,0xa86b41,0x995732][i%3]:[0x505761,0x555e67][i%2],0,y,-2.55+.30*i,9.43,.065,.288);
 box(fixed,wall,0,y+1.55,-2.58,9.6,3.25,.2);
 box(fixed,wall,-4.7,y+1.55,0,.18,3.23,5.38);
 for(const x of [-4.65,4.65]){
  box(fixed,metal,x,y+1.54,2.55,.315,3.19,.34,.03);
  for(const h of [.16,2.96])box(fixed,ink,x,y+h,2.55,.45,.25,.44,.025);
 }
 for(const h of [.09,3.02])box(fixed,wood,0,y+h,-2.44,9.6,.16,.115);
 for(let i=0;i<19;i++)box(fixed,0x314a4d,-4.5+i*.5,y+.52,-2.44,.473,.91,.06);
 box(fixed,oak,0,y+1,-2.38,9.47,.08,.12);
 // Deep, mullioned windows in the side elevation.
 for (const z of [-2.42,-.05,2.43]){
  box(fixed,0x364552,4.68,y+1.55,z,.29,3.2,.49);
  for(let k=0;k<12;k++)box(fixed,k%3?0x4f5055:0x70493b,4.84,y+.13+k*.264,z,.065,.238,k%2?.47:.54);
 }
 for (const z of [-1.24,1.19]){
  for(const h of [.31,2.96])box(fixed,metal,4.7,y+h,z,.3,.61,2.04);
  box(fixed,ink,4.69,y+1.62,z,.16,2.17,2.02);
  for(let i=0;i<3;i++)for(let j=0;j<3;j++)
   box(fixed,neon([0xe18a46,0xf8bc63,0x955034,0xffd889][(i+j+level)%4]),4.79,y+.99+.636*j,z-.58+i*.58,.055,.57,.51);
  box(fixed,0x737c82,4.84,y+.62,z,.44,.13,2.14);
  box(fixed,metal,4.84,y+2.66,z,.4,.13,2.14);
 }
}
for(let i=0;i<9;i++)box(fixed,0x19222e,0,-.37+i*.065,2.845,9.75,.036,.067);
cyl(fixed,brass,4.99,3.17,2.12,.068,6.71);
for(let i=0;i<=4;i++)cyl(fixed,wood,4.99,i*1.6,2.12,.105,.085);
for(const y of [3.18,6.65]){
 box(fixed,0x213042,0,y,2.51,9.62,.22,.27);
 for(let i=0;i<17;i++)cyl(fixed,steel,i*.56-4.48,y,2.651,.035,.02,'z');
}
function windowPane(x,y,w,h){
 box(fixed,0x192739,x,y,-2.34,w+.15,h+.16,.18);
 for(let i=0;i<4;i++)for(let j=0;j<3;j++){
  box(fixed,neon([0x516a89,0x597698,0x405876][j]),x+(i-1.5)*w/4,y+(j-1)*h/3,-2.234,w/4-.045,h/3-.06,.055);
 }
 for(let i=0;i<16;i++)box(fixed,0x253b51,x+(ran()-.5)*(w-.12),y-h/2+.19,-2.191,ran()*.21+.07,.3+ran()*.38,.04);
 box(fixed,oak,x,y-h/2,-2.19,w+.3,.105,.38);
}
windowPane(-2.3,5.29,3.15,2.22);windowPane(2.42,1.85,2.73,1.96);

// Rooftop. Individual letter lights sit on an iron truss.
const rooftop=group(fixed,0,7,0);
for(const z of [-2.57,2.57])box(rooftop,metal,0,.07,z,9.8,.15,.15);
for(const x of [-4.72,4.72])box(rooftop,metal,x,.07,0,.15,.15,5.2);
for(let i=0;i<9;i++)box(rooftop,0x374453,i-4,.022,0,.95,.026,5.13);
const board=group(rooftop,-.38,.96,1.43);
for(const x of [-3.38,-1.22,1.22,3.38]){
 box(board,metal,x,-.13,0,.12,1.68,.13);
 line(board,metal,[x,.53,-.04],[x,-.92,-1.27],.062);
 box(board,steel,x,-.93,0,.36,.1,.35);
}
for(const h of [-.61,.6])box(board,metal,0,h,0,7.46,.08,.07);
box(board,0x261b20,0,0,0,7.65,1.33,.2,.07);
box(board,0x922e1e,0,0,.115,7.6,1.285,.05);
box(board,neon(0xff9356),0,0,.148,7.47,1.17,.02);
box(board,neon(0x742c25),0,0,.165,7.425,1.12,.02);
sign(board,'CITE OR DIE',0,.025,.185,7.05,1.34,'#ffedb2');
for(let i=0;i<15;i++)for(const h of [-.633,.633]) {
 const x=(i-7)*.51;
 ball(board,neon(0xffd285),x,h,.162,.026);
 if(i%3===1)glow(board,x,h,.199,.38,.55)
}
for(const x of [-3,0,3])glow(board,x,.1,.25,2.2,.16);
const water=group(rooftop,3.04,0,-.88);
for(let i=0;i<4;i++){
 const x=i%2?.52:-.52,z=i>1?.52:-.52;
 box(water,metal,x,.53,z,.09,1.13,.09);
 line(water,metal,[x,.05,z],[-x,1,z],.032);
}
cyl(water,0x854631,0,1.55,0,.87,1.35,'y',.87,24);
for(let i=0;i<24;i++)box(water,wood,.87*Math.sin(tau*i/24),1.52,.87*Math.cos(tau*i/24),.027,1.35,.028);
for(const h of [.88,1.22,1.99,2.18])cyl(water,ink,0,h,0,.9,.063);
cyl(water,0x31475c,0,2.46,0,.99,.51,'y',.06,24);
cyl(water,brass,0,2.77,0,.05,.2);
const beacon=ball(water,neon(0xff4e2a),0,2.93,0,.078);glow(water,0,2.94,0,.67,.8);
const pole=group(rooftop,-3.6,0,-1.75);
cyl(pole,steel,0,1.41,0,.04,2.82);
for(let i=0;i<5;i++)cyl(pole,steel,0,1.54+i*.28,0,.024,1.42-i*.14,'x');
line(pole,metal,[0,1.6,0],[-.81,0,.54],.021);
line(pole,metal,[0,1.6,0],[.86,0,-.44],.021);
for(const x of [-1.96,-.53]){
 box(rooftop,0x465463,x,.235,-.75,1.1,.47,1.17,.05);
 cyl(rooftop,ink,x,.52,-.75,.44,.1);
 for(let i=-3;i<=3;i++)box(rooftop,steel,x+i*.1,.59,-.75,.026,.025,.8-.039*i*i);
}
// Wall clock and the chief editor's board.
const clock=group(fixed,.25,5.69,-2.12);
cyl(clock,ink,0,0,0,.63,.19,'z',.63,48);cyl(clock,neon(0xffedc8),0,0,.125,.558,.08,'z',.558,48);
ring(clock,brass,0,0,.175,.567,.042);
for(let i=0;i<12;i++)box(clock,ink,.47*Math.sin(i*pi/6),.47*Math.cos(i*pi/6),.185,.034,.095,.021).rotation.z=-i*pi/6;
line(clock,ink,[0,0,.195],[-.24,.18,.195],.034);
line(clock,ink,[0,0,.195],[.32,.23,.195],.022);
ball(clock,red,0,0,.21,.049);
const second=group(building,.25,5.69,-1.89);
box(second,red,0,.184,0,.018,.58,.022);
box(fixed,wood,2.57,5.41,-2.27,2.96,1.75,.19,.06);
box(fixed,0xac7a4a,2.57,5.41,-2.15,2.8,1.59,.04);
for(let i=0;i<7;i++){
 const x=1.54+i%4*.667,y=i<4?5.75:5.04;
 const note=group(fixed,x,y,-2.096+ran()*.03);note.rotation.z=(ran()-.5)*.42;
 box(note,[paper,0xffca57,0xdd9f70,0xc2d4cf][i%4],0,0,0,.49,.6,.02);
 for(let j=0;j<4;j++)box(note,0x806c5a,-.04,.15-j*.1,.016,.3+ran()*.08,.016,.01);
 ball(note,red,0,.245,.045,.035);
}
for(const [a,b] of [[[1.54,5.9],[2.82,5.33]],[[2.82,5.33],[3.56,6]],[[2.82,5.33],[1.5,5.23]]])line(fixed,red,[...a,-2],[...b,-2],.013);
// Books, drawers and a rolling desk chair.
function cabinet(g,x,y,z,w,levels){
 const unit=group(g,x,y,z);
 box(unit,0x1d343b,0,levels*.218,0,w,levels*.44,.84,.04);
 for(let j=0;j<levels;j++){
  box(unit,0x38585a,0,.23+j*.435,.446,w-.06,.387,.069,.024);
  box(unit,brass,0,.28+j*.435,.5,.29,.139,.018);
  box(unit,cream,0,.28+j*.435,.517,.23,.086,.016);
  box(unit,ink,0,.14+j*.435,.53,.31,.05,.063,.02);
 }
}
function books(g,x,y,z,n){
 for(let k=0;k<n;k++){
  const h=.58+.32*ran();
  box(g,[red,0x34766f,0xd29545,ink,0xc57e48][k%5],x+k*.157,y+h/2,z,.15,h,.43,.02);
  box(g,cream,x+k*.157,y+h-.165,z+.219,.102,.042,.01);
 }
}
cabinet(fixed,-3.88,3.524,-1.4,.99,4);books(fixed,-4.21,5.29,-1.36,5);
cabinet(fixed,.66,3.524,-1.7,1.13,2);stack(fixed,.66,4.42,-1.71,9);
cabinet(fixed,3.69,3.524,-1.61,1.04,3);books(fixed,3.34,4.86,-1.51,5);
const chair=group(fixed,-1.97,3.53,-.97);
cyl(chair,metal,0,.4,0,.077,.8);
for(let i=0;i<5;i++){
 const leg=group(chair);leg.rotation.y=i*tau/5;line(leg,metal,[0,.15,0],[.56,.084,0],.052);ball(leg,ink,.54,.07,0,.073);
}
box(chair,0x6e3123,0,.84,0,1.15,.21,.89,.093);
for(let x of [-.43,.43])box(chair,wood,x,1.43,-.33,.09,1.09,.091);
box(chair,0x964834,0,1.68,-.37,1.23,.72,.17,.085);
for(let i=-2;i<=2;i++)ball(chair,brass,i*.235,1.68,-.269,.027);
function table(x,w,z){
 const t=group(fixed,x,3.51,z);
 for(const dx of [w/2-.2,.2-w/2])for(const dz of [-.65,.65]){
  box(t,wood,dx,.628,dz,.16,1.24,.16);
  box(t,brass,dx,.105,dz,.177,.167,.17);
 }
 box(t,wood,0,1,.04,w-.25,.32,1.41);
 box(t,oak,0,1.26,0,w,.15,1.88,.044);
 for(let i=0;i<3;i++){
  box(t,0x915632,(i-1)*(w-.22)/3,1.02,.76,(w-.28)/3-.05,.247,.08,.014);
  ball(t,brass,(i-1)*(w-.22)/3,1.02,.84,.057);
 }
 return group(t,0,1.34,0);
}
const writer=table(-2.09,4.29,.78),reader=table(2.39,3.64,.54);
function lamp(g,x,z,dir){
 const l=group(g,x,0,z);
 cyl(l,ink,0,.063,0,.265,.095);
 cyl(l,brass,0,.14,0,.19,.09,'y',.1);
 line(l,brass,[0,.15,0],[-.12*dir,.92,0],.045);
 ball(l,ink,-.12*dir,.92,0,.086);
 for(const dz of [-.055,.055]) line(l,teal,[-.12*dir,.92,dz],[.45*dir,1.32,dz],.032);
 const shade=group(l,.48*dir,1.28,0);shade.rotation.z=dir*.21;
 cyl(shade,0x0b6258,0,-.16,0,.396,.357,'y',.142);
 cyl(shade,brass,0,-.336,0,.414,.038);
 cyl(shade,neon(0xffedad),0,-.36,0,.384,.027);
 ball(shade,neon(0xfff1c7),0,-.38,0,.132,.1,.13);
 glow(shade,0,-.449,.095,1.23,.8);
 point(l,.59*dir,.67,.073,1.93,2.56,0xffce76);
}
lamp(writer,-1.74,-.12,1);lamp(reader,1.46,-.21,-1);
function cup(g,x,z){
 const c=group(g,x,0,z);shade(c,0,.015,0,.56,.48);
 cyl(c,cream,0,.18,0,.143,.33,'y',.167);cyl(c,wood,0,.346,0,.146,.012);
 ring(c,cream,.165,.207,0,.097,.027);
}
cup(writer,.945,.44);cup(reader,-1.27,.33);
stack(writer,1.47,.012,-.29,6,.73,.9);
stack(reader,-1.13,.01,-.4,7,.59,.62);
sheet(reader,.19,.018,.16,1.2,1.3,.25);sheet(reader,-.16,.056,.13,1.03,1.26,-.18);
line(reader,red,[-.32,.102,.47],[.38,.102,.15],.028);
ring(reader,brass,.555,.127,.29,.24,.031).rotation.x=-pi/2;
line(reader,ink,[.75,.125,.45],[1.11,.09,.78],.055);
const type=group(writer,-.36,0,.09);type.rotation.y=.12;
shade(type,0,.014,0,2.16,1.85);
box(type,ink,0,.113,0,1.38,.21,1.095,.08);
box(type,0x206d64,0,.33,-.213,1.37,.46,.72,.11);
box(type,metal,0,.242,.259,1.29,.095,.59,.035).rotation.x=.18;
for(let i=0;i<3;i++)for(let j=-5;j<=5;j++)
 cyl(type,j===-5&&i===0?red:cream,j*.103,.319+(2-i)*.026,.169+i*.122,.039,.06);
box(type,cream,0,.297,.521,.62,.046,.065,.02);
cyl(type,ink,0,.579,-.39,.115,1.69,'x');
for(const dx of [-.81,.81])cyl(type,brass,dx,.579,-.39,.129,.04,'x');
const manuscript=group(building,-2.5,5.42,.49);manuscript.rotation.x=-.14;
box(manuscript,paper,0,.294,0,.98,.722,.02);
for(let i=0;i<5;i++)box(manuscript,ink,-.1,.54-i*.094,.017,.43+.225*ran(),.022,.009);
box(manuscript,red,.255,.266,.014,.137,.046,.02);

// Press. The paper travels through counter-rotating steel cylinders.
const press=group(fixed,.23,.096,.46),wheels=[],prints=[];
shade(press,0,.012,.15,6.8,3.6);
box(press,ink,0,.16,0,4.83,.26,2.4,.08);
box(press,0x195454,0,.411,.02,4.51,.47,2.1,.11);
for(const x of [-1.46,1.49]){
 box(press,0x1b6566,x,1.29,0,.37,1.89,1.71,.13);
 box(press,0x38857b,x,2.18,0,.48,.25,1.76,.062);
 for(const y of [.73,1.49,2.04])ball(press,brass,x,y,.867,.07);
}
for(let i=0;i<3;i++){
 const y=.895+i*.527;
 cyl(press,i===1?0xf4c993:0x304049,0,y,.21,.254,2.6,'x',.254,32);
 for(const x of [-1.17,1.17])cyl(press,brass,x,y,.21,.27,.093,'x');
}
cyl(press,cream,0,2.266,-.501,.433,2.51,'x',.433,36);
cyl(press,metal,0,2.266,-.501,.109,3.63,'x');
for(let x of [-1.64,1.66]){
 const rotor=group(building,x+.23,1.358,1.407);wheels.push(rotor);
 ring(rotor,0x92321d,0,0,0,.661,.078);
 ring(rotor,brass,0,0,.035,.662,.025);
 for(let i=0;i<6;i++)box(rotor,red,0,0,0,1.275,.059,.082).rotation.z=i*pi/6;
 cyl(rotor,ink,0,0,0,.177,.144,'z');cyl(rotor,brass,0,0,.096,.101,.083,'z');
}
box(press,metal,0,.642,1.032,2.58,.127,1.68).rotation.x=.22;
for(let i=0;i<3;i++){
 const p=group(building,.23,.887,1.11);p.rotation.x=.22;
 sheet(p,0,0,0,1.72,1.12,0);prints.push(p)
}
for(let i=0;i<3;i++)cyl(press,i===1?red:brass,2.007,.693,.57-i*.26,.084,.174);
for(const z of [-.35,.52,1.39])stack(fixed,3.49,.109,z,z===.52?19:12,1.31,.93);
for(let j=0;j<3;j++)stack(fixed,-3.517,.109,.17+.83*j,21-j*6,1.39,.81);
for(const x of [-3.57,-2.91,-2.25,-1.59])cyl(fixed,0xb79369,x,.96,-1.69,.32,1.78);
for(const x of [-3.04,2.73]){
 const l=group(fixed,x,3.096,.06);
 cyl(l,ink,0,-.19,0,.032,.38);
 cyl(l,teal,0,-.516,0,.46,.3,'y',.13);
 cyl(l,neon(0xffecaa),0,-.675,0,.436,.029);
 glow(l,0,-.769,.07,1.67,.59);
}
point(fixed,-2.2,2.18,.89,5.91,4.66);
point(fixed,2.57,2.1,1.18,6.18,4.71);
point(fixed,-1.47,5.49,1.79,4.07,4.3,0xffae4a);
point(fixed,2.1,5.6,.14,4.5,4.9,0xffb660);
// Small illuminated details on the outer wall and overhead trim.
for(let i=0;i<3;i++){
 const p=group(fixed,4.68,5.84-i*.799,2.878);
 box(p,0x743222,0,0,0,.682,.704,.32,.05);
 box(p,neon(0xff7444),0,0,.17,.624,.646,.022);
 box(p,neon(0x88221c),0,0,.19,.559,.581,.02);
 sign(p,'编辑部'[i],0,0,.208,.72,.73,'#ffecb5','',"'Microsoft YaHei', sans-serif");
}
for(let floor of [3.07,6.51])for(let i=0;i<8;i++){
 const x=-4.11+1.17*i;
 box(fixed,neon(0xffc872),x,floor,2.53,.085,.075,.072);
 glow(fixed,x,floor-.03,2.58,.515,.28);
}
// Resident black cat.
const cat=group(fixed,3.12,4.89,1.265);
ball(cat,ink,0,.28,0,.222,.306,.194);
ball(cat,ink,0,.577,.034,.24,.211,.19);
for(const x of [-.148,.148]){
 cyl(cat,ink,x,.777,.031,.116,.215,'y',.012,4).rotation.z=-x;
 ball(cat,neon(0xffcc55),x*.655,.607,.212,.032,.043,.018);
}
cyl(cat,red,0,.407,.024,.19,.054);ball(cat,brass,0,.386,.207,.044);
const tail=group(building,3.264,4.974,1.303);
line(tail,ink,[0,0,0],[.308,.116,0],.051);line(tail,ink,[.308,.116,0],[.415,.356,0],.049);ball(tail,ink,.415,.356,0,.05);
point(fixed,-3.5,1.6,-.5,6.83,4.7,0xff8732);
point(fixed,.18,5.2,-1,5.6,4.9,0xff9846);
point(fixed,3.5,1.38,1.92,4.48,3.85,0xffa44c);
for (const y of [3.02,6.46]){
 box(fixed,neon(0xffad49),0,y,2.4,8.94,.034,.09);
 for(let j=0;j<4;j++)glow(fixed,-3.5+2.29*j,y-.03,2.45,1.17,.24);
}
for(const x of [-3.97,-1.27,1.51,3.59]){
 const wire=group(fixed,x,1.6,-2.12);
 cyl(wire,brass,0,0,0,.039,2.85);
}
for(const x of [-4.56,4.56]){
 for(let i=0;i<18;i++){
  box(fixed,0x475263,x,3.49+i*.171,2.737,.079,.146,.039);
  box(fixed,0x394754,x,.08+i*.171,2.737,.079,.146,.039);
 }
}
const key=new T.DirectionalLight(0xffd4a0,1.78);key.position.set(-5,12,8);scene.add(key);
key.castShadow=true;key.shadow.mapSize.set(1024,1024);
Object.assign(key.shadow.camera,{near:.2,far:43,left:-11,right:11,top:12,bottom:-8});
key.shadow.bias=-.0006;key.shadow.normalBias=.018;
const rim=new T.DirectionalLight(0x81b6f8,1.38);rim.position.set(6,9,-10);scene.add(rim);
scene.add(new T.HemisphereLight(0x98c1ec,0xb57754,1.05));
// Batch static surfaces into two vertex-coloured meshes. Textures remain separate.
function bake(group){
 group.updateMatrixWorld(true);
 const inverse=group.matrixWorld.clone().invert();
 for(const lit of [false,true]){
  const parts=[],originals=[];
  group.traverse(o=>{
   if(!o.isMesh||o.material.map||!!o.material.isMeshBasicMaterial!==lit)return;
   const part=o.geometry.index?o.geometry.toNonIndexed():o.geometry.clone();
   part.applyMatrix4(new T.Matrix4().multiplyMatrices(inverse,o.matrixWorld));
   const n=part.attributes.position.count,arr=new Float32Array(n*3);
   for(let i=0;i<n;i++)o.material.color.toArray(arr,3*i);
   part.setAttribute('color',new T.BufferAttribute(arr,3));parts.push(part);originals.push(o);
  });
  if(parts.length){
   const result=T.mergeGeometries(parts);
   if(result){
    const mesh=new T.Mesh(result,lit?new T.MeshBasicMaterial({vertexColors:true}):new T.MeshLambertMaterial({vertexColors:true}));
    mesh.receiveShadow=mesh.castShadow=!lit;
    originals.forEach(o=>o.removeFromParent());group.add(mesh);
   }
   for(const part of parts)part.dispose();
  }
 }
}
bake(fixed);wheels.forEach(bake);bake(manuscript);bake(tail);
renderer.shadowMap.autoUpdate=false;renderer.shadowMap.needsUpdate=true;
const poses=[
 // position of interest, field height, horizontal angle, elevation
 [0,4.47,.04,12.75,.43,.175],
 [-1.8,5.02,.45,5.39,.297,.194],
 [2.02,5.12,.32,5.2,-.218,.18],
 [.1,1.49,.72,5.6,.29,.16],
 [0,1.31,1.2,3.73,-.06,.189]
];
let pose=poses[0].slice(),index=0,axis=0,lift=0,visible=true,drag=0,startX=0,startAngle=0,dirty=true;
const goal=()=>poses[index];
let width=1,height=1;
function size(){
 width=Math.max(1,mount.clientWidth);height=Math.max(1,mount.clientHeight);
 renderer.setPixelRatio(Math.min(devicePixelRatio||1,1.65,1440/Math.max(width,height)));
 renderer.setSize(width,height,false);dirty=true;
}
size();new ResizeObserver(size).observe(mount);
// Pass the signed sheet between desks, then feed it down to the press.
const courier=sheet(building,0,0,0,.99,1.24);
let flight=null,arrival=0;
const paths={
 2:[[-2.54,5.58,.54],[-1.88,6.87,2.32],[1.73,6.12,2.61],[2.35,5,.69]],
 3:[[2.35,5,.69],[2.4,5.69,5.1],[.6,3.15,4.5],[.24,1.02,1.07]]
};
function view(i){
 if(!poses[i])return;
 flight=!paused&&i===index+1?paths[i]:null;
 arrival=0;index=i;drag=axis=lift=0;
 if(paused)pose=goal().slice();
 dirty=true;
}
window.addEventListener('press:focus',e=>view(e.detail));
view(Number(mount.dataset.pose||0));
window.addEventListener('press:pause',e=>{
 paused=e.detail;dirty=true;
 if(paused){axis=lift=0;flight=null;}
});
let flash=null;
window.addEventListener('press:verdict',e=>{
 if(paused)return;
 const colors={KEEP:0x4effbf,KILL:0xff522c,FIX:0xffb526};
 if(flash)building.remove(flash);
 const [x,y]=goal();flash=point(building,x,y+.35,2.12,12,4.27,colors[e.detail]);
});
canvas.addEventListener('pointerdown',e=>{
 startX=e.clientX;startAngle=drag;canvas.setPointerCapture(e.pointerId)
});
canvas.addEventListener('pointermove',e=>{
 if(canvas.hasPointerCapture(e.pointerId)){
  drag=T.MathUtils.clamp(startAngle+(startX-e.clientX)/width*1.9,-1.16,.58);dirty=true;
 }
});
window.addEventListener('pointermove',e=>{
 if(e.pointerType==='mouse'&&!paused){
  axis=(e.clientX/innerWidth-.5)*.122;lift=(.5-e.clientY/innerHeight)*.077;
 }
});
canvas.addEventListener('dblclick',()=>view(index));
canvas.addEventListener('webglcontextlost',()=>{mount.classList.remove('ready');document.getElementById('still').src='night/view'+index+'.webp';window.dispatchEvent(new Event('press:still'))});
canvas.addEventListener('webglcontextrestored',()=>{first=true;dirty=true;renderer.shadowMap.needsUpdate=true});
new IntersectionObserver(entries=>{visible=entries[0].isIntersecting;dirty=true}).observe(mount);
const catTarget=document.getElementById('cat'),catPoint=new T.Vector3();
let last=0,age=0,first=true;
function animate(now){
 requestAnimationFrame(animate);
 if(document.hidden||!visible||(!dirty&&paused)||now-last<32)return;
 const dt=Math.min((now-last)/1000,.16);
 last=now;age+=paused?0:dt;
 const t=age;
 if(flash){
  flash.intensity*=paused?0:Math.exp(-dt*3);
  if(flash.intensity<.09){building.remove(flash);flash=null}
 }
 courier.visible=!!flight;
 if(flight){
  arrival=Math.min(1,arrival+dt/1.05);
  const a=arrival,b=1-a;
  const xyz=flight[0].map((v,j)=>b**3*v+3*b*b*a*flight[1][j]+3*b*a*a*flight[2][j]+a**3*flight[3][j]);
  courier.position.set(...xyz);
  courier.rotation.set((index===2?1.4*b:.16)+.48*Math.sin(pi*a),a*pi*2,.32*Math.sin(2*pi*a));
  courier.scale.setScalar(Math.min(1,a*8,b*9));
  if(a>=1)flight=null;
 }
 for(let j=0;j<6;j++){
  const motion=j===4?axis+drag:j===5?lift:0;
  pose[j]=T.MathUtils.lerp(pose[j],goal()[j]+motion,paused?1:1-Math.exp(-dt*(flight?2.67:4.24)));
 }
 const [x,y,z,span,ang,elev]=pose;
 const aspect=width/height;
 const hh=Math.max(span,span*(index===0?1.025:1.19)/aspect)*.5;
 cam.left=-hh*aspect;cam.right=hh*aspect;cam.top=hh;cam.bottom=-hh;cam.updateProjectionMatrix();
 cam.position.set(x+24*Math.sin(ang)*Math.cos(elev),y+24*Math.sin(elev),z+24*Math.cos(ang)*Math.cos(elev));cam.lookAt(x,y,z);
 let velocity=index===4?2.8:index===3?1.18:.29;
 for(const wheel of wheels) wheel.rotation.z-=velocity*(paused?0:dt);
 second.rotation.z=-Math.floor(t+14)*pi/30;
 tail.rotation.x=.61*Math.sin(t*2.8);
 manuscript.position.y=5.408+.069*(Math.floor(t*1.35)%4);
 const movement=-wheels[0].rotation.z/pi;
 prints.forEach((p,i)=>{
  const phase=(movement+i/3)%1;
  p.position.z=.95+phase*1.8;p.position.y=1.078-.425*phase;
  p.scale.x=.985;
  p.scale.z=Math.min(1,phase*5,(1-phase)*6)+.001;
 });
 renderer.render(scene,cam);dirty=false;
 if(catTarget){
  const p=catPoint.set(3.12,5.35,1.37).project(cam);
  const x=Math.round((p.x+1)*width/2),y=Math.round((1-p.y)*height/2);
  catTarget.hidden=(index!==0&&index!==2)||x<37||x>width-45||y<40||y>height-24;
  if(!catTarget.hidden)catTarget.style.transform='translate(-50%,-50%) translate('+x+'px,'+y+'px)';
 }
 if(first){mount.classList.add('ready');first=false}
}
requestAnimationFrame(animate);
})();
