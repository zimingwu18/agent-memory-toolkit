# LoCoMo case study data

The public files contain numeric aggregates and controlled method labels. The case study used LoCoMo, local Qwen3 readers, and a 12 GB NVIDIA RTX 5070. It is distinct from the synthetic CLI example.

| File | Contents |
| --- | --- |
| [oracle_context.csv](oracle_context.csv) | 60 questions per reader, original retrieved context versus annotated source turns. |
| [retrieval_sweep.csv](retrieval_sweep.csv) | 60 exploration and 20 confirmation questions, four retrievers, Top-K 4/8/16/32/64. The `multiple` rows summarize the multi-evidence subsets of the corresponding `all` rows. |
| [single_slot_swaps.csv](single_slot_swaps.csv) and [swap_oracle.csv](swap_oracle.csv) | Aggregate distribution of 478 fixed-slot, equal-token replacements over 64 development questions. The finite oracle uses reference answers to choose among observed alternatives. |
| [selection_cost.csv](selection_cost.csv) | Median warm times and evidence retention for three selection configurations on 11 questions. |

All F1 and recall values are fractions. Retrieval `context_tokens` are retrieved-text tokens, while the fixed-slot study controls the rendered prompt. Confirmation items have disjoint questions and evidence IDs from exploration and share its conversation pool. The aggregate data can regenerate the figures. Re-running the original model experiments requires their separate local artifacts and setup.

**Source attribution.** LoCoMo is described by Maharana et al. in [Evaluating Very Long-Term Conversational Memory of LLM Agents](https://arxiv.org/abs/2402.17753). The original case study used the [public dataset snapshot](https://github.com/snap-research/locomo/tree/3eb6f2c585f5e1699204e3c3bdf7adc5c28cb376) and the separately installed [MemPursuit method](https://arxiv.org/abs/2610.15642v1). This directory contains aggregate measurements and synthetic examples. Obtain upstream materials from their respective sources under their terms. The MIT license here covers the toolkit code.
