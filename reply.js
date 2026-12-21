// Construct a short self-report from a closed list. No draft or account access.
(() => {
  'use strict';
  const outcomes = {
    keep: '我决定保留原句',
    narrow: '我缩小了原句的适用范围',
    fix: '我改了数字、日期或单位',
    source: '我换了引用来源',
    cut: '我删掉了原句',
    later: '还要补查，目前没决定'
  };
  const plugin = {
    download: '卡在下载',
    install: '下载好了，安装或启用时卡住',
    launch: '已装好，还没能启动调研',
    start: '已用自己的问题启动调研，还没拿到完整的报告和账本',
    pair: '已拿到自己选题的报告和账本，还没回查原文',
    lost: '拿到报告和账本，但没能从编号找到对应原文',
    trace: '已从自己报告的账本追到一处原文'
  };
  const routes = {
    practice: {
      name: '网页练习', steps: {stop:'没看懂怎么对照摘录', tried:'试判过一题', done:'做完了夜班头版', desk:'签完了两份虚构校样'}
    },
    bulletin: {
      name: '断链演习 · 虚构夜报',
      steps: {switches:'没看懂怎样操作开关', slip:'读到了剩余摘录', edit:'对照过一行编辑稿', two:'试编了两行并看过取舍'}
    },
    map: {
      name: '断链演习 · 自己的报告',
      steps: {build:'没能生成入口图', importMap:'生成了入口图，没能导入', linked:'按页面或主机名查过自己的报告',
        local:'看到了回查命令，没能读到本地摘录', decide:'对照过自己报告里一行的原文和剩余摘录'}
    },
    hand: {
      name: '复核台 · 自带文字', steps: {enter:'不知道该填哪段原文', paste:'放入了自己的原句和摘录，还没判断', decide:'对照了一条自己的原句和摘录'}
    },
    proof: {
      name: '校样室 · 收到的盲审单', steps: {open:'没能打开盲审单', locate:'能打开，但不清楚怎样标依据或缺口', resume:'卡在保存或恢复进度', returnFile:'签完了，没找到如何交回', end:'已下载回执'}
    },
    offline: {
      name: '离线示例', steps: {download:'下载时遇到困难', run:'没能运行示例命令', found:'看到了示例的检查结果', lost:'看到结果，但没找到原始摘录', traced:'从示例账本找到了原始摘录'}
    },
    claude: {name: '插件 · Claude Code', steps: plugin},
    buddy: {name: '插件 · CodeBuddy CLI', steps: plugin},
    other: {name: '插件 · 其他宿主', steps: plugin}
  };
  const byId = name => document.getElementById('reply-' + name);
  const route = byId('route'), step = byId('step'), result = byId('result');
  const more = byId('more'), status = byId('status'), text = byId('text'), copy = byId('copy');
  const privacy = status.textContent, empty = text.textContent;
  function fill(select, labels, placeholder) {
    select.replaceChildren(new Option(placeholder, ''));
    for (const [value, label] of Object.entries(labels)) select.add(new Option(label, value));
    select.value = '';
  }
  function compose() {
    const item = routes[route.value], choice = step.value;
    if (!item || !Object.hasOwn(item.steps, choice)) return '';
    const last = item.steps[choice];
    if (choice === 'trace' || choice === 'decide') {
      if (!Object.hasOwn(outcomes, result.value)) return '';
      return '【' + item.name + '】' + last + '。' + outcomes[result.value] + '。';
    }
    return '【' + item.name + '】' + last + '。';
  }
  function preview() {
    const sentence = compose();
    text.textContent = sentence || (more.hidden ? empty : '再选一项，写下你最后的取舍。');
    copy.disabled = !sentence;
    status.textContent = privacy;
  }
  function changeStep() {
    more.hidden = !['trace', 'decide'].includes(step.value);
    result.value = '';
    result.disabled = more.hidden;
    preview();
  }
  const shortSteps = {
    switches:'开关没看懂', slip:'读过剩余摘录', edit:'对照了一行编辑稿', two:'试编了两行',
    build:'生成入口图卡住', importMap:'卡在导入', linked:'查过引用分组', local:'没读到本地摘录',
    download:'卡在下载', install:'安装或启用卡住', launch:'装好但没能启动',
    start:'已启动，缺少产物', pair:'已拿到报告和账本', lost:'没找到原始摘录', trace:'从账本追到原文',
    stop:'没看懂怎么对照', tried:'试判过一题', done:'完成夜班头版', desk:'签完虚构校样',
    enter:'不清楚该填哪段', paste:'已填入，未判断', decide:'已对照自己的原句',
    open:'没能打开盲审单', locate:'不清楚如何标记', resume:'保存或恢复卡住',
    returnFile:'不清楚怎么交回', end:'已下载回执', run:'没能运行命令', found:'看到了示例结果', traced:'找到示例原文'
  };
  function changeRoute() {
    const item = routes[route.value];
    const options = item ? Object.fromEntries(Object.keys(item.steps).map(k => [k, shortSteps[k]])) : {};
    if (route.value === 'map') options.decide = '核对过原文和摘录';
    fill(step, options, item ? '选择最后一步' : '先选一种体验');
    step.disabled = !item;
    changeStep();
  }
  function reset() {
    route.value = '';
    changeRoute();
  }
  fill(route, Object.fromEntries(Object.entries(routes).map(([k, v]) => [k, v.name])), '请选择一种体验');
  fill(result, outcomes, '选择处理方式');
  route.onchange = changeRoute;
  step.onchange = changeStep;
  result.onchange = preview;
  byId('reset').onclick = () => { reset(); route.focus(); };
  copy.onclick = async () => {
    const message = compose();
    if (!message) return;
    try {
      await navigator.clipboard.writeText(message);
      if (compose() === message) status.textContent = '已复制，尚未发送。请先核对内容，再自行决定是否公开留言。';
    } catch {
      if (compose() !== message) return;
      const selection = window.getSelection(), range = document.createRange();
      range.selectNodeContents(text);
      selection.removeAllRanges();
      selection.addRange(range);
      status.textContent = '已选中这句话，请手动复制。没有发送任何内容。';
    }
  };
  window.addEventListener('pageshow', e => { if (e.persisted) reset(); });
  reset();
  document.getElementById('reply').hidden = false;
})();
