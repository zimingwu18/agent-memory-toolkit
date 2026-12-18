# Agent Memory Toolkit

[![Version: v0.1.0](https://img.shields.io/badge/version-v0.1.0-blue)](https://github.com/zimingwu18/agent-memory-toolkit/releases/tag/v0.1.0) [![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE) [![Tests](https://github.com/zimingwu18/agent-memory-toolkit/actions/workflows/ci.yml/badge.svg?branch=main&event=push)](https://github.com/zimingwu18/agent-memory-toolkit/actions/workflows/ci.yml)

**A reproducible toolkit for evaluating, diagnosing, and benchmarking long-term memory in LLM agents.**

[简体中文](README.zh-CN.md) · [Quick start](#quick-start) · [Use your own agent](#use-your-own-agent) · [LoCoMo benchmark](benchmarks/locomo.md)

![Evaluation workflow: export results, score, inspect, and compare](docs/assets/workflow.svg)

| What you want to do | What you get |
| --- | --- |
| Score one run | Answer F1, exact match, and evidence recall |
| Find questions worth checking | Per-question scores, evidence recall, and whether an answer hit its length limit |
| Compare two memory strategies | Score changes on the same questions, outcome counts, and a confidence interval |
| Track cost | A summary of the token counts and latency you recorded |

## Quick start

Get the source code using Git or download a ZIP from the [Releases page](https://github.com/zimingwu18/agent-memory-toolkit/releases).

```bash
git clone https://github.com/zimingwu18/agent-memory-toolkit.git
cd agent-memory-toolkit
```

Run these commands from the source folder with Python 3.10 or newer. The examples work offline.

```bash
python -m agent_memory_toolkit score examples/baseline.jsonl --include-cases
python -m agent_memory_toolkit compare examples/baseline.jsonl examples/candidate.jsonl --include-cases
```

The first command scores one run. The second compares two runs. Here is the comparison on the four bundled synthetic questions:

| Result | Value |
| --- | ---: |
| Baseline answer F1 | 25% |
| Candidate answer F1 | 100% |
| Per-question changes | 3 improved, 0 worsened, 1 unchanged |

Add `--output report.json` to save the report. Run `python -m pip install -e .` to use the shorter `agent-memory score` and `agent-memory compare` commands.

### What does the report look like?

Here is part of a per-question record produced by the first command on the bundled synthetic questions.

```json
{
  "id": "demo-4",
  "answer_status": "length",
  "token_f1": 0.0,
  "evidence_recall": 1.0
}
```

`demo-4` retrieved all the evidence and hit the answer length limit. Check the generation budget when you see this pattern.

[Full scoring report (JSON)](examples/score-report.json) · [Full comparison report (JSON)](examples/comparison-report.json)

## Use your own agent

1. **Prepare questions and reference answers.** Give each question a stable ID. Reuse the questions and references across runs.
2. **Export the agent’s results.** Write one JSON object per question with its ID and answer. Include annotated and retrieved evidence IDs when available. You can also include why generation stopped, token counts, and latency.
3. **Score and inspect.** Use `score --include-cases` to find missed evidence, truncated answers, and low-scoring questions. Use `compare --include-cases` to see what changed on each question after a strategy update.

The smallest record looks like this:

```json
{"id":"q1","answer":"Tuesday","references":["Tuesday"]}
```

[Record format and metrics](docs/records.md) · [Complete sample file](examples/baseline.jsonl)

## LoCoMo benchmark

The toolkit ships with aggregate LoCoMo results and a script for rebuilding the charts. Explore evidence recall, context length, single-memory replacements, and selection time in the [benchmark report](benchmarks/locomo.md), along with all five charts and their CSVs.

[Contributing](CONTRIBUTING.md) · [MIT license](LICENSE) · [Report an issue](https://github.com/zimingwu18/agent-memory-toolkit/issues)
