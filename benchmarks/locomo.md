# LoCoMo benchmark

[Back to the toolkit](../README.md) · [Data and setup](README.md)

The figures below use exported statistics from local Qwen3 runs on an RTX 5070 with 12 GB of VRAM. These benchmarks use **LoCoMo native Answer F1**. The standalone CLI reports **normalized token F1** for general JSONL inputs. [Protocol and aggregate data](README.md)

### What if the model gets all the right evidence?

Giving the same 60 questions their annotated evidence increased answer F1 by **23.51 percentage points** for Qwen3-4B and **19.88 points** for Qwen3-8B. [Download the numbers](oracle_context.csv)

![Dumbbell chart showing retrieved versus annotated-evidence F1 for the two Qwen3 readers](../docs/assets/evidence-gap.png)

### How many memories do you need to find all the evidence?

We compared four ways of finding memories, keeping the top 4, 8, 16, 32, or 64 results. For each question that needed several pieces of evidence, we checked whether retrieval found all of them. [Full retrieval sweep](retrieval_sweep.csv)

![Four retrieval curves for exploration and confirmation, showing complete evidence coverage by Top K](../docs/assets/retrieval-coverage.png)

### Does more context lead to better answers?

RRF@64 used about twice the context tokens of RRF@32. In exploration, F1 fell from **40.70% to 30.83%**. In confirmation it rose from **22.07% to 24.45%**. The splits share the same conversation pool and use distinct questions and evidence IDs. [Token and F1 data](retrieval_sweep.csv)

![Token-versus-F1 curves for reciprocal rank fusion on exploration and confirmation questions](../docs/assets/retrieval-budget.png)

### What happens if you swap just one memory?

Across **478** equal-token replacements on 64 development questions, **10 improved**, **23 degraded**, and **445 left F1 unchanged**. Using the reference answers to pick the best swap we tried on each question raised average F1 from **19.96% to 24.62%**. [Outcomes](single_slot_swaps.csv) · [Best swaps tried](swap_oracle.csv)

![Horizontal bars with 10 improved, 23 degraded, and 445 unchanged single-slot replacements](../docs/assets/swap-outcomes.png)

### How long does it take to pick the evidence?

On 11 warm runs per configuration, median latency was **0.781 s** for sequential independent selection, **0.465 s** for batched independent selection, and **0.282 s** for joint selection. [Latency data](selection_cost.csv)

![Median warm selection time for sequential independent, batched independent, and joint selection](../docs/assets/selection-latency.png)

## Rebuild these charts

```bash
python -m pip install -e ".[plots,test]"
python scripts/plot_case_study.py
```
