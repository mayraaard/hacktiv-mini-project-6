# Cost Analysis

## Assumptions

* Model input price: USD 0.10 / 1M tokens.
* Model output price: USD 0.40 / 1M tokens.
* Exchange rate: IDR 17,845 / USD.
* Average input: 1,100 tokens.
* Average output: 180 tokens.
* Embedding/vector search: local, no per-token API cost.
* Safety: rule-based, no model call.

## Formula

Input:

```text
1,100 / 1,000,000 * USD 0.10 * IDR 17,845
= IDR 1.96
```

Output:

```text
180 / 1,000,000 * USD 0.40 * IDR 17,845
= IDR 1.28
```

Total model cost:

```text
IDR 1.96 + IDR 1.28
= IDR 3.24/query
```

Estimated total cost including infrastructure/logging buffer:

```text
IDR 3.24 + IDR 1.00
= IDR 4.24/query
```

---

## Evaluation Results

Two retrieval configurations were evaluated:

| Variant | TOP_K | Avg BLEU | Avg ROUGE-L | Avg Latency (ms) | Avg Cost (IDR/query) |
| ------- | ----- | -------- | ----------- | ---------------: | -------------------: |
| A       | 4     | 0.3865   | 0.4313      |          1882.06 |               3.2655 |
| B       | 8     | 0.3882   | 0.4322      |          2996.94 |               3.2649 |

Observations:

* Variant B achieved slightly higher BLEU and ROUGE-L scores.
* Retrieval hit rate, groundedness, and refusal accuracy remained unchanged.
* Average cost per query was nearly identical between both variants.
* Increasing TOP_K from 4 to 8 increased latency significantly (approximately 59%) while providing only marginal quality improvement.

Based on the evaluation results, Variant A (TOP_K=4) provides a better quality-to-latency trade-off and is recommended as the default production configuration.

## 10k Queries/Day

Using the measured average query cost:

```text
IDR 3.27 * 10,000
= IDR 32,700/day
```

## 100k Queries/Day

```text
IDR 3.27 * 100,000
= IDR 327,000/day
```

## Conclusion

The estimated operational cost is approximately IDR 3.27 per query, which is significantly below the target threshold of IDR 250/query.

The system scales efficiently because retrieval is performed locally and safety filtering is rule-based, avoiding additional LLM calls.

Status: PASS.
