const PROOFS = {
  "C09": {
    "whole": "S MATCH",
    "parts": [
      "S",
      "S",
      "I"
    ],
    "review": "I - 3",
    "route": "support_split",
    "outcome": "I",
    "note": "第 3 项需要证明夜游票能用来乘接驳车。只出现车名，还缺一层关系。"
  },
  "C10": {
    "whole": "I SCOPE",
    "parts": [
      "S",
      "S"
    ],
    "review": "S 1,2 -",
    "route": "support_split",
    "outcome": "S",
    "note": "第 1 句定时间，第 2 句给出服务和费用。把两句话连起来，整句就有了依据。"
  },
  "C11": {
    "whole": "I TIME",
    "parts": [
      "S",
      "C"
    ],
    "review": "C 2 2",
    "route": "reason_split",
    "outcome": "C",
    "note": "两路都不放行。第 2 句明确否定第 2 项，复核把“没交代”纠正为“有冲突”。"
  },
  "C12": {
    "whole": "S MATCH",
    "parts": [
      "S",
      "S"
    ],
    "review": null,
    "route": "agree",
    "outcome": "S",
    "note": "两路都误把同时发生当成因果关系，一致时不会触发复核。编辑仍应删掉“导致”，保留可证实的两件事。"
  },
  "C13": {
    "whole": "S MATCH",
    "parts": ["S", "S"],
    "review": null,
    "route": "agree",
    "outcome": "S",
    "note": "两句合读能确认两天的服务内容。两路都支持，编辑也同意。"
  },
  "C14": {
    "whole": "I TIME",
    "parts": ["I"],
    "review": null,
    "route": "agree",
    "outcome": "I",
    "note": "两路都因没有直接写出“半小时”而误拦。用闭馆时间减去停止入场时间，就能验证原句。"
  }
};
