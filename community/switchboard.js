'use strict';
// Produced with source_map.py --demo --out sources.json. All examples are invented.
const EXAMPLE = {"format":"cite-or-die/source-map-v1","sources":[["T1-01",1,1],["T1-02",1,1],["T2-01",2,1],["T2-02",3,2],["T3-01",4,3],["T3-02",5,3],["T1-03",1,1],["T2-03",3,2]],"lines":[[4,["T1-01","T1-02"]],[7,["T2-01","T2-02"]],[9,["T3-01","T3-02"]],[12,["T1-03","T2-01"]],[15,["T2-03"]],[18,["T1-01","T3-02","T2-03"]]]};
const pages = ['正门公告', '码头须知', '班船时刻', '周六票务', '周日票务'];
const hosts = ['公告栏', '渡船社', '票务处'];
const headlines = ["正门下午五点开，晚上九点半停止入场。","末班船从二号码头出发。","周六、周日的联票分开预约。","夜游在正门集合，再步行到码头。","渡船票含回程。","周日联票可从正门入场，乘船须另购船票。"];
// The six lines below are the only edited examples. Never match by ID on an import.
const CLIPPINGS = {
  "T1-01": [
    "正门公告",
    "正门于17:00开放。周末联票持有人从正门入场。"
  ],
  "T1-02": [
    "正门公告",
    "21:30停止入场，22:00闭园。"
  ],
  "T1-03": [
    "正门公告",
    "参加夜游请在正门集合。"
  ],
  "T2-01": [
    "码头须知",
    "夜游队伍集合后步行到二号码头。末班船从二号码头出发。"
  ],
  "T2-02": [
    "班船时刻",
    "末班渡船由二号码头开出。"
  ],
  "T2-03": [
    "班船时刻",
    "每位乘客均须另购船票。渡船票含回程。"
  ],
  "T3-01": [
    "周六票务",
    "周六联票须单独预约周六场。"
  ],
  "T3-02": [
    "周日票务",
    "周日联票属于周末联票，须单独预约周日场。"
  ]
};
// For each rewrite, any listed alternative suffices. Every ID in that alternative is needed.
const READINGS = {
  "4": [
    ["正门下午五点开放。",[["T1-01"]],"开放时间看正门公告的第一句。"],
    ["晚上九点半停止入场。",[["T1-02"]],"停止入场和闭园是两个时间。"]
  ],
  "7": [
    ["末班船从二号码头出发。",[["T2-01"],["T2-02"]],"码头须知和班船时刻各自写明了船次和出发点。任一条可查，就能支持这句。"]
  ],
  "9": [
    ["周六联票须单独预约。",[["T3-01"]],"周六票务只说周六。"],
    ["周日联票须单独预约。",[["T3-02"]],"周日的预约规则要读周日票务。"]
  ],
  "12": [
    ["夜游在正门集合。",[["T1-03"]],"码头须知说了集合后的路线，没说集合地点。"],
    ["夜游队伍集合后步行到码头。",[["T2-01"]],"集合地点不能说明队伍接下来怎样走。"]
  ],
  "15": [
    ["渡船票含回程。",[["T2-03"]],"看渡船的票务条款，不能根据开船地点推断。"]
  ],
  "18": [
    ["周日联票可从正门入场。",[["T1-01","T3-02"]],"需要两条合读。票务说明周日联票属于周末联票，正门公告才规定这种票走哪道门。"],
    ["乘船须另购船票。",[["T2-03"]],"购票条件只见于班船时刻的票务条款。"]
  ]
};
const $ = id => document.getElementById(id);
const pad = n => String(n).padStart(2, '0');
const BANK = 6, LINES = 6;
function elem(tag, value = '', cls = '') {
  const e = document.createElement(tag);
  e.className = cls;
  e.textContent = value;
  return e;
}
function parseMap(obj) {
  function fail() { throw Error('入口图格式不符。请使用 source_map.py --out 新导出的文件。'); }
  if (!obj || typeof obj !== 'object' || Object.keys(obj).length !== 3 ||
      obj.format !== EXAMPLE.format || !Array.isArray(obj.sources) || !Array.isArray(obj.lines) ||
      !obj.sources.length || obj.sources.length > 500 || !obj.lines.length || obj.lines.length > 10000) fail();
  const ids = new Map(), byPage = new Map(), seen = new Set();
  let maxHost = 0, last = 0, count = 0;
  for (const row of obj.sources) {
    if (!Array.isArray(row) || row.length !== 3) fail();
    const [cid,p,h] = row;
    if (typeof cid !== 'string' || !/^T[1-5]-[0-9]{2}$/.test(cid) || ids.has(cid) ||
        !Number.isInteger(p) || p < 1 || p > byPage.size+1 ||
        !Number.isInteger(h) || h < 1 || h > maxHost+1 || (byPage.has(p) && byPage.get(p) !== h)) fail();
    ids.set(cid,[p,h]);
    byPage.set(p,h);
    maxHost = Math.max(maxHost,h);
  }
  for (const row of obj.lines) {
    if (!Array.isArray(row) || row.length !== 2) fail();
    const [n,refs] = row;
    if (!Number.isInteger(n) || n <= last || n > 2147483647 ||
        !Array.isArray(refs) || !refs.length || refs.length > ids.size || new Set(refs).size !== refs.length) fail();
    last = n;
    count += refs.length;
    if(count > 50000) fail();
    for (const k of refs) {
      if (!ids.has(k)) fail();
      seen.add(k);
    }
  }
  if (ids.size !== seen.size || [...seen].some((x,i)=>obj.sources[i][0]!==x)) fail();
  return {obj,ids,pages:byPage.size,hosts:maxHost};
}
let data = parseMap(EXAMPLE);
let unit = 'page', bankPage = 0, linePage = 0, request = 0, frame = 0;
let removed = new Set(), codes, groups, visible;
const isDemo = ()=>data.obj === EXAMPLE;
const groupID = n=>(unit === 'page' ? 'P' : 'H')+pad(n);
function groupName(n){
  return isDemo() ? (unit === 'page' ? pages : hosts)[n-1] : groupID(n);
}
function prepare(){
  codes = new Map();
  groups = new Map();
  for (const [cid,nums] of data.ids) {
    const n = nums[Number(unit === 'host')];
    codes.set(cid,n);
    if(!groups.has(n)) groups.set(n,{n,ids:[],all:0,partial:0});
    groups.get(n).ids.push(cid);
  }
  for(const [,ids] of data.obj.lines){
    const set = new Set(ids.map(k=>codes.get(k)));
    for(const n of set) groups.get(n)[set.size === 1?'all':'partial']++;
  }
}
function pageInfo(prefix, index, length, size){
  const total = Math.max(1,Math.ceil(length/size));
  $(prefix+'-back').disabled = index === 0;
  $(prefix+'-more').disabled = index >= total-1;
  $(prefix+'-page').textContent = (index+1)+' / '+total;
  $('turn-'+(prefix==='line'?'lines':'bank')).hidden = total === 1;
}
function highlight(n){
  for(const node of document.querySelectorAll('[data-group]')){
    node.classList.toggle('lit', Number(node.dataset.group)===n);
  }
}
function connect(b,n) {
  b.dataset.group = n;
  b.onpointerenter = b.onfocus = ()=>highlight(n);
  b.onpointerleave = b.onblur = ()=>highlight(null);
}
function drawSwitches(){
  const arr = [...groups.values()];
  const nodes = arr.slice(bankPage*BANK,(bankPage+1)*BANK).map(g=>{
    const n = g.n, off = removed.has(n);
    const b = elem('button','','switch');
    b.setAttribute('aria-pressed',String(off));
    b.setAttribute('aria-label',groupID(n)+(isDemo()?' '+groupName(n):'')+'，'+g.ids.length+' 个编号。'+(off?'已断开，点击接回':'已接通，点击断开'));
    b.id = 'group-'+n;
    const title = elem('span','','channel');
    title.append(elem('b',groupName(n)),elem('small',(isDemo()?groupID(n)+' · ':'')+g.ids.length+' 个编号'));
    const lever = elem('span','','lever');
    lever.setAttribute('aria-hidden','true');
    lever.append(elem('i'),elem('span',off?'断':'通'));
    b.append(lever,title,elem('i','','jack'));
    connect(b,n);
    b.onclick = ()=>{
      if(off)removed.delete(n);else removed.add(n);
      linePage = 0;
      render();
      $('group-'+n).focus({preventScroll:true});
    };
    return b;
  });
  $('rack').replaceChildren(...nodes);
  pageInfo('bank',bankPage,arr.length,BANK);
}
function setLines() {
  const counts = [0,0,0];
  visible = [];
  const rescue = new Map();
  for(const [line,ids] of data.obj.lines){
    let down = 0;
    for(const cid of ids)down+=Number(removed.has(codes.get(cid)));
    const level = !down ? 0 : down === ids.length ? 2 : 1;
    counts[level]++;
    if(level === 2){
      const unique=new Set(ids.map(cid=>codes.get(cid)));
      for(const n of unique)rescue.set(n,(rescue.get(n)||0)+1);
    }
    if(level || !$('affected').checked)visible.push({line,ids,level,down});
  }
  $('full').textContent=counts[2];
  $('some').textContent=counts[1];
  $('safe').textContent=counts[0];
  $('reset').disabled = !removed.size;
  let hint;
  if(!removed.size){
    const high = [...groups.values()].sort((a,b)=>b.all-a.all || b.partial-a.partial || a.n-b.n)[0];
    hint = '先试 '+groupID(high.n)+'。单独断开它，'+high.all+' 行会失去全部入口，'+high.partial+' 行会失去部分入口。';
    if(isDemo() && unit==='page')hint='第 4 行有两个编号。拨开正门公告，看看它们会不会同时断开。';
  }else if(isDemo() && unit==='page' && removed.size===1 && removed.has(1)){
    hint='第 4 行的开放和停止入场时间分列两处，两个编号都在同一页。切到主机名，再断开公告栏，留意第 12 行。';
  }else if(isDemo() && unit==='host' && removed.size===1 && removed.has(1)){
    hint='第 12 行引用两张不同页面，两页都在公告栏。再断开渡船社，看看第 7 行。';
  }else if(removed.size===groups.size){
    hint='全部入口都已断开。接回其中一个，看看哪几行重新有了线索。';
  }else {
    hint='已断开 '+removed.size+' 个入口。'+(counts[1]?'部分断开的行还留有入口，请核对它能证明哪一项。':'请回查全断行的来源版本或原始记录。');
  }
  $('hint').textContent=hint;
  $('restore').hidden=removed.size<2 || !rescue.size;
  $('reconnect').onclick=null;
  $('suggest').textContent='';
  $('reconnect').textContent='';
  if(!$('restore').hidden){
    const rank=[...rescue].sort((a,b)=>b[1]-a[1] || a[0]-b[0]);
    const [n,gain]=rank[0];
    const ties=rank.filter(x=>x[1]===gain).length;
    $('suggest').textContent='只接回一个入口，最多能让 '+gain+' 行全断稿件重新有出处可查。'+
        (ties>1?'有 '+ties+' 个并列，先试编号最小的。':'');
    $('reconnect').textContent='接回 '+groupID(n);
    $('reconnect').onclick=()=>{
      removed.delete(n);
      linePage=0;
      bankPage=Math.floor((n-1)/BANK);
      render();
      $('group-'+n).focus({preventScroll:true});
      $('group-'+n).scrollIntoView({block:'nearest'});
    };
  }
}
function drawLines(){
  linePage=Math.min(linePage,Math.max(0,Math.ceil(visible.length/LINES)-1));
  const nodes = visible.slice(linePage*LINES,(linePage+1)*LINES).map(row=>{
    const {line,ids,level,down}=row;
    const article=elem('article','',['safe','partial','full'][level]);
    const lineNo=elem('span',line<1000?pad(line):'¶','lineno');
    const content=elem('div','','story');
    if(isDemo()){
      const i=data.obj.lines.findIndex(a=>a[0]===line);
      content.append(elem('h3',headlines[i]));
    }else content.append(elem('h3','正文第 '+line+' 行'));
    const tags=elem('div','','refs');
    for(const cid of ids){
      const n=codes.get(cid),off=removed.has(n);
      const b=elem('button',cid,'ref'+(off?' off':''));
      b.title=groupID(n)+' · '+(off?'断开':'接通');
      b.setAttribute('aria-label',cid+'，'+b.title+'，定位开关');
      b.append(elem('span',groupID(n)));
      connect(b,n);
      b.onclick=()=>{
        bankPage=Math.floor((n-1)/BANK);
        drawSwitches();
        const target=$('group-'+n);
        target.focus({preventScroll:true});
        target.scrollIntoView({block:'nearest'});
        rewire();
      };
      tags.append(b);
    }
    const badge=elem('span',['未断','部分断','全断'][level],'badge');
    if(!isDemo())badge.title=down+' / '+ids.length;
    tags.append(traceControl(line,ids));
    content.append(tags);
    article.append(elem('i','','pin'),lineNo,content,badge);
    return article;
  });
  if(!nodes.length)nodes.push(elem('p','目前没有受影响的行。断开一个入口试试，或取消筛选。','empty'));
  $('lines').replaceChildren(...nodes);
  pageInfo('line',linePage,visible.length,LINES);
}

function traceControl(line,ids) {
  const button=elem('button',isDemo()?'读原文':'回查命令','read-line');
  button.id='read-'+line;
  button.setAttribute('aria-haspopup','dialog');
  button.setAttribute('aria-label','第 '+line+' 行，'+button.textContent);
  button.onclick=()=>openLine(line,ids);
  return button;
}
function openLine(line,ids,paired=false){
  const card=$('clipping'), panel=$('clipping-body');
  const live=ids.filter(cid=>!removed.has(codes.get(cid)));
  const label=unit==='page'?'按页面':'按主机名';
  $('folio-no').textContent=(isDemo()?'模拟剪报':'本地回查')+'　/　第 '+line+' 行　·　'+label;
  $('clipping-title').textContent=isDemo()?headlines[data.obj.lines.findIndex(a=>a[0]===line)]:'正文第 '+line+' 行';
  panel.replaceChildren();
  const left=elem('section','','cuttings');
  left.append(elem('h3','可查 '+live.length+' / '+ids.length+' 条'+(isDemo()?'摘录':'引用')));
  for(const id of ids){
    const present=live.includes(id);
    const slip=elem('div','',present?'scrap':'scrap missed');
    const name=isDemo()?CLIPPINGS[id][0]+'　':'';
    slip.append(elem('strong',name+id+' · '+groupID(codes.get(id))));
    if(!present)slip.append(elem('small','已断开'));
    else if(isDemo())slip.append(elem('p',CLIPPINGS[id][1]));
    else slip.append(elem('small','可回查'));
    left.append(slip);
  }
  const right=elem('section','','editor');
  if(isDemo()) editLine(right,line,live,paired);
  else localTrace(right,line);
  panel.append(left,right);
  if(!card.open)card.showModal();
  card.scrollTop=0;
  $('clipping-title').focus({preventScroll:true});
}

function localTrace(pane,line){
  const off=[...removed].sort((a,b)=>a-b);
  const switches=off.length?' --remove '+off.join(' '):'';
  const cmd='python scripts/source_map.py "RUN" --line '+line+' --unit '+unit+switches+' --against "sources.json" --excerpts';
  pane.append(elem('h3','回到本机核对'),
    elem('p','在项目根目录运行。将 RUN 换成原报告目录，将 sources.json 换成刚才导入的入口图路径。'),
    elem('pre',cmd,'command'),
    elem('p','这条命令会在终端显示仍接通的摘录。请勿分享输出。去掉 --excerpts 只看编号。'),
    elem('p','入口图不含原文。分组一致也不保证文字一致，改稿后请重新生成。','fine'));
}

function editLine(pane,line,live,paired){
  const parts=READINGS[line], boxes=[], items=[];
  const field=elem('fieldset');
  field.append(elem('legend','哪些话还有依据？'),elem('p',parts.length===1?'只凭仍可查的摘录，选一项。':'选出所有仍有依据的句子。都缺依据就暂缓。','fine'));
  const check=elem('button','对照编辑稿','compare');
  check.id='compare';
  check.disabled=true;
  const result=elem('div','','margin-note');
  result.id='reason';
  result.setAttribute('tabindex','-1');
  result.setAttribute('role','region');
  result.setAttribute('aria-label','编辑稿与依据');
  result.hidden=true;
  const next=elem('button','同一处断链，再读第 18 行 →','continue');
  next.id='read-pair';
  next.hidden=true;
  next.onclick=()=>openLine(18,data.obj.lines.find(row=>row[0]===18)[1],true);
  for(const [i,wording] of [...parts.map(p=>p[0]),'整行暂缓'].entries()){
    const row=elem('label','','choice'), input=elem('input');
    input.type=parts.length===1?'radio':'checkbox';
    if(parts.length===1)input.name='single-line';
    input.onchange=()=>{
      if(input.checked){
        if(i===parts.length)boxes.slice(0,-1).forEach(b=>b.checked=false);
        else boxes[parts.length].checked=false;
      }
      check.disabled=!boxes.some(b=>b.checked);
      next.hidden=result.hidden=true;
      delete result.dataset.ruling;
      result.replaceChildren();
      items.forEach(l=>l.classList.remove('miss'));
    };
    row.append(input,elem('span',wording));
    boxes.push(input);
    items.push(row);
    field.append(row);
  }
  pane.append(field,check,result,next);
  check.onclick=()=>{
    const proof=parts.map(([,paths])=>paths.find(path=>path.every(id=>live.includes(id))));
    const kept=parts.filter((_,i)=>proof[i]).map(part=>part[0]);
    const expected=[...proof.map(Boolean),!kept.length];
    const same=boxes.every((b,i)=>b.checked===expected[i]);
    items.forEach((l,i)=>l.classList.toggle('miss',boxes[i].checked!==expected[i]));
    const ruling=kept.length===parts.length?'照发':kept.length?'缩短':'暂缓';
    result.dataset.ruling=ruling;
    result.replaceChildren(elem('h3',ruling+'　·　'+(same?'和编辑稿一致':'再看标线处')),
      elem('p',kept.join('')||'本行还缺依据，先不发。','rewrite'));
    for(const [i,[phrase,paths,note]] of parts.entries()){
      const label=proof[i]?'可留 · '+proof[i].join(' + '):'待查 · '+paths.map(path=>path.filter(id=>!live.includes(id)).join(' + ')).join(' 或 ');
      const reason=elem('div','','fact-check');
      reason.append(elem('strong',label),elem('p',phrase+' '+note));
      result.append(reason);
    }
    if(line===4 && live.includes('T1-02'))result.append(elem('p','改稿记录　记者把闭园时间写成了停止入场时间。核查后从晚上十点改成了九点半。','correction'));
    if(paired && line===18)result.append(elem('p','同样断开班船时刻，第 7 行还能照发，第 18 行要先拿掉另购船票的提醒。','correction'));
    result.hidden=false;
    next.hidden=!(paired && line===7);
    result.focus({preventScroll:true});
    result.scrollIntoView({block:'nearest'});
  };
}
$('close-clipping').onclick=()=>$('clipping').close();
$('clipping').onclose=()=>{
  if(!$('clipping').open)$('clipping-body').replaceChildren();
};
$('pair').onclick=()=>{
  if(!isDemo())return;
  start(data,'page');
  removed.add(3);
  render();
  openLine(7,data.obj.lines.find(row=>row[0]===7)[1],true);
};

function wires(){
  const svg=$('wires'), area=svg.getBoundingClientRect();
  svg.replaceChildren();
  if(!area.width || !area.height)return;
  const ns='http://www.w3.org/2000/svg';
  const focus=document.activeElement.dataset.group;
  const paths=[];
  for(const article of $('lines').querySelectorAll('article')){
    const center = article.querySelector('.pin').getBoundingClientRect();
    const used=new Set([...article.querySelectorAll('.ref')].map(b=>Number(b.dataset.group)));
    for(const n of used){
      const b=$('group-'+n);
      if(!b)continue;
      const jack=b.querySelector('.jack').getBoundingClientRect();
      const x=jack.x+jack.width/2-area.left, y=jack.y+jack.height/2-area.top;
      const u=center.x+center.width/2-area.left, v=center.y+center.height/2-area.top;
      const dx=(u-x)*.49;
      const path=document.createElementNS(ns,'path');
      path.dataset.group=n;
      path.setAttribute('d','M '+x+' '+y+' C '+(x+dx)+' '+(y+16)+', '+(u-dx)+' '+(v+13)+', '+u+' '+v);
      if(removed.has(n))path.classList.add('loose');
      if(String(n)===focus)path.classList.add('lit');
      paths.push(path);
    }
  }
  svg.append(...paths);
}
function rewire(){cancelAnimationFrame(frame);frame=requestAnimationFrame(wires);}
function render(){
  drawSwitches();
  setLines();
  drawLines();
  rewire();
}
function start(next,which){
  data=next;
  unit=which;
  for(const b of document.querySelectorAll('[data-unit]'))b.setAttribute('aria-pressed',String(b.dataset.unit===unit));
  linePage=bankPage=0;
  removed.clear();
  $('affected').checked=false;
  $('alert').hidden=true;
  if($('clipping').open)$('clipping').close();
  $('duet').hidden=$('discard').hidden=!isDemo();
  $('discard').open=false;
  $('practice').hidden=isDemo();
  $('lead').textContent=isDemo()?(unit==='page'?'码头夜市即将开场。试着断开正门公告，看看哪行稿件会失去全部引用入口。':'把同一主机下的页面一起断开。先拨一下公告栏，看看第 12 行。'):'只显示正文行号、引用编号和分组。切换分组会接回所有入口。';
  $('news').textContent=isDemo()?'码头夜报':'正文引用';
  $('edition').textContent=isDemo()?'周末特刊':'本地入口图';
  $('mode').textContent=isDemo()?'虚构练习':'本地导入';
  $('size').textContent=data.ids.size+' 个编号 · '+data.pages+' 页 · '+data.hosts+' 个主机名';
  $('label').textContent=unit==='page'?'页面开关':'主机开关';
  prepare();
  render();
}
for(const b of document.querySelectorAll('[data-unit]'))b.onclick=()=>{
  if(unit!==b.dataset.unit)start(data,b.dataset.unit);
};
$('line-back').onclick=()=>{linePage--;drawLines();rewire();};
$('line-more').onclick=()=>{linePage++;drawLines();rewire();};
$('bank-back').onclick=()=>{bankPage--;drawSwitches();rewire();};
$('bank-more').onclick=()=>{bankPage++;drawSwitches();rewire();};
$('reset').onclick=()=>{start(data,unit);$('rack').firstElementChild.focus({preventScroll:true});};
$('affected').onchange=()=>{linePage=0;setLines();drawLines();rewire();};
$('practice').onclick=()=>{request++;start(parseMap(EXAMPLE),'page');$('controls').scrollIntoView();};
$('upload').onchange=async event=>{
  const f=event.target.files[0];
  event.target.value='';
  if(!f)return;
  const job=++request;
  try{
    if(f.size>4*1024*1024)throw Error('too large');
    const text=new TextDecoder('utf-8',{fatal:true}).decode(await f.arrayBuffer());
    const next=parseMap(JSON.parse(text));
    if(job===request)start(next,'page');
  }catch{
    if(job!==request)return;
    $('alert').textContent='未替换当前内容。请选择 source_map.py --out 导出的入口图，文件不能超过 4 MiB。';
    $('alert').hidden=false;
  }
};
window.addEventListener('resize',rewire);
if('ResizeObserver' in window){
  const observer=new ResizeObserver(rewire);
  observer.observe($('rack'));
  observer.observe($('lines'));
}
start(data,'page');
