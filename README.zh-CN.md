# Agent Memory Toolkit

[![版本 v0.1.0](https://img.shields.io/badge/version-v0.1.0-blue)](https://github.com/zimingwu18/agent-memory-toolkit/releases/tag/v0.1.0) [![MIT 许可证](https://img.shields.io/badge/license-MIT-green)](LICENSE) [![自动测试](https://github.com/zimingwu18/agent-memory-toolkit/actions/workflows/ci.yml/badge.svg?branch=main&event=push)](https://github.com/zimingwu18/agent-memory-toolkit/actions/workflows/ci.yml)

**一套可复现的 LLM Agent 长期记忆评测工具。给结果打分，找出掉分的题，用同一批题比较不同记忆策略。**

[English](README.md) · [快速开始](#快速开始) · [接入自己的 Agent](#接入自己的-agent) · [LoCoMo 基准报告](benchmarks/locomo.zh-CN.md)

![评测流程：导出结果 → 打分 → 查错 → 比较](docs/assets/workflow.zh-CN.svg)

| 你要做什么 | 工具会给你什么 |
| --- | --- |
| 给一次运行打分 | 答案 F1、完全匹配率、证据召回率 |
| 找到值得检查的题 | 逐题分数、证据召回、输出是否因长度限制而结束 |
| 比较两套记忆策略 | 同题分数差、变好和变差的题数，以及整体差异的置信区间 |
| 看运行成本 | 输入和输出 token 数、耗时，使用你在运行时记录的数值 |

## 快速开始

用 Git 下载源码，也可以从 [Releases 页面](https://github.com/zimingwu18/agent-memory-toolkit/releases)下载源码 ZIP 并解压。

```bash
git clone https://github.com/zimingwu18/agent-memory-toolkit.git
cd agent-memory-toolkit
```

用 Python 3.10 或更新版本，在源码目录运行下面两条命令。示例可离线运行。

```bash
python -m agent_memory_toolkit score examples/baseline.jsonl --include-cases
python -m agent_memory_toolkit compare examples/baseline.jsonl examples/candidate.jsonl --include-cases
```

第一条给一份结果打分，第二条比较两份结果。在随包提供的四道自编题上，比较命令输出的摘要如下：

| 结果 | 数值 |
| --- | ---: |
| 基线答案 F1 | 25% |
| 新策略答案 F1 | 100% |
| 逐题变化 | 3 道变好，0 道变差，1 道不变 |

加上 `--output report.json` 可以把结果存下来。运行 `python -m pip install -e .` 后，也可以直接用 `agent-memory score` 和 `agent-memory compare`。

### 报告长什么样？

这是第一条命令用随包的四道自编题跑出来的逐题记录节选。

```json
{
  "id": "demo-4",
  "answer_status": "length",
  "token_f1": 0.0,
  "evidence_recall": 1.0
}
```

`demo-4` 找齐了证据，回答却在达到长度上限时结束。这种题可以先检查生成长度，再决定是否调整检索。

[完整打分报告 JSON](examples/score-report.json) · [完整对比报告 JSON](examples/comparison-report.json)

## 接入自己的 Agent

1. **准备题目和参考答案。** 为每道题分配固定 ID。比较两个版本时，用同一批题和参考答案。
2. **导出 Agent 的结果。** 每题一行 JSON，写下答案和题目 ID。有证据标注时，再加上标注 ID 和检索到的 ID。可以一并记录输出结束原因、token 数和耗时。
3. **打分并查错。** 用 `score --include-cases` 找出答错、漏掉证据或输出截断的题，再用 `compare --include-cases` 看换策略后哪些题发生了变化。

最简记录长这样，一行就是一道题：

```json
{"id":"q1","answer":"周二","references":["周二"]}
```

[JSONL 字段和评分方式](docs/records.md) · [完整示例数据](examples/baseline.jsonl)

## LoCoMo 基准

随包提供一套在 LoCoMo 上跑出的汇总数据和画图脚本。可以查看证据召回、上下文长度、替换一条记忆和选择证据的耗时。五张图、对应 CSV 和复现图表的命令集中在[基准报告](benchmarks/locomo.zh-CN.md)。

[贡献指南](CONTRIBUTING.md) · [MIT 许可证](LICENSE) · [反馈问题](https://github.com/zimingwu18/agent-memory-toolkit/issues)
