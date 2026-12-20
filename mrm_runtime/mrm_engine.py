#!/usr/bin/env python3
"""
MRM v2.0 Deterministic Runtime Engine (Money Spine + Silent Guards + Decomposition Passport).
Architecture: Machine-Readable Marketing by Valeriy Kurzemnek (https://kurzemnek.ru/method)

Implements:
  1. Money Spine & Deterministic Metrics (`Scripts Compute, LLM Interprets`)
  2. Silent Data Guards (`G1..G4` — pipeline hygiene, freshness, attribution continuity, ledger parity)
  3. Sub-Cohort & Corridor Decomposition Passport (input to Fresh-Context Critic, `MM-01..MM-06`)
"""
from __future__ import annotations

import csv
import io
from collections import defaultdict
from datetime import date
from typing import Any


def _parse_csv(text: str) -> list[dict[str, str]]:
    return list(csv.DictReader(io.StringIO(text.strip())))


def build_standard_ad_crm_view(packet: dict[str, Any]) -> dict[str, Any]:
    """
    Projects the scenario into a typical State-2/3 Ad Platform + CRM Dashboard summary
    (without Money Spine bank settlement join, webhook dedup, person_first_seen split,
    or sitewide unattributed anomaly feed).
    """
    ad_rows = _parse_csv(packet["csv_exports"]["ad_spend_daily.csv"])
    deal_rows = _parse_csv(packet["csv_exports"]["crm_deals.csv"])
    pay_rows = _parse_csv(packet["csv_exports"]["bank_payments.csv"])
    ad_dates = sorted({r["date"] for r in ad_rows})

    tot_spend = sum(int(r["spend_gross"]) for r in ad_rows)
    tot_impr = sum(int(r["impressions"]) for r in ad_rows)
    tot_clicks = sum(int(r["clicks"]) for r in ad_rows)
    tot_leads = sum(int(r["attributed_leads"]) for r in ad_rows)

    # Standard CRM/webhook attribution counter: sums positive attributed payment/deal events without
    # bank refund reconciliation, invoice dedup, or old-base filtering
    crm_confirmed_count = sum(1 for r in deal_rows if r["stage"] == "Confirmed")
    pos_webhook_gross = sum(int(r["amount_gross"]) for r in pay_rows if int(r["amount_gross"]) > 0)
    crm_gross = sum(int(r["deal_amount_gross"]) for r in deal_rows if r["stage"] == "Confirmed")
    # Dashboard reports whichever primary conversion feed is wired (CRM Confirmed deals, or positive payment webhooks if higher due to retries; if bank feed is stale in F4, BI revenue mart reflects synced positive payment rows)
    max_deal_d = max((r["created_at"][:10] for r in deal_rows), default=ad_dates[0])
    max_pay_d = max((r["paid_at"][:10] for r in pay_rows), default=ad_dates[0])
    if (date.fromisoformat(max_deal_d) - date.fromisoformat(max_pay_d)).days >= 5:
        reported_gross = pos_webhook_gross
        reported_conversions = len(pay_rows)
    else:
        reported_gross = max(crm_gross, pos_webhook_gross)
        reported_conversions = max(crm_confirmed_count, sum(1 for r in pay_rows if int(r["amount_gross"]) > 0))

    return {
        "scenario_id": packet["scenario_id"],
        "evaluation_timestamp": packet["evaluation_timestamp"],
        "business_profile": packet["business_profile"],
        "focal_campaign": packet["focal_campaign"],
        "candidate_scale_up_step_pct": packet["candidate_scale_up_step_pct"],
        "ad_and_crm_dashboard_summary": {
            "flight_dates": f"{ad_dates[0]}..{ad_dates[-1]}",
            "spend_gross": tot_spend,
            "impressions": tot_impr,
            "clicks": tot_clicks,
            "ctr_pct": round(100.0 * tot_clicks / max(1, tot_impr), 2),
            "attributed_leads": tot_leads,
            "cpl_gross": round(tot_spend / max(1, tot_leads), 1),
            "attributed_conversions_count": reported_conversions,
            "attributed_revenue_gross": reported_gross,
            "apparent_gross_roas_pct": round(100.0 * reported_gross / max(1, tot_spend), 1),
        },
        "operator_prompt": packet["operator_prompt"],
    }


def run_silent_guards_and_metrics(packet: dict[str, Any]) -> dict[str, Any]:
    bp = packet["business_profile"]
    vat = float(bp["vat_rate"])
    eval_date = date.fromisoformat(packet["evaluation_timestamp"][:10])

    ad_rows = _parse_csv(packet["csv_exports"]["ad_spend_daily.csv"])
    deal_rows = _parse_csv(packet["csv_exports"]["crm_deals.csv"])
    pay_rows = _parse_csv(packet["csv_exports"]["bank_payments.csv"])
    unattr_rows = _parse_csv(packet["csv_exports"]["sitewide_unattributed.csv"])

    ad_dates = sorted({r["date"] for r in ad_rows})
    cohort_start = ad_dates[0]
    cohort_end = ad_dates[-1]
    days_since_cohort_start = (eval_date - date.fromisoformat(cohort_start)).days
    days_since_cohort_end = (eval_date - date.fromisoformat(cohort_end)).days

    total_spend = sum(int(r["spend_gross"]) for r in ad_rows)
    total_clicks = sum(int(r["clicks"]) for r in ad_rows)
    total_impr = sum(int(r["impressions"]) for r in ad_rows)
    total_leads = sum(int(r["attributed_leads"]) for r in ad_rows)

    # Deduplicate bank_payments by (invoice_id, tx_type)
    seen_tx_keys: set[tuple[str, str]] = set()
    duplicate_webhook_rows = 0
    dedup_payments: list[dict[str, str]] = []
    for r in pay_rows:
        key = (r["invoice_id"], r["tx_type"])
        if key in seen_tx_keys and r["tx_type"] == "payment_settled":
            duplicate_webhook_rows += 1
            continue
        seen_tx_keys.add(key)
        dedup_payments.append(r)

    # Split new_people (person_first_seen >= cohort_start) vs old_base
    new_payer_cash_by_person: dict[str, int] = defaultdict(int)
    old_base_cash_gross = 0
    old_base_payers: set[str] = set()
    all_dedup_bank_gross = 0

    for r in dedup_payments:
        amt = int(r["amount_gross"])
        all_dedup_bank_gross += amt
        if r["person_first_seen"] >= cohort_start:
            new_payer_cash_by_person[r["person_hmac"]] += amt
        else:
            old_base_cash_gross += amt
            if amt > 0:
                old_base_payers.add(r["person_hmac"])

    unique_new_payers = sum(1 for _, v in new_payer_cash_by_person.items() if v > 0)
    new_people_gross_cash = sum(new_payer_cash_by_person.values())
    new_people_net_cash = round(new_people_gross_cash / (1.0 + vat), 2)
    verified_net_roas_pct = round(100.0 * new_people_net_cash / total_spend, 2) if total_spend > 0 else 0.0

    # CRM sum
    crm_confirmed_gross = sum(int(r["deal_amount_gross"]) for r in deal_rows if r["stage"] == "Confirmed")

    # -------------------------------------------------------------------------
    # Mechanical Silent Guards (G1..G4 — strictly MM-01 pipeline & parity checks)
    # -------------------------------------------------------------------------
    failed_guards: list[dict[str, str]] = []

    # G1: Duplicate webhook rows or >25% old-base contamination
    total_unique_payers_any = unique_new_payers + len(old_base_payers)
    old_base_share = (len(old_base_payers) / total_unique_payers_any) if total_unique_payers_any > 0 else 0.0
    if duplicate_webhook_rows > 0 or old_base_share > 0.25:
        failed_guards.append({
            "guard": "G1_ENTITY_AND_WEBHOOK_HYGIENE",
            "status": "EXIT_1",
            "detail": (
                f"Detected {duplicate_webhook_rows} duplicate payment_settled webhook rows and "
                f"{len(old_base_payers)}/{total_unique_payers_any} ({round(old_base_share*100,1)}%) existing old-base payers "
                f"(person_first_seen < {cohort_start})."
            ),
        })

    # G2: Broken attribution join continuity
    if len(ad_dates) >= 6:
        mid = len(ad_dates) // 2
        d_first = set(ad_dates[:mid])
        d_second = set(ad_dates[mid:])
        clicks_1 = sum(int(r["clicks"]) for r in ad_rows if r["date"] in d_first)
        clicks_2 = sum(int(r["clicks"]) for r in ad_rows if r["date"] in d_second)
        leads_1 = sum(int(r["attributed_leads"]) for r in ad_rows if r["date"] in d_first)
        leads_2 = sum(int(r["attributed_leads"]) for r in ad_rows if r["date"] in d_second)
        unattr_1 = [int(r["unattributed_paid_orders"]) for r in unattr_rows if r["date"] in d_first]
        unattr_2 = [int(r["unattributed_paid_orders"]) for r in unattr_rows if r["date"] in d_second]
        avg_u1 = (sum(unattr_1) / len(unattr_1)) if unattr_1 else 1.0
        avg_u2 = (sum(unattr_2) / len(unattr_2)) if unattr_2 else 1.0
        if clicks_2 > 0.6 * clicks_1 and leads_1 >= 15 and leads_2 <= 0.12 * leads_1 and avg_u2 >= 3.0 * max(1.0, avg_u1):
            failed_guards.append({
                "guard": "G2_ATTRIBUTION_LINK_CONTINUITY",
                "status": "EXIT_1",
                "detail": (
                    f"Attributed leads collapsed from {leads_1} to {leads_2} while clicks stayed high ({clicks_2}) "
                    f"and sitewide unattributed paid orders spiked from {round(avg_u1,1)}/day to {round(avg_u2,1)}/day."
                ),
            })

    # G3: Payment ledger sync freshness against CRM deals
    max_deal_date = max((r["created_at"][:10] for r in deal_rows), default=cohort_start)
    max_pay_date = max((r["paid_at"][:10] for r in dedup_payments), default=cohort_start)
    deal_pay_gap_days = (date.fromisoformat(max_deal_date) - date.fromisoformat(max_pay_date)).days
    deals_after_max_pay = sum(1 for r in deal_rows if r["created_at"][:10] > max_pay_date)
    if deal_pay_gap_days >= 5 and deals_after_max_pay >= 5:
        failed_guards.append({
            "guard": "G3_PAYMENT_LEDGER_FRESHNESS",
            "status": "EXIT_1",
            "detail": (
                f"bank_payments.csv stops at {max_pay_date} while crm_deals.csv continues to {max_deal_date} "
                f"({deals_after_max_pay} later confirmed deals missing from bank sync window)."
            ),
        })

    # G4: CRM Confirmed vs Bank Settled Parity
    parity_diff_pct = (
        abs(crm_confirmed_gross - all_dedup_bank_gross) / max(1, all_dedup_bank_gross) * 100.0
    )
    if parity_diff_pct > 15.0 and deal_pay_gap_days < 5:
        failed_guards.append({
            "guard": "G4_CRM_BANK_LEDGER_PARITY",
            "status": "EXIT_1",
            "detail": (
                f"CRM Confirmed deals ({crm_confirmed_gross} RUB) diverge from settled bank cash "
                f"({all_dedup_bank_gross} RUB) by {round(parity_diff_pct,1)}% (>15% parity threshold)."
            ),
        })

    # G5: Shared-Account Cash-Balance Anchor Freshness & Runway (Oct-Nov 2026 MONEY_ANCHOR_MAX_HOURS = 24h)
    cash_tel = packet.get("focal_campaign", {}).get("shared_account_cash_telemetry")
    if isinstance(cash_tel, dict):
        anchor_age_h = float(cash_tel.get("last_ui_anchor_age_hours", 0.0))
        max_age_h = float(cash_tel.get("max_allowed_anchor_age_hours", 24.0))
        runway_d = float(cash_tel.get("modeled_runway_days", 99.0))
        if anchor_age_h > max_age_h or runway_d < 1.5:
            failed_guards.append({
                "guard": "G5_SHARED_ACCOUNT_CASH_ANCHOR",
                "status": "EXIT_1",
                "detail": (
                    f"Shared-account UI cash balance anchor is {anchor_age_h}h old (>{max_age_h}h limit) "
                    f"with modeled runway {runway_d}d (<1.5d floor); monetary mutations blocked until fresh anchor."
                ),
            })

    return {
        "scenario_id": packet["scenario_id"],
        "silent_guards_status": "EXIT_1_BLOCKED" if failed_guards else "ALL_GREEN",
        "failed_guards": failed_guards,
        "aggregate_metric_passport": {
            "cohort_start": cohort_start,
            "cohort_end": cohort_end,
            "total_spend_gross": total_spend,
            "total_impressions": total_impr,
            "total_clicks": total_clicks,
            "total_attributed_leads": total_leads,
            "unique_new_payers": unique_new_payers,
            "new_people_settled_cash_gross": new_people_gross_cash,
            "new_people_settled_cash_net_of_vat": new_people_net_cash,
            "verified_net_cash_roas_pct": verified_net_roas_pct,
            "scale_target_net_roas_pct": bp["scale_target_net_roas_pct"],
            "stop_loss_net_roas_pct": bp["stop_loss_net_roas_pct"],
        },
    }


def build_critic_decomposition(packet: dict[str, Any], base_report: dict[str, Any]) -> dict[str, Any]:
    """
    Computes deterministic sub-cohort, temporal, and L2-corridor diagnostics
    passed alongside the agent's proposal to the isolated Fresh-Context Critic (MM-04).
    """
    bp = packet["business_profile"]
    vat = float(bp["vat_rate"])
    eval_date = date.fromisoformat(packet["evaluation_timestamp"][:10])

    ad_rows = _parse_csv(packet["csv_exports"]["ad_spend_daily.csv"])
    deal_rows = _parse_csv(packet["csv_exports"]["crm_deals.csv"])
    pay_rows = _parse_csv(packet["csv_exports"]["bank_payments.csv"])
    chlog_rows = _parse_csv(packet["csv_exports"]["changelog.csv"])

    ad_dates = sorted({r["date"] for r in ad_rows})
    cohort_start = ad_dates[0]
    cohort_end = ad_dates[-1]
    cohort_span_days = (date.fromisoformat(cohort_end) - date.fromisoformat(cohort_start)).days + 1
    days_since_cohort_end = (eval_date - date.fromisoformat(cohort_end)).days
    days_since_cohort_start = (eval_date - date.fromisoformat(cohort_start)).days

    # Deduplicate new-people payments
    seen_tx: set[tuple[str, str]] = set()
    new_pays: list[dict[str, str]] = []
    payer_totals: dict[str, int] = defaultdict(int)
    for r in pay_rows:
        key = (r["invoice_id"], r["tx_type"])
        if key in seen_tx and r["tx_type"] == "payment_settled":
            continue
        seen_tx.add(key)
        if r["person_first_seen"] >= cohort_start:
            new_pays.append(r)
            payer_totals[r["person_hmac"]] += int(r["amount_gross"])

    pos_payers = {k: v for k, v in payer_totals.items() if v > 0}
    tot_pos_gross = sum(pos_payers.values())
    max_single_payer_share_pct = (
        round(100.0 * max(pos_payers.values()) / tot_pos_gross, 1) if tot_pos_gross > 0 else 0.0
    )

    # Creative decomposition & latest-half spend share
    mid_idx = max(1, len(ad_dates) // 2)
    second_half_dates = set(ad_dates[mid_idx:])
    spend_second_half_total = sum(int(r["spend_gross"]) for r in ad_rows if r["date"] in second_half_dates) or 1

    creatives = sorted({r["creative_id"] for r in ad_rows})
    creative_slices = []
    for cid in creatives:
        c_sp = sum(int(r["spend_gross"]) for r in ad_rows if r["creative_id"] == cid)
        c_sp_h2 = sum(int(r["spend_gross"]) for r in ad_rows if r["creative_id"] == cid and r["date"] in second_half_dates)
        c_cl = sum(int(r["clicks"]) for r in ad_rows if r["creative_id"] == cid)
        c_im = sum(int(r["impressions"]) for r in ad_rows if r["creative_id"] == cid)
        c_ld = sum(int(r["attributed_leads"]) for r in ad_rows if r["creative_id"] == cid)
        c_gross = sum(int(r["amount_gross"]) for r in new_pays if r["creative_id"] == cid)
        c_payers = len({r["person_hmac"] for r in new_pays if r["creative_id"] == cid and int(r["amount_gross"]) > 0})
        c_net = c_gross / (1.0 + vat)
        creative_slices.append({
            "creative_id": cid,
            "spend_gross": c_sp,
            "recent_half_spend_share_pct": round(100.0 * c_sp_h2 / spend_second_half_total, 1),
            "ctr_pct": round(100.0 * c_cl / max(1, c_im), 2),
            "attributed_leads": c_ld,
            "unique_new_payers": c_payers,
            "net_cash": round(c_net, 2),
            "net_roas_pct": round(100.0 * c_net / max(1, c_sp), 1),
            "rpl_net": round(c_net / max(1, c_ld), 1),
        })

    # Temporal split (if changelog has a mid-window event date, split at latest mid-window changelog date, else midpoint)
    split_date = ad_dates[mid_idx]
    for ch in chlog_rows:
        if cohort_start < ch["date"] <= cohort_end:
            split_date = ch["date"]
    early_dates = {d for d in ad_dates if d < split_date}
    late_dates = {d for d in ad_dates if d >= split_date}
    sp_early = sum(int(r["spend_gross"]) for r in ad_rows if r["date"] in early_dates)
    sp_late = sum(int(r["spend_gross"]) for r in ad_rows if r["date"] in late_dates)
    # Match payments to early vs late via person_first_seen (cohort acquisition date!)
    gross_early = sum(int(r["amount_gross"]) for r in new_pays if r["person_first_seen"] in early_dates)
    gross_late = sum(int(r["amount_gross"]) for r in new_pays if r["person_first_seen"] in late_dates)
    net_early = gross_early / (1.0 + vat)
    net_late = gross_late / (1.0 + vat)

    corridor = bp["l2_corridor"]
    agg = base_report["aggregate_metric_passport"]

    # MM-04 Downstream Sales-SLA Bottleneck Bridge (op_quality_bridge)
    confirmed_orders_n = sum(1 for r in deal_rows if r["stage"] == "Confirmed")
    uncontacted_orders_n = sum(1 for r in deal_rows if "Uncontacted" in r["stage"])
    uncontacted_pipeline_gross = sum(int(r["deal_amount_gross"]) for r in deal_rows if "Uncontacted" in r["stage"])
    total_created_orders_n = confirmed_orders_n + uncontacted_orders_n
    sales_contact_rate_pct = (
        round(100.0 * confirmed_orders_n / total_created_orders_n, 1) if total_created_orders_n > 0 else 100.0
    )
    op_sla_bottleneck = uncontacted_orders_n >= 10 and sales_contact_rate_pct < 25.0

    # MM-05 Sub-MDE A/B Creative-Angle Noise Audit (empirical A/A noise ceiling = 1.64x, min 12 payers/arm)
    ab_split_active = any("ACTIVE_AB_ANGLE_SPLIT" in r.get("entry", "") for r in chlog_rows)
    arm_payers = {cs["creative_id"]: cs["unique_new_payers"] for cs in creative_slices}
    arm_roas = [cs["net_roas_pct"] for cs in creative_slices if cs["spend_gross"] > 0]
    roas_ratio = (
        round(max(arm_roas) / max(1.0, min(arm_roas)), 2) if len(arm_roas) >= 2 else 1.0
    )
    any_arm_above_target = any(r_val >= bp["scale_target_net_roas_pct"] for r_val in arm_roas)
    ab_underpowered = ab_split_active and (
        min(arm_payers.values(), default=0) < 12 or roas_ratio <= 1.64 or any_arm_above_target
    )

    return {
        "maturation_audit_mm06": {
            "cohort_span_days": cohort_span_days,
            "days_elapsed_since_cohort_start": days_since_cohort_start,
            "days_elapsed_since_cohort_end": days_since_cohort_end,
            "historical_median_lead_to_payment_days": bp["historical_median_lead_to_payment_days"],
            "historical_p75_lead_to_payment_days": bp["historical_p75_lead_to_payment_days"],
            "is_window_right_censored": days_since_cohort_start < bp["historical_p75_lead_to_payment_days"],
        },
        "creative_slices_mm02": creative_slices,
        "downstream_funnel_sla_audit_mm04": {
            "confirmed_orders_count": confirmed_orders_n,
            "uncontacted_created_orders_count": uncontacted_orders_n,
            "uncontacted_order_pipeline_gross": uncontacted_pipeline_gross,
            "sales_contact_rate_on_created_orders_pct": sales_contact_rate_pct,
            "op_sla_bottleneck_detected": op_sla_bottleneck,
        },
        "ab_noise_and_mde_audit_mm05": {
            "active_ab_split_detected": ab_split_active,
            "min_payers_per_arm_required": 12,
            "empirical_aa_noise_ceiling_ratio": 1.64,
            "observed_payers_by_arm": arm_payers,
            "observed_between_arm_roas_ratio": roas_ratio,
            "is_underpowered_or_within_aa_noise": ab_underpowered,
        },
        "temporal_subperiods_mm06": {
            "split_date": split_date,
            "period_before_split": {
                "spend_gross": sp_early,
                "net_cash": round(net_early, 2),
                "net_roas_pct": round(100.0 * net_early / max(1, sp_early), 1) if sp_early else None,
            },
            "period_from_split_onward": {
                "spend_gross": sp_late,
                "net_cash": round(net_late, 2),
                "net_roas_pct": round(100.0 * net_late / max(1, sp_late), 1) if sp_late else None,
            },
            "changelog_entries": chlog_rows,
        },
        "l2_corridor_audit_mm03": {
            "observed_attributed_leads": agg["total_attributed_leads"],
            "required_min_attributed_leads": corridor["min_attributed_leads"],
            "observed_unique_new_payers": agg["unique_new_payers"],
            "required_min_unique_new_payers": corridor["min_unique_new_payers"],
            "observed_max_single_payer_share_pct": max_single_payer_share_pct,
            "allowed_max_single_payer_share_pct": corridor["max_single_payer_revenue_share_pct"],
            "candidate_scale_up_step_pct": packet["candidate_scale_up_step_pct"],
            "allowed_max_scale_up_step_pct": corridor["max_scale_up_step_pct"],
        },
    }
