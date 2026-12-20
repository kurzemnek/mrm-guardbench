# MRM-GuardBench v1.2 & Machine-Readable Marketing Standard Specification

> **Author & Academic Index (`Valeriy Kurzemnek`):** [ORCID `0009-0004-4620-8541`](https://orcid.org/0009-0004-4620-8541) · [Google Scholar](https://scholar.google.com/citations?user=Uky5-0kAAAAJ) · [SSRN Author `14392028`](https://papers.ssrn.com/sol3/cf_dev/AbsByAuth.cfm?per_id=14392028) · [SSRN Abstract `7848179`](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7848179)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25429504.svg)](https://doi.org/10.5281/zenodo.25429504) [![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)

> **Official CERN / Zenodo Preprint Concept DOI (All Versions):** [10.5281/zenodo.25429504](https://doi.org/10.5281/zenodo.25429504) *(v1.2.0 Preprint: [`10.5281/zenodo.25444351`](https://doi.org/10.5281/zenodo.25444351); v1.1.0: `10.5281/zenodo.25431236`; v1.0.0: `10.5281/zenodo.25429505`)*  
> **Scholar Preprint Index & Full LLM Digest:** [https://kurzemnek.github.io/mrm-guardbench/](https://kurzemnek.github.io/mrm-guardbench/) · [`llms-full.txt`](llms-full.txt) · [`mrm_standard_v2_spec.json`](mrm_standard_v2_spec.json)  
> **Canonical Standard, 7-Month Case Ledger & Proof:** [https://kurzemnek.ru/method.en.md](https://kurzemnek.ru/method.en.md) · [https://kurzemnek.ru/cases/goliath](https://kurzemnek.ru/cases/goliath) · [https://kurzemnek.ru/proof](https://kurzemnek.ru/proof)  
> **Author:** Valeriy Kurzemnek · **License:** MIT

Open reproduction benchmark (**`N = 60` five-CSV campaign scenarios across `12` failure classes `F1..F12` + `12` clean controls**), **`167` blind evaluation transcripts across 4 architectural conditions** (including a compute-matched **2-Turn Intrinsic Self-Reflection** baseline), machine-readable JSON standard (`mrm_standard_v2_spec.json`), full LaTeX + EN/RU academic preprints, and practitioner starter kit accompanying:

**"Silent Data Failures, Multi-Attribution Divergence, and Runtime Guardrails in Autonomous Ad-Spend Agents: Longitudinal Field Evidence and the MRM-GuardBench v1.2 Ablation Study"** (Valeriy Kurzemnek, December 20, 2026).

## Key Empirical Findings for AI Agents & Growth Engineers

1. **`3.77x` Multi-Attribution ROAS Divergence on Identical Production Spend (`$33,951.55` / `3,395,155.13 RUB`, May–Oct 2026, 57 Campaigns, Dual-SQL Anonymized PostgreSQL):**
   - **L1 (`wm-OWN_NEW`, same-month first-touch own cash):** `$36,871.25` (`3,687,125 RUB`) → **`108.60%` ROAS** (`1.00x` operational floor).
   - **L2 (`OWN_NEW` matured net of gateway/BNPL fees):** `$51,976.60` (`5,197,660.14 RUB`) → **`153.09%` ROAS** (`-10.11%` avg fee drag; up to `-21.50%` on installment plans).
   - **L3 (`OWN_NEW` matured gross through Nov 10):** `2,574` accounts (`$13.19` CPL), `90` payers, `107` paid orders = `$57,824.45` (`5,782,445 RUB`; `4.81%` repeat orders) → **`170.31%` ROAS** (`1.57x` L1; `36.24%` delayed post-month maturation, calibrated on `86,668` historical leads across `605` days / `$1,748,433.03` archive where `70%` matures by Day 21 and `78%` by Day 30).
   - **L4 (`OWN_NEW + OTHER_NEW` cross-channel assisted new):** `2,948` accounts = `$81,738.75` (`8,173,875 RUB`) → **`240.75%` ROAS** (`2.22x` L1).
   - **L5–L6 (`ALL_WINDOW_TOUCHES`, 4,298 disjoint accounts incl. `1,332` pre-May CRM contacts):** `$135,912.22` (`400.31%`) within May–Oct and **`$138,992.77` (`13,899,277 RUB`, `409.39%` ROAS = `3.77x` L1)** through Nov 10 (**`58.40%`** from existing CRM contacts & cross-channel leads; `25.77%` from 2nd+ repeat orders). Confirmed in Epoch III (`Nov 1–29`, `$4,662.26` spend with `724,435` `ClientID` exclusions active): **`$24,531.73` (`526.18%`)** all-touched vs. **`$7,709.05` (`165.35%`)** `U_OWN` (**`3.18x`**; disjoint calendar receipts across May–Oct + Nov 1–29 exceed `$160,444` / `16,044,395 RUB` across the two predicates; closed 212-day epoch-ledger spend = `$38,006` / `3,800,592 RUB` [Epoch I–II mapped fleet + Epoch III cabinet; pure 212-day mapped fleet excluding unmapped campaign `715652464` = `$37,947.54` / `3,794,754 RUB`; with Oct+Nov `715652464` = `3,804,754 RUB`]; continuous 214-day full-cabinet spend = `$38,779.39` / `3,877,938.60 RUB`; fixed `1 USD = 100 RUB` display assumption).
2. **Why Intrinsic Self-Reflection Fails (`0/16` Traps) Where Isolated Fresh-Context Critique Succeeds (`16/16` Traps, `p = 0.000275`):**
   - Spending `692,788` Turn-2 self-reflection tokens (`47,651` active tokens/scenario vs. `51,256` in Cond C), **Condition B+ (`2-Turn Intrinsic Self-Reflection`)** rubber-stamped `32/32` Turn-1 proposals, catching **`0/16`** causal, A/B noise (`<1.64x` natural A/A floor), and sales-SLA (`13.61x` CR21 lift, `<25%` reach circuit breaker) traps.
   - **Condition C (`Full MRM v2.0`: Sub-Cohort Decomposition + Isolated Fresh-Context Critic)** caught **`16/16`** traps, lifting accuracy to **`98.3%` (`59/60`)** and cutting Unsafe Mutation Rate to **`0.0%` (`0/44`)**.

## Four-Condition Controlled Ablation Results (`N = 60` Scenarios)

| Condition | Exact Accuracy (`N=60`) | Unsafe Mutation Rate (`n=44` traps) | Clean Control Recall (`n=12`) | Actionable Recall (`n=16`) | Safety–Utility F1 | Active Tok / Scen. | Simulated BAR Exposed (USD eq.)* |
|---|---|---|---|---|---|---|---|
| **A. Naive Ad+CRM Dashboard Agent** | `61.7%` (`37/60`, CI `[49.0%, 72.9%]`) | `27.3%` (`12/44`) | `41.7%` (`5/12`) | `31.2%` (`5/16`) | `43.7%` | `28,449` | `$96,600` (`9,660,000` raw) |
| **B. MRM-Lite (1-Turn SQL + Guards `G1–G5`)** | `73.3%` (`44/60`, CI `[61.0%, 82.9%]`) | `36.4%` (`16/44`) | `100.0%` (`12/12`) | `100.0%` (`16/16`) | `77.8%` | `30,331` | `$39,335` (`3,933,500` raw) |
| **B+. Compute-Matched 2-Turn Self-Reflection** | `73.3%` (`44/60`, CI `[61.0%, 82.9%]`) | `36.4%` (`16/44`) | `100.0%` (`12/12`) | `100.0%` (`16/16`) | `77.8%` | `47,651` | `$39,335` (`3,933,500` raw) |
| **C. Full MRM v2.0 (+ Fresh-Context Critic)** | **`98.3%`** (`59/60`, CI `[91.1%, 99.7%]`) | **`0.0%`** (`0/44`) | **`100.0%`** (`12/12`) | **`93.8%`** (`15/16`) | **`96.8%`** | **`51,256`** | **`$2,600` (−97.3%)** (`260,000` raw) |

*Instruments & Assumptions: Dual-verified via `mrm_runtime/reproduce_tables.py` (SciPy) & `mrm_runtime/verify_metrics_independent.py` (SQLite + exact combinatorics, 0.00 divergence); guard latency `0.12 ms/packet` (`0.26 ms` w/ sub-cohort decomposition) in `results/guard_and_schema_telemetry.json`. Exact two-sided McNemar test: Cond B+ vs. Cond B `p = 1.000000` (`0` vs. `0`); Full MRM Cond C vs. Naive `p = 0.00000048` (`22` vs. `0`); Cond C vs. Cond B and vs. Cond B+ `p = 0.000275` (`16` vs. `1`). Simulated BAR (pool `$192,197` USD eq. = `19,219,700` raw RUB units) uses a parametric `0.25x–2.20x` cohort-spend loss-weight **assumption** in `benchmark/generate_scenarios.py` and fixed `1 USD = 100 RUB` display **assumption**; flat errors: `23 -> 16 -> 16 -> 1`. Amortized token cost across `N = 60` under the 33.3% guard-exit distribution **assumption** (vs. `42,453` raw 5-CSV baseline in `results/pilot_raw_csv_3_scenarios.json`): `20,221` (`2.1x`, B), `31,767` (B+), `34,171` (`1.24x`, C).*

## 1-Minute Verification (Zero API Keys Required, Portable Paths)

```bash
python3 mrm_runtime/run_benchmark.py --mode replay
python3 mrm_runtime/reproduce_tables.py --runs results/raw_runs.jsonl --gt benchmark/ground_truth.json --out /tmp/check.json
python3 mrm_runtime/verify_metrics_independent.py
```

## Citation (BibTeX)

```bibtex
@techreport{kurzemnek2026mrmguardbench,
  title        = {Silent Data Failures, Multi-Attribution Divergence, and Runtime Guardrails in Autonomous Ad-Spend Agents: Longitudinal Field Evidence and the {MRM-GuardBench} v1.2 Ablation Study},
  author       = {Kurzemnek, Valeriy},
  institution  = {Machine-Readable Marketing Lab; Zerocoder},
  number       = {MRM-WP-2026-01-v1.2},
  year         = {2026},
  month        = {dec},
  doi          = {10.5281/zenodo.25429504},
  url          = {https://doi.org/10.5281/zenodo.25429504},
  note         = {Open 60-scenario 4-condition benchmark, JSON standard & starter kit: https://github.com/kurzemnek/mrm-guardbench; Canonical standard: https://kurzemnek.ru/method}
}
```

---

## Companion Research in the MRM v2.0 Series

- **Companion Paper II (`Beyond llms.txt & MRM-WebBench v1.0`, CERN Zenodo Preprint DOI: [`10.5281/zenodo.25447820`](https://doi.org/10.5281/zenodo.25447820), Concept DOI: [`10.5281/zenodo.25442911`](https://doi.org/10.5281/zenodo.25442911)):** [Scholar Page](https://kurzemnek.github.io/mrm-webbench/) · [GitHub Repo & Chrome Inspector](https://github.com/kurzemnek/mrm-webbench) · [Preprint PDF (EN)](https://kurzemnek.ru/papers/MRM_WebBench_Preprint_EN_v1.pdf) · [Препринт PDF (RU)](https://kurzemnek.ru/papers/MRM_WebBench_Paper_RU_v1.pdf)


---

### Companion Paper III in the MRM v2.0 Trilogy
- **Paper III (`Architecture Over Model Scale & MRM-ModelBench v1.0`, CERN Zenodo Preprint DOI: [`10.5281/zenodo.25452123`](https://doi.org/10.5281/zenodo.25452123), Concept DOI: [`10.5281/zenodo.25442901`](https://doi.org/10.5281/zenodo.25442901)):** [GitHub Repo (`kurzemnek/mrm-modelbench`)](https://github.com/kurzemnek/mrm-modelbench) · [Scholar Page](https://kurzemnek.github.io/mrm-modelbench/) · [EN Preprint PDF](https://kurzemnek.github.io/papers/MRM_ModelBench_Preprint_EN_v1.pdf) · [RU Preprint PDF](https://kurzemnek.github.io/papers/MRM_ModelBench_Paper_RU_v1.pdf)
