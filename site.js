const el=id=>document.getElementById(id);
const entries=[
  {id:'T3-11',label:'中国领事服务网',claim:'中国与阿塞拜疆的普通护照互免签证政策于 2025 年 7 月 16 日生效。',quote:'（更新至2026年5月29日）',
   file:'03-mutual-exemption.md#L27',choice:'no',verdict:'KILL',action:'删除原句',why:'摘录只说明名单何时更新。它没有提到阿塞拜疆，也没写政策生效日。核查员在页面别处找到了对应表格行，但记者引用的这句话不足以作证。删稿并不等于宣称政策为假。'},
  {id:'T1-01',label:'外交部通知',claim:'通知将交流访问纳入免签事由，并把免签停留期限从 15 日延长到 30 日。',quote:'将交流访问纳入免签事由，将免签停留期限自现行15日延长至30日。',
   file:'01-unilateral-visa-free.md#L7',choice:'yes',verdict:'KEEP',action:'保留原句',why:'摘录同时写明了新增事由和停留期限的变化。这句话限定在当时的通知内，没有把规定推给所有旅客。'},
  {id:'T4-01',label:'海南省政府英文网站',claim:'自 2024 年 2 月 9 日起，61 国普通护照持有人可免签入境海南，最长停留 30 天。',quote:'can visit Hainan visa-free for up to 30 days.',
   file:'04-regional-special.md#L7',choice:'some',verdict:'FIX',action:'拆开改写',why:'摘录支持“海南免签最长 30 天”，没有说明国家数量或起始日期。原稿把两个时间点合在一起。核查员另查来源后，编辑拆开了时间和适用范围。'}
];
let at=0;
const choices=Array.from(document.querySelectorAll('[data-choice]'));
function decide(btn){
  const q=entries[at];
  choices.forEach(b=>b.setAttribute('aria-pressed',String(btn===b)));
  const res=el('result');
  res.dataset.verdict=q.verdict;
  res.textContent=(q.choice===btn.dataset.choice?'与账本一致':'再对照摘录')+' · '+q.verdict+' '+q.action;
  el('why').textContent=q.why;
  el('original').href='https://github.com/VelVet8418/cite-or-die/blob/main/examples/visa-free-china-2026/tracks/'+q.file;
  el('answer').hidden=false;
  el('next').textContent=at===2?'重新试判':'再判一条';
  el('answer').focus({preventScroll:true});
  if(el('answer').getBoundingClientRect().bottom>window.innerHeight) el('answer').scrollIntoView({block:'nearest'});
}
choices.forEach(b=>b.addEventListener('click',()=>decide(b)));
el('next').addEventListener('click',()=>{
  at=(at+1)%entries.length;
  const q=entries[at];
  el('number').textContent=q.id;
  el('pos').textContent=(at+1)+' / '+entries.length;
  el('from').textContent=q.label+' · 记者摘录';
  el('claim').textContent=q.claim;
  el('quote').textContent=q.quote;
  el('answer').hidden=true;
  choices.forEach(b=>b.removeAttribute('aria-pressed'));
  choices[0].focus({preventScroll:true});
  el('quiz').scrollIntoView({block:'nearest'});
});
const task='请查中国铁路 12306 的官方公开资料，核对火车票改签的时间限制和收费规则，逐条附原文、链接与信息日期。';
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
