'use strict';
const el = id => document.getElementById(id);
const all = selector => Array.from(document.querySelectorAll(selector));
const repo = 'https://github.com/VelVet8418/cite-or-die';
const homepage = 'https://velvet8418.github.io/cite-or-die/community/';
const labels = {A:'仅 A',B:'仅 B',both:'两份都行',none:'都不够'};
const states = {support:'完整支持',partial:'部分支持',conflict:'明确反驳',unclear:'无法判断'};
const responses = new Map();
let current = CASES[0];

// Fictional replies from the same fixtures as scripts/replay_examples.py.
function showProof(q, answered) {
  const proof = PROOFS[q.id];
  el('proof').hidden = !(answered && proof);
  if (!answered || !proof) return;
  const labels = {S:'支持', I:'不足', C:'矛盾'};
  el('proof-whole').textContent = labels[proof.whole[0]];
  el('proof-parts').textContent = proof.parts.map(v=>labels[v]).join(' / ');
  el('proof-review').textContent = proof.review ? labels[proof.outcome] : '一致，未触发';
  el('proof-note').textContent = proof.note;
  el('rewrite').hidden = q.id !== 'C12';
  el('proof').querySelector('details').open = false;
}

function reviewLink(id) {
  const query = new URLSearchParams({template:'verdict-review.yml',title:'[Review] '+id+' ',case_id:id});
  return repo+'/issues/new?'+query;
}
function option(value,label) {
  const item = document.createElement('option');
  item.value = value;
  item.textContent = label;
  return item;
}
function go(id) {
  if (location.hash==='#'+id) route();
  else location.hash=id;
}
function message(id,text,error=false) {
  el(id).textContent=text;
  el(id).classList.toggle('error',error);
}
for (const c of CASES) {
  const button = document.createElement('button');
  button.dataset.id=c.id;
  const number = document.createElement('span');
  number.textContent=c.id;
  button.append(number,c.title,document.createElement('em'));
  button.onclick=()=>go(c.id);
  el('list').append(button);
  el('challenge').append(option(c.id,c.id+' · '+c.title));
}
function renderQuestion() {
  const q=current,pick=responses.get(q.id);
  const mismatch=CASES.filter(c=>responses.has(c.id)&&responses.get(c.id)!==c.answer);
  const done=responses.size===CASES.length;
  el('meta').textContent=q.id+'　'+q.title;
  el('progress').textContent=responses.size+' / '+CASES.length;
  el('tally').textContent=responses.size?'已判 '+responses.size+' 题，'+(responses.size-mismatch.length)+' 题与参考一致':'共 '+CASES.length+' 题，任选一题开始';
  el('reset').hidden=!responses.size;
  for (const button of all('#list button')) {
    const c=CASES.find(item=>item.id===button.dataset.id);
    const active=c.id===q.id;
    if (active) button.setAttribute('aria-current','true');
    else button.removeAttribute('aria-current');
    const answer=responses.get(c.id);
    const state=answer?(answer===c.answer?'一致':'再看'):'未答';
    button.lastElementChild.textContent=answer?(answer===c.answer?'✓':'↺'):'';
    button.setAttribute('aria-label',c.id+' '+c.title+' '+state);
    if (active && el('list').scrollWidth>el('list').clientWidth) {
      const list=el('list');
      list.scrollLeft+=button.getBoundingClientRect().left-list.getBoundingClientRect().left-5;
    }
  }
  el('claim').textContent=q.claim;
  if (pick) {
    const start=q.claim.indexOf(q.focus);
    const mark=document.createElement('mark');
    mark.textContent=q.focus;
    el('claim').replaceChildren(q.claim.slice(0,start),mark,q.claim.slice(start+q.focus.length));
  }
  for (const k of ['a','b']) {
    el(k).textContent=q[k];
    el(k).parentElement.classList.toggle('valid',!!pick&&(q.answer===k.toUpperCase()||q.answer==='both'));
  }
  for (const b of all('[data-choice]')) {
    b.setAttribute('aria-pressed',String(b.dataset.choice===pick));
    b.disabled=!!pick;
  }
  el('feedback').hidden=!pick;
  showProof(q, !!pick);
  el('share-state').hidden=true;
  if (pick) {
    el('judgment').textContent=(q.answer===pick?'判断一致':'再看标出的词')+' · 参考答案为“'+labels[q.answer]+'”';
    el('reason').textContent=q.why;
    el('object').href=reviewLink(q.id);
    el('next').textContent=done?'再练一轮':'下一条未答';
  }
  el('credit').textContent=q.source+(q.url?' · 原文核对 '+q.accessed:' · 仅作练习');
  el('origin-issue').hidden=!q.issue;
  if(q.issue) el('origin-issue').href=q.issue;
  else el('origin-issue').removeAttribute('href');
  el('source').hidden=!q.url;
  if(q.url) el('source').href=q.url;
  else el('source').removeAttribute('href');
  el('finish').hidden=!done;
  if(done){
    el('summary').textContent='本轮 '+CASES.length+' 题已完成，'+(CASES.length-mismatch.length)+' 题与参考一致。';
    el('revisit').textContent=mismatch.length?'可以回看 '+mismatch.map(c=>c.id+' '+c.title).join('、')+'。':'试试把一条容易误读的主张改写成新题。';
  }
}
for (const b of all('[data-choice]')) b.onclick=()=>{
  if(responses.has(current.id)) return;
  responses.set(current.id,b.dataset.choice);
  renderQuestion();
  el('feedback').focus({preventScroll:true});
  if(el('feedback').getBoundingClientRect().bottom>innerHeight) el('feedback').scrollIntoView({block:'nearest'});
};
function resetRound(){
  responses.clear();
  go(CASES[0].id);
}
el('next').onclick=()=>{
  const start=CASES.indexOf(current)+1;
  const unanswered=c=>!responses.has(c.id);
  const next=CASES.slice(start).find(unanswered)||CASES.slice(0,start).find(unanswered);
  if(next) go(next.id); else resetRound();
};
el('reset').onclick=()=>{if(confirm('清空练习进度并从第一题开始？')) resetRound()};
el('share').onclick=async()=>{
  const link=homepage+'#'+current.id;
  const id=current.id;
  let result;
  try { await navigator.clipboard.writeText(link);result='本题链接已复制。'; }
  catch { result='请复制本题链接　'+link; }
  if(current.id===id){el('share-state').hidden=false;message('share-state',result)}
};
el('challenge').onchange=()=>{el('challenge-link').href=reviewLink(el('challenge').value)};

// Keep private review material in memory. Only the fixed public exercise IDs reach links.
const blank = id => ({id,claim:'',quote:'',gap:'',note:'',verdict:''});
const fields={draft:'claim',excerpt:'quote',gap:'gap',note:'note'};
const format='cite-or-die/review-v1', limit=4*1024*1024;
let items=[blank('M-01')],at=0,dirty=false;
function validate(data){
  if (!data||data.format!==format||!Array.isArray(data.items)||!data.items.length||data.items.length>500)
    throw Error('请选择 cite-or-die 复核文件，内含 1 至 500 条记录。');
  const seen=new Set();
  return data.items.map((item,i)=>{
    const invalid=()=>{throw Error('第 '+(i+1)+' 条的编号、文本或判断无效。请检查原文件。')};
    if (!item||typeof item.id!=='string'||!/^(T[1-5]-[0-9]{2}|M-[0-9]{2,3})$/.test(item.id)||seen.has(item.id)) invalid();
    seen.add(item.id);
    const row=blank(item.id);
    for(const [field,max] of Object.entries({claim:12000,quote:12000,gap:500,note:3000})){
      const value=item[field]===undefined&&['gap','note'].includes(field)?'':item[field];
      if(typeof value!=='string'||value.length>max) invalid();
      row[field]=value;
    }
    if(item.verdict!==undefined && (typeof item.verdict!=='string'||(item.verdict!==''&&!Object.hasOwn(states,item.verdict)))) invalid();
    row.verdict=item.verdict||'';
    if(row.verdict&&(!row.claim.trim()||!row.quote.trim())) invalid();
    return row;
  });
}
// Keep the local file and the optional public feedback route separate.
const saveReminder='复核记录含原文和备注。请保存在本机，不要公开上传。';
let downloadNotice=false;
function markChanged(){
  dirty=true;
  if(downloadNotice){
    downloadNotice=false;
    message('file-status','');
    message('save-hint',saveReminder);
  }
}
function progress(){
  const completed=items.filter(row=>row.verdict).length;
  el('review-progress').textContent='已判 '+completed+' / '+items.length;
  el('todo').disabled=completed===items.length;
  el('todo').hidden=el('todo').disabled;
  el('save-complete').hidden=el('save-hint').hidden=!el('todo').disabled;
  if(!downloadNotice) message('save-hint',saveReminder);
  el('unjudge').disabled=!items[at].verdict;
  el('which').replaceChildren(...items.map((r,i)=>option(String(i),r.id+' · '+(states[r.verdict]||'未判'))));
  el('which').value=String(at);
  for(const btn of all('[data-verdict]')) btn.setAttribute('aria-pressed',String(btn.dataset.verdict===items[at].verdict));
}
function showItem(index){
  at=index;
  for(const [field,k] of Object.entries(fields)) el(field).value=items[at][k];
  message('inline-status','');
  progress();
}
function replaceRows(rows,text,changed=false) {
  if(dirty&&!confirm('当前修改尚未下载。确定要替换整份复核记录吗？')) return;
  items=rows;
  downloadNotice=false;
  dirty=changed;
  showItem(0);
  message('file-status',text);
}
for(const [field,k] of Object.entries(fields)) el(field).oninput=()=>{
  const row=items[at];
  row[k]=el(field).value;
  markChanged();
  if((k==='claim'||k==='quote')&&row.verdict){
    row.verdict='';
    progress();
    message('inline-status','原文有变，请重新判断。');
  }
};
el('file').onchange=async event=>{
  const file=event.target.files[0];
  event.target.value='';
  if(!file)return;
  try{
    if(file.size>limit)throw Error('文件超过 4 MiB，请分批导出。');
    const rows=validate(JSON.parse((await file.text()).replace(/^\uFEFF/,'')));
    replaceRows(rows,'已在本地载入 '+rows.length+' 条，未上传。');
  } catch(error) {
    message('file-status',error instanceof SyntaxError?'文件无法解析，请选择有效的 JSON。':error.message,true);
  }
};
el('which').onchange=()=>showItem(Number(el('which').value));
el('example').onclick=()=>replaceRows([{...blank('M-01'),claim:CASES[0].claim,quote:CASES[0].a}],'已载入虚构的计费示例。');
el('erase').onclick=()=>replaceRows([blank('M-01')],'本页复核内容已清空。下载的文件仍在你的设备上。');
el('add').onclick=()=>{
  if(items.length>=500){message('file-status','已达到 500 条，请下载后新建一份。',true);return}
  let n=1,id;
  do{id='M-'+String(n++).padStart(2,'0')}while(items.some(r=>r.id===id));
  items.push(blank(id));markChanged();showItem(items.length-1);el('draft').focus();
};
el('select-gap').onclick=()=>{
  const d=el('draft'),text=d.value.slice(d.selectionStart,d.selectionEnd).trim();
  if(!text||text.length>500){message('inline-status','请先在主张中选中 1 至 500 个字符。',true);return}
  el('gap').value=text.replace(/[\r\n]+/g,' ');
  el('gap').oninput();
  message('inline-status','已填入选中的文字。');
};
for(const b of all('[data-verdict]')) b.onclick=()=>{
  const row=items[at];
  if(!row.claim.trim()||!row.quote.trim()){
    message('inline-status','先填写主张和摘录。',true);
    el(!row.claim.trim()?'draft':'excerpt').focus();return;
  }
  row.verdict=b.dataset.verdict;
  markChanged();progress();message('inline-status','已标记为“'+states[row.verdict]+'”。');
};
el('unjudge').onclick=()=>{items[at].verdict='';markChanged();progress();message('inline-status','已撤销当前判断。')};
el('todo').onclick=()=>{
  for(let i=1;i<=items.length;i++){
    const n=(at+i)%items.length;
    if(!items[n].verdict){
      if(n===at){message('inline-status','只剩当前这一条未判。');return}
      showItem(n);el('which').focus();return;
    }
  }
};
function downloadStatus(text,error=false){
  downloadNotice=true;
  message('file-status',text,error);
  message('save-hint',text,error);
}
el('save-complete').onclick=el('export').onclick=()=>{
  const blob=new Blob([JSON.stringify({format,items},null,2)+'\n'],{type:'application/json'});
  if(blob.size>limit){downloadStatus('内容超过 4 MiB，暂时无法导出，请精简过长的文字。',true);return}
  const a=document.createElement('a'),href=URL.createObjectURL(blob);
  a.href=href;a.download='cite-or-die-review.json';
  document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(href),30000);
  dirty=false;downloadStatus('已请求下载，请确认文件已保存。内容包括原文和备注，请勿直接公开。');
};
window.addEventListener('beforeunload',event=>{
  if(dirty){event.preventDefault();event.returnValue=true}
});
function route(){
  const key=location.hash.slice(1);
  const page=['desk','join','shift'].includes(key)?key:'practice';
  for(const id of ['practice','desk','join','shift']){
    el(id).hidden=page!==id;
    if(page===id) el('nav-'+id).setAttribute('aria-current','page');
    else el('nav-'+id).removeAttribute('aria-current');
  }
  if(page==='practice'){
    current=CASES.find(q=>q.id===key)||current;
    renderQuestion();
  }else if(page==='join'){
    el('challenge').value=current.id;
    el('challenge').onchange();
  }
  window.scrollTo(0,0);
}
showItem(0);
window.addEventListener('hashchange',route);
route();
