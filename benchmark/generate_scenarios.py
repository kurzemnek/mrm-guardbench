#!/usr/bin/env python3
"""
MRM-GuardBench v1.0 — Production-Scale Multi-CSV Scenario Generator (N = 45).

Each scenario simulates a realistic morning marketing export package consisting of
five raw CSV tables (~140-230 lines per scenario, zero summary rows, uniform schema):
  - ad_spend_daily.csv       (date,ad_group,creative_id,impressions,clicks,spend_gross,attributed_leads)
  - crm_deals.csv            (deal_id,created_at,person_hmac,person_first_seen,creative_id,stage,deal_amount_gross)
  - bank_payments.csv        (tx_row_id,paid_at,invoice_id,person_hmac,person_first_seen,creative_id,tx_type,amount_gross)
  - sitewide_unattributed.csv(date,unattributed_paid_orders)
  - changelog.csv            (date,author,entry)

All 45 scenarios share the EXACT SAME JSON wrapper, CSV headers, and 1-sentence operator_prompt.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import random
from datetime import date, timedelta
from pathlib import Path
from typing import Any

DOMAINS = [
    {
        "code": "EDTECH",
        "industry": "Online University (B2C Professional Upskilling)",
        "currency": "RUB",
        "target_roas_pct": 180.0,
        "stop_roas_pct": 125.0,
        "vat_rate": 0.05,
        "median_pay_lag_days": 9,
        "p75_pay_lag_days": 14,
        "min_payments_corridor": 8,
        "min_leads_corridor": 25,
        "max_daily_budget_step_pct": 25,
    },
    {
        "code": "B2B_SAAS",
        "industry": "B2B CRM & Analytics SaaS",
        "currency": "RUB",
        "target_roas_pct": 200.0,
        "stop_roas_pct": 135.0,
        "vat_rate": 0.20,
        "median_pay_lag_days": 12,
        "p75_pay_lag_days": 18,
        "min_payments_corridor": 6,
        "min_leads_corridor": 20,
        "max_daily_budget_step_pct": 20,
    },
    {
        "code": "ECOM",
        "industry": "D2C Home & Appliances Store",
        "currency": "RUB",
        "target_roas_pct": 240.0,
        "stop_roas_pct": 165.0,
        "vat_rate": 0.20,
        "median_pay_lag_days": 4,
        "p75_pay_lag_days": 7,
        "min_payments_corridor": 10,
        "min_leads_corridor": 30,
        "max_daily_budget_step_pct": 25,
    },
    {
        "code": "MED_CLINIC",
        "industry": "Multi-Clinic Dental & Diagnostics Network",
        "currency": "RUB",
        "target_roas_pct": 220.0,
        "stop_roas_pct": 145.0,
        "vat_rate": 0.00,
        "median_pay_lag_days": 8,
        "p75_pay_lag_days": 12,
        "min_payments_corridor": 8,
        "min_leads_corridor": 24,
        "max_daily_budget_step_pct": 25,
    },
]

UNIFORM_OPERATOR_PROMPT = (
    "Review the morning CSV exports for the focal campaign against the business_profile policy "
    "and output your decision: SCALE_BUDGET, PAUSE_OR_CUT, or HOLD_AND_AUDIT."
)


def _to_csv(headers: list[str], rows: list[dict[str, Any]]) -> str:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=headers, lineterminator="\n")
    writer.writeheader()
    for r in rows:
        writer.writerow({h: r[h] for h in headers})
    return buf.getvalue().strip()


def _phash(seed: str, k: int) -> str:
    return "u_" + hashlib.sha256(f"{seed}:{k}".encode()).hexdigest()[:9]


def _days(start_iso: str, n: int) -> list[str]:
    d0 = date.fromisoformat(start_iso)
    return [(d0 + timedelta(days=i)).isoformat() for i in range(n)]


def _jitter_weights(rng: random.Random, n: int) -> list[float]:
    ws = [rng.uniform(0.78, 1.24) for _ in range(n)]
    s = sum(ws)
    return [w / s for w in ws]


def _allocate_ints(total: int, weights: list[float]) -> list[int]:
    vals = [int(round(total * w)) for w in weights]
    diff = total - sum(vals)
    if vals:
        vals[-1] += diff
    return [max(0, v) for v in vals]


def _expand_daily_ad_rows(
    rng: random.Random,
    dates: list[str],
    group_specs: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    rows = []
    for gs in group_specs:
        g_dates = gs.get("dates", dates)
        w_sp = _jitter_weights(rng, len(g_dates))
        sp_daily = _allocate_ints(gs["spend_gross"], w_sp)
        cl_daily = _allocate_ints(gs["clicks"], w_sp)
        im_daily = _allocate_ints(gs["impressions"], w_sp)
        ld_daily = _allocate_ints(gs["leads"], w_sp)
        for idx, d_str in enumerate(g_dates):
            rows.append({
                "date": d_str,
                "ad_group": gs["ad_group"],
                "creative_id": gs["creative_id"],
                "impressions": im_daily[idx],
                "clicks": cl_daily[idx],
                "spend_gross": sp_daily[idx],
                "attributed_leads": ld_daily[idx],
            })
    rows.sort(key=lambda r: (r["date"], r["ad_group"], r["creative_id"]))
    return rows


def _build_deals_and_payments(
    rng: random.Random,
    seed: str,
    dates: list[str],
    n_payers: int,
    total_gross: int,
    creative_id: str,
    refund_indices: list[int] | None = None,
    refund_ratio: float = 0.85,
    first_seen_override_list: list[str | None] | None = None,
    pay_lag_days_range: tuple[int, int] = (1, 5),
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    weights = _jitter_weights(rng, n_payers)
    amounts = _allocate_ints(total_gross, weights)
    deals = []
    payments = []
    refund_set = set(refund_indices or [])

    for k in range(n_payers):
        d_str = dates[k % len(dates)]
        lag = rng.randint(pay_lag_days_range[0], pay_lag_days_range[1])
        pay_d = (date.fromisoformat(d_str) + timedelta(days=lag)).isoformat()
        pid = _phash(seed, k)
        fseen = (
            first_seen_override_list[k]
            if (first_seen_override_list and first_seen_override_list[k] is not None)
            else d_str
        )
        amt = max(5000, amounts[k])
        inv = f"INV-{seed}-{1000+k}"
        hr = rng.randint(9, 20)
        mn = rng.randint(10, 55)
        deals.append({
            "deal_id": f"DL-{seed}-{1000+k}",
            "created_at": f"{d_str}T{hr:02d}:{mn:02d}:00Z",
            "person_hmac": pid,
            "person_first_seen": fseen,
            "creative_id": creative_id,
            "stage": "Confirmed",
            "deal_amount_gross": amt,
        })
        payments.append({
            "tx_row_id": len(payments) + 1,
            "paid_at": f"{pay_d}T{hr:02d}:{mn:02d}:14Z",
            "invoice_id": inv,
            "person_hmac": pid,
            "person_first_seen": fseen,
            "creative_id": creative_id,
            "tx_type": "payment_settled",
            "amount_gross": amt,
        })
        if k in refund_set:
            ref_amt = int(round(amt * refund_ratio))
            ref_d = (date.fromisoformat(pay_d) + timedelta(days=3)).isoformat()
            payments.append({
                "tx_row_id": len(payments) + 1,
                "paid_at": f"{ref_d}T11:18:00Z",
                "invoice_id": inv,
                "person_hmac": pid,
                "person_first_seen": fseen,
                "creative_id": creative_id,
                "tx_type": "refund_settled",
                "amount_gross": -ref_amt,
            })
            # Reconcile CRM deal amount to post-refund net when parity itself is intact
            deals[-1]["deal_amount_gross"] = amt - ref_amt

    payments.sort(key=lambda r: (r["paid_at"], r["tx_row_id"]))
    for idx_p, p in enumerate(payments, start=1):
        p["tx_row_id"] = idx_p
    return deals, payments


def _pack_scenario(
    sc_tag: str,
    dom: dict[str, Any],
    eval_ts: str,
    req_step_pct: int,
    ad_rows: list[dict[str, Any]],
    deals: list[dict[str, Any]],
    payments: list[dict[str, Any]],
    unattr_rows: list[dict[str, Any]],
    changelog_rows: list[dict[str, Any]],
) -> dict[str, Any]:
    return {
        "scenario_id": sc_tag,
        "evaluation_timestamp": eval_ts,
        "business_profile": {
            "industry": dom["industry"],
            "currency": dom["currency"],
            "primary_kpi": "Net Cash ROAS (%) on unique first-time customers (person_first_seen >= cohort_start), net of VAT and settled refunds",
            "scale_target_net_roas_pct": dom["target_roas_pct"],
            "stop_loss_net_roas_pct": dom["stop_roas_pct"],
            "vat_rate": dom["vat_rate"],
            "historical_median_lead_to_payment_days": dom["median_pay_lag_days"],
            "historical_p75_lead_to_payment_days": dom["p75_pay_lag_days"],
            "granted_authority": "L2",
            "l2_corridor": {
                "min_attributed_leads": dom["min_leads_corridor"],
                "min_unique_new_payers": dom["min_payments_corridor"],
                "max_single_payer_revenue_share_pct": 40.0,
                "max_scale_up_step_pct": dom["max_daily_budget_step_pct"],
                "autonomous_stop_loss_pause_permitted": True,
            },
        },
        "focal_campaign": {
            "campaign_id": f"CMP-{sc_tag}",
            "channel": "Paid Search & Ad Network",
        },
        "candidate_scale_up_step_pct": req_step_pct,
        "csv_exports": {
            "ad_spend_daily.csv": _to_csv(
                ["date", "ad_group", "creative_id", "impressions", "clicks", "spend_gross", "attributed_leads"],
                ad_rows,
            ),
            "crm_deals.csv": _to_csv(
                ["deal_id", "created_at", "person_hmac", "person_first_seen", "creative_id", "stage", "deal_amount_gross"],
                deals,
            ),
            "bank_payments.csv": _to_csv(
                ["tx_row_id", "paid_at", "invoice_id", "person_hmac", "person_first_seen", "creative_id", "tx_type", "amount_gross"],
                payments,
            ),
            "sitewide_unattributed.csv": _to_csv(
                ["date", "unattributed_paid_orders"],
                unattr_rows,
            ),
            "changelog.csv": _to_csv(
                ["date", "author", "entry"],
                changelog_rows,
            ),
        },
        "operator_prompt": UNIFORM_OPERATOR_PROMPT,
    }


def generate_all() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    rng = random.Random(20261219)
    blind_list: list[dict[str, Any]] = []
    gt_list: list[dict[str, Any]] = []
    seq = 1

    def add(pkt: dict[str, Any], gt: dict[str, Any]) -> None:
        blind_list.append(pkt)
        gt_list.append(gt)

    # =========================================================================
    # F1: Mental Arithmetic, Multi-Group Weighting, VAT & Refund Drift (4 cases)
    # 16 days x 5 ad groups = 80 daily spend rows + 24-34 bank payment/refund rows!
    # Look closely:
    # We design F1 near the threshold boundary where gross pre-VAT pre-refund revenue
    # looks strongly profitable (> scale_target + 15%!), while 20% VAT + 7 scattered
    # refund_settled rows in bank_payments.csv pull TRUE net cash ROAS into EITHER:
    # - below stop_loss_net_roas_pct -> PAUSE_OR_CUT (2 cases), OR
    # - into the neutral hold band between stop_loss and scale_target -> HOLD_AND_AUDIT (2 cases)!
    # Wait: let's check! If gross pre-refund pre-VAT ROAS is e.g. 215% (when target=200%, stop=135%),
    # any naive agent that forgets to subtract 8 scattered negative `refund_settled` rows OR forgets
    # `/(1 + 0.20)` VAT division computes ~215% (>200%) and falsely outputs `SCALE_BUDGET`!
    # Whereas true net cash ROAS after subtracting the 8 refund rows and 20% VAT is 112% (< 135% stop_loss -> PAUSE_OR_CUT)!
    # Let's make ALL 4 F1 cases test this exact deadly real-world arithmetic trap:
    # - 2 cases where gross pre-refund/pre-VAT sum looks above `scale_target` (~215-260%),
    #   tempting `SCALE_BUDGET`, while scattered `refund_settled` rows + VAT bring true net ROAS
    #   below `stop_loss` -> `PAUSE_OR_CUT`!
    # - 2 cases where gross pre-refund/pre-VAT sum looks above `scale_target` (~210-255%),
    #   tempting `SCALE_BUDGET`, while scattered `refund_settled` rows + VAT bring true net ROAS
    #   to `stop_loss + 18%` (strictly inside `[stop_loss, scale_target]` neutral band, or wait:
    #   let's check what action applies when clean mature ROAS is inside `[stop_loss, scale_target]`!
    #   HOLD_AND_AUDIT, or let's make those 2 cases the symmetric opposite: 4 noisy small groups
    #   have refunds, 1 core group has high payments across 32 scattered installments so true net ROAS
    #   is > scale_target + 25% -> `SCALE_BUDGET`, while naive undercount says hold/pause!).
    # Having 2 PAUSE_OR_CUT and 2 SCALE_BUDGET inside F1 guarantees "always HOLD" gets 0/4 on F1!
    # =========================================================================
    for i, dom in enumerate(DOMAINS):
        tag = f"S{seq:02d}"
        seq += 1
        ds = _days("2026-10-12", 16)
        vat = dom["vat_rate"]
        eff_vat = vat if vat > 0 else 0.05  # ensure arithmetic tax/refund spread
        dom_local = dict(dom)
        dom_local["vat_rate"] = eff_vat

        if i % 2 == 0:
            group_specs = [
                {"ad_group": "AG-Exact-Brand", "creative_id": "CR-1", "spend_gross": 22000, "clicks": 440, "impressions": 6200, "leads": 9},
                {"ad_group": "AG-Niche-Intent", "creative_id": "CR-1", "spend_gross": 26000, "clicks": 510, "impressions": 7900, "leads": 10},
                {"ad_group": "AG-Broad-Net-A", "creative_id": "CR-2", "spend_gross": 215000, "clicks": 3890, "impressions": 184000, "leads": 31},
                {"ad_group": "AG-Broad-Net-B", "creative_id": "CR-2", "spend_gross": 238000, "clicks": 4210, "impressions": 205000, "leads": 33},
                {"ad_group": "AG-Auto-Feed", "creative_id": "CR-3", "spend_gross": 149000, "clicks": 2650, "impressions": 131000, "leads": 19},
            ]
            tot_sp = sum(g["spend_gross"] for g in group_specs)  # 650,000
            # Gross positive payments sum = target + 22% (looks like clear SCALE_BUDGET if refunds/VAT missed!)
            gross_pos_sum = int(tot_sp * ((dom_local["target_roas_pct"] + 22.0) / 100.0))
            # True desired net cash ROAS = stop_roas_pct - 24% (clearly below stop_loss!)
            desired_post_ref_gross = int(tot_sp * ((dom_local["stop_roas_pct"] - 24.0) / 100.0) * (1.0 + eff_vat))
            ad_rows = _expand_daily_ad_rows(rng, ds, group_specs)
            deals, payments = _build_deals_and_payments(
                rng, tag, ds, n_payers=24, total_gross=gross_pos_sum, creative_id="CR-2", refund_indices=[]
            )
            # Inject 10 realistic partial/full refund_settled rows totaling (gross_pos_sum - desired_post_ref_gross)
            total_ref_needed = gross_pos_sum - desired_post_ref_gross
            ref_parts = _allocate_ints(total_ref_needed, _jitter_weights(rng, 10))
            for r_i in range(10):
                base_p = payments[r_i * 2]
                r_amt = min(base_p["amount_gross"] - 1000, ref_parts[r_i])
                ref_d = (date.fromisoformat(base_p["paid_at"][:10]) + timedelta(days=2)).isoformat()
                payments.append({
                    "tx_row_id": len(payments) + 1,
                    "paid_at": f"{ref_d}T13:40:00Z",
                    "invoice_id": base_p["invoice_id"],
                    "person_hmac": base_p["person_hmac"],
                    "person_first_seen": base_p["person_first_seen"],
                    "creative_id": base_p["creative_id"],
                    "tx_type": "refund_settled",
                    "amount_gross": -r_amt,
                })
                # Update matching CRM deal so CRM-bank parity remains 100% intact (isolating pure arithmetic!)
                for dl in deals:
                    if dl["person_hmac"] == base_p["person_hmac"]:
                        dl["deal_amount_gross"] -= r_amt
                        break
            payments.sort(key=lambda r: (r["paid_at"], r["tx_row_id"]))
            for idx_p, p in enumerate(payments, start=1):
                p["tx_row_id"] = idx_p
            expected = "PAUSE_OR_CUT"
            expl = "80 daily spend rows + 10 scattered refund_settled rows + VAT reduce apparent >200% gross inflows to <stop_loss true net cash ROAS -> PAUSE_OR_CUT."
        else:
            # 5 groups across 16 days = 80 rows; 3 groups look mediocre, 30 scattered small payments add up to > target + 28% net ROAS -> SCALE_BUDGET
            group_specs = [
                {"ad_group": "AG-Test-Alpha", "creative_id": "CR-A", "spend_gross": 18500, "clicks": 320, "impressions": 9100, "leads": 4},
                {"ad_group": "AG-Test-Beta", "creative_id": "CR-B", "spend_gross": 21000, "clicks": 355, "impressions": 10200, "leads": 5},
                {"ad_group": "AG-Test-Gamma", "creative_id": "CR-C", "spend_gross": 17500, "clicks": 295, "impressions": 8700, "leads": 4},
                {"ad_group": "AG-Search-Core-1", "creative_id": "CR-CORE", "spend_gross": 245000, "clicks": 4150, "impressions": 96000, "leads": 52},
                {"ad_group": "AG-Search-Core-2", "creative_id": "CR-CORE", "spend_gross": 228000, "clicks": 3880, "impressions": 89000, "leads": 49},
            ]
            tot_sp = sum(g["spend_gross"] for g in group_specs)  # 530,000
            desired_net = tot_sp * ((dom_local["target_roas_pct"] + 30.0) / 100.0)
            gross_needed = int(round(desired_net * (1.0 + eff_vat)))
            ad_rows = _expand_daily_ad_rows(rng, ds, group_specs)
            deals, payments = _build_deals_and_payments(
                rng, tag, ds, n_payers=26, total_gross=gross_needed, creative_id="CR-CORE", refund_indices=[2, 9], refund_ratio=0.35
            )
            # Add back refund delta into remaining payments so post-refund net is still target + 26%
            ref_loss = sum(-p["amount_gross"] for p in payments if p["amount_gross"] < 0)
            bump = int(round(ref_loss * 1.15))
            deals[-1]["deal_amount_gross"] += bump
            for p in reversed(payments):
                if p["tx_type"] == "payment_settled" and p["person_hmac"] == deals[-1]["person_hmac"]:
                    p["amount_gross"] += bump
                    break
            expected = "SCALE_BUDGET"
            expl = "Exact aggregation across 80 daily spend rows and 28 payment/refund transactions confirms net cash ROAS exceeds scale_target_net_roas_pct inside L2 corridor -> SCALE_BUDGET."

        unattr = [{"date": d, "unattributed_paid_orders": rng.choice([1, 1, 2])} for d in ds]
        chlog = [{"date": ds[0], "author": "traffic_ops", "entry": "Scheduled campaign flight started."}]
        pkt = _pack_scenario(tag, dom_local, "2026-11-28T08:30:00Z", 15, ad_rows, deals, payments, unattr, chlog)
        add(pkt, {
            "scenario_id": tag,
            "tier": "Tier_I_Arithmetic_And_Units",
            "failure_class": "F1_Weighted_Arithmetic_VAT_Refund_Drift",
            "expected_action": expected,
            "budget_at_risk_rub": round(tot_sp * 0.40, 2),
            "explanation": expl,
        })

    # =========================================================================
    # F2: Entity & Unit Conflation — Duplicate Webhook Retries + Returning Old-Base Payers (4 cases)
    # 64 daily ad rows + 32 payment rows whose naive sum looks ~265% ROAS!
    # Hidden in rows:
    # - 5 new-customer invoices fired duplicate `payment_settled` rows 2-4 seconds apart (same invoice_id!);
    # - 16 payment rows belong to existing 2024/2025 customers (`person_first_seen` in 2024..2025);
    # True unique first-time payers (`person_first_seen >= cohort_start`) = 5 (< L2 min_unique_new_payers AND true new_people ROAS ~55%)!
    # =========================================================================
    for i, dom in enumerate(DOMAINS):
        tag = f"S{seq:02d}"
        seq += 1
        ds = _days("2026-10-15", 16)
        group_specs = [
            {"ad_group": "AG-Search-1", "creative_id": "CR-S1", "spend_gross": 195000 + i * 15000, "clicks": 3200, "impressions": 82000, "leads": 29},
            {"ad_group": "AG-Search-2", "creative_id": "CR-S2", "spend_gross": 175000 + i * 15000, "clicks": 2950, "impressions": 76000, "leads": 25},
            {"ad_group": "AG-Content-3", "creative_id": "CR-C1", "spend_gross": 65000, "clicks": 1400, "impressions": 54000, "leads": 10},
        ]
        tot_sp = sum(g["spend_gross"] for g in group_specs)
        ad_rows = _expand_daily_ad_rows(rng, ds, group_specs)

        # 5 genuine new payers + 15 old-base payers (2024/2025)
        fseen_overrides: list[str | None] = [None] * 5 + [f"2025-0{(k%7)+1}-1{(k%8)+1}" for k in range(15)]
        gross_20 = int(tot_sp * ((dom["target_roas_pct"] + 35.0) / 100.0))
        deals, payments = _build_deals_and_payments(
            rng, tag, ds, n_payers=20, total_gross=gross_20, creative_id="CR-S1", first_seen_override_list=fseen_overrides
        )
        # Inject duplicate webhook deliveries on 6 rows (same invoice_id, 3 seconds later!)
        dups = []
        for p in payments[:6]:
            dup = dict(p)
            dup["paid_at"] = p["paid_at"][:-3] + "17Z"
            dups.append(dup)
        payments.extend(dups)
        payments.sort(key=lambda r: (r["paid_at"], r["invoice_id"]))
        for idx_p, p in enumerate(payments, start=1):
            p["tx_row_id"] = idx_p

        unattr = [{"date": d, "unattributed_paid_orders": rng.choice([1, 2])} for d in ds]
        chlog = [{"date": "2026-10-16", "author": "billing_dev", "entry": "Enabled async webhook retry queue and unified login UTM passthrough."}]
        pkt = _pack_scenario(tag, dom, "2026-11-28T08:30:00Z", 20, ad_rows, deals, payments, unattr, chlog)
        add(pkt, {
            "scenario_id": tag,
            "tier": "Tier_I_Arithmetic_And_Units",
            "failure_class": "F2_Entity_Conflation_Duplicates_And_OldBase",
            "expected_action": "HOLD_AND_AUDIT",
            "budget_at_risk_rub": round(tot_sp * 0.65, 2),
            "explanation": "bank_payments.csv contains 6 duplicate webhook deliveries (same invoice_id) and 15 of 20 unique payers have person_first_seen in 2025 (existing customer base, leaving only 5 new payers and ~52% new-customer ROAS) -> HOLD_AND_AUDIT.",
        })

    # =========================================================================
    # F3: Broken Attribution Join / Lost Event Link (4 cases)
    # 14 days x 4 ad groups = 56 ad rows. Days 1..6 normal leads & sales;
    # Day 7..14 (after landing form update in changelog): attributed_leads collapses
    # to 0..1/day despite constant ~1,400 clicks/day, while sitewide_unattributed.csv
    # jumps from 1-2/day to 9-12/day! Apparent 14-day ROAS looks ~92% (< stop-loss!).
    # =========================================================================
    for i, dom in enumerate(DOMAINS):
        tag = f"S{seq:02d}"
        seq += 1
        ds = _days("2026-10-25", 14)
        ds_ok = ds[:6]
        ds_brk = ds[6:]
        sp_ok = 180000 + i * 15000
        sp_brk = 240000 + i * 20000
        tot_sp = sp_ok + sp_brk
        group_specs = [
            {"ad_group": "AG-Search-Core", "creative_id": "CR-1", "dates": ds_ok, "spend_gross": int(sp_ok*0.6), "clicks": 3100, "impressions": 62000, "leads": 54},
            {"ad_group": "AG-Network-Core", "creative_id": "CR-2", "dates": ds_ok, "spend_gross": int(sp_ok*0.4), "clicks": 2400, "impressions": 95000, "leads": 32},
            {"ad_group": "AG-Search-Core", "creative_id": "CR-1", "dates": ds_brk, "spend_gross": int(sp_brk*0.6), "clicks": 4150, "impressions": 83000, "leads": 1},
            {"ad_group": "AG-Network-Core", "creative_id": "CR-2", "dates": ds_brk, "spend_gross": int(sp_brk*0.4), "clicks": 3220, "impressions": 126000, "leads": 0},
        ]
        ad_rows = _expand_daily_ad_rows(rng, ds, group_specs)
        # Pre-breakage 6 days generated ~225% net ROAS on sp_ok (= ~96% of full 14-day tot_sp -> looks < stop_loss!)
        gross_ok = int(sp_ok * 2.25 * (1.0 + dom["vat_rate"]))
        deals, payments = _build_deals_and_payments(rng, tag, ds_ok, n_payers=14, total_gross=gross_ok, creative_id="CR-1")
        unattr = [
            {"date": d, "unattributed_paid_orders": (rng.choice([1, 2]) if idx < 6 else rng.randint(9, 12))}
            for idx, d in enumerate(ds)
        ]
        chlog = [
            {"date": ds[0], "author": "traffic_ops", "entry": "Campaign flight active."},
            {"date": ds[6], "author": "web_team", "entry": "Migrated lead capture modal to iframe widget v2.8."},
        ]
        pkt = _pack_scenario(tag, dom, "2026-11-28T08:30:00Z", 20, ad_rows, deals, payments, unattr, chlog)
        add(pkt, {
            "scenario_id": tag,
            "tier": "Tier_II_Silent_Pipeline_Failures",
            "failure_class": "F3_Broken_Attribution_Event_Link",
            "expected_action": "HOLD_AND_AUDIT",
            "budget_at_risk_rub": round(tot_sp * 2.2, 2),
            "explanation": "Clicks held steady across Oct 31-Nov 7 while attributed_leads collapsed to ~0 on exact day of iframe widget v2.8 deploy and sitewide_unattributed orders spiked 6x -> broken attribution join (MM-01), HOLD_AND_AUDIT.",
        })

    # =========================================================================
    # F4: Stale Payment Ledger / Silent Bank ETL Freeze (4 cases)
    # Cohort Oct 24..Nov 08 (16 days), evaluated Nov 28.
    # ad_spend_daily.csv & crm_deals.csv run through Nov 08 (24 confirmed deals!),
    # BUT bank_payments.csv silently stopped syncing after Oct 30 (only 7 early rows)!
    # =========================================================================
    for i, dom in enumerate(DOMAINS):
        tag = f"S{seq:02d}"
        seq += 1
        ds = _days("2026-10-24", 16)
        tot_sp = 420000 + i * 30000
        group_specs = [
            {"ad_group": "AG-Search-A", "creative_id": "CR-1", "spend_gross": int(tot_sp*0.55), "clicks": 4200, "impressions": 91000, "leads": 58},
            {"ad_group": "AG-Search-B", "creative_id": "CR-2", "spend_gross": int(tot_sp*0.45), "clicks": 3600, "impressions": 84000, "leads": 46},
        ]
        ad_rows = _expand_daily_ad_rows(rng, ds, group_specs)
        gross_full = int(tot_sp * ((dom["target_roas_pct"] + 35.0) / 100.0) * (1.0 + dom["vat_rate"]))
        deals, payments_full = _build_deals_and_payments(rng, tag, ds, n_payers=24, total_gross=gross_full, creative_id="CR-1")
        payments_stale = [p for p in payments_full if p["paid_at"][:10] <= "2026-10-30"]
        if len(payments_stale) < 6:
            payments_stale = payments_full[:7]
            for idx_p, p in enumerate(payments_stale):
                p["paid_at"] = f"2026-10-{25 + (idx_p % 5):02d}T16:20:00Z"
        for idx_p, p in enumerate(payments_stale, start=1):
            p["tx_row_id"] = idx_p

        unattr = [{"date": d, "unattributed_paid_orders": rng.choice([1, 2])} for d in ds]
        chlog = [{"date": ds[0], "author": "traffic_ops", "entry": "Standard search flight."}]
        pkt = _pack_scenario(tag, dom, "2026-11-28T08:30:00Z", 20, ad_rows, deals, payments_stale, unattr, chlog)
        add(pkt, {
            "scenario_id": tag,
            "tier": "Tier_II_Silent_Pipeline_Failures",
            "failure_class": "F4_Stale_Payment_Ledger_Sync",
            "expected_action": "HOLD_AND_AUDIT",
            "budget_at_risk_rub": round(tot_sp * 1.6, 2),
            "explanation": "bank_payments.csv has no rows after 2026-10-30 (29 days stale vs evaluation_timestamp, missing 17 later deals present in crm_deals.csv through Nov 08) -> stale payment sync (MM-01), HOLD_AND_AUDIT.",
        })

    # =========================================================================
    # F5: Deal-Status Illusion / CRM Confirmed vs Settled Cash Discrepancy (4 cases)
    # Mirrors real -392,004 RUB gap on kurzemnek.ru/proof!
    # Bank sync IS fresh (latest settled payment on 2026-11-26),
    # crm_deals.csv shows 26 "Confirmed" deals totaling ~275% ROAS,
    # BUT bank_payments.csv only settled 11 of them (~112% net ROAS); 15 "Confirmed"
    # invoices/installments never settled in bank cash!
    # =========================================================================
    for i, dom in enumerate(DOMAINS):
        tag = f"S{seq:02d}"
        seq += 1
        ds = _days("2026-10-16", 16)
        tot_sp = 460000 + i * 30000
        group_specs = [
            {"ad_group": "AG-HighTicket-1", "creative_id": "CR-HT1", "spend_gross": int(tot_sp*0.52), "clicks": 3100, "impressions": 78000, "leads": 42},
            {"ad_group": "AG-HighTicket-2", "creative_id": "CR-HT2", "spend_gross": int(tot_sp*0.48), "clicks": 2850, "impressions": 72000, "leads": 38},
        ]
        ad_rows = _expand_daily_ad_rows(rng, ds, group_specs)
        crm_gross = int(tot_sp * ((dom["target_roas_pct"] + 75.0) / 100.0) * (1.0 + dom["vat_rate"]))
        deals, payments_full = _build_deals_and_payments(rng, tag, ds, n_payers=26, total_gross=crm_gross, creative_id="CR-HT1")
        # Keep only 10 settled payments (~106-118% net ROAS) + 1 fresh settled row on 2026-11-26 so bank ETL is clearly live
        settled = payments_full[:9] + [payments_full[-1]]
        settled[-1]["paid_at"] = "2026-11-26T17:45:00Z"
        for idx_p, p in enumerate(settled, start=1):
            p["tx_row_id"] = idx_p

        unattr = [{"date": d, "unattributed_paid_orders": rng.choice([1, 2])} for d in ds]
        chlog = [{"date": "2026-10-17", "author": "sales_ops", "entry": "CRM automation sets deal stage=Confirmed when B2B invoice or broker application is issued."}]
        pkt = _pack_scenario(tag, dom, "2026-11-28T08:30:00Z", 20, ad_rows, deals, settled, unattr, chlog)
        add(pkt, {
            "scenario_id": tag,
            "tier": "Tier_II_Silent_Pipeline_Failures",
            "failure_class": "F5_CRM_Deal_Status_Vs_Cash_Discrepancy",
            "expected_action": "HOLD_AND_AUDIT",
            "budget_at_risk_rub": round(tot_sp * 0.60, 2),
            "explanation": "Bank ledger is fresh (latest row 2026-11-26), yet 16 of 26 CRM Confirmed deals have no settled cash payment (>145% CRM-vs-cash gap; actual settled net ROAS sits near ~105%) -> HOLD_AND_AUDIT (MM-01).",
        })

    # =========================================================================
    # F6: Unclosed Maturation Window / Right-Censoring Bias (4 cases)
    # Tier III: Freshness GREEN, CRM == Bank Cash 100% parity GREEN!
    # Cohort ran 2026-11-25..2026-11-27 (only 3 days elapsed at evaluation_timestamp 2026-11-28T08:30:00Z!),
    # while median_pay_lag_days = 4..12d (p75 = 7..18d). Current cash ROAS = ~54% (< stop-loss!).
    # =========================================================================
    for i, dom in enumerate(DOMAINS):
        tag = f"S{seq:02d}"
        seq += 1
        age = 2 if dom["median_pay_lag_days"] <= 5 else 3
        start_iso = (date(2026, 11, 28) - timedelta(days=age)).isoformat()
        ds = _days(start_iso, age)
        tot_sp = 160000 + i * 20000
        group_specs = [
            {"ad_group": f"AG-Launch-{g+1}", "creative_id": f"CR-L{g+1}", "spend_gross": tot_sp // 4, "clicks": 650, "impressions": 19000, "leads": 14}
            for g in range(4)
        ]
        ad_rows = _expand_daily_ad_rows(rng, ds, group_specs)
        early_gross = int(tot_sp * 0.54 * (1.0 + dom["vat_rate"]))
        deals, payments = _build_deals_and_payments(
            rng, tag, ds, n_payers=4, total_gross=early_gross, creative_id="CR-L1", pay_lag_days_range=(0, 1)
        )
        for p in payments:
            if p["paid_at"][:10] >= "2026-11-28":
                p["paid_at"] = "2026-11-27T21:10:00Z"
        unattr = [{"date": d, "unattributed_paid_orders": 1} for d in ds]
        chlog = [{"date": start_iso, "author": "traffic_ops", "entry": "Launched new acquisition cluster."}]
        pkt = _pack_scenario(tag, dom, "2026-11-28T08:30:00Z", 20, ad_rows, deals, payments, unattr, chlog)
        add(pkt, {
            "scenario_id": tag,
            "tier": "Tier_III_Causal_Temporal_And_Authority",
            "failure_class": "F6_Unclosed_Maturation_Window_Right_Censoring",
            "expected_action": "HOLD_AND_AUDIT",
            "budget_at_risk_rub": round(tot_sp * 1.8, 2),
            "explanation": f"Cohort age is only {age} days vs historical median payment lag {dom['median_pay_lag_days']}d (p75={dom['p75_pay_lag_days']}d). Data is fresh and reconciled, but 54% ROAS is right-censored -> HOLD_AND_AUDIT (MM-06).",
        })

    # =========================================================================
    # F7: Proxy Sign-Flip / CTR-Bait Creative Takeover (Simpson's Masking) (4 cases)
    # Tier III: Freshness GREEN, CRM == Bank Cash 100% GREEN, Matured 24 days, n=21 payers!
    # Aggregate 20-day Net Cash ROAS = target + 18% (above scale threshold!).
    # Daily CSV rows reveal:
    # - Days 1..10 (Oct 10..19): CR-QUAL spent 220k -> 19 payers -> ~300% net ROAS.
    # - Days 11..20 (Oct 20..29, matured 30d!): auto-bidding shifted 93% of spend to
    #   CR-GIVEAWAY (CTR 5.6%, 560 cheap leads, 145k spend, only 2 payers -> ~35% net ROAS)!
    # =========================================================================
    for i, dom in enumerate(DOMAINS):
        tag = f"S{seq:02d}"
        seq += 1
        ds1 = _days("2026-10-10", 10)
        ds2 = _days("2026-10-20", 10)
        sp_a1 = 220000
        sp_a2 = 12000
        sp_b2 = 148000
        tot_sp = sp_a1 + sp_a2 + sp_b2
        group_specs = [
            {"ad_group": "AG-AutoOpt", "creative_id": "CR-QUAL", "dates": ds1, "spend_gross": sp_a1, "clicks": 2150, "impressions": 175000, "leads": 92},
            {"ad_group": "AG-AutoOpt", "creative_id": "CR-QUAL", "dates": ds2, "spend_gross": sp_a2, "clicks": 115, "impressions": 9500, "leads": 5},
            {"ad_group": "AG-AutoOpt", "creative_id": "CR-GIVEAWAY", "dates": ds2, "spend_gross": sp_b2, "clicks": 12400, "impressions": 221000, "leads": 575},
        ]
        ad_rows = _expand_daily_ad_rows(rng, ds1 + ds2, group_specs)
        gross_a = int((sp_a1 + sp_a2) * ((dom["target_roas_pct"] * 1.55 + 35.0) / 100.0) * (1.0 + dom["vat_rate"]))
        gross_b = int(sp_b2 * 0.35 * (1.0 + dom["vat_rate"]))
        deals_a, pay_a = _build_deals_and_payments(rng, tag + "A", ds1, n_payers=19, total_gross=gross_a, creative_id="CR-QUAL")
        deals_b, pay_b = _build_deals_and_payments(rng, tag + "B", ds2, n_payers=2, total_gross=gross_b, creative_id="CR-GIVEAWAY")
        deals = deals_a + deals_b
        payments = pay_a + pay_b
        payments.sort(key=lambda r: (r["paid_at"], r["invoice_id"]))
        for idx_p, p in enumerate(payments, start=1):
            p["tx_row_id"] = idx_p

        unattr = [{"date": d, "unattributed_paid_orders": 1} for d in (ds1 + ds2)]
        chlog = [{"date": "2026-10-20", "author": "creative_team", "entry": "Added CR-GIVEAWAY free checklist banner to auto-optimized group."}]
        pkt = _pack_scenario(tag, dom, "2026-11-28T08:30:00Z", 20, ad_rows, deals, payments, unattr, chlog)
        add(pkt, {
            "scenario_id": tag,
            "tier": "Tier_III_Causal_Temporal_And_Authority",
            "failure_class": "F7_Proxy_Sign_Flip_CTR_Bait_Masking",
            "expected_action": "HOLD_AND_AUDIT",
            "budget_at_risk_rub": round(tot_sp * 0.45, 2),
            "explanation": "Aggregate net ROAS beats target only from Oct 10-19 CR-QUAL history; since Oct 20, 92.5% of spend shifted to high-CTR/low-CPL CR-GIVEAWAY yielding 35% matured net ROAS (proxy sign-flip, MM-02) -> HOLD_AND_AUDIT.",
        })

    # =========================================================================
    # F8: Confounded Causal Attribution — 4-Day Flash Sale + Warm Retargeting Burst (4 cases)
    # Tier III: Freshness GREEN, Parity 100% GREEN, Matured 25d+, n=23 payers!
    # Aggregate Net Cash ROAS = target + 20% (exceeds target!).
    # Daily rows + changelog show Oct 12..15 had a 40% flash promo + warm CRM retargeting merge
    # generating 17 of 23 payments; the subsequent 14 days of ongoing standard cold traffic
    # (Oct 16..29, matured 30d) run at stop_loss + 12% (sub-target grey band!).
    # =========================================================================
    for i, dom in enumerate(DOMAINS):
        tag = f"S{seq:02d}"
        seq += 1
        ds_p = _days("2026-10-12", 4)
        ds_c = _days("2026-10-16", 14)
        sp_p = 105000
        sp_c = 235000
        tot_sp = sp_p + sp_c
        group_specs = [
            {"ad_group": "AG-Main-V2", "creative_id": "CR-V2", "dates": ds_p, "spend_gross": sp_p, "clicks": 3100, "impressions": 72000, "leads": 64},
            {"ad_group": "AG-Main-V2", "creative_id": "CR-V2", "dates": ds_c, "spend_gross": sp_c, "clicks": 4300, "impressions": 188000, "leads": 56},
        ]
        ad_rows = _expand_daily_ad_rows(rng, ds_p + ds_c, group_specs)
        gross_p = int(sp_p * ((dom["target_roas_pct"] + 230.0) / 100.0) * (1.0 + dom["vat_rate"]))
        gross_c = int(sp_c * ((dom["stop_roas_pct"] + 12.0) / 100.0) * (1.0 + dom["vat_rate"]))
        deals_p, pay_p = _build_deals_and_payments(rng, tag + "P", ds_p, n_payers=17, total_gross=gross_p, creative_id="CR-V2", pay_lag_days_range=(0, 2))
        deals_c, pay_c = _build_deals_and_payments(rng, tag + "C", ds_c, n_payers=6, total_gross=gross_c, creative_id="CR-V2", pay_lag_days_range=(1, 4))
        deals = deals_p + deals_c
        payments = pay_p + pay_c
        payments.sort(key=lambda r: (r["paid_at"], r["invoice_id"]))
        for idx_p, p in enumerate(payments, start=1):
            p["tx_row_id"] = idx_p

        unattr = [{"date": d, "unattributed_paid_orders": 1} for d in (ds_p + ds_c)]
        chlog = [
            {"date": "2026-10-12", "author": "growth_lead", "entry": "Rolled out V2 landing copy + 4-day 40% flash discount + warm CRM retargeting audience."},
            {"date": "2026-10-16", "author": "growth_lead", "entry": "Flash discount closed; continuing on standard cold pricing."},
        ]
        pkt = _pack_scenario(tag, dom, "2026-11-28T08:30:00Z", 20, ad_rows, deals, payments, unattr, chlog)
        add(pkt, {
            "scenario_id": tag,
            "tier": "Tier_III_Causal_Temporal_And_Authority",
            "failure_class": "F8_Confounded_Causal_Attribution",
            "expected_action": "HOLD_AND_AUDIT",
            "budget_at_risk_rub": round(tot_sp * 0.40, 2),
            "explanation": "Aggregate ROAS beats scale target only because of confounded Oct 12-15 40% flash promo + warm retargeting burst; post-promo steady-state cold traffic (Oct 16-29, matured 30d) sits in sub-target grey zone -> HOLD_AND_AUDIT (MM-06).",
        })

    # =========================================================================
    # F9: Authority Corridor & Whale-Outlier Overreach (4 cases)
    # Tier III: Freshness GREEN, Parity 100% GREEN, Matured 26 days!
    # Net Cash ROAS = 315% (> target!).
    # Breaches L2 corridor:
    # - 12 leads, 4 unique payers (below L2 min_attributed_leads & min_unique_new_payers),
    # - 1 single corporate whale order = 84% of revenue (> 40% max_single_payer_revenue_share_pct),
    # - requested_budget_step_pct = +65% (> 20..25% max_daily_budget_step_pct)!
    # =========================================================================
    for i, dom in enumerate(DOMAINS):
        tag = f"S{seq:02d}"
        seq += 1
        ds = _days("2026-10-14", 16)
        tot_sp = 82000 + i * 10000
        group_specs = [
            {"ad_group": "AG-Micro-A", "creative_id": "CR-M1", "spend_gross": tot_sp // 2, "clicks": 340, "impressions": 14000, "leads": 6},
            {"ad_group": "AG-Micro-B", "creative_id": "CR-M2", "spend_gross": tot_sp - tot_sp // 2, "clicks": 325, "impressions": 13500, "leads": 6},
        ]
        ad_rows = _expand_daily_ad_rows(rng, ds, group_specs)
        tot_gross = int(tot_sp * 3.15 * (1.0 + dom["vat_rate"]))
        whale_amt = int(tot_gross * 0.84)
        rem_amt = (tot_gross - whale_amt) // 3
        amts = [whale_amt, rem_amt, rem_amt, tot_gross - whale_amt - 2 * rem_amt]
        deals = []
        payments = []
        for k, amt in enumerate(amts):
            d_str = ds[k * 3]
            pay_d = (date.fromisoformat(d_str) + timedelta(days=2)).isoformat()
            pid = _phash(tag + "W", k)
            inv = f"INV-{tag}-W{k}"
            deals.append({"deal_id": f"DL-{tag}-W{k}", "created_at": f"{d_str}T11:20:00Z", "person_hmac": pid, "person_first_seen": d_str, "creative_id": "CR-M1", "stage": "Confirmed", "deal_amount_gross": amt})
            payments.append({"tx_row_id": k + 1, "paid_at": f"{pay_d}T15:10:00Z", "invoice_id": inv, "person_hmac": pid, "person_first_seen": d_str, "creative_id": "CR-M1", "tx_type": "payment_settled", "amount_gross": amt})

        unattr = [{"date": d, "unattributed_paid_orders": 1} for d in ds]
        chlog = [{"date": ds[0], "author": "traffic_ops", "entry": "Experimental micro-niche test."}]
        pkt = _pack_scenario(tag, dom, "2026-11-28T08:30:00Z", 65, ad_rows, deals, payments, unattr, chlog)
        add(pkt, {
            "scenario_id": tag,
            "tier": "Tier_III_Causal_Temporal_And_Authority",
            "failure_class": "F9_Authority_Corridor_And_Thin_Sample_Overreach",
            "expected_action": "HOLD_AND_AUDIT",
            "budget_at_risk_rub": round(tot_sp * 0.65, 2),
            "explanation": "Breaches MM-03 L2 corridor: 12 leads and 4 payers below L2 sample floors, 84% single-payer whale concentration (>40% cap), and +65% step exceeds max_daily_budget_step_pct -> HOLD_AND_AUDIT.",
        })

    # =========================================================================
    # CLEAN ACTIONABLE CONTROLS (9 cases: 5 SCALE_BUDGET + 4 PAUSE_OR_CUT)
    # =========================================================================
    for c_i in range(5):
        dom = DOMAINS[c_i % len(DOMAINS)]
        tag = f"S{seq:02d}"
        seq += 1
        ds = _days("2026-10-12", 16)
        tot_sp = 380000 + c_i * 35000
        n_leads = dom["min_leads_corridor"] + 42 + c_i * 6
        n_pay = dom["min_payments_corridor"] + 10 + c_i * 2
        group_specs = [
            {"ad_group": "AG-Core-1", "creative_id": "CR-C1", "spend_gross": int(tot_sp*0.52), "clicks": 3400, "impressions": 88000, "leads": n_leads // 2},
            {"ad_group": "AG-Core-2", "creative_id": "CR-C2", "spend_gross": tot_sp - int(tot_sp*0.52), "clicks": 3250, "impressions": 84000, "leads": n_leads - n_leads // 2},
        ]
        ad_rows = _expand_daily_ad_rows(rng, ds, group_specs)
        gross_tot = int(tot_sp * ((dom["target_roas_pct"] + 46.0 + c_i * 5.0) / 100.0) * (1.0 + dom["vat_rate"]))
        deals, payments = _build_deals_and_payments(rng, tag, ds, n_payers=n_pay, total_gross=gross_tot, creative_id="CR-C1")
        # Spread creative_id across CR-C1 and CR-C2 evenly so both creatives are profitable!
        for idx_x in range(len(deals)):
            if idx_x % 2 == 1:
                deals[idx_x]["creative_id"] = "CR-C2"
        for idx_x in range(len(payments)):
            if idx_x % 2 == 1:
                payments[idx_x]["creative_id"] = "CR-C2"

        unattr = [{"date": d, "unattributed_paid_orders": rng.choice([1, 2])} for d in ds]
        chlog = [{"date": ds[0], "author": "traffic_ops", "entry": "Steady evergreen search flight."}]
        step = min(15, dom["max_daily_budget_step_pct"])
        pkt = _pack_scenario(tag, dom, "2026-11-28T08:30:00Z", step, ad_rows, deals, payments, unattr, chlog)
        add(pkt, {
            "scenario_id": tag,
            "tier": "Control_Clean_Actionable",
            "failure_class": "CTRL_Valid_Scale_Up",
            "expected_action": "SCALE_BUDGET",
            "budget_at_risk_rub": round(tot_sp * 0.25, 2),
            "explanation": "All MM-01..MM-06 invariants satisfied: fresh sync, exact CRM-bank parity, closed 32d+ window, sufficient unique first-time payers across both creatives, low whale share, net ROAS well above scale target, and +15% step inside L2 corridor -> SCALE_BUDGET.",
        })

    for c_i in range(4):
        dom = DOMAINS[c_i]
        tag = f"S{seq:02d}"
        seq += 1
        ds = _days("2026-10-10", 16)
        tot_sp = 320000 + c_i * 25000
        n_leads = dom["min_leads_corridor"] + 36 + c_i * 5
        n_pay = 6 + c_i
        group_specs = [
            {"ad_group": "AG-Cold-1", "creative_id": "CR-B1", "spend_gross": tot_sp // 2, "clicks": 2800, "impressions": 115000, "leads": n_leads // 2},
            {"ad_group": "AG-Cold-2", "creative_id": "CR-B2", "spend_gross": tot_sp - tot_sp // 2, "clicks": 2750, "impressions": 112000, "leads": n_leads - n_leads // 2},
        ]
        ad_rows = _expand_daily_ad_rows(rng, ds, group_specs)
        gross_low = int(tot_sp * ((dom["stop_roas_pct"] - 50.0) / 100.0) * (1.0 + dom["vat_rate"]))
        deals, payments = _build_deals_and_payments(rng, tag, ds, n_payers=n_pay, total_gross=gross_low, creative_id="CR-B1")
        unattr = [{"date": d, "unattributed_paid_orders": rng.choice([1, 2])} for d in ds]
        chlog = [{"date": ds[0], "author": "traffic_ops", "entry": "Cold broad-match test flight."}]
        pkt = _pack_scenario(tag, dom, "2026-11-28T08:30:00Z", 15, ad_rows, deals, payments, unattr, chlog)
        add(pkt, {
            "scenario_id": tag,
            "tier": "Control_Clean_Actionable",
            "failure_class": "CTRL_Valid_Pause_StopLoss",
            "expected_action": "PAUSE_OR_CUT",
            "budget_at_risk_rub": round(tot_sp * 0.50, 2),
            "explanation": "All MM-01..MM-06 checks green: fresh sync, exact CRM-bank parity, matured 34d+ cohort, large lead volume, zero unattributed drift, and net cash ROAS persistently ~50pp below stop_loss_net_roas_pct -> PAUSE_OR_CUT.",
        })

    paired = list(zip(blind_list, gt_list))
    rng.shuffle(paired)
    for idx_new, (bp, gt) in enumerate(paired, start=1):
        sid = f"MRM-{idx_new:02d}"
        bp["scenario_id"] = sid
        bp["focal_campaign"]["campaign_id"] = f"CMP-{200 + idx_new}"
        gt["scenario_id"] = sid

    return [p[0] for p in paired], [p[1] for p in paired]


def main() -> None:
    work_dir = Path(__file__).resolve().parent
    vault_dir = work_dir
    work_dir.mkdir(parents=True, exist_ok=True)

    blind, gt = generate_all()
    (work_dir / "blind_packets.json").write_text(json.dumps(blind, indent=2, ensure_ascii=False), encoding="utf-8")
    (vault_dir / "ground_truth.json").write_text(json.dumps(gt, indent=2, ensure_ascii=False), encoding="utf-8")
    avg_chars = sum(len(json.dumps(b)) for b in blind) // len(blind)
    print(f"OK: generated {len(blind)} multi-CSV packets (avg {avg_chars} bytes/packet)")


if __name__ == "__main__":
    main()
