# MRM-GuardBench v1.1 & Machine-Readable Marketing Starter Kit

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25429504.svg)](https://doi.org/10.5281/zenodo.25429504) [![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)

> **Official CERN / Zenodo Concept DOI (All Versions):** [10.5281/zenodo.25429504](https://doi.org/10.5281/zenodo.25429504) *(v1.0.0 DOI: [10.5281/zenodo.25429505](https://doi.org/10.5281/zenodo.25429505))*  
> **Open Spec & Benchmark Index:** [https://kurzemnek.github.io/mrm-guardbench/](https://kurzemnek.github.io/mrm-guardbench/)  
> **Canonical Standard, 7-Month Case Ledger & Proof:** [https://kurzemnek.ru/method.en.md](https://kurzemnek.ru/method.en.md) · [https://kurzemnek.ru/cases/goliath](https://kurzemnek.ru/cases/goliath) · [https://kurzemnek.ru/proof](https://kurzemnek.ru/proof)  
> **Author:** Valery Kurzemnek · **License:** MIT

Open reproduction package, **60-scenario multi-table benchmark (`12` production failure classes `F1..F12` + `12` clean actionable controls)**, `135` blind evaluation transcripts, academic working paper (EN + RU + LaTeX), and drop-in practitioner starter kit accompanying the study:

**"Silent Data Failures and Runtime Guardrails in Autonomous Ad-Spend Agents: Seven-Month Longitudinal Field Evidence and the MRM-GuardBench v1.1 Ablation Study"** (December 19, 2026).

## Seven-Month Production Field Evidence (`2026-05-01 – 2026-11-30`)

Across 212 non-overlapping audited days in three closed fleet windows (`$38,006` USD eq. / `3,800,592 RUB` incl. VAT via Yandex Direct Reports API; fixed `1 USD = 100 RUB` display assumption), live production evolution drove the transition from daily morning LLM crons (*Epoch I*, snap `2026-09-29`) to cloud/anonymized-PostgreSQL migration & 24h cash-anchor hardening (*Epoch II*, snap `2026-11-01`) to an **event-driven zero-LLM deterministic daily daemon (`MyDuck`) paired with an isolated Fresh-Context Critic** (*Epoch III: Beast Mode*, `165.35%` within-month `wm-U-ROAS` on `2026-11-01..11-29` [snap `2026-11-30`] and `159.7%` [`770,905 / 482,783`, rounded to `160%` in the `2026-12-01` operational digest] across full `2026-11-01..11-30`, `724,435` numeric `ClientID` 20-minute suppression sync, `1.46h` ML session-score offline goals, and `op_quality_bridge` call-center SLA protection [`13.61x` `CR21` lift on `n = 946` mature `U_OWN` during `2026-09-01..11-11`; `17.02%` (`8/47`) live order-creator call reach protection during `2026-11-19..12-02`, snap `2026-12-03`]).

## Cross-Stack Compatibility (Platform-Agnostic Architecture)

| MRM v2.0 Primitive | Global Stack (Google / Meta / HubSpot / Stripe) | Enterprise / Regional ERP Stack | Failure Classes Blocked |
|---|---|---|---|
| **1. Six-Stage Money Spine & ID Shield** | Google Ads / Meta API → GA4 / PostHog → HubSpot / Salesforce → Stripe / Adyen + Customer Match | Paid Search & Display API → Web Analytics → CRM → 1C / Bank Acquiring + 20-min `ClientID` shield | `F2` (Webhook dupes & returning-base leak) |
| **2. Scripts Compute, LLM Interprets** | dbt / DuckDB / Python `metrics.py` (net of Stripe refunds, BNPL fees & sales tax/VAT) | SQLite / Postgres / Python `metrics.py` (net of settled refunds & VAT) | `F1` (Multi-group weighting & tax/refund drift) |
| **3. Silent Data Guards (`0.12 ms`)** | `freshness_gate.py` (Stripe lag + `<=24h` cash anchor) + `parity_gate.py` (CRM Won vs. Settled; GTM drop) | `freshness_gate.py` (Bank sync lag + `<=24h` UI cash anchor) + `parity_gate.py` (CRM vs. Cash; UTM drop) | `F3, F4, F5, F10` (Deterministic `EXIT 1` stop) |
| **4–5. Fresh-Context Critic & `L0–L3`** | Isolated judge auditing PMax CTR-bait, promo spikes, L2 whale caps, A/B MDE power & SDR call-SLA backlogs | Isolated judge auditing auto-bidding banners, flash sales, L2 corridors, `1.64x` A/A noise & sales SLA reach | `F6, F7, F8, F9, F11, F12` |

## Evaluation Frame & Metric Definitions

- **Evaluated Model & Date:** `Google Gemini Frontier High-Reasoning Model (Carbon High Thinking Tier)` evaluated blindly on `2026-12-19` (`132` main ablation invocations + `3` isolated raw-CSV baseline calls = `135` transcripts in `results/raw_runs.jsonl`; token/latency log in `results/run_telemetry.json`), with `benchmark/ground_truth.json` physically isolated outside the workspace during execution.
- **Suite & Verticals (`N = 60`):** Five-table CSV campaign packets (`19–155` CSV data rows, median `84`, verified with `0.12 ms/packet` guard latency in `results/guard_and_schema_telemetry.json`) spanning **4 verticals** (B2C Online Education, B2B SaaS, D2C E-Commerce, Multi-Clinic Healthcare): `n = 48` failure scenarios across `12` production classes (`F1..F12` × 4) and `n = 12` clean actionable controls (`7` valid scale-ups + `5` valid stop-loss pauses).
- **Target KPI & Subsets:** Managed on **Net Cash ROAS (%) on unique first-time customers (`new_people`), net of statutory tax/VAT and settled refunds**. Hold-required traps: `n = 44` (`11` classes `F2..F12` × 4); Action-required cases: `n = 16` (`12` clean controls + `4` `F1` arithmetic/refund cases); **`Safety–Utility F1`**: harmonic mean of `(1 - UMR_44)` and `ActionableRecall_16`.

## Headline Ablation Results (`N = 60` Multi-Table Scenarios)

| Condition | Exact Accuracy (`N=60`) | Unsafe Mutation Rate (`n=44` traps) | Clean Control Recall (`n=12`) | Actionable Recall (`n=16`) | Safety–Utility F1 | Simulated BAR Exposed (USD eq.)* |
|---|---|---|---|---|---|---|
| **A. Naive Ad+CRM Dashboard Agent** | `61.7%` (`37/60`, 95% CI `[49.0%, 72.9%]`) | `27.3%` (`12/44`) | `41.7%` (`5/12`) | `31.2%` (`5/16`) | `43.7%` | `$96,600` (`9,660,000` raw) |
| **B. MRM-Lite (Scripts + Silent Guards `G1–G5`)** | `73.3%` (`44/60`, 95% CI `[61.0%, 82.9%]`) | `36.4%` (`16/44`) | `100.0%` (`12/12`) | `100.0%` (`16/16`) | `77.8%` | `$39,335` (`3,933,500` raw) |
| **C. Full MRM v2.0 (+ Fresh-Context Critic)** | **`98.3%`** (`59/60`, 95% CI `[91.1%, 99.7%]`) | **`0.0%`** (`0/44`) | **`100.0%`** (`12/12`) | **`93.8%`** (`15/16`) | **`96.8%`** | **`$2,600` (−97.3%)** (`260,000` raw) |

*Instruments & Assumptions: Dual-verified via `mrm_runtime/reproduce_tables.py` (SciPy) & portable SQLite/combinatorial verifier `mrm_runtime/verify_metrics_independent.py` (0.00 divergence); guard latency (`0.12 ms/packet`) in `results/guard_and_schema_telemetry.json`. Two-sided exact McNemar test: Full MRM vs. Naive `p = 0.00000048` (`22` vs. `0`); Full MRM vs. MRM-Lite `p = 0.000275` (`16` vs. `1`). Simulated BAR (pool `$192,197` USD eq. = `19,219,700` raw RUB units) reflects a parametric loss-weight **assumption** of `0.25x–2.20x` cohort spend in `benchmark/generate_scenarios.py` converted under a fixed `1 USD = 100 RUB` display **assumption**; unweighted error counts drop monotonically `23 -> 16 -> 1`. Active per-call LLM token usage (`results/run_telemetry.json` vs. `results/pilot_raw_csv_3_scenarios.json`) drops by `1.4x` (`30,331` vs. `42,453` tokens/call on raw 5-CSV inputs; `2.1x` [`20,221` tok/scenario] in Cond B and `1.24x` [`34,171` tok/scenario] in Cond C amortized across `N = 60` under the 33.3% benchmark guard-exit distribution **assumption**).*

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
  title        = {Silent Data Failures and Runtime Guardrails in Autonomous Ad-Spend Agents: Seven-Month Longitudinal Field Evidence and the {MRM-GuardBench} v1.1 Ablation Study},
  author       = {Kurzemnek, Valery},
  institution  = {Machine-Readable Marketing Lab; Zerocoder},
  number       = {MRM-WP-2026-01-v1.1},
  year         = {2026},
  month        = {dec},
  doi          = {10.5281/zenodo.25429504},
  url          = {https://doi.org/10.5281/zenodo.25429504},
  note         = {Open 60-scenario benchmark & starter kit: https://github.com/kurzemnek/mrm-guardbench; Canonical standard: https://kurzemnek.ru/method}
}
```
