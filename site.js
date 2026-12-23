const el=id=>document.getElementById(id);
const entries=[
  {id:'T3-11',label:'中国领事服务网',claim:'中国与阿塞拜疆的普通护照互免签证政策于 2025 年 7 月 16 日生效。',quote:'（更新至2026年5月29日）',
   file:'03-mutual-exemption.md#L27',choice:'no',verdict:'KILL',action:'删除原句',why:'摘录只说明名单何时更新。它没有提到阿塞拜疆，也没写政策生效日。核查员在页面别处找到了对应表格行，但记者引用的这句话不足以作证。删稿并不等于宣称政策为假。'},
  {id:'T1-01',label:'外交部通知',claim:'通知将交流访问纳入免签事由，并把免签停留期限从 15 日延长到 30 日。',quote:'将交流访问纳入免签事由，将免签停留期限自现行15日延长至30日。',
   file:'01-unilateral-visa-free.md#L7',choice:'yes',verdict:'KEEP',action:'保留原句',why:'摘录同时写明了新增事由和停留期限的变化。这句话限定在当时的通知内，没有把规定推给所有旅客。'},
  {id:'T4-01',label:'海南省政府英文网站',claim:'自 2024 年 2 月 9 日起，61 国普通护照持有人可免签入境海南，最长停留 30 天。',quote:'can visit Hainan visa-free for up to 30 days.',
   file:'04-regional-special.md#L7',choice:'some',verdict:'FIX',action:'拆开改写',why:'摘录支持“海南免签最长 30 天”，没有说明国家数量或起始日期。原稿把两个时间点合在一起。核查员另查来源后，编辑拆开了时间和适用范围。'}
];
const shift=el('practice'),studio=el('studio'),choices=[...document.querySelectorAll('[data-choice]')];
const reduced=matchMedia('(prefers-reduced-motion:reduce)');
const stations=['01　记者桌','02　核查台','03　印刷间'];
const labels={yes:'足以支持',some:'部分支持',no:'无法支持'};
let at=0,decisions=[],paused=reduced.matches;
const signal=(name,detail)=>window.dispatchEvent(new CustomEvent('press:'+name,{detail}));
const tour=[...document.querySelectorAll('[data-view]')];
function focusOn(i){
 studio.dataset.pose=String(i);
 if(!studio.classList.contains('ready'))el('still').src='night/view'+i+'.webp';
 tour.forEach(btn=>btn.setAttribute('aria-pressed',btn.dataset.view===String(i)));
 signal('focus',i);
 positionStillCat();
}
tour.forEach(b=>b.addEventListener('click',()=>{focusOn(Number(b.dataset.view));play('turn')}));
function pause(state){
 paused=state;
 shift.classList.toggle('paused',state);
 studio.dataset.paused=String(state);
 el('pause').setAttribute('aria-pressed',String(state));
 el('pause').title=state?'播放动效':'暂停动效';
 el('pause').querySelector('path').setAttribute('d',state?'M4 2L15 9L4 16Z':'M5 2v14M13 2v14');
 signal('pause',state);
}
pause(paused);
el('pause').addEventListener('click',()=>pause(!paused));
reduced.addEventListener('change',e=>pause(e.matches));

// Short, locally synthesised mechanical sounds. No autoplay or external audio.
let ctx,enabled=false;
function sound(freq,length,gain,delay=0,type='sine',end=freq){
 const time=ctx.currentTime+delay,osc=ctx.createOscillator(),v=ctx.createGain();
 osc.type=type;osc.frequency.setValueAtTime(freq,time);osc.frequency.exponentialRampToValueAtTime(end,time+length);
 v.gain.setValueAtTime(.00001,time);v.gain.exponentialRampToValueAtTime(gain,time+.003);
 v.gain.exponentialRampToValueAtTime(.00001,time+length);osc.connect(v).connect(ctx.destination);osc.start(time);osc.stop(time+length+.01);
}
function play(key){
 if(!enabled||!ctx)return;
 if(key==='stamp'){
  sound(158,.24,.43,0,'sine',41);sound(300,.08,.13,.008,'triangle',92);sound(680,.09,.035,.052,'square',370);
 }else if(key==='print'){
  for(let i=0;i<8;i++){sound(123,.2,.13,i*.105,'triangle',59);sound(570,.052,.04,i*.105+.048,'triangle',138)}
  sound(988,.86,.078,.92);sound(1480,.43,.031,.92);
 }else{
  for(let i=0;i<(key==='type'?5:1);i++) {
   sound(344+i*17,.067,.12,i*.09,'triangle',85);sound(1294,.044,.03,i*.09+.02,'sine',596);
  }
 }
}
el('audio').addEventListener('click',async()=>{
 try{
  ctx=ctx||new AudioContext();enabled=!enabled;
  el('audio').setAttribute('aria-pressed',String(enabled));
  el('audio').querySelector('span').textContent=enabled?'音效开':'音效关';
  if(enabled){await ctx.resume();play('type')}else{await ctx.suspend()}
 }catch{enabled=false;el('audio').hidden=true}
});
function show(step,focusId){
 shift.dataset.step=String(step);
 el('intro').hidden=step!==0;
 el('quiz').hidden=step===0||step===4;
 el('edition').hidden=step!==4;
 el('tour').hidden=step!==0;
 focusOn(step);
 window.scrollTo({top:0,behavior:'instant'});
 el(focusId).focus({preventScroll:true});
}
function loadProof(){
 const q=entries[at];
 el('station').textContent=stations[at];
 el('number').textContent=q.id;
 el('pos').textContent='0'+(at+1)+' / 03';
 el('from').textContent=q.label+' · 记者摘录';
 el('claim').textContent=q.claim;
 el('quote').textContent=q.quote;
 el('choice-block').hidden=false;
 el('answer').hidden=true;
 show(at+1,'claim');play('type');
 if(el('choice-block').getBoundingClientRect().bottom>innerHeight)
  el('choice-block').scrollIntoView({block:'nearest',behavior:'instant'});
}
// The night editor can ask the resident cat to countersign the edition.
const catButton=el('cat');
let paw=false,said;
function positionStillCat(){
 if(studio.classList.contains('ready'))return;
 const i=Number(studio.dataset.pose);
 catButton.hidden=i!==0&&i!==2;
 if(catButton.hidden)return;
 const width=studio.clientWidth,height=studio.clientHeight;
 const size=i===0?Math.min(width,height):Math.max(width,height);
 const x=width*.5+size*(i===0?.17:.219),y=height*.5-size*(i===0?.055:.035);
 catButton.style.transform='translate(-50%,-50%) translate('+x+'px,'+y+'px)';
}
window.addEventListener('press:still',positionStillCat);
new ResizeObserver(positionStillCat).observe(studio);
function setPaw(value){
 paw=value;
 catButton.setAttribute('aria-pressed',String(paw));
 catButton.querySelector('span').textContent=paw?'喵，头版已签爪！':'请值班猫盖章';
 catButton.setAttribute('aria-label',paw?'取消值班猫爪印':'请值班猫在头版盖章');
}
catButton.addEventListener('click',()=>{
 setPaw(!paw);
 if(enabled&&ctx){
  sound(501,.22,.073,0,'triangle',817);sound(792,.32,.07,.12,'triangle',480);
 }
 catButton.classList.add('cat-talk');
 clearTimeout(said);said=setTimeout(()=>catButton.classList.remove('cat-talk'),2100);
});
function restart(){
 setPaw(false);
 decisions=[];at=0;el('byline').value='';
 el('print-status').textContent='';
 el('cover').setAttribute('aria-label','本次引用核查练习头版');
 el('cover').getContext('2d').clearRect(0,0,1200,1510);
 show(0,'title');play('turn');
}
function decide(btn){
 if(!el('answer').hidden)return;
 const q=entries[at],choice=btn.dataset.choice;
 decisions[at]=choice;
 el('result').textContent=choice===q.choice?'与账本一致 · '+labels[q.choice]:'账本判断 · '+labels[q.choice];
 el('stamp').textContent=q.action;
 el('stamp').dataset.verdict=q.verdict;
 el('why').textContent=(choice===q.choice?'':'你选了“'+labels[choice]+'”。')+q.why;
 el('original').href='https://github.com/VelVet8418/cite-or-die/blob/main/examples/visa-free-china-2026/tracks/'+q.file;
 el('next').textContent=['去核查台 →','到印刷间 →','签发头版 →'][at];
 el('choice-block').hidden=true;
 el('answer').hidden=false;
 el('result').focus({preventScroll:true});
 if(el('next').getBoundingClientRect().bottom>innerHeight)
  el('next').scrollIntoView({block:'nearest',behavior:paused?'instant':'smooth'});
 signal('verdict',q.verdict);play('stamp');
}
el('begin-shift').addEventListener('click',loadProof);
document.querySelectorAll('.back').forEach(b=>b.addEventListener('click',restart));
choices.forEach(b=>b.addEventListener('click',()=>decide(b)));
el('next').addEventListener('click',()=>{
 if(++at<entries.length)loadProof();
 else{
  play('print');
  const count=entries.filter((q,i)=>decisions[i]===q.choice).length;
  el('score').textContent='三条稿件中，'+count+' 条判断与公开账本一致。';
  show(4,'farewell');renderPaper();
  document.fonts.ready.then(()=>{if(!el('edition').hidden)renderPaper()});
 }
});

// Keep the front page and its export identical. All personalisation is ephemeral.
const art=document.querySelector('.archive-body img');
function renderPaper(){
 const cover=el('cover'),g=cover.getContext('2d');
 const dark='#1c2528',red='#a63621',ivory='#f6ecd6',ink='#574a41';
 const sans='"Microsoft YaHei","PingFang SC",sans-serif',headline='Press,"Songti SC",SimSun,serif';
 const rect=(x,y,w,h,color=dark)=>{g.fillStyle=color;g.fillRect(x,y,w,h)};
 const write=(s,x,y,size,font=sans,color=dark,align='left',w=1080)=>{
  g.fillStyle=color;g.textAlign=align;g.font=size+' '+font;g.fillText(s,x,y,w);
 };
 const rule=(y,h=2)=>rect(56,y,1088,h);
 rect(0,0,1200,1510,ivory);
 let seed=718;
 for(let i=0;i<47000;i++){
  seed=(seed*16807)%2147483647;
  rect(seed%1200,Math.floor(seed/1200)%1510,2,2,'rgba(103,67,22,.065)');
 }
 rule(50,6);
 write('THE NIGHT EDITION',56,103,'bold 26px','Georgia',red);
 write('引用核查练习　/　入境游特刊',1144,103,'bold 26px',sans,dark,'right');
 rule(128);
 write('Cite or Die',600,302,'bold 185px','Georgia',dark,'center');
 rule(335,8);rule(350);
 write('主编手记',58,417,'bold 34px',sans,red);
 write('一句话有出处，',50,536,'900 87px',headline,dark,'left',650);
 write('就能过稿吗？',50,650,'900 87px',headline,dark,'left',650);
 write(el('score').textContent,56,751,'bold 31px',sans,ink,'left',636);
 if(art.naturalWidth&&location.protocol!=='file:'){
  g.globalCompositeOperation='multiply';g.drawImage(art,702,365,438,444);g.globalCompositeOperation='source-over';
 }else{
  g.save();g.translate(920,588);g.rotate(-.13);g.strokeStyle=red;g.lineWidth=9;g.strokeRect(-173,-84,346,168);
  write('付印',0,38,'900 108px',headline,red,'center');g.restore();
 }
 rule(835,4);
 write('原稿编号　 /　核查重点',56,894,'bold 28px',sans);
 write('我的判断',780,894,'bold 28px',sans,dark,'center');
 write('账本处理',1032,894,'bold 28px',sans,dark,'center');
 rule(922);
 const subjects=['更新日期能证明生效日吗？','事由与期限都写全了吗？','停留期限能证明适用范围吗？'];
 const alt=[];
 entries.forEach((q,i)=>{
  const y=990+108*i;
  write(q.id,56,y,'bold 31px','Georgia');
  write(subjects[i],183,y,'29px',sans,dark,'left',472);
  write(labels[decisions[i]],780,y,'bold 30px',sans,dark,'center');
  g.save();g.translate(1032,y-12);g.rotate(-.07+.05*i);
  g.lineWidth=3;g.strokeStyle=red;g.strokeRect(-97,-34,194,67);
  write(q.action,0,13,'900 36px',headline,red,'center');g.restore();
  rule(y+40);
  alt.push(q.id+'，你的判断为'+labels[decisions[i]]+'，账本处理为'+q.action);
 });
 write('AI 调研历史案例，仅供练习，不作出行建议。',56,1320,'25px',sans,ink);
 write('值班主编',56,1402,'bold 29px',sans);
 if(paw){
  g.save();g.translate(690,1321);g.rotate(.24);g.scale(.86,.86);g.fillStyle=red;g.strokeStyle=red;g.lineWidth=3;
  g.beginPath();g.arc(0,0,58,0,2*Math.PI);g.stroke();
  for(const [x,y,r,h] of [[-32,-11,8,12],[-13,-26,9,13],[12,-26,9,13],[32,-11,8,12],[0,13,23,19],[-14,20,13,12],[14,20,13,12]]){
   g.beginPath();g.ellipse(x,y,r,h,x*.015,0,2*Math.PI);g.fill();
  }
  g.restore();
 }
 const byline=el('byline').value.trim()||'夜班主编';
 write(byline,211,1403,'bold 41px',sans,dark,'left',463);
 write('velvet8418.github.io/cite-or-die/',1144,1402,'26px','Georgia',ink,'right');
 rule(1444,5);rule(1457);
 cover.setAttribute('aria-label','值班主编 '+byline+'。'+alt.join('。'));
}
art.addEventListener('load',()=>{if(!el('edition').hidden)renderPaper()});
el('byline').addEventListener('input',renderPaper);
el('save').addEventListener('click',async()=>{
 const status=el('print-status');
 try{
  await document.fonts.ready;
  try{await art.decode()}catch{}
  if(el('edition').hidden)return;
  renderPaper();
  const data=await new Promise(resolve=>el('cover').toBlob(resolve,'image/png'));
  if(!data)throw new Error('image unavailable');
  const link=document.createElement('a');
  link.href=URL.createObjectURL(data);link.download='cite-or-die-night-edition.png';link.click();
  setTimeout(()=>URL.revokeObjectURL(link.href),60000);
  status.textContent='已生成 PNG，若未下载可长按或右键保存头版。';
 }catch{status.textContent='请长按或右键保存头版。'}
});
// Slow, layered snow. Stop both animation loops when the newsroom leaves view.
(()=>{
 const canvas=el('weather'),g=canvas.getContext('2d');
 let w,h,pixels,flakes=[],last=0,active=false;
 const resize=()=>{
  w=shift.clientWidth;h=shift.clientHeight;
  pixels=Math.min(1.5,devicePixelRatio||1);
  canvas.width=w*pixels;canvas.height=h*pixels;g.setTransform(pixels,0,0,pixels,0,0);
  flakes=Array.from({length:Math.min(225,w*.16)},(_,i)=>({
   x:Math.random()*w,y:Math.random()*h,size:.46+1.9*Math.random()**3,
   alpha:.22+Math.random()*.53,speed:9+i%13,offset:i*.8
  }));
  draw(0);
 };
 function draw(time){
  if(!active&&time)return;
  if(time)requestAnimationFrame(draw);
  if(time&&(paused||document.hidden||time-last<40))return;
  const dt=time?Math.min(.067,(time-last)/1000):0;
  last=time;g.clearRect(0,0,w,h);g.fillStyle='#f2f5ff';
  for(const s of flakes){
   s.y+=dt*s.speed*s.size;s.x+=dt*(7+5*Math.sin(time*.00077+s.offset));
   if(s.y>h+6){s.y=-5;s.x=Math.random()*w}
   if(s.x>w+6)s.x=-3;
   g.globalAlpha=s.alpha*(s.x<w*.41?.42:1);
   g.beginPath();g.arc(s.x,s.y,s.size,0,Math.PI*2);g.fill();
  }
 }
 resize();new ResizeObserver(resize).observe(shift);
 new IntersectionObserver(([entry])=>{
  if(!active&&entry.isIntersecting)requestAnimationFrame(draw);
  active=entry.isIntersecting;
 }).observe(shift);
})();

// The first paint and the entire exercise work independently of WebGL.
function startScene(){
 if(navigator.connection?.saveData||!window.WebGL2RenderingContext)return;
 const script=src=>{
  const s=document.createElement('script');s.src=src;s.async=false;document.head.append(s);return s;
 };
 script('night/engine.min.js').onload=()=>script('night/scene.js');
}
if('requestIdleCallback' in window)requestIdleCallback(startScene,{timeout:1300});
else setTimeout(startScene,90);

const task='请查中国铁路 12306 的官方公开资料，分三题核对火车票改签的办理时限、收费规则和办理渠道。每题最多核对一条主张，附原文、链接与信息日期。';
const modes={
 offline:{intro:el('prepare').innerHTML,cmd:el('cmd').textContent,expect:el('expect').innerHTML},
 claude:{intro:'在 Claude Code 会话中逐条输入这两条命令。',cmd:'/plugin marketplace add VelVet8418/cite-or-die\n/plugin install cite-or-die@cite-or-die',
 expect:'安装后在终端运行 <code>claude plugin list</code>，确认插件为 enabled，再在可写的项目目录新开会话。',cost:'以下为会话示例。可换成自己的公开问题。联网调研需要子代理和网页工具，会消耗模型额度。',prompt:'/cite-or-die:research '+task},
 buddy:{intro:'在终端逐行执行，最后一行用来检查启用状态。',cmd:'codebuddy plugin marketplace add VelVet8418/cite-or-die\ncodebuddy plugin install cite-or-die@cite-or-die\ncodebuddy plugin list',
 expect:'确认列表中出现 <code>cite-or-die@cite-or-die</code> 且显示 enabled。仅凭退出码无法确认安装成功。',cost:'以下为终端示例。显式加载插件通道，需要联网和模型额度。可将引号内的问题改成自己的公开任务。',prompt:'codebuddy -p --channels plugin:cite-or-die@cite-or-die "/cite-or-die:research '+task+'"'}
};
const modesBtns=Array.from(document.querySelectorAll('[data-mode]'));
modesBtns.forEach(b=>b.addEventListener('click',()=>{
 modesBtns.forEach(o=>o.setAttribute('aria-pressed',String(b===o)));
 const cfg=modes[b.dataset.mode];
 el('prepare').innerHTML=cfg.intro;
 el('expect').innerHTML=cfg.expect;
 el('cmd').textContent=cfg.cmd;
 el('own').hidden=!cfg.prompt;
 el('prompt').textContent=cfg.prompt||'';
 el('cost').textContent=cfg.cost||'';
 el('clipstatus').textContent='';
}));
document.querySelectorAll('[data-copy]').forEach(button=>button.addEventListener('click',async()=>{
 const element=el(button.dataset.copy);
 try{
  await navigator.clipboard.writeText(element.textContent);
  el('clipstatus').textContent='已复制。请逐行确认后执行。';
 } catch{
  const sel=window.getSelection(),r=document.createRange();
  r.selectNodeContents(element);sel.removeAllRanges();sel.addRange(r);
  el('clipstatus').textContent='已选中命令，请手动复制。';
 }
}));
