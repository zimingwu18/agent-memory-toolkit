# Prediction record format

Export one JSON object per line in UTF-8. This example uses synthetic identifiers.

```json
{"id":"q1","group":"dialogue-a","answer":"Tuesday","references":["Tuesday"],"evidence_ids":["e1","e4"],"retrieved_ids":["e4","e6","e1"],"finish_reason":"stop","prompt_tokens":240,"output_tokens":2,"latency_ms":100}
```

| Field | Meaning |
| --- | --- |
| `id` | Unique question ID within the file. Use the same ID across runs. |
| `answer` and `references` | Extracted answer string and a non-empty array of acceptable reference answers. |
| `group` | Conversation, user, or session identifier for cluster resampling. Defaults to the question ID. |
| `evidence_ids` and `retrieved_ids` | Optional reference IDs and an ordered list of retrieved IDs. Supply both together. Duplicates are invalid. |
| `finish_reason` | `stop` (default), `length`, `error`, or `incomplete`. Map provider-specific statuses before export. |
| `prompt_tokens`, `output_tokens`, `latency_ms` | Optional non-negative measurements. Counts must be integers. |

The caller extracts the final answer from the provider response. Empty answers and non-stop finishes score zero. Text is normalized with Unicode NFKC and case folding, then split into alphanumeric token sequences. F1 uses token multiplicity and the best reference. Exact match uses token order. This generic scorer suits whitespace-separated text and has limited granularity for scripts without word boundaries. Use a dataset's own scorer when publishing dataset-native numbers.

Evidence recall is hits divided by the number of unique reference IDs. Full recall requires all IDs. Reciprocal rank uses the position of the first hit. Records without non-empty evidence labels are omitted from evidence metric denominators. Optional measurement summaries carry their sample counts. Paired comparison requires identical IDs, group assignments, references, and evidence labels. Its 95% bootstrap interval resamples groups and recomputes a question-weighted mean. With a single group the interval is empty.

Reports omit answer text and references. `--include-cases` includes the input IDs, group IDs, and scores. Use non-identifying keys if you plan to share those reports.
