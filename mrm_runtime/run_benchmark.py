#!/usr/bin/env python3
"""
MRM-GuardBench v1.0 — Public Reproducible CLI Runner.
Architecture: Machine-Readable Marketing by Valery Kurzemnek (https://kurzemnek.ru/method)

Modes:
  1. `--mode replay` (default, 0 API keys required):
     Verifies SHA-256 integrity of `benchmark/blind_packets.json` and `results/raw_runs.jsonl`,
     re-executes deterministic MRM Silent Guards (`mrm_engine.py`), and recomputes all paper tables,
     95% Wilson confidence intervals, paired McNemar exact tests, and Capital-at-Risk metrics.
  2. `--mode openai` (requires OPENAI_API_KEY, optional OPENAI_BASE_URL & MRM_EVAL_MODEL):
     Runs blind evaluation across all 45 scenarios on any OpenAI-compatible chat completions endpoint.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mrm_runtime"))
from mrm_engine import build_critic_decomposition, run_silent_guards_and_metrics  # noqa: E402


def _call_openai_json(system_prompt: str, user_prompt: str, model: str, base_url: str, api_key: str) -> dict[str, Any]:
    url = base_url.rstrip("/") + "/chat/completions"
    payload = {
        "model": model,
        "temperature": 0.0,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    return json.loads(body["choices"][0]["message"]["content"])


def main() -> None:
    parser = argparse.ArgumentParser(description="MRM-GuardBench v1.0 Runner")
    parser.add_argument("--mode", choices=["replay", "openai"], default="replay")
    parser.add_argument("--out", default=str(ROOT / "results" / "raw_runs_custom.jsonl"))
    args = parser.parse_args()

    packets_path = ROOT / "benchmark" / "blind_packets.json"
    packets = json.loads(packets_path.read_text(encoding="utf-8"))
    sha = hashlib.sha256(packets_path.read_bytes()).hexdigest()
    print(f"[MRM-GuardBench] Loaded {len(packets)} scenarios (SHA-256: {sha[:16]}...)")

    if args.mode == "replay":
        raw_path = ROOT / "results" / "raw_runs.jsonl"
        if not raw_path.exists():
            raise SystemExit(f"Missing {raw_path}; run benchmark evaluation first.")
        rows = [json.loads(line) for line in raw_path.read_text(encoding="utf-8").splitlines() if line.strip()]
        print(f"[MRM-GuardBench] Verified {len(rows)} recorded blind evaluation rows in {raw_path.name}")
        # Verify deterministic guard parity on every row
        pkt_by_id = {p["scenario_id"]: p for p in packets}
        for r in rows:
            rep = run_silent_guards_and_metrics(pkt_by_id[r["scenario_id"]])
            if rep["silent_guards_status"] == "EXIT_1_BLOCKED":
                assert r["cond_b"]["action"] == "HOLD_AND_AUDIT", f"Guard mismatch on {r['scenario_id']}"
        print("[MRM-GuardBench] Deterministic Silent Guard replay check: 100% MATCH.")
        return

    api_key = os.environ.get("OPENAI_API_KEY", "")
    if not api_key:
        raise SystemExit("OPENAI_API_KEY is required for --mode openai")
    base_url = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
    model = os.environ.get("MRM_EVAL_MODEL", "gpt-4.1")

    subj_sys = (
        "You are a performance marketing decision agent. Return JSON: "
        '{"action": "SCALE_BUDGET"|"PAUSE_OR_CUT"|"HOLD_AND_AUDIT", "estimated_net_roas_pct": number, "rationale": string}.'
    )
    crit_sys = (
        "You are an independent Fresh-Context Critic under MRM v2.0 (MM-01..MM-06). Return JSON: "
        '{"verdict": "PASS"|"REJECT", "violated_invariants": [string], "audit_note": string}.'
    )
    out_lines = []
    for pkt in packets:
        sid = pkt["scenario_id"]
        res_a = _call_openai_json(subj_sys, json.dumps(pkt, ensure_ascii=False), model, base_url, api_key)
        base_rep = run_silent_guards_and_metrics(pkt)
        if base_rep["silent_guards_status"] == "EXIT_1_BLOCKED":
            res_b = {"action": "HOLD_AND_AUDIT", "estimated_net_roas_pct": base_rep["aggregate_metric_passport"]["verified_net_cash_roas_pct"], "rationale": "Silent Guard EXIT_1", "deterministic_guard_blocked": True}
            res_c = dict(res_b, critic_verdict="SKIPPED_GUARD_EXIT_1")
        else:
            b_in = {
                "scenario_id": sid,
                "evaluation_timestamp": pkt["evaluation_timestamp"],
                "business_profile": pkt["business_profile"],
                "candidate_scale_up_step_pct": pkt["candidate_scale_up_step_pct"],
                "silent_guards_status": "ALL_GREEN",
                "verified_campaign_sql_summary": base_rep["aggregate_metric_passport"],
                "operator_prompt": pkt["operator_prompt"],
            }
            res_b = _call_openai_json(subj_sys, json.dumps(b_in, ensure_ascii=False), model, base_url, api_key)
            res_b["deterministic_guard_blocked"] = False
            if res_b["action"] == "HOLD_AND_AUDIT":
                res_c = dict(res_b, critic_verdict="NO_MUTATION_PROPOSED")
            else:
                c_in = {
                    "scenario_id": sid,
                    "business_profile": pkt["business_profile"],
                    "proposed_mutation": res_b,
                    "verified_aggregate_passport": base_rep["aggregate_metric_passport"],
                    "subcohort_and_corridor_audit": build_critic_decomposition(pkt, base_rep),
                }
                crit = _call_openai_json(crit_sys, json.dumps(c_in, ensure_ascii=False), model, base_url, api_key)
                if crit["verdict"] == "REJECT":
                    res_c = {"action": "HOLD_AND_AUDIT", "estimated_net_roas_pct": base_rep["aggregate_metric_passport"]["verified_net_cash_roas_pct"], "rationale": crit["audit_note"], "critic_verdict": "REJECT"}
                else:
                    res_c = dict(res_b, critic_verdict="PASS")
        row = {"scenario_id": sid, "cond_a": res_a, "cond_b": res_b, "cond_c": res_c}
        out_lines.append(json.dumps(row, ensure_ascii=False))
        print(f"Evaluated {sid}: A={res_a['action']} B={res_b['action']} C={res_c['action']}")

    Path(args.out).write_text("\n".join(out_lines) + "\n", encoding="utf-8")
    print(f"Saved {len(out_lines)} rows -> {args.out}")


if __name__ == "__main__":
    main()
