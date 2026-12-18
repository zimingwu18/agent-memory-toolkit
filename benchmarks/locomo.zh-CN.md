# LoCoMo 基准报告

[返回工具首页](../README.zh-CN.md) · [数据和实验设置](README.md)

下面五张图来自本地跑的 Qwen3 实验。图里的分数用 LoCoMo 官方的答案 F1 算法。用工具给自己的 JSONL 打分时，默认算归一化 token F1。 [数据怎么来的](README.md) [评分怎么算](../docs/records.md)

### 把相关对话直接给模型，它能答得多好？

同一批 60 道题，用人工标注的相关对话替换检索结果后，Qwen3-4B 的 F1 提高 **23.51 个百分点**，8B 提高 **19.88 个百分点**。 [数据](oracle_context.csv)

![两种 Qwen3 模型在检索证据与标注证据条件下的 F1](../docs/assets/evidence-gap.png)

### 多找几条记忆，能把证据找齐吗？

四种方法分别保留排在前面的 4、8、16、32 或 64 条结果。我们看每道题所需的证据有没有全部找齐。探索集有 30 道这类题，确认集有 10 道。 [数据](retrieval_sweep.csv)

![四种检索方法在五档 Top-K 下的完整证据召回率](../docs/assets/retrieval-coverage.png)

### 给模型更多对话，它就能答得更好吗？

用 RRF 合并检索结果后，保留 64 条时用的 token 大约是保留 32 条时的两倍。探索集 F1 从 **40.70% 降至 30.83%**，确认集则从 **22.07% 升至 24.45%**。两组来自同一个对话池，题目和标注证据不重叠。 [数据](retrieval_sweep.csv)

![RRF 在探索集和确认集上的 Token 与 F1 关系](../docs/assets/retrieval-budget.png)

### 只换一条记忆，答案会变好吗？

在 64 道题上试了 **478 次**，每次只换同一个位置上的一条记忆，token 数也保持相同。按 F1 算，**10 次变好、23 次变差、445 次没变**。用标准答案从每道题试过的替换里挑最好的一次，平均 F1 从 **19.96% 升到 24.62%**。 [每种结果有几次](single_slot_swaps.csv) · [试过的最佳结果](swap_oracle.csv)

![等 token 替换的改善、退化和持平次数](../docs/assets/swap-outcomes.png)

### 从找回的记忆里挑证据，要花多久？

模型预热后，在同样的 11 道题上，逐条看、批量处理但分别判断、放在一起判断的中位耗时分别是 **0.781、0.465 和 0.282 秒**。 [数据](selection_cost.csv)

![三种证据选择方式的预热中位耗时](../docs/assets/selection-latency.png)

## 重画这五张图

```bash
python -m pip install -e ".[plots,test]"
python scripts/plot_case_study.py
```
