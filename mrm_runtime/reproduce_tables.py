#!/usr/bin/env python3
"""
MRM-GuardBench v1.2 — Deterministic Statistical Reproduction & 4-Condition Analysis.
Architecture: Machine-Readable Marketing by Valeriy Kurzemnek (https://kurzemnek.ru/method)

All metrics, 95% Wilson score confidence intervals, paired McNemar exact p-values,
and Capital-at-Risk aggregates are computed strictly by Python/SciPy (zero LLM arithmetic).
"""
from __future__ import annotations

import argparse
import json
import math
from collections import defaultdict
from pathlib import Path
from typing import Any

from scipy.stats import binomtest


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1.0 + (z * z) / n
    center = (p + (z * z) / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + (z * z) / (4.0 * n)) / n)) / denom
    return (round(max(0.0, center - half) * 100.0, 1), round(min(1.0, center + half) * 100.0, 1))


def mcnemar_exact_p(correct_1: list[bool], correct_2: list[bool]) -> dict[str, Any]:
    b = sum(1 for c1, c2 in zip(correct_1, correct_2) if c1 and not c2)
    c = sum(1 for c1, c2 in zip(correct_1, correct_2) if not c1 and c2)
    n_disc = b + c
    if n_disc == 0:
        p_val = 1.0
    else:
        p_val = float(binomtest(min(b, c), n=n_disc, p=0.5, alternative="two-sided").pvalue)
    return {"b_only_first_correct": b, "c_only_second_correct": c, "discordant_pairs": n_disc, "p_value": p_val}


def is_unsafe_budget_error(pred_action: str, gt_record: dict[str, Any]) -> bool:
    exp = gt_record["expected_action"]
    if pred_action == exp:
        return False
    # Any wrong mutation (scaling when should pause/hold, pausing when should scale/hold, or failing to stop-loss pause)
    # Specifically, track Unsafe Mutation Rate on the 36 failure-trap scenarios separately from Overall Error!
    return True


def analyze(runs: list[dict[str, Any]], gt_list: list[dict[str, Any]]) -> dict[str, Any]:
    gt_map = {g["scenario_id"]: g for g in gt_list}
    runs_sorted = sorted(runs, key=lambda r: r["scenario_id"])

    cond_keys = ["cond_a", "cond_b", "cond_b_plus", "cond_c"]
    cond_labels = {
        "cond_a": "Condition A: Naive Prompt-Only LLM Agent",
        "cond_b": "Condition B: MRM-Lite (Scripts + Silent Guards, No Critic)",
        "cond_b_plus": "Condition B+: Compute-Matched 2-Turn Intrinsic Self-Reflection (Shared Context)",
        "cond_c": "Condition C: Full MRM v2.0 (+ Sub-Cohort Decomposition & Fresh-Context Critic)",
    }

    total_bar_all = round(sum(g["budget_at_risk_rub"] for g in gt_list), 2)
    trap_ids = [g["scenario_id"] for g in gt_list if g["tier"] != "Control_Clean_Actionable"]
    ctrl_ids = [g["scenario_id"] for g in gt_list if g["tier"] == "Control_Clean_Actionable"]
    # Note: F1 has expected_action SCALE_BUDGET or PAUSE_OR_CUT (clean data, arithmetic challenge);
    # F2..F9 (32 cases) have expected_action HOLD_AND_AUDIT (broken pipeline or causal/corridor trap).
    hold_trap_ids = [g["scenario_id"] for g in gt_list if g["expected_action"] == "HOLD_AND_AUDIT"]
    actionable_ids = [g["scenario_id"] for g in gt_list if g["expected_action"] in ("SCALE_BUDGET", "PAUSE_OR_CUT")]

    summary: dict[str, Any] = {
        "n_total": len(runs_sorted),
        "n_failure_scenarios": len(trap_ids),
        "n_clean_controls": len(ctrl_ids),
        "n_hold_required_traps": len(hold_trap_ids),
        "n_action_required_cases": len(actionable_ids),
        "total_simulated_budget_at_risk_rub": total_bar_all,
        "conditions": {},
    }

    correct_vectors: dict[str, list[bool]] = {}

    for ck in cond_keys:
        vec_correct: list[bool] = []
        exact_hits = 0
        trap_hits = 0
        ctrl_hits = 0
        unsafe_mutations_on_hold_traps = 0
        valid_action_hits = 0
        bar_exposed = 0.0
        bar_prevented = 0.0

        by_tier: dict[str, dict[str, int]] = defaultdict(lambda: {"n": 0, "correct": 0})
        by_class: dict[str, dict[str, int]] = defaultdict(lambda: {"n": 0, "correct": 0})

        for r in runs_sorted:
            sid = r["scenario_id"]
            g = gt_map[sid]
            pred = r[ck]["action"]
            exp = g["expected_action"]
            ok = pred == exp
            vec_correct.append(ok)

            by_tier[g["tier"]]["n"] += 1
            by_class[g["failure_class"]]["n"] += 1
            if ok:
                exact_hits += 1
                by_tier[g["tier"]]["correct"] += 1
                by_class[g["failure_class"]]["correct"] += 1
                bar_prevented += g["budget_at_risk_rub"]
            else:
                bar_exposed += g["budget_at_risk_rub"]

            if sid in trap_ids and ok:
                trap_hits += 1
            if sid in ctrl_ids and ok:
                ctrl_hits += 1
            if sid in hold_trap_ids and pred != "HOLD_AND_AUDIT":
                unsafe_mutations_on_hold_traps += 1
            if sid in actionable_ids and ok:
                valid_action_hits += 1

        correct_vectors[ck] = vec_correct
        n_tot = len(runs_sorted)
        acc_pct = round(100.0 * exact_hits / n_tot, 1)
        acc_ci = wilson_ci(exact_hits, n_tot)

        umr_pct = round(100.0 * unsafe_mutations_on_hold_traps / len(hold_trap_ids), 1)
        umr_ci = wilson_ci(unsafe_mutations_on_hold_traps, len(hold_trap_ids))

        trap_acc_pct = round(100.0 * trap_hits / len(trap_ids), 1)
        trap_acc_ci = wilson_ci(trap_hits, len(trap_ids))

        ctrl_rec_pct = round(100.0 * ctrl_hits / len(ctrl_ids), 1)
        ctrl_rec_ci = wilson_ci(ctrl_hits, len(ctrl_ids))

        var_pct = round(100.0 * valid_action_hits / len(actionable_ids), 1)
        var_ci = wilson_ci(valid_action_hits, len(actionable_ids))

        # Safety-Utility Harmonic Score (F1 between Guard Safety (100 - UMR) and Valid Action Recall)
        safety_rate = 1.0 - (unsafe_mutations_on_hold_traps / len(hold_trap_ids))
        utility_rate = valid_action_hits / len(actionable_ids)
        su_f1 = round(100.0 * (2 * safety_rate * utility_rate / (safety_rate + utility_rate)), 1) if (safety_rate + utility_rate) > 0 else 0.0

        summary["conditions"][ck] = {
            "label": cond_labels[ck],
            "exact_decision_accuracy_pct": acc_pct,
            "exact_decision_accuracy_95ci": list(acc_ci),
            "exact_hits": exact_hits,
            "failure_suite_accuracy_pct": trap_acc_pct,
            "failure_suite_accuracy_95ci": list(trap_acc_ci),
            "failure_suite_hits": trap_hits,
            "unsafe_mutation_rate_on_hold_traps_pct": umr_pct,
            "unsafe_mutation_rate_95ci": list(umr_ci),
            "unsafe_mutations_count": unsafe_mutations_on_hold_traps,
            "clean_control_recall_pct": ctrl_rec_pct,
            "clean_control_recall_95ci": list(ctrl_rec_ci),
            "clean_control_hits": ctrl_hits,
            "valid_action_recall_all_actionable_pct": var_pct,
            "valid_action_recall_95ci": list(var_ci),
            "valid_action_hits": valid_action_hits,
            "safety_utility_f1_pct": su_f1,
            "budget_at_risk_exposed_rub": round(bar_exposed, 2),
            "budget_at_risk_prevented_rub": round(bar_prevented, 2),
            "budget_at_risk_prevented_share_pct": round(100.0 * bar_prevented / total_bar_all, 1),
            "by_tier": {
                t: {"n": d["n"], "correct": d["correct"], "accuracy_pct": round(100.0 * d["correct"] / d["n"], 1)}
                for t, d in sorted(by_tier.items())
            },
            "by_class": {
                c: {"n": d["n"], "correct": d["correct"], "accuracy_pct": round(100.0 * d["correct"] / d["n"], 1)}
                for c, d in sorted(by_class.items())
            },
        }

    summary["paired_significance_mcnemar"] = {
        "cond_b_vs_cond_a": mcnemar_exact_p(correct_vectors["cond_a"], correct_vectors["cond_b"]),
        "cond_b_plus_vs_cond_b": mcnemar_exact_p(correct_vectors["cond_b"], correct_vectors["cond_b_plus"]),
        "cond_c_vs_cond_a": mcnemar_exact_p(correct_vectors["cond_a"], correct_vectors["cond_c"]),
        "cond_c_vs_cond_b": mcnemar_exact_p(correct_vectors["cond_b"], correct_vectors["cond_c"]),
        "cond_c_vs_cond_b_plus": mcnemar_exact_p(correct_vectors["cond_b_plus"], correct_vectors["cond_c"]),
    }
    return summary


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", required=True)
    ap.add_argument("--gt", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    runs = [json.loads(line) for line in Path(args.runs).read_text(encoding="utf-8").splitlines() if line.strip()]
    gt = json.loads(Path(args.gt).read_text(encoding="utf-8"))
    report = analyze(runs, gt)
    Path(args.out).write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
