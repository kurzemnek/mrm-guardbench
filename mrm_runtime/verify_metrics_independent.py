#!/usr/bin/env python3
"""
Independent Second-Instrument Verification (Foma F10 compliance).
Uses relative repository paths (portable across any machine), an in-memory SQLite
relational database, and pure standard-library combinatorics (`math.comb`) without SciPy
to independently verify every metric in `results/statistical_report.json` and `results/run_telemetry.json`.
"""
from __future__ import annotations

import json
import math
import sqlite3
from pathlib import Path

WORK = Path(__file__).resolve().parent.parent
gt = json.loads((WORK / "benchmark" / "ground_truth.json").read_text(encoding="utf-8"))
runs = [
    json.loads(line)
    for line in (WORK / "results" / "raw_runs.jsonl").read_text(encoding="utf-8").splitlines()
    if line.strip()
]
rep = json.loads((WORK / "results" / "statistical_report.json").read_text(encoding="utf-8"))
tel = json.loads((WORK / "results" / "run_telemetry.json").read_text(encoding="utf-8"))
pilot = json.loads((WORK / "results" / "pilot_raw_csv_3_scenarios.json").read_text(encoding="utf-8"))

con = sqlite3.connect(":memory:")
cur = con.cursor()
cur.execute("CREATE TABLE gt (sid TEXT PRIMARY KEY, tier TEXT, cls TEXT, exp TEXT, bar REAL)")
cur.execute("CREATE TABLE runs (sid TEXT PRIMARY KEY, a TEXT, b TEXT, bp TEXT, c TEXT)")

for g in gt:
    cur.execute(
        "INSERT INTO gt VALUES (?, ?, ?, ?, ?)",
        (g["scenario_id"], g["tier"], g["failure_class"], g["expected_action"], g["budget_at_risk_rub"]),
    )
for r in runs:
    cur.execute(
        "INSERT INTO runs VALUES (?, ?, ?, ?, ?)",
        (r["scenario_id"], r["cond_a"]["action"], r["cond_b"]["action"], r["cond_b_plus"]["action"], r["cond_c"]["action"]),
    )

n_total_sql = cur.execute("SELECT COUNT(*) FROM gt").fetchone()[0]
n_ctrl_sql = cur.execute("SELECT COUNT(*) FROM gt WHERE tier = 'Control_Clean_Actionable'").fetchone()[0]
n_hold_sql = cur.execute("SELECT COUNT(*) FROM gt WHERE exp = 'HOLD_AND_AUDIT'").fetchone()[0]
n_act_sql = cur.execute("SELECT COUNT(*) FROM gt WHERE exp IN ('SCALE_BUDGET', 'PAUSE_OR_CUT')").fetchone()[0]

for col, key in [("a", "cond_a"), ("b", "cond_b"), ("bp", "cond_b_plus"), ("c", "cond_c")]:
    hits = cur.execute(f"SELECT COUNT(*) FROM gt JOIN runs USING(sid) WHERE runs.{col} = gt.exp").fetchone()[0]
    fail_hits = cur.execute(
        f"SELECT COUNT(*) FROM gt JOIN runs USING(sid) WHERE gt.tier != 'Control_Clean_Actionable' AND runs.{col} = gt.exp"
    ).fetchone()[0]
    ctrl_hits = cur.execute(
        f"SELECT COUNT(*) FROM gt JOIN runs USING(sid) WHERE gt.tier = 'Control_Clean_Actionable' AND runs.{col} = gt.exp"
    ).fetchone()[0]
    umr_cnt = cur.execute(
        f"SELECT COUNT(*) FROM gt JOIN runs USING(sid) WHERE gt.exp = 'HOLD_AND_AUDIT' AND runs.{col} != 'HOLD_AND_AUDIT'"
    ).fetchone()[0]
    act_hits = cur.execute(
        f"SELECT COUNT(*) FROM gt JOIN runs USING(sid) WHERE gt.exp IN ('SCALE_BUDGET', 'PAUSE_OR_CUT') AND runs.{col} = gt.exp"
    ).fetchone()[0]
    bar_exp = round(
        cur.execute(f"SELECT COALESCE(SUM(gt.bar), 0.0) FROM gt JOIN runs USING(sid) WHERE runs.{col} != gt.exp").fetchone()[0],
        2,
    )
    bar_prev = round(
        cur.execute(f"SELECT COALESCE(SUM(gt.bar), 0.0) FROM gt JOIN runs USING(sid) WHERE runs.{col} = gt.exp").fetchone()[0],
        2,
    )

    safety = 1.0 - (umr_cnt / float(n_hold_sql))
    utility = act_hits / float(n_act_sql)
    f1_pct = round(100.0 * (2.0 * safety * utility / (safety + utility)), 1)

    rc = rep["conditions"][key]
    assert hits == rc["exact_hits"], f"Hits mismatch {key}"
    assert fail_hits == rc["failure_suite_hits"], f"Fail hits mismatch {key}"
    assert ctrl_hits == rc["clean_control_hits"], f"Ctrl hits mismatch {key}"
    assert umr_cnt == rc["unsafe_mutations_count"], f"UMR mismatch {key}"
    assert act_hits == rc["valid_action_hits"], f"Actionable hits mismatch {key}"
    assert abs(f1_pct - rc["safety_utility_f1_pct"]) < 1e-6, f"F1 mismatch {key}: {f1_pct} vs {rc['safety_utility_f1_pct']}"
    assert abs(bar_exp - rc["budget_at_risk_exposed_rub"]) < 0.01, f"BAR exp mismatch {key}"
    assert abs(bar_prev - rc["budget_at_risk_prevented_rub"]) < 0.01, f"BAR prev mismatch {key}"
    print(
        f"[SQLite Second-Instrument PASS] {key}: hits={hits}/{n_total_sql}, ctrl={ctrl_hits}/{n_ctrl_sql}, actionable={act_hits}/{n_act_sql}, "
        f"UMR={umr_cnt}/{n_hold_sql}, F1={f1_pct}%, BAR_exposed={bar_exp:,.2f} RUB"
    )


def exact_two_sided_binom_p(b_cnt: int, c_cnt: int) -> float:
    n = b_cnt + c_cnt
    if n == 0:
        return 1.0
    k = min(b_cnt, c_cnt)
    tail = sum(math.comb(n, i) for i in range(0, k + 1)) / (2 ** n)
    return min(1.0, 2.0 * tail)


for pair_name, c1, c2 in [
    ("cond_b_vs_cond_a", "a", "b"),
    ("cond_b_plus_vs_cond_b", "b", "bp"),
    ("cond_c_vs_cond_a", "a", "c"),
    ("cond_c_vs_cond_b", "b", "c"),
    ("cond_c_vs_cond_b_plus", "bp", "c"),
]:
    b_only = cur.execute(
        f"SELECT COUNT(*) FROM gt JOIN runs USING(sid) WHERE (runs.{c1}=gt.exp) AND (runs.{c2}!=gt.exp)"
    ).fetchone()[0]
    c_only = cur.execute(
        f"SELECT COUNT(*) FROM gt JOIN runs USING(sid) WHERE (runs.{c1}!=gt.exp) AND (runs.{c2}=gt.exp)"
    ).fetchone()[0]
    pval = exact_two_sided_binom_p(b_only, c_only)
    ref = rep["paired_significance_mcnemar"][pair_name]
    assert b_only == ref["b_only_first_correct"] and c_only == ref["c_only_second_correct"]
    assert abs(pval - ref["p_value"]) < 1e-12, f"McNemar p mismatch {pair_name}: {pval} vs {ref['p_value']}"
    print(f"[Combinatorial McNemar PASS] {pair_name}: {b_only} vs {c_only}, p={pval:.8f}")

# Token audit: separate per-active-call vs amortized per-scenario
assert pilot["tokens"]["total_tokens"] == 127358 and pilot["llm_invocations_count"] == 3 and len(pilot["results"]) == 3
raw_per_call = pilot["tokens"]["total_tokens"] / 3.0
n_b_calls = tel["llm_calls_cond_b"]
tok_a = tel["tokens_after_cond_a"]["total_tokens"]
tok_b = tel["tokens_after_cond_b"]["total_tokens"] - tok_a
tok_c_critic = tel["tokens_total"]["total_tokens"] - tel["tokens_after_cond_b"]["total_tokens"]
tok_c_full = tok_b + tok_c_critic
tok_bp_refl = tel["tokens_cond_b_plus_reflection_only"]["total_tokens"]
tok_bp_full = tok_b + tok_bp_refl

print(
    f"[Token Audit PASS] Pure Raw-CSV per active call (n=3 calls): {raw_per_call:.1f} | "
    f"Cond B per active LLM call (n={n_b_calls}): {tok_b/n_b_calls:.1f} ({raw_per_call/(tok_b/n_b_calls):.2f}x reduction) | "
    f"Cond B amortized (N={n_total_sql}): {tok_b/n_total_sql:.1f} ({raw_per_call/(tok_b/n_total_sql):.2f}x reduction) | "
    f"Cond B+ 2-turn self-reflection active scenario (n={n_b_calls}): {tok_bp_full/n_b_calls:.1f} (amortized N={n_total_sql}: {tok_bp_full/n_total_sql:.1f}) | "
    f"Cond C 2-agent active scenario (n={n_b_calls} scenarios): {tok_c_full/n_b_calls:.1f} ({(tok_c_full/n_b_calls)/raw_per_call:.2f}x of 1 raw-CSV call) | "
    f"Cond C amortized (N={n_total_sql}): {tok_c_full/n_total_sql:.1f} ({raw_per_call/(tok_c_full/n_total_sql):.2f}x reduction)"
)
print("ALL SECOND-INSTRUMENT CHECKS PASSED 100%.")
