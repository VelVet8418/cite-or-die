'use strict';
// The three sample draws use the same six fictional records as plan_review.py.
const SHIFT_DRAWS = {"random":["C11","C10"],"splits":["C10","C09"],"mixed":["C14","C09"]};
{
  const get = id => document.getElementById(id);
  const labels = {S:'支持', I:'不足', C:'矛盾'};
  const rows = CASES.filter(item => PROOFS[item.id]);
  const chosen = new Set();
  const passed = item => PROOFS[item.id].whole[0]==='S';
  const errors = rows.filter(item => passed(item) && !['A','both'].includes(item.answer));
  const hits = ids => errors.filter(item => ids.includes(item.id)).length;
  const stamped = new Map();
  function add(parent, tag, text) {
    const node = document.createElement(tag);
    node.textContent = text;
    parent.append(node);
    return node;
  }
  function paint(done) {
    const ids = Array.from(chosen);
    for (const [id, slip] of stamped) {
      const on = chosen.has(id);
      slip.button.setAttribute('aria-pressed', String(on));
      slip.button.disabled = done || (!on && chosen.size===2);
      slip.stamp.textContent = on ? '复核' : done ? '未选' : '盖章';
      slip.source.hidden = !done;
    }
    Array.from(get('places').children).forEach((b,i) => {
      b.textContent = ids[i] || '空位';
      b.classList.toggle('inked', !!ids[i]);
    });
    get('shift-count').textContent = done ? '已揭晓 · 原文见发稿单' :
      (ids.length===2 ? '两枚章已用完，可撤销重选。' : '还可以选 '+(2-ids.length)+' 条。');
    get('reveal').disabled = ids.length!==2;
    get('reveal').hidden = done;
    get('again').hidden = !done;
    get('stamp-help').hidden = done;
    get('shift-result').hidden = !done;
    if (done) {
      get('shift-score').textContent = '选中 '+hits(ids)+' / '+errors.length+' 条错放';
      const missed = errors.filter(item => !chosen.has(item.id)).map(item => item.id);
      get('shift-missed').textContent = missed.length ?
        '漏在名单外的稿子有 '+missed.join('、')+'。回看发稿单上的原文。' :
        '两处错放都在名单上。再找找哪些稿子被误拦了。';
      get('shift-score').focus();
    }
  }
  for (const item of rows) {
    const proof = PROOFS[item.id];
    const slip = add(get('slips'),'div','');
    const button = add(slip,'button','');
    const words = add(button,'span','');
    add(words,'small',item.id+'　'+(passed(item)?'拟发':'暂扣'));
    add(words,'strong',item.claim);
    add(words,'span','整句 '+labels[proof.whole[0]]+'　/　逐项 '+proof.parts.map(s=>labels[s]).join('、'));
    const stamp = add(button,'b','');
    const source = add(slip,'div','');
    source.className='unsealed';
    const allowed = ['A','both'].includes(item.answer);
    add(source,'b',passed(item) ? (allowed?'可发':'错放') : (allowed?'误拦':'暂扣有据'));
    add(source,'q',item.a);
    add(source,'p',proof.note);
    add(source,'a','对照摘录 B').href='#'+item.id;
    button.onclick = () => {
      if (chosen.has(item.id)) chosen.delete(item.id);
      else if (chosen.size<2) chosen.add(item.id);
      paint(false);
    };
    stamped.set(item.id,{button,stamp,source});
  }
  for (const [policy,title] of [['random','随机'],['splits','只查分歧'],['mixed','留一席查一致']]) {
    const line = add(get('presets'),'div','');
    const ids = SHIFT_DRAWS[policy];
    add(line,'b',title);
    add(line,'span',ids.join('、')+' · 覆盖 '+hits(ids)+' 条');
  }
  get('back-to-slips').onclick = () => get('slips-title').focus();
  get('reveal').onclick = () => paint(true);
  get('again').onclick = () => {
    chosen.clear();
    paint(false);
    stamped.values().next().value.button.focus();
  };
  paint(false);
}
