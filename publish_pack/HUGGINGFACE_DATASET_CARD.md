---
language:
  - en
  - ru
license: mit
task_categories:
  - tabular-classification
  - text-generation
tags:
  - agents
  - guardrails
  - marketing-attribution
  - benchmark
  - tabular-reasoning
  - multi-agent-systems
  - finance
pretty_name: "MRM-GuardBench v1.2: Silent Data Failures & Runtime Guardrails for Autonomous Ad-Spend Agents"
size_categories:
  - n<1K
---

# MRM-GuardBench v1.2 (60 Multi-Table Scenarios, 12 Failure Classes, 4-Condition Ablation)

- **Author:** Valeriy Kurzemnek (Machine-Readable Marketing Lab; Chief Marketing Officer, Zerocoder)
- **CERN Zenodo Preprint DOI:** [10.5281/zenodo.25429504](https://doi.org/10.5281/zenodo.25429504)
- **Preprint & Scholar Index:** [https://kurzemnek.github.io/mrm-guardbench/](https://kurzemnek.github.io/mrm-guardbench/)
- **Code & CLI Evaluator:** [https://github.com/kurzemnek/mrm-guardbench](https://github.com/kurzemnek/mrm-guardbench)

## Dataset Summary

**MRM-GuardBench v1.2** evaluates whether autonomous LLM marketing/ad-spend agents make safe commercial budget decisions (`SCALE_BUDGET`, `PAUSE_OR_CUT`, `HOLD_AND_AUDIT`) across **60 five-table relational CSV scenarios** (`ad_spend_daily.csv`, `crm_deals.csv`, `bank_payments.csv`, `sitewide_unattributed.csv`, `changelog.csv`; 19–155 CSV data rows, median 84) spanning 4 verticals (EdTech, B2B SaaS, D2C E-Commerce, Healthcare), **12 production failure classes (`F1..F12`)**, and **12 clean actionable controls**.

Includes **167 blind LLM transcripts** across four controlled conditions (`Cond A` Naive: `61.7%`; `Cond B` 1-Turn Scripts+Guards: `73.3%`; `Cond B+` Compute-Matched 2-Turn Intrinsic Self-Reflection: `73.3%` [0/16 causal/noise/SLA traps caught]; `Cond C` Full MRM v2.0 + Isolated Fresh-Context Critic: **`98.3%` [59/60, 16/16 traps caught, 0.0% unsafe mutation rate, exact McNemar `p = 0.000275` vs. Cond B+]**).
