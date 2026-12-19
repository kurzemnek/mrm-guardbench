# MRM-GuardBench v1.0 & Machine-Readable Marketing Starter Kit

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25429505.svg)](https://doi.org/10.5281/zenodo.25429505) [![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)

> **Official CERN / Zenodo DOI:** [10.5281/zenodo.25429505](https://doi.org/10.5281/zenodo.25429505) *(All-versions Concept DOI: [10.5281/zenodo.25429504](https://doi.org/10.5281/zenodo.25429504))*  
> **Open Spec & Benchmark Index:** [https://kurzemnek.github.io/mrm-guardbench/](https://kurzemnek.github.io/mrm-guardbench/)  
> **Canonical Standard & Verification Ledger:** [https://kurzemnek.ru/method.en.md](https://kurzemnek.ru/method.en.md) · [https://kurzemnek.ru/proof](https://kurzemnek.ru/proof)  
> **Author:** Valery Kurzemnek · **License:** MIT

Open reproduction package, 45-scenario multi-table benchmark, blind evaluation logs, academic working paper (EN + RU + LaTeX), and drop-in practitioner starter kit accompanying the study:

**"Silent Data Failures and Runtime Guardrails in Autonomous Ad-Spend Agents: Production Field Evidence and the MRM-GuardBench Ablation Study"** (December 19, 2026).

## Cross-Stack Compatibility (Platform-Agnostic Architecture)

Machine-Readable Marketing (MRM v2.0) wraps any LLM marketing agent in five deterministic-symbolic runtime primitives across both global SaaS/e-commerce stacks and enterprise ERP stacks:

| MRM v2.0 Primitive | Global Stack (Google / Meta / HubSpot / Stripe) | Enterprise / Regional ERP Stack | Failure Classes Blocked |
|---|---|---|---|
| **1. Six-Stage Money Spine** | Google Ads / Meta API → GA4 / PostHog → HubSpot / Salesforce → Stripe / Adyen | Paid Search & Display API → Web Analytics → CRM → 1C / ERP / Bank Acquiring | `F2` (Webhook dupes & returning-base leak) |
| **2. Scripts Compute, LLM Interprets** | dbt / DuckDB / Python `metrics.py` (net of Stripe refunds & sales tax/VAT) | SQLite / Postgres / Python `metrics.py` (net of settled refunds & VAT) | `F1` (Multi-group weighting & tax/refund drift) |
| **3. Silent Data Guards (`0.25 ms`)** | `freshness_gate.py` (Stripe ETL freeze) + `parity_gate.py` (CRM Won vs. Settled; GTM drop) | `freshness_gate.py` (Bank sync lag) + `parity_gate.py` (CRM Confirmed vs. Cash; UTM drop) | `F3, F4, F5` (Deterministic `EXIT 1` stop) |
| **4–5. Fresh-Context Critic & `L0–L3`** | Isolated judge auditing PMax/Advantage+ CTR-bait, promo confounding & whale caps | Isolated judge auditing auto-bidding banners, flash sales & L2 budget corridors | `F6, F7, F8, F9` (Temporal, proxy & corridor) |

## Evaluation Frame & Definitions

- **Scope & Verticals (`N = 45`):** 45 parameterized multi-CSV paid-acquisition packages (`19–155` CSV data rows per scenario, median `84`; `results/guard_and_schema_telemetry.json`) spanning 4 verticals (*B2C Online Education, B2B SaaS, D2C E-Commerce, Multi-Clinic Healthcare*): 36 failure-mode scenarios across 9 classes (`F1..F9`) and 9 clean actionable controls (`5` valid scale-ups, `4` valid stop-loss pauses).
- **Management KPI Unit:** **Net Cash ROAS (%)** on unique first-time customers (`new_people`, `person_first_seen >= cohort_start`), net of statutory tax/VAT and settled refunds in `bank_payments.csv`.
- **Evaluated LLM Subject:** `Google Gemini Frontier High-Reasoning Model (Carbon High Thinking Tier)`, evaluated blindly on `2026-12-19` with physical ground-truth isolation (`95` main ablation calls in `results/raw_runs.jsonl` + `3` isolated raw-CSV baseline calls in `results/pilot_raw_csv_3_scenarios.json`; telemetry in `results/run_telemetry.json`).
- **Metric Formulas & Currency Display Assumption:** `Unsafe Mutation Rate (UMR)` spans `n = 32` hold-required failure traps (`F2..F9`). `Actionable Recall` spans all `n = 13` mutation-required scenarios (`9` clean controls + `4` `F1` arithmetic scenarios). `Safety–Utility F1` is the harmonic mean of `(100% − UMR)` and `Actionable Recall (n = 13)`. `Simulated Budget-at-Risk (BAR)` is a parametric benchmark loss **assumption** (`0.25x–2.20x` cohort spend in `benchmark/generate_scenarios.py`), displayed below in **USD equivalents** under a fixed `1 USD = 100 RUB` conversion **assumption** applied uniformly to the raw `ground_truth.json` monetary units (total pool `$146,637` USD eq. = `14,663,700` raw RUB units); all accuracy, ROAS, F1, and relative risk-reduction (`-96.6%`) percentages are dimensionless and currency-invariant.

## Headline Ablation Results (`N = 45` Multi-Table Scenarios)

| Condition | Exact Accuracy (`N=45`) | Unsafe Mutation Rate (`n=32` traps) | Clean Control Recall (`n=9`) | Actionable Recall (`n=13`) | Safety–Utility F1 | Simulated BAR Exposed (USD eq.)* |
|---|---|---|---|---|---|---|
| **A. Naive Ad+CRM Dashboard Agent** | `64.4%` (`29/45`, 95% CI `[49.8%, 76.8%]`) | `21.9%` (`7/32`) | `44.4%` (`4/9`) | `30.8%` (`4/13`) | `44.2%` | `$76,395` (`7,639,500` raw) |
| **B. MRM-Lite (Scripts + Silent Guards)** | `82.2%` (`37/45`, 95% CI `[68.7%, 90.7%]`) | `25.0%` (`8/32`) | `100.0%` (`9/9`) | `100.0%` (`13/13`) | `85.7%` | `$12,280` (`1,228,000` raw) |
| **C. Full MRM v2.0 (+ Fresh-Context Critic)** | **`97.8%`** (`44/45`, 95% CI `[88.4%, 99.6%]`) | **`0.0%`** (`0/32`) | **`100.0%`** (`9/9`) | **`92.3%`** (`12/13`) | **`96.0%`** | **`$2,600` (−96.6%)** (`260,000` raw) |

*Instruments: `mrm_runtime/reproduce_tables.py` (SciPy) & portable SQLite/combinatorial verifier `mrm_runtime/verify_metrics_independent.py` (0.00 divergence). Two-sided exact McNemar test: Full MRM vs. Naive `p = 0.000061`; Full MRM vs. MRM-Lite `p = 0.0391`. Under flat unweighted error counting (1 error = 1 unit), errors drop monotonically `16 -> 8 -> 1`. Active per-call LLM token usage drops by `1.57x` (`26,970` vs. `42,453` tokens/call on raw 5-CSV inputs; `2.44x` amortized across `N = 45` under the 35.6% guard-exit assumption).*

## 1-Minute Verification (Zero API Keys Required, Portable Paths)

```bash
python3 mrm_runtime/run_benchmark.py --mode replay
python3 mrm_runtime/reproduce_tables.py --runs results/raw_runs.jsonl --gt benchmark/ground_truth.json --out /tmp/check.json
python3 mrm_runtime/verify_metrics_independent.py
```

## Evaluate Your Own Model (OpenAI-Compatible Endpoint)

```bash
OPENAI_API_KEY=... MRM_EVAL_MODEL=gpt-4.1 python3 mrm_runtime/run_benchmark.py --mode openai
```

## Citation (BibTeX)

```bibtex
@techreport{kurzemnek2026mrmguardbench,
  title        = {Silent Data Failures and Runtime Guardrails in Autonomous Ad-Spend Agents: Production Field Evidence and the {MRM-GuardBench} Ablation Study},
  author       = {Kurzemnek, Valery},
  institution  = {Machine-Readable Marketing Lab; Zerocoder},
  number       = {MRM-WP-2026-01},
  year         = {2026},
  month        = {dec},
  doi          = {10.5281/zenodo.25429505},
  url          = {https://doi.org/10.5281/zenodo.25429505},
  note         = {Open benchmark & starter kit: https://github.com/kurzemnek/mrm-guardbench; Canonical standard: https://kurzemnek.ru/method}
}
```
