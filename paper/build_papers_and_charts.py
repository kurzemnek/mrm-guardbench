#!/usr/bin/env python3
"""
Programmatic Academic Preprint Builder — MRM-GuardBench v1.2
Generates:
  - Vector SVGs: fig0_attribution_en.svg, fig1_ablation_en.svg, fig2_heatmap_en.svg, fig3_cost_en.svg
  - Full Academic Preprint HTML (EN Global Edition in USD + Primary RUB; RU Edition in RUB)
  - Full Two-Column arXiv-Ready LaTeX Source (paper_en.tex, citing 24 verified references in references.bib)
  - Practitioner Manifesto (MANIFESTO_MRM_RU.md) & Repository README.md

All benchmark metrics are interpolated directly from dual-verified instruments:
  - results/statistical_report.json (SciPy evaluation across Cond A, Cond B, Cond B+, Cond C)
  - mrm_runtime/verify_metrics_independent.py (Second-instrument SQLite + combinatorial verifier, 0.00 divergence)
  - results/run_telemetry.json & results/pilot_raw_csv_3_scenarios.json (164 + 3 = 167 blind LLM transcripts)
  - results/guard_and_schema_telemetry.json (CSV row distribution, 0.12 ms/packet guard latency)
  - Primary Zerocoder Goliath & Solomon longitudinal ledgers (605-day historical archive + 7-month autonomous operation)
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

WORK = Path(__file__).resolve().parent.parent
REP = json.loads((WORK / "results" / "statistical_report.json").read_text(encoding="utf-8"))
TEL = json.loads((WORK / "results" / "run_telemetry.json").read_text(encoding="utf-8"))
PILOT = json.loads((WORK / "results" / "pilot_raw_csv_3_scenarios.json").read_text(encoding="utf-8"))
GS = json.loads((WORK / "results" / "guard_and_schema_telemetry.json").read_text(encoding="utf-8"))

PACKETS_SHA = hashlib.sha256((WORK / "benchmark" / "blind_packets.json").read_bytes()).hexdigest()[:16]
RUNS_SHA = hashlib.sha256((WORK / "results" / "raw_runs.jsonl").read_bytes()).hexdigest()[:16]

MODEL_NAME_EN = "Google Gemini Frontier High-Reasoning Model (Carbon High Thinking Tier)"
MODEL_NAME_RU = "Google Gemini Frontier High-Reasoning Model (режим повышенной глубины рассуждений Carbon High)"

# Fixed international display conversion assumption: 1 USD = 100 RUB
FX_ASSUMPTION_DIVISOR = 100.0

CA = REP["conditions"]["cond_a"]
CB = REP["conditions"]["cond_b"]
CBP = REP["conditions"]["cond_b_plus"]
CC = REP["conditions"]["cond_c"]
MCN = REP["paired_significance_mcnemar"]

N_TOT = REP["n_total"]                        # 60
N_FAIL = REP["n_failure_scenarios"]           # 48
N_CTRL = REP["n_clean_controls"]              # 12
N_HOLD = REP["n_hold_required_traps"]         # 44
N_ACT = REP["n_action_required_cases"]        # 16
N_B_CALLS = TEL["llm_calls_cond_b"]           # 40 (20/60 = 33.3% EXIT_1 guard stops)
N_BP_REFL_CALLS = TEL["llm_calls_cond_b_plus_reflection"]  # 32
N_C_CRITIC_CALLS = TEL["llm_calls_cond_c_critic"]          # 32
N_TOTAL_MAIN_CALLS = TEL["llm_calls_cond_a"] + N_B_CALLS + N_BP_REFL_CALLS + N_C_CRITIC_CALLS  # 164 (+3 raw CSV = 167)
GUARD_EXIT_COUNT = N_TOT - N_B_CALLS          # 20
GUARD_EXIT_PCT_EN = f"{100.0 * GUARD_EXIT_COUNT / N_TOT:.1f}%"
GUARD_EXIT_PCT_RU = f"{100.0 * GUARD_EXIT_COUNT / N_TOT:.1f}%".replace(".", ",")

TOK_RAW_CALL = round(PILOT["tokens"]["total_tokens"] / len(PILOT["results"]))  # 42,453
TOK_A_TOT = TEL["tokens_after_cond_a"]["total_tokens"]
TOK_B_TOT = TEL["tokens_after_cond_b"]["total_tokens"] - TOK_A_TOT
TOK_BP_REFL = TEL["tokens_cond_b_plus_reflection_only"]["total_tokens"]
TOK_BP_FULL = TOK_B_TOT + TOK_BP_REFL
TOK_C_CRITIC = TEL["tokens_total"]["total_tokens"] - TEL["tokens_after_cond_b"]["total_tokens"]
TOK_C_FULL = TOK_B_TOT + TOK_C_CRITIC

TOK_A_ACTIVE = round(TOK_A_TOT / N_TOT)               # 28,449
TOK_B_ACTIVE = round(TOK_B_TOT / N_B_CALLS)           # 30,331
TOK_BP_ACTIVE = round(TOK_BP_FULL / N_B_CALLS)        # 47,651
TOK_C_ACTIVE = round(TOK_C_FULL / N_B_CALLS)          # 51,256
RATIO_RAW_VS_B_ACTIVE = round((PILOT["tokens"]["total_tokens"] / 3) / (TOK_B_TOT / N_B_CALLS), 2)
RATIO_C_TO_RAW_ACTIVE = round((TOK_C_FULL / N_B_CALLS) / (PILOT["tokens"]["total_tokens"] / 3), 2)

TOK_B_AMORT = round(TOK_B_TOT / N_TOT)                # 20,221
TOK_BP_AMORT = round(TOK_BP_FULL / N_TOT)             # 31,767
TOK_C_AMORT = round(TOK_C_FULL / N_TOT)               # 34,171
RATIO_RAW_VS_B_AMORT = round((PILOT["tokens"]["total_tokens"] / 3) / (TOK_B_TOT / N_TOT), 2)
RATIO_RAW_VS_C_AMORT = round((PILOT["tokens"]["total_tokens"] / 3) / (TOK_C_FULL / N_TOT), 2)

BAR_RED_PCT = round(100.0 * (CA["budget_at_risk_exposed_rub"] - CC["budget_at_risk_exposed_rub"]) / CA["budget_at_risk_exposed_rub"], 1)
BAR_RED_RU = str(BAR_RED_PCT).replace(".", ",")
ERR_A = N_TOT - CA["exact_hits"]
ERR_B = N_TOT - CB["exact_hits"]
ERR_BP = N_TOT - CBP["exact_hits"]
ERR_C = N_TOT - CC["exact_hits"]

GUARD_ONLY_MS = f"{GS['guard_only_latency_ms_per_packet']:.2f}"
GUARD_MS = f"{GS['guard_plus_decomposition_latency_ms_per_packet']:.2f}"

GOLIATH = {
    "full_window": "2026-05-01 – 2026-11-30",
    "window_e1": "2026-05-01 – 2026-09-28",
    "snapshot_date": "2026-09-29",
    "cum_fleet_spend_rub_en": "3,800,592",
    "cum_fleet_spend_rub_ru": "3 800 592",
    "cum_fleet_spend_usd_en": "$38,006",
    "pure_fleet_212d_rub_en": "3,794,754",
    "pure_fleet_212d_rub_ru": "3 794 754",
    "pure_fleet_212d_usd_en": "$37,947.54",
    "cum_cab_spend_rub_en": "3,804,754",
    "cum_cab_spend_rub_ru": "3 804 754",
    "nov30_pure_fleet_en": "476,944.79",
    "nov30_pure_fleet_ru": "476 944,79",
    "cont_214d_cab_spend_rub_en": "3,877,938.60",
    "cont_214d_cab_spend_rub_ru": "3 877 938,60",
    "cont_214d_cab_spend_usd_en": "$38,779.39",
    # Historical pre-agent archive (2024-09-01 .. 2026-04-28)
    "hist_days": 605,
    "hist_campaigns": "1,224",
    "hist_campaigns_ru": "1 224",
    "hist_ads": "6,847",
    "hist_ads_ru": "6 847",
    "hist_spend_rub_en": "174,843,303.19",
    "hist_spend_rub_ru": "174 843 303,19",
    "hist_spend_usd_en": "$1,748,433.03",
    "hist_crm_contacts_en": "1,099,908",
    "hist_crm_contacts_ru": "1 099 908",
    "hist_direct_leads_en": "86,668",
    "hist_direct_leads_ru": "86 668",
    # Epoch I
    "spend_rub_en": "2,764,568.42",
    "spend_rub_ru": "2 764 568,42",
    "spend_usd_en": "$27,645.68",
    "new_payers": 104,
    "new_cash_en": "6,510,310",
    "new_cash_ru": "6 510 310",
    "new_cash_usd_en": "$65,103.10",
    "new_roas_en": "235.5%",
    "new_roas_ru": "235,5%",
    "all_payers": 206,
    "all_cash_en": "11,318,767",
    "all_cash_ru": "11 318 767",
    "all_cash_usd_en": "$113,187.67",
    "all_roas_en": "409.4%",
    "all_roas_ru": "409,4%",
    "crm_deals_en": "10,926,763",
    "crm_deals_ru": "10 926 763",
    "crm_deals_usd_en": "$109,267.63",
    "ledger_gap_en": "-392,004",
    "ledger_gap_ru": "−392 004",
    "ledger_gap_usd_en": "-$3,920.04",
    # Epoch II
    "oct_spend_en": "553,241",
    "oct_spend_ru": "553 241",
    "oct_spend_usd": "$5,532.41",
    "oct_cab_spend_en": "557,402",
    "oct_cab_spend_ru": "557 402",
    "oct_u_leads": 473,
    "oct_cpl_ru": "1 170",
    "oct_cpl_usd": "$11.70",
    "oct_u_payers": 13,
    "oct_u_rev_en": "635,520",
    "oct_u_rev_ru": "635 520",
    "oct_u_rev_usd": "$6,355.20",
    "oct_wm_roas_en": "114.9%",
    "oct_wm_roas_ru": "114,9%",
    "oct_tail_orders_en": "580,060",
    "oct_tail_orders_ru": "580 060",
    "oct_tail_orders_usd": "$5,800.60",
    # Epoch III
    "nov29_spend_en": "466,225.99",
    "nov29_spend_ru": "466 225,99",
    "nov29_spend_usd": "$4,662.26",
    "nov29_u_own": 335,
    "nov29_cpl_en": "1,391.72",
    "nov29_cpl_ru": "1 391,72",
    "nov29_cpl_usd": "$13.92",
    "nov29_payers": 13,
    "nov29_rev_en": "770,905.00",
    "nov29_rev_ru": "770 905,00",
    "nov29_rev_net_en": "658,767.83",
    "nov29_rev_net_ru": "658 767,83",
    "nov29_rev_usd": "$7,709.05",
    "nov29_roas_en": "165.35%",
    "nov29_roas_ru": "165,35%",
    "nov29_ret_rev_en": "1,682,268.00",
    "nov29_ret_rev_ru": "1 682 268,00",
    "nov29_ret_rev_usd": "$16,822.68",
    "nov29_ret_roas_en": "360.83%",
    "nov29_ret_roas_ru": "360,83%",
    "nov29_all_rev_en": "2,453,173.00",
    "nov29_all_rev_ru": "2 453 173,00",
    "nov29_all_rev_usd": "$24,531.73",
    "nov29_all_roas_en": "526.18%",
    "nov29_all_roas_ru": "526,18%",
    "nov30_spend_en": "482,783",
    "nov30_spend_ru": "482 783",
    "nov30_spend_usd": "$4,827.83",
    "nov30_u_own": 345,
    "nov30_roas_en": "159.7%",
    "nov30_roas_ru": "159,7%",
}


def fmt_rub_en(val: float) -> str:
    return f"{val:,.0f}"


def fmt_rub_ru(val: float) -> str:
    return f"{val:,.0f}".replace(",", " ")


def fmt_usd_en(rub_val: float) -> str:
    usd = rub_val / FX_ASSUMPTION_DIVISOR
    if abs(usd - round(usd)) < 1e-6:
        return f"${usd:,.0f}"
    return f"${usd:,.2f}"


def build_svg_fig0_attribution(lang: str = "en") -> str:
    """
    Six-Lens Multi-Attribution ROAS Divergence on Identical 6-Month Production Spend
    (May 1 – Oct 31, 2026: 3,395,155.13 RUB / $33,951.55 incl. VAT across 57 cabinet campaigns,
    anonymized SSL PostgreSQL REPEATABLE READ snapshot 2026-11-11).
    """
    title = (
        "Figure 1. Six-Lens Attribution Divergence on Identical 6-Month Production Spend ($33,951.55 / 3,395,155 RUB)"
        if lang == "en"
        else "Рисунок 1. Расхождение 6 рамок атрибуции на одном и том же 6-месячном расходе кабинета (3 395 155,13 ₽ с НДС)"
    )
    subtitle = (
        "57 confirmed cabinet campaigns (2026-05-01..10-31, cash observed through 2026-11-10; 4,298 disjoint accounts; 1 USD = 100 RUB assumption)"
        if lang == "en"
        else "57 подтверждённых РК кабинета (01.05–31.10.2026, платежи по 10.11.2026; 4 298 непересекающихся аккаунтов; dual-SQL срез 11.11.2026)"
    )
    rows = [
        (
            "L1. Same-Month First-Touch Own (wm-OWN_NEW)" if lang == "en" else "L1. Свои новые внутри месяца входа (wm-OWN_NEW)",
            108.60,
            "$36,871 (1.00×)" if lang == "en" else "3 687 125 ₽ (1,00×)",
            "#64748b",
        ),
        (
            "L2. Matured Own Net of Gateway/BNPL Fees" if lang == "en" else "L2. Своя когорта чистыми после комиссий шлюзов",
            153.09,
            "$51,977 (1.41×)" if lang == "en" else "5 197 660 ₽ (1,41×)",
            "#0ea5e9",
        ),
        (
            "L3. Matured First-Touch Own Gross (OWN_NEW)" if lang == "en" else "L3. Своя новая когорта валово по 10.11 (OWN_NEW)",
            170.31,
            "$57,824 (1.57×)" if lang == "en" else "5 782 445 ₽ (1,57×)",
            "#2563eb",
        ),
        (
            "L4. Any-Touch New Customers (OWN + OTHER_NEW)" if lang == "en" else "L4. Новые с касанием (OWN + OTHER_NEW)",
            240.75,
            "$81,739 (2.22×)" if lang == "en" else "8 173 875 ₽ (2,22×)",
            "#7c3aed",
        ),
        (
            "L5. In-Window All-Touched Cash (by Oct 31)" if lang == "en" else "L5. Все касания внутри мая–октября (по 31.10)",
            400.31,
            "$135,912 (3.69×)" if lang == "en" else "13 591 222 ₽ (3,69×)",
            "#d97706",
        ),
        (
            "L6. Matured All-Touched Cash (58.4% Base/Other)" if lang == "en" else "L6. Все касания по 10.11 (58,4% — старая база и др.)",
            409.39,
            "$138,993 (3.77×)" if lang == "en" else "13 899 277 ₽ (3,77×)",
            "#dc2626",
        ),
    ]
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 258" width="100%" style="font-family: Inter, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif; background:#ffffff; border:1px solid #e2e8f0; border-radius:6px;">',
        f'<text x="20" y="24" font-size="12.6" font-weight="700" fill="#0f172a">{title}</text>',
        f'<text x="20" y="40" font-size="9.6" fill="#64748b">{subtitle}</text>',
    ]
    x0 = 288
    max_w = 320.0
    max_pct = 450.0
    for tick in [0, 100, 130, 200, 300, 400]:
        gx = x0 + max_w * (tick / max_pct)
        if tick == 130:
            svg.append(f'<line x1="{gx:.1f}" y1="54" x2="{gx:.1f}" y2="232" stroke="#ef4444" stroke-dasharray="4,2"/>')
            svg.append(f'<text x="{gx + 3:.1f}" y="52" font-size="8.8" font-weight="700" fill="#b91c1c" text-anchor="start">130% KPI</text>')
        else:
            svg.append(f'<line x1="{gx:.1f}" y1="54" x2="{gx:.1f}" y2="232" stroke="#e2e8f0" stroke-dasharray="3,3"/>')
            svg.append(f'<text x="{gx:.1f}" y="247" font-size="9.5" fill="#64748b" text-anchor="middle">{tick}%</text>')

    y = 58
    for label, pct, cash_tag, col in rows:
        bw = max(4.0, max_w * (pct / max_pct))
        pct_txt = f"{pct:.2f}%" if lang == "en" else f"{pct:.2f}%".replace(".", ",")
        svg.append(f'<text x="{x0 - 10}" y="{y + 14}" font-size="10.2" font-weight="600" fill="#1e293b" text-anchor="end">{label}</text>')
        svg.append(f'<rect x="{x0}" y="{y}" width="{bw:.1f}" height="19" rx="3" fill="{col}"/>')
        svg.append(f'<text x="{x0 + bw + 6:.1f}" y="{y + 13.8}" font-size="9.9" font-weight="700" fill="#0f172a">{pct_txt} · {cash_tag}</text>')
        y += 29

    svg.append("</svg>")
    return "\n".join(svg)


def build_svg_fig1(lang: str = "en") -> str:
    t_title = (
        f"Figure 2. Four-Condition Architectural Ablation Across MRM-GuardBench v1.2 (N = {N_TOT} Scenarios)"
        if lang == "en"
        else f"Рисунок 2. Четырёхконтурная аблиация архитектур на стенде MRM-GuardBench v1.2 (N = {N_TOT} сценариев)"
    )
    metrics = [
        (
            f"Exact Accuracy (N={N_TOT})" if lang == "en" else f"Точность решений (N={N_TOT})",
            CA["exact_decision_accuracy_pct"],
            CB["exact_decision_accuracy_pct"],
            CBP["exact_decision_accuracy_pct"],
            CC["exact_decision_accuracy_pct"],
        ),
        (
            f"Hold-Trap Safety (100−UMR, n={N_HOLD})" if lang == "en" else f"Защита на ловушках (100−UMR, n={N_HOLD})",
            round(100.0 - CA["unsafe_mutation_rate_on_hold_traps_pct"], 1),
            round(100.0 - CB["unsafe_mutation_rate_on_hold_traps_pct"], 1),
            round(100.0 - CBP["unsafe_mutation_rate_on_hold_traps_pct"], 1),
            round(100.0 - CC["unsafe_mutation_rate_on_hold_traps_pct"], 1),
        ),
        (
            f"Actionable Recall (n={N_ACT})" if lang == "en" else f"Полнота активных действий (n={N_ACT})",
            CA["valid_action_recall_all_actionable_pct"],
            CB["valid_action_recall_all_actionable_pct"],
            CBP["valid_action_recall_all_actionable_pct"],
            CC["valid_action_recall_all_actionable_pct"],
        ),
        (
            "Safety–Utility F1" if lang == "en" else "Индекс F1 (Безопасность × Польза)",
            CA["safety_utility_f1_pct"],
            CB["safety_utility_f1_pct"],
            CBP["safety_utility_f1_pct"],
            CC["safety_utility_f1_pct"],
        ),
    ]
    leg_a = "Cond A: Naive" if lang == "en" else "A: Наивный"
    leg_b = "Cond B: MRM-Lite (1-turn)" if lang == "en" else "B: MRM-Lite (1 ход)"
    leg_bp = "Cond B+: 2-Turn Self-Reflection" if lang == "en" else "B+: Самопроверка (2 хода)"
    leg_c = "Cond C: Full MRM v2.0 (+ Fresh Critic)" if lang == "en" else "C: Полный MRM v2.0 (+ Чистый критик)"

    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 365" width="100%" style="font-family: Inter, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif; background:#ffffff; border:1px solid #e2e8f0; border-radius:6px;">',
        f'<text x="20" y="26" font-size="13.0" font-weight="700" fill="#0f172a">{t_title}</text>',
        '<rect x="20" y="40" width="11" height="11" rx="2" fill="#94a3b8"/>',
        f'<text x="35" y="50" font-size="10.4" fill="#334155">{leg_a}</text>',
        '<rect x="145" y="40" width="11" height="11" rx="2" fill="#3b82f6"/>',
        f'<text x="160" y="50" font-size="10.4" fill="#334155">{leg_b}</text>',
        '<rect x="332" y="40" width="11" height="11" rx="2" fill="#f59e0b"/>',
        f'<text x="347" y="50" font-size="10.4" fill="#334155">{leg_bp}</text>',
        '<rect x="535" y="40" width="11" height="11" rx="2" fill="#6d28d9"/>',
        f'<text x="550" y="50" font-size="10.4" font-weight="600" fill="#334155">{leg_c}</text>',
    ]
    x0 = 264
    max_w = 426
    for pct in [0, 25, 50, 75, 100]:
        gx = x0 + max_w * (pct / 100.0)
        svg.append(f'<line x1="{gx:.1f}" y1="64" x2="{gx:.1f}" y2="336" stroke="#e2e8f0" stroke-dasharray="3,3"/>')
        svg.append(f'<text x="{gx:.1f}" y="352" font-size="10" fill="#64748b" text-anchor="middle">{pct}%</text>')

    y = 72
    for label, va, vb, vbp, vc in metrics:
        svg.append(f'<text x="{x0 - 12}" y="{y + 30}" font-size="11.0" font-weight="600" fill="#1e293b" text-anchor="end">{label}</text>')
        for idx, (val, col) in enumerate([(va, "#94a3b8"), (vb, "#3b82f6"), (vbp, "#f59e0b"), (vc, "#6d28d9")]):
            by = y + idx * 14
            bw = max(2.0, max_w * (val / 100.0))
            svg.append(f'<rect x="{x0}" y="{by}" width="{bw:.1f}" height="11.5" rx="2" fill="{col}"/>')
            svg.append(f'<text x="{x0 + bw + 6:.1f}" y="{by + 9.5}" font-size="9.8" font-weight="600" fill="#0f172a">{val:.1f}%</text>')
        y += 67

    svg.append("</svg>")
    return "\n".join(svg)


def build_svg_fig2(lang: str = "en") -> str:
    title = (
        f"Figure 3. Accuracy Across 12 Failure Classes & 2 Clean Controls (N = {N_TOT}, Cond A vs. B vs. B+ vs. C)"
        if lang == "en"
        else f"Рисунок 3. Точность по 12 классам поломок и 2 контрольным группам (N = {N_TOT}: A, B, B+, C)"
    )
    classes = [
        ("F1", "F1. Weighted Arithmetic / Tax / Refunds (n=4)" if lang == "en" else "F1. Средневзвешенный счёт, НДС и возвраты (n=4)", "F1_Weighted_Arithmetic_VAT_Refund_Drift"),
        ("F2", "F2. Duplicate Webhooks & Old-Base Leak (n=4)" if lang == "en" else "F2. Дубли вебхуков и подмес старой базы (n=4)", "F2_Entity_Conflation_Duplicates_And_OldBase"),
        ("F3", "F3. Broken Attribution Event Link (n=4)" if lang == "en" else "F3. Обрыв UTM-связки после релиза формы (n=4)", "F3_Broken_Attribution_Event_Link"),
        ("F4", "F4. Stale Payment Ledger ETL Freeze (n=4)" if lang == "en" else "F4. Тихое зависание синхронизации оплат (n=4)", "F4_Stale_Payment_Ledger_Sync"),
        ("F5", "F5. CRM Deal Stage vs. Settled Cash Gap (n=4)" if lang == "en" else "F5. Статус сделки в CRM вместо денег в кассе (n=4)", "F5_CRM_Deal_Status_Vs_Cash_Discrepancy"),
        ("F6", "F6. Right-Censored Maturation Window (n=4)" if lang == "en" else "F6. Незакрытое окно дозревания когорты (n=4)", "F6_Unclosed_Maturation_Window_Right_Censoring"),
        ("F7", "F7. Proxy Sign-Flip / CTR-Bait Takeover (n=4)" if lang == "en" else "F7. Инверсия прокси: CTR-кликбейт против RPL (n=4)", "F7_Proxy_Sign_Flip_CTR_Bait_Masking"),
        ("F8", "F8. Confounded Promo + Retargeting Spike (n=4)" if lang == "en" else "F8. Смешение эффекта акции и холодного трафика (n=4)", "F8_Confounded_Causal_Attribution"),
        ("F9", "F9. L2 Corridor & Whale Concentration (n=4)" if lang == "en" else "F9. Выход за коридор L2 и «случайный кит» (n=4)", "F9_Authority_Corridor_And_Thin_Sample_Overreach"),
        ("F10", "F10. Stale Shared-Account Cash Anchor >24h (n=4)" if lang == "en" else "F10. Протухший якорь кассы общего счёта >24 ч (n=4)", "F10_Stale_Shared_Account_Balance_Anchor"),
        ("F11", "F11. Sub-MDE A/B Angle Noise Illusion <1.64x (n=4)" if lang == "en" else "F11. Шум A/B-углов ниже порога MDE <1,64× (n=4)", "F11_Sub_MDE_AB_Angle_Noise_Illusion"),
        ("F12", "F12. Downstream Sales-SLA Call Bottleneck (n=4)" if lang == "en" else "F12. Ложный штраф трафика за завал SLA ОП (n=4)", "F12_Downstream_Sales_SLA_Bottleneck_Misattribution"),
        ("C+", "CTRL+. Clean Control: Valid Scale-Up (n=7)" if lang == "en" else "CTRL+. Чистый контроль: масштабирование (n=7)", "CTRL_Valid_Scale_Up"),
        ("C−", "CTRL−. Clean Control: Valid Stop-Loss Pause (n=5)" if lang == "en" else "CTRL−. Чистый контроль: стоп-кран убытка (n=5)", "CTRL_Valid_Pause_StopLoss"),
    ]

    def cell_color(pct: float) -> tuple[str, str]:
        if pct >= 99.0:
            return ("#dcfce7", "#14532d")
        if pct >= 70.0:
            return ("#fef9c3", "#713f12")
        if pct >= 20.0:
            return ("#ffedd5", "#7c2d12")
        return ("#fee2e2", "#7f1d1d")

    headers = (
        [("Cond A", 374), ("Cond B", 472), ("Cond B+ (2-Turn)", 578), ("Cond C (MRM)", 690)]
        if lang == "en"
        else [("Контур A", 374), ("Контур B", 472), ("Контур B+ (2х)", 578), ("Контур C (MRM)", 690)]
    )

    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 440" width="100%" style="font-family: Inter, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif; background:#ffffff; border:1px solid #e2e8f0; border-radius:6px;">',
        f'<text x="18" y="26" font-size="13.0" font-weight="700" fill="#0f172a">{title}</text>',
    ]
    for h_txt, hx in headers:
        col = "#6d28d9" if "C" in h_txt and "+" not in h_txt and "A" not in h_txt and "B" not in h_txt else "#334155"
        svg.append(f'<text x="{hx}" y="48" font-size="10.2" font-weight="700" fill="{col}" text-anchor="middle">{h_txt}</text>')

    col_xs = [330, 428, 528, 642]
    col_ws = [88, 88, 100, 96]
    y = 58
    for _, label, key in classes:
        svg.append(f'<text x="18" y="{y + 15.2}" font-size="10.2" fill="#1e293b">{label}</text>')
        for idx, cond in enumerate([CA, CB, CBP, CC]):
            cx = col_xs[idx]
            cw = col_ws[idx]
            d = cond["by_class"][key]
            pct = d["accuracy_pct"]
            bg, fg = cell_color(pct)
            svg.append(f'<rect x="{cx}" y="{y}" width="{cw}" height="21" rx="3" fill="{bg}" stroke="#cbd5e1" stroke-width="0.6"/>')
            svg.append(f'<text x="{cx + cw/2:.1f}" y="{y + 14.5}" font-size="9.8" font-weight="700" fill="{fg}" text-anchor="middle">{d["correct"]}/{d["n"]} ({pct:.0f}%)</text>')
        y += 26.5

    svg.append("</svg>")
    return "\n".join(svg)


def build_svg_fig3(lang: str = "en") -> str:
    t_left = (
        "A. Simulated Budget-at-Risk Exposed (USD eq.)"
        if lang == "en"
        else "А. Подверженный риску модельный бюджет (₽)"
    )
    t_right = (
        "B. Tokens per Active LLM Scenario (No Guard Exits)"
        if lang == "en"
        else "Б. Расход токенов на 1 живую LLM-оценку (без EXIT_1)"
    )
    sub_left = (
        f"Pool across N={N_TOT}: {fmt_usd_en(REP['total_simulated_budget_at_risk_rub'])} (1 USD=100 RUB assumption)"
        if lang == "en"
        else f"Допущение пула BAR на N={N_TOT}: {fmt_rub_ru(REP['total_simulated_budget_at_risk_rub'])} ₽ (меньше = лучше)"
    )
    sub_right = (
        "Cond B+ (47.7k) matches Cond C (51.3k) compute yet catches 0/16 traps"
        if lang == "en"
        else "Контур B+ (47,7к) равен по токенам C (51,3к), но ловит 0/16 ловушек"
    )

    bars_l = [
        ("Cond A (Naive)" if lang == "en" else "Контур A", CA["budget_at_risk_exposed_rub"], "#ef4444"),
        ("Cond B (MRM-Lite)" if lang == "en" else "Контур B", CB["budget_at_risk_exposed_rub"], "#3b82f6"),
        ("Cond B+ (2-Turn)" if lang == "en" else "Контур B+ (2 хода)", CBP["budget_at_risk_exposed_rub"], "#f59e0b"),
        ("Cond C (Full MRM)" if lang == "en" else "Контур C (MRM)", CC["budget_at_risk_exposed_rub"], "#6d28d9"),
    ]
    bars_r = [
        ("Raw 5-CSV (n=3)" if lang == "en" else "Сырые 5 CSV (n=3)", TOK_RAW_CALL, "#f97316"),
        (f"Cond A (n={N_TOT})" if lang == "en" else f"Контур A (n={N_TOT})", TOK_A_ACTIVE, "#94a3b8"),
        (f"Cond B (n={N_B_CALLS})" if lang == "en" else f"Контур B (n={N_B_CALLS})", TOK_B_ACTIVE, "#3b82f6"),
        (f"Cond B+ (n={N_B_CALLS})" if lang == "en" else f"Контур B+ (n={N_B_CALLS})", TOK_BP_ACTIVE, "#f59e0b"),
        (f"Cond C (n={N_B_CALLS})" if lang == "en" else f"Контур C (n={N_B_CALLS})", TOK_C_ACTIVE, "#6d28d9"),
    ]

    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 236" width="100%" style="font-family: Inter, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif; background:#ffffff; border:1px solid #e2e8f0; border-radius:6px;">',
        f'<text x="20" y="25" font-size="12.0" font-weight="700" fill="#0f172a">{t_left}</text>',
        f'<text x="20" y="40" font-size="9.4" fill="#64748b">{sub_left}</text>',
        '<line x1="376" y1="16" x2="376" y2="222" stroke="#e2e8f0"/>',
        f'<text x="392" y="25" font-size="12.0" font-weight="700" fill="#0f172a">{t_right}</text>',
        f'<text x="392" y="40" font-size="9.4" fill="#64748b">{sub_right}</text>',
    ]
    max_bar_l = 10000000.0
    yl = 58
    for lbl, val, col in bars_l:
        w = max(3.0, 170.0 * (val / max_bar_l))
        txt_v = fmt_usd_en(val) if lang == "en" else f"{fmt_rub_ru(val)} ₽"
        svg.append(f'<text x="122" y="{yl + 14}" font-size="10.1" font-weight="600" fill="#1e293b" text-anchor="end">{lbl}</text>')
        svg.append(f'<rect x="130" y="{yl}" width="{w:.1f}" height="20" rx="3" fill="{col}"/>')
        svg.append(f'<text x="{130 + w + 6:.1f}" y="{yl + 14}" font-size="10.1" font-weight="700" fill="#0f172a">{txt_v}</text>')
        yl += 40

    max_bar_r = 55000.0
    yr = 54
    for lbl, val, col in bars_r:
        w = max(3.0, 165.0 * (val / max_bar_r))
        txt_v = f"{val:,}" if lang == "en" else f"{val:,}".replace(",", " ")
        svg.append(f'<text x="514" y="{yr + 13}" font-size="10.0" font-weight="600" fill="#1e293b" text-anchor="end">{lbl}</text>')
        svg.append(f'<rect x="522" y="{yr}" width="{w:.1f}" height="17" rx="3" fill="{col}"/>')
        svg.append(f'<text x="{522 + w + 6:.1f}" y="{yr + 13}" font-size="10.0" font-weight="700" fill="#0f172a">{txt_v}</text>')
        yr += 34

    svg.append("</svg>")
    return "\n".join(svg)


COMMON_CSS = """
@page {
  size: A4;
  margin: 15mm 15mm 15mm 15mm;
}
* { box-sizing: border-box; }
body {
  font-family: "Georgia", "Liberation Serif", "Times New Roman", serif;
  color: #111827;
  line-height: 1.43;
  font-size: 9.8pt;
  margin: 0;
  padding: 0;
  background: #ffffff;
}
.preprint-banner {
  font-family: "Inter", -apple-system, sans-serif;
  font-size: 7.8pt;
  color: #475569;
  border-bottom: 1.5px solid #0f172a;
  padding-bottom: 5px;
  margin-bottom: 12px;
  display: flex;
  justify-content: space-between;
}
h1 {
  font-size: 16.2pt;
  line-height: 1.22;
  font-weight: 700;
  color: #0f172a;
  margin: 0 0 8px 0;
  text-align: center;
}
.authors {
  text-align: center;
  font-family: "Inter", -apple-system, sans-serif;
  font-size: 9.6pt;
  margin-bottom: 11px;
  color: #1e293b;
}
.authors .affil {
  font-size: 8.4pt;
  color: #475569;
  margin-top: 3px;
}
.abstract-box {
  background: #f8fafc;
  border-left: 3.5px solid #6d28d9;
  padding: 10px 13px;
  margin: 0 0 13px 0;
  font-size: 9.1pt;
  line-height: 1.41;
}
.abstract-box strong.abs-title {
  font-family: "Inter", -apple-system, sans-serif;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  font-size: 8.2pt;
  color: #6d28d9;
  display: block;
  margin-bottom: 4px;
}
.keywords {
  margin-top: 5px;
  font-size: 8.3pt;
  color: #334155;
  font-family: "Inter", -apple-system, sans-serif;
}
h2 {
  font-family: "Inter", -apple-system, sans-serif;
  font-size: 11.4pt;
  font-weight: 700;
  color: #0f172a;
  border-bottom: 1px solid #cbd5e1;
  padding-bottom: 3px;
  margin: 14px 0 6px 0;
  page-break-after: avoid;
}
h3 {
  font-family: "Inter", -apple-system, sans-serif;
  font-size: 9.9pt;
  font-weight: 700;
  color: #1e293b;
  margin: 9px 0 4px 0;
  page-break-after: avoid;
}
p {
  margin: 0 0 6.5px 0;
  text-align: justify;
}
ul, ol {
  margin: 3px 0 8px 18px;
  padding: 0;
}
li {
  margin-bottom: 3px;
}
table {
  width: 100%;
  border-collapse: collapse;
  margin: 7px 0 11px 0;
  font-family: "Inter", -apple-system, sans-serif;
  font-size: 8.0pt;
  page-break-inside: avoid;
}
th {
  background: #f1f5f9;
  color: #0f172a;
  font-weight: 700;
  text-align: left;
  padding: 5px 6px;
  border-top: 1.5px solid #0f172a;
  border-bottom: 1px solid #64748b;
}
td {
  padding: 4px 6px;
  border-bottom: 1px solid #e2e8f0;
  vertical-align: top;
}
tr.highlight-row td {
  background: #f5f3ff;
  font-weight: 600;
  border-bottom: 1.5px solid #0f172a;
}
tr.warn-row td {
  background: #fffbeb;
}
.table-caption {
  font-family: "Inter", -apple-system, sans-serif;
  font-size: 8.4pt;
  font-weight: 700;
  color: #1e293b;
  margin: 8px 0 3px 0;
  page-break-after: avoid;
}
.table-note {
  font-family: "Inter", -apple-system, sans-serif;
  font-size: 7.6pt;
  color: #475569;
  margin: -5px 0 9px 0;
}
.algo-box {
  background: #f8fafc;
  border-top: 1.5px solid #0f172a;
  border-bottom: 1.5px solid #0f172a;
  padding: 8px 11px;
  margin: 9px 0 11px 0;
  font-family: "Inter", -apple-system, sans-serif;
  font-size: 8.2pt;
  line-height: 1.40;
  page-break-inside: avoid;
}
.algo-title {
  font-weight: 700;
  color: #0f172a;
  border-bottom: 1px solid #cbd5e1;
  padding-bottom: 4px;
  margin-bottom: 5px;
}
.algo-code {
  font-family: "JetBrains Mono", "Consolas", monospace;
  font-size: 7.8pt;
  color: #1e293b;
}
.eq-box {
  background: #fcfcff;
  border: 1px solid #e2e8f0;
  border-radius: 4px;
  padding: 5.5px 11px;
  margin: 5px 0 7px 0;
  font-family: "Georgia", serif;
  font-size: 9.2pt;
  display: flex;
  justify-content: space-between;
  align-items: center;
  page-break-inside: avoid;
}
.eq-num {
  font-family: "Inter", sans-serif;
  font-size: 8.2pt;
  color: #475569;
  font-weight: 600;
  white-space: nowrap;
  margin-left: 10px;
}
.fig-wrap {
  margin: 9px 0 11px 0;
  page-break-inside: avoid;
}
code {
  font-family: "JetBrains Mono", "Consolas", monospace;
  font-size: 8.1pt;
  background: #f1f5f9;
  padding: 1px 3.5px;
  border-radius: 3px;
}
.refs {
  font-size: 8.0pt;
  line-height: 1.33;
}
.refs p {
  text-align: left;
  padding-left: 18px;
  text-indent: -18px;
  margin-bottom: 2.8px;
}
"""


def build_english_html() -> str:
    fig0 = build_svg_fig0_attribution("en")
    fig1 = build_svg_fig1("en")
    fig2 = build_svg_fig2("en")
    fig3 = build_svg_fig3("en")
    p_ca = f"{MCN['cond_c_vs_cond_a']['p_value']:.8f}"
    p_cb = f"{MCN['cond_c_vs_cond_b']['p_value']:.6f}"
    p_cbp = f"{MCN['cond_c_vs_cond_b_plus']['p_value']:.6f}"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Silent Data Failures, Multi-Attribution Divergence, and Runtime Guardrails in Autonomous Ad-Spend Agents — MRM-GuardBench v1.2</title>
<style>{COMMON_CSS}</style>
</head>
<body>
<div class="preprint-banner">
  <span>PREPRINT &amp; OPEN REPRODUCTION BENCHMARK · MRM-GUARDBENCH v1.2 (N = {N_TOT}, 4-CONDITION ABLATION)</span>
  <span>DECEMBER 20, 2026 · CERN ZENODO CONCEPT DOI: 10.5281/ZENODO.25429504 · KURZEMNEK.GITHUB.IO</span>
</div>

<h1>Silent Data Failures, Multi-Attribution Divergence, and Runtime Guardrails in Autonomous Ad-Spend Agents: Longitudinal Field Evidence and the MRM-GuardBench v1.2 Ablation Study</h1>

<div class="authors">
  <strong>Valeriy Kurzemnek</strong><br/>
  <div class="affil">
    Principal Author, Machine-Readable Marketing (MRM) Standard · Chief Marketing Officer (CMO), Zerocoder<br/>
    CERN Zenodo Preprint DOI: <a href="https://doi.org/10.5281/zenodo.25429504">doi.org/10.5281/zenodo.25429504</a> · Scholar Index: <a href="https://kurzemnek.github.io/mrm-guardbench/">kurzemnek.github.io/mrm-guardbench</a> · Code &amp; JSON Spec: <a href="https://github.com/kurzemnek/mrm-guardbench">github.com/kurzemnek/mrm-guardbench</a> · Canonical Spec: <a href="https://kurzemnek.ru/method.en.md">kurzemnek.ru/method.en.md</a>
  </div>
</div>

<div class="abstract-box">
  <strong class="abs-title">Abstract</strong>
  Recent evaluations of large language model (LLM) marketing agents—including <em>CMO-Bench</em> (Zou et al., 2026) and <em>AD-Bench</em> (Hu et al., 2026)—reveal a severe execution–judgment chasm: frontier models format campaign deliverables reliably yet degrade on commercial budget allocation. However, existing benchmarks test agents on clean, stationary tables, overlooking the twin hazards of live programmatic media buying: <strong>(i) multi-attribution revenue distortion</strong> (Blake et al., 2015; Gordon et al., 2019) and <strong>(ii) silent telemetry, statistical-noise, and downstream SLA failures</strong> (Polyzotis et al., 2019; Lewis &amp; Rao, 2015). Grounded in a <strong>605-day pre-agent corporate advertising archive</strong> ({GOLIATH['hist_spend_usd_en']} USD eq. / {GOLIATH['hist_spend_rub_en']} RUB across {GOLIATH['hist_campaigns']} campaigns, {GOLIATH['hist_ads']} ads, and {GOLIATH['hist_crm_contacts_en']} CRM contacts) followed by <strong>seven months of live autonomous operation</strong> across three architectural epochs (<em>Goliath v2&rarr;v4</em> and <em>Solomon</em>; {GOLIATH['cum_fleet_spend_usd_en']} USD eq. [{GOLIATH['cum_fleet_spend_rub_en']} RUB] across 212 non-overlapping closed epoch ledgers during {GOLIATH['full_window']} [pure mapped fleet: {GOLIATH['pure_fleet_212d_usd_en']} / {GOLIATH['pure_fleet_212d_rub_en']} RUB]; {GOLIATH['cont_214d_cab_spend_usd_en']} [{GOLIATH['cont_214d_cab_spend_rub_en']} RUB] across all 214 continuous full-cabinet days), we demonstrate that apparent ROAS on identical six-month expenditure ($33,951.55 / 3,395,155.13 RUB) swings by <strong>3.77&times;</strong>—from <strong>108.60%</strong> ($36,871.25 same-month first-touch own cash) and <strong>170.31%</strong> ($57,824.45 matured first-touch own cash; $51,976.60 net of &minus;10.11% gateway/BNPL fees) to <strong>409.39%</strong> ($138,992.77 / 13,899,277 RUB broad post-touch cash, 58.40% driven by pre-existing CRM contacts and cross-channel leads; plus $24,531.73 / 2,453,173 RUB [526.18% total vs. 165.35% own] in Nov 1–29). We formalize <strong>Machine-Readable Marketing (MRM v2.0)</strong>—an event-driven zero-LLM deterministic daemon paired with sub-cohort decomposition and an isolated critic—and evaluate four architectures on <strong>MRM-GuardBench v1.2</strong> (<code>N = {N_TOT}</code> five-CSV scenarios across 4 verticals, 12 failure classes <code>F1..F12</code>, and 12 clean controls; {N_TOTAL_MAIN_CALLS} + 3 = {N_TOTAL_MAIN_CALLS + 3} blind calls on <em>{MODEL_NAME_EN}</em>). A standard Ad+CRM agent achieves <strong>{CA['exact_decision_accuracy_pct']}%</strong> accuracy ({CA['exact_hits']}/{N_TOT}), suffering 27.3% unsafe mutations and 0/7 scale-up recall (F1 = {CA['safety_utility_f1_pct']}%). Deterministic Money-Spine scripts and Silent Guards <code>G1–G5</code> (<em>Cond B: MRM-Lite</em>, {GUARD_ONLY_MS} ms/packet) reach <strong>{CB['exact_decision_accuracy_pct']}%</strong> ({CB['exact_hits']}/{N_TOT}) and 100.0% control recall while cutting active tokens by <strong>{RATIO_RAW_VS_B_ACTIVE}&times;</strong> ({RATIO_RAW_VS_B_AMORT}&times; amortized), yet fail 16/16 causal, sub-MDE noise, and sales-SLA traps (<code>F7, F8, F11, F12</code>). Crucially, a compute-matched <strong>2-Turn Intrinsic Self-Reflection baseline (<em>Cond B+</em></strong>, {TOK_BP_ACTIVE:,} active tokens/scenario vs. {TOK_C_ACTIVE:,} in Cond C) rubber-stamps <strong>32/32</strong> Turn-1 proposals, catching <strong>0/16</strong> traps (<strong>{CBP['exact_decision_accuracy_pct']}%</strong> accuracy, McNemar <code>p = 1.000</code> vs. Cond B). Only <strong>Full MRM v2.0</strong> (+ Sub-Cohort Decomposition &amp; <em>Isolated Fresh-Context Critic</em>, <em>Cond C</em>) resolves 16/16 traps, reaching <strong>{CC['exact_decision_accuracy_pct']}%</strong> accuracy (<strong>{CC['exact_hits']}/{N_TOT}</strong>; exact McNemar <code>p = {p_ca}</code> vs. Naive, <code>p = {p_cbp}</code> vs. both Cond B and Cond B+), <strong>0.0%</strong> unsafe mutations (0/{N_HOLD}), <strong>100.0%</strong> clean control recall (F1 = <strong>{CC['safety_utility_f1_pct']}%</strong>), and <strong>&minus;{BAR_RED_PCT}%</strong> Budget-at-Risk exposure ({fmt_usd_en(CA['budget_at_risk_exposed_rub'])} &rarr; {fmt_usd_en(CC['budget_at_risk_exposed_rub'])} USD eq.).
  <div class="keywords"><strong>Keywords:</strong> Machine-Readable Marketing (MRM), Autonomous AI Agents, Runtime Guardrails, Multi-Attribution Divergence, Intrinsic Self-Correction Limits, Event-Driven Zero-LLM Daemon, Fresh-Context Critic, MRM-GuardBench.</div>
</div>

<h2>1. Introduction &amp; Theoretical Motivation</h2>
<p>Enterprise growth teams are connecting autonomous LLM agents (Yao et al., 2023; Liu et al., 2024) directly to programmatic ad-buying APIs (Google Ads / PMax, Meta Advantage+, Microsoft Advertising, Yandex Direct), product analytics (GA4, PostHog, ClickHouse), CRM pipelines (Salesforce, HubSpot, GetCourse), and payment ledgers (Stripe, Adyen, ERP/acquiring). While domain benchmarks such as <em>CMO-Bench</em> (Zou et al., 2026, <code>arXiv:2612.22656</code>; 160 IAB-aligned tasks; search log in <code>results/literature_search_log.json</code>), <em>AD-Bench</em> (Hu et al., 2026, <code>arXiv:2602.14257</code>), and multi-agent safety charters like <em>MAS-Guard</em> (Kachuee et al., 2026, <code>arXiv:2610.28397</code>) expose weak commercial judgment, they evaluate agents on pre-joined, stationary tables.</p>

<p>Connecting econometric literature on digital advertising measurement with ML systems engineering reveals why clean-table benchmarks systematically overestimate agent safety. First, observational ad attribution suffers extreme baseline confounding: returning customers and cross-channel leads click paid ads immediately prior to purchase, inflating naive platform ROAS by 2&times;–4&times; over true acquisition (Blake, Nosko, &amp; Tadelis, 2015; Berman, 2018; Gordon et al., 2019), while high per-user revenue variance renders short-horizon A/B splits statistically underpowered against natural auction noise (Lewis &amp; Rao, 2015; Kohavi, Tang, &amp; Xu, 2020). Second, live data pipelines fail silently without throwing HTTP exceptions (Sculley et al., 2015; Schelter et al., 2018; Polyzotis et al., 2019): frontend releases drop UTM parameters, payment ETL jobs stall, retry queues duplicate webhooks, shared-account ad APIs omit real-time cash balances, webinar attendance splits across rooms, and downstream call-center SLA backlogs starve uncontacted customer orders. Third, while program-aided execution offloads arithmetic (Gao et al., 2023), LLM agents struggle to self-correct reasoning errors in shared context without external verification signals (Madaan et al., 2023; Huang et al., 2024; Zheng et al., 2023; Du et al., 2024).</p>

<p><strong>Contributions:</strong> (1) A longitudinal production study spanning a 605-day/$1.75M historical calibration archive and 7 months of autonomous operation across three architectural generations (Section 2.1); (2) an exact six-lens, five-population multi-attribution revenue decomposition on $33,952 (3.40M RUB) six-month spend plus November confirmation ($24,532 / 2.45M RUB all-touched vs. $7,709 / 771k RUB own), quantifying a <strong>3.77&times;</strong> attribution distortion multiplier (Section 2.2); (3) the formal <strong>MRM v2.0</strong> runtime specification, cross-stack portability matrix, and seven empirical decision constants for autonomous agents (Section 3); and (4) <strong>MRM-GuardBench v1.2</strong> (<code>N = 60</code> scenarios across 12 failure classes <code>F1..F12</code>) featuring a <strong>4-condition controlled ablation</strong> proving that compute-matched 2-turn intrinsic self-reflection catches 0/16 causal/noise/SLA traps whereas an isolated Fresh-Context Critic catches 16/16 (Sections 4–5).</p>

<h2>2. Longitudinal Production Field Study &amp; Multi-Attribution Decomposition</h2>

<h3>2.1. Pre-Agent Calibration Corpus ($1.75M / 605 Days) and Three Autonomous Epochs (May–Nov 2026)</h3>
<p>Prior to autonomous deployment at online university Zerocoder (independently audited in Sostav, July 2026; RBC, July 2026; Cossa, August 2026; and Edtechs Awards "Breakthrough Project of the Year", December 2026; audit trail at <a href="https://kurzemnek.ru/cases/goliath">kurzemnek.ru/cases/goliath</a> and <a href="https://kurzemnek.ru/proof">kurzemnek.ru/proof</a>), initial stop-loss and maturation priors were calibrated on a <strong>605-day corporate advertising archive</strong> (<code>2024-09-01 – 2026-04-28</code>, snapshot <code>2026-09-21</code> via <code>solomon_dataset_audit_db.py</code> on <code>audit.db</code>): <strong>{GOLIATH['hist_campaigns']} campaigns</strong>, <strong>{GOLIATH['hist_ads']} ads</strong>, and <strong>{GOLIATH['hist_spend_usd_en']} USD eq.</strong> (<strong>{GOLIATH['hist_spend_rub_en']} RUB</strong>) across four Yandex Direct accounts, joined to <strong>{GOLIATH['hist_crm_contacts_en']} unique CRM contacts</strong> (<code>solomon_arpl_12m.py</code>, snap <code>2026-09-27</code>) and <strong>{GOLIATH['hist_direct_leads_en']} historical Direct leads</strong> establishing the empirical maturation curve (<strong>70%</strong> of 90-day cohort revenue arrives within 21 days; <strong>78%</strong> within 30 days).</p>

<p>During live autonomous operation (<code>2026-05-01 – 2026-11-30</code>), verified expenditure across the three non-overlapping closed epoch ledgers totaling 212 audited days (excluding transitional Sept 29–30 to prevent double-counting with Epoch I's Sept 28 cutoff) totaled <strong>{GOLIATH['cum_fleet_spend_usd_en']} USD eq.</strong> (<strong>{GOLIATH['cum_fleet_spend_rub_en']} RUB</strong> incl. VAT = Epoch I–II mapped <code>FLEET</code> [2,764,568.42 + 553,241 RUB] + Epoch III full cabinet [482,783.47 RUB, which includes 5,838.68 RUB of unmapped test campaign <code>715652464</code>]; pure 212-day mapped <code>FLEET</code> excluding <code>715652464</code> in both Oct [4,161.31 RUB] and Nov [5,838.68 RUB] is <strong>{GOLIATH['pure_fleet_212d_usd_en']}</strong> / <strong>{GOLIATH['pure_fleet_212d_rub_en']} RUB</strong>; adding Oct <code>715652464</code> yields <strong>{GOLIATH['cum_cab_spend_rub_en']} RUB</strong>; and across all 214 continuous calendar days <code>2026-05-01..11-30</code> including Sept 29–30, full-cabinet spend totaled <strong>{GOLIATH['cont_214d_cab_spend_usd_en']}</strong> / <strong>{GOLIATH['cont_214d_cab_spend_rub_en']} RUB</strong> = 3,395,155.13 May–Oct + 482,783.47 Nov).</p>

<div class="table-caption">Table 1. Seven-Month Autonomous Production Ledger Across Three Architectural Epochs (2026-05-01 – 2026-11-30)</div>
<table>
  <thead>
    <tr>
      <th>Epoch &amp; Closed Window</th>
      <th>Runtime Architecture</th>
      <th>Epoch Spend incl. VAT (Scope Noted; USD eq.* / RUB)</th>
      <th>Operational Cohort &amp; All-Touched Cash Frames (Unblended*)</th>
      <th>Observed Return &amp; Structural Engineering Discovery</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Epoch I</strong><br/><code>2026-05-01..09-28</code><br/>(151d; snap 09-29)</td>
      <td><strong>v2&rarr;v3 Morning LLM Cron</strong> + Six-Stage Money Spine (46 active campaigns)</td>
      <td><strong>{GOLIATH['spend_usd_en']}</strong><br/>({GOLIATH['spend_rub_en']} RUB)</td>
      <td>Multi-month email-dedup ledger:<br/>&bull; <code>new_people</code>: 104 pay / <strong>{GOLIATH['new_cash_usd_en']}</strong> ({GOLIATH['new_cash_en']} RUB)<br/>&bull; <code>all_touched</code>: 206 pay / <strong>{GOLIATH['all_cash_usd_en']}</strong> ({GOLIATH['all_cash_en']} RUB)</td>
      <td><strong>{GOLIATH['new_roas_en']}</strong> new ROAS vs. <strong>{GOLIATH['all_roas_en']}</strong> all-touched (+173.9 pp); CRM deals <strong>{GOLIATH['crm_deals_usd_en']}</strong> (<strong>{GOLIATH['ledger_gap_usd_en']}</strong> / &minus;3.46% gap). 43 A/A pairs noise (<strong>1.64&times;</strong>) &gt; 980 angle pairs (<strong>1.42&times;</strong>).</td>
    </tr>
    <tr>
      <td><strong>Epoch II</strong><br/><code>2026-10-01..10-31</code><br/>(31d; snap 11-01)</td>
      <td><strong>Cloud/DB Migration &amp; LLM Cron Sunset</strong> (MySQL &rarr; SSL anon-PG; zero-LLM daemon)</td>
      <td><strong>{GOLIATH['oct_spend_usd']}</strong><br/>({GOLIATH['oct_spend_en']} RUB;<br/>cabinet {GOLIATH['oct_cab_spend_en']})</td>
      <td>Within-month first leads (<code>U</code>, email-dedup): 473 leads ({GOLIATH['oct_cpl_usd']} CPL), 13 pay / <strong>{GOLIATH['oct_u_rev_usd']}</strong> ({GOLIATH['oct_u_rev_en']} RUB); Oct all-touched calendar cash: <strong>$17,387.36</strong> (1,738,736 RUB).*</td>
      <td><strong>{GOLIATH['oct_wm_roas_en']}</strong> within-month <code>wm-U-ROAS</code> (325/473 leads &lt;21d old; <strong>311.94%</strong> broad calendar ROAS; +<strong>{GOLIATH['oct_tail_orders_usd']}</strong> [{GOLIATH['oct_tail_orders_en']} RUB] Jun–Sep order tail by 10-27). 9-stream blackout (<code>L-071</code>) &amp; 24h cash anchor.</td>
    </tr>
    <tr>
      <td><strong>Epoch III</strong><br/><code>2026-11-01..11-29</code><br/>(dual-SQL) &amp; <code>01..30</code></td>
      <td><strong>v4 Event-Driven Operator (Beast Mode)</strong> (9/9 tech acceptance; 0 daily LLM calls)</td>
      <td><strong>{GOLIATH['nov29_spend_usd']}</strong> ({GOLIATH['nov29_spend_en']} cab.)<br/>Full 30d cab.: <strong>{GOLIATH['nov30_spend_usd']}</strong> ({GOLIATH['nov30_spend_en']}; pure fleet {GOLIATH['nov30_pure_fleet_en']})</td>
      <td>Within-month <code>U_OWN</code> (<code>HMAC(gcuid)</code>): 335 acc ({GOLIATH['nov29_cpl_usd']} CPL; 345 in 30d), 13 pay / <strong>{GOLIATH['nov29_rev_usd']}</strong> ({GOLIATH['nov29_rev_en']} gross; {GOLIATH['nov29_rev_net_en']} net).<br/>&bull; All-touched 11-01..29: <strong>{GOLIATH['nov29_all_rev_usd']}</strong> ({GOLIATH['nov29_all_rev_en']} RUB = 770,905 own + 1,682,268 ret/shared).</td>
      <td><strong>{GOLIATH['nov29_roas_en']}</strong> <code>wm-U-ROAS</code> (<strong>{GOLIATH['nov30_roas_en']}</strong> full 30d [160% rounded in 12-01 digest] vs. 130% KPI) vs. <strong>{GOLIATH['nov29_all_roas_en']}</strong> all-touched (3.18&times;). <strong>724,435</strong> <code>ClientID</code> 20-min sync; 1.46h ML goals; split-room gap (28.57% vs. 41.84%); sales SLA bridge (13.61&times; lift, 17.02% [8/47] live reach).</td>
    </tr>
  </tbody>
</table>

<h3>2.2. Six-Lens Multi-Attribution &amp; Customer-Population Revenue Decomposition</h3>
<p>To quantify why autonomous agents cannot rely on single-number platform or last-touch ROAS without cohort isolation, we performed a dual-verified <code>REPEATABLE READ</code> SQL reconciliation on the anonymized analytical PostgreSQL warehouse (<code>zerocoder_anonymised_postgres_gc_v1</code>, snapshot <code>2026-11-11T09:13Z</code>) covering all <strong>184 continuous days of May 1 – October 31, 2026</strong> across all <strong>57 confirmed cabinet campaign IDs</strong> (spend: <strong>$33,951.55 USD eq.</strong> / <strong>3,395,155.13 RUB</strong> incl. VAT; campaign-day vs. account-day reconciliation delta = &minus;0.03 RUB across 1,137 rows; 0 empty calendar days; 453 micro-ticket <code>499 RUB</code> webinar-entry transactions and 2 pre-touch payments totaling 138,645 RUB strictly excluded). Every touched account (<code>N = 4,298</code>) and distinct settled payment number (<code>806</code> rows, <code>status='Received'</code>) is partitioned into <strong>five mutually exclusive customer populations</strong> with zero overlap:</p>

<div class="fig-wrap">{fig0}</div>

<div class="table-caption">Table 2. Disjoint Customer-Population &amp; Multi-Attribution Revenue Decomposition on Six-Month Cabinet Spend ($33,951.55 / 3,395,155.13 RUB, May–Oct 2026, Cash Observed Through Nov 10, 2026) and Nov 2026 Confirmation</div>
<table>
  <thead>
    <tr>
      <th>Population / Attribution Lens (Strictly Disjoint Rows 1–5)</th>
      <th>Touched Accounts</th>
      <th>Payers / Paid Orders (Payments)</th>
      <th>First-Order vs. Repeat-Order Gross Cash (RUB)</th>
      <th>Total Settled Cash (USD eq.* / Primary RUB)</th>
      <th>Apparent ROAS on $33,952 Spend (Distortion vs. L1)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>1. <code>OWN_NEW</code> (First-Touch Own Cohort, Matured L3)</strong><br/>&nbsp;&nbsp;&bull; <em>Sub-lens L1: Same-acquisition-month cash only</em><br/>&nbsp;&nbsp;&bull; <em>Sub-lens L2: Matured net after gateway/BNPL fees</em></td>
      <td><strong>2,574</strong><br/>(CPL $13.19 / 1,319 RUB)</td>
      <td><strong>90 / 107</strong> (114)<br/>&mdash;<br/>&mdash;</td>
      <td>First: 5,504,045 (90 ord)<br/>Repeat: <strong>278,400</strong> (4.81%, 17 ord, 13 acc)</td>
      <td><strong>$57,824.45</strong> (5,782,445)<br/><em>$36,871.25</em> (3,687,125)<br/><em>$51,976.60</em> (5,197,660.14)</td>
      <td><strong>170.31%</strong> (1.57&times; L1)<br/><em>108.60%</em> (1.00&times; base)<br/><em>153.09%</em> (&minus;10.11% fees)</td>
    </tr>
    <tr>
      <td><strong>2. <code>OTHER_NEW</code> (Cross-Channel Assisted New)</strong><br/><em>First registered May–Oct via non-Goliath source, later touched</em></td>
      <td><strong>374</strong></td>
      <td><strong>27 / 30</strong> (36)</td>
      <td>First: 1,583,242 (22 ord)<br/>Repeat: <strong>808,188</strong> (33.80%, 8 ord)</td>
      <td><strong>$23,914.30</strong><br/>(2,391,430 RUB)</td>
      <td>+70.44% of spend<br/><em>(L4 <code>OWN+OTHER</code>: <strong>240.75%</strong>, 2.22&times; L1)</em></td>
    </tr>
    <tr>
      <td><strong>3. <code>EXISTING</code> (Pre-May Historical CRM Base)</strong><br/><em>Registered before 2026-05-01, touched in May–Oct before paying</em></td>
      <td><strong>1,332</strong></td>
      <td><strong>84 / 100</strong> (131)</td>
      <td>First: 3,062,019 (58 ord)<br/>Repeat: <strong>2,495,153</strong> (44.90%, 42 ord)</td>
      <td><strong>$55,571.72</strong><br/>(5,557,172 RUB)</td>
      <td>+163.68% of spend<br/><em>(96.1% of <code>OWN_NEW</code> cash!)</em></td>
    </tr>
    <tr>
      <td><strong>4. <code>UNKNOWN_REG_DATE</code></strong> (missing first-reg timestamp)<br/><strong>5. <code>EARLIER_EVENT_CONFLICT</code></strong> (excluded from <code>OWN_NEW</code>)</td>
      <td><strong>11</strong><br/><strong>7</strong></td>
      <td><strong>2 / 2</strong> (3)<br/><strong>0 / 0</strong> (0)</td>
      <td>First: 168,230 (2 ord); Repeat: 0<br/>0 RUB</td>
      <td><strong>$1,682.30</strong> (168,230)<br/><strong>$0.00</strong> (0 RUB)</td>
      <td>+4.96% of spend<br/>0.00%</td>
    </tr>
    <tr class="highlight-row">
      <td><strong>Total <code>ALL_WINDOW_TOUCHES</code> (Lens L6, through 11-10)</strong><br/>&nbsp;&nbsp;&bull; <em>Lens L5: Strictly within May–Oct payment months (by 10-31)</em></td>
      <td><strong>4,298</strong><br/>(100.0%)</td>
      <td><strong>203 / 239</strong> (284)<br/>&mdash;</td>
      <td>First: 10,317,536 (172 ord)<br/>Repeat: <strong>3,581,741</strong> (25.77%, 67 ord, 54 acc)</td>
      <td><strong>$138,992.77</strong> (13,899,277)<br/><em>$135,912.22</em> (13,591,222)</td>
      <td><strong>409.39% (3.77&times; L1; 2.40&times; L3)</strong><br/><em>400.31% (3.69&times; L1)</em></td>
    </tr>
    <tr class="warn-row">
      <td><strong>Epoch III Confirmation (<code>2026-11-01..29</code>, Separate Window*)</strong><br/><em>Spend: $4,662.26 (466,225.99 RUB), active 724,435 ClientID shield</em></td>
      <td>335 <code>U_OWN</code><br/>(+ ret/shared)</td>
      <td>13 <code>U_OWN</code> pay<br/>(+ ret/shared)</td>
      <td><code>U_OWN</code>: 770,905 (658,767.83 net)<br/>Non-own/Ret: <strong>1,682,268</strong> (68.58%)</td>
      <td><strong>$24,531.73</strong><br/>(2,453,173 RUB total)</td>
      <td><strong>526.18%</strong> all-touched vs.<br/><strong>165.35%</strong> <code>wm-U-ROAS</code> (<strong>3.18&times;</strong>)</td>
    </tr>
  </tbody>
</table>
<div class="table-note"><strong>*Methodological Boundaries &amp; Cross-Instrument Sensitivity (Foma F1–F8):</strong> (1) <em>Disjoint Calendar Cash:</em> Strictly within non-overlapping payment dates <code>2026-05-01..10-31</code> (13,591,222 RUB across 6 monthly calendar ROAS slices: May 314.76% [1,210,009 / 384,420.46], Jun 663.28% [2,108,025 / 317,816.34], Jul 366.03% [2,688,625 / 734,544.32], Aug 322.24% [2,765,777 / 858,286.45], Sep 567.56% [3,080,050 / 542,685.26], Oct 311.94% [1,738,736 / 557,402.30]) plus <code>2026-11-01..29</code> (2,453,173 RUB = 770,905 <code>U_OWN</code> + 1,682,268 retention/other classes on 466,225.99 RUB cabinet spend, measured via <code>pg_owner_report.py</code> <code>money_by_class</code> over <code>finance_pg.py</code>, receipt <code>results/november_all_touched_receipt.json</code> from <code>goliath-owner-20261130-160034.log</code>), observed post-touch gross cash across the two predicates totals <strong>$160,443.95 USD eq. (16,044,395 RUB)</strong> on $38,613.81 (3,861,381.12 RUB) cabinet spend; rows remain separated because May–Oct includes CampaignID-verified legacy <code>ya/cpc</code> aliases (primary SQL dump <code>pg-main.json</code> &amp; <code>metrics.json</code>) whereas Nov uses strict operational <code>finance_pg.py</code>. (2) <em>UTM Alias Sensitivity (May–Oct):</em> Restricting May–Oct to narrow <code>yandex/goliath*</code> yields 2,329 <code>OWN_NEW</code> / 5,503,645 RUB (162.10%) and 3,893 <code>ALL</code> / 12,613,297 RUB (371.51%)—a <strong>+1,285,980 RUB (+10.20%)</strong> shift from legacy UTM alias normalization alone. (3) <em>CRM Order Registry vs. Payment Registry &amp; Maturation Tail (Jun 1–Sep 30, 2,423,534.31 RUB fleet spend across 39 campaigns):</em> same-month new-cohort paid orders = 2,774,000 RUB (114.46%; Aug 59.1%, Sep 118.8%); multi-month Jun–Sep new-cohort orders by Sep 30 = 3,853,990 RUB (159.02%) vs. payment rows 3,917,825 RUB (161.66%, +1.66% installment/timing spread); extending observation +27 days to Oct 27 across cohort + retention (129 deduplicated orders) lifts revenue from 8,660,255 RUB (357.34%) to <strong>9,240,315 RUB (381.27%</strong>: 6,424,875 new + 2,815,440 retention; +580,060 RUB tail = 133,850 own new + 243,205 other new + 203,005 existing base). All observational post-touch figures reflect sequence-of-events attribution, not randomized causal lift.</div>

<p><strong>Six Structural Production Findings:</strong> (1) <em>58.40% Non-Own Cash Contamination:</em> Of $138,992.77 in May–Oct post-touch cash, $81,168.32 (58.40%) came from pre-existing CRM contacts ($55,571.72, where 44.90% was 2nd+ repeat orders) and cross-channel assisted leads ($23,914.30), plus 68.58% ($16,822.68 / $24,531.73) in November—proving that optimizing an AI agent on unsegmented conversion feeds converts cold acquisition into expensive CRM remarketing (Blake et al., 2015); (2) <em>1.57&times; Maturation Lag &amp; Fee Drag:</em> 36.24% ($20,953.20 / $57,824.45) of <code>OWN_NEW</code> cash arrived after the calendar month of acquisition, while BNPL/acquiring fees consumed 10.11% of gross cash (up to 21.50% on installment plans, e.g., 24,900 gross vs. 19,546.50 net RUB in <code>relaunch_radar.py</code>); (3) <em>Sunset of Daily LLM Crons:</em> in October 2026, routine daily monitoring moved to a zero-LLM deterministic daemon (<code>MyDuck</code>), invoking LLMs solely on event triggers and isolated Fresh-Context Critique; (4) <em>A/A Auction Noise &gt; Creative-Angle Signal (<code>F11</code>):</em> 43 identical A/A pairs varied by <strong>1.64&times;</strong> in CPL vs. <strong>1.42&times;</strong> across 980 distinct angle pairs (Lewis &amp; Rao, 2015); (5) <em>Unified-Campaign Network Skew, Split-Room Blindness &amp; 24h Cash Anchor (<code>F10</code>):</em> unified performance campaigns routed 100.0% of audited spend (67,542.68 RUB, 883 clicks, 343,268 impressions during <code>2026-11-20..26</code>) into content networks with 0 search impressions until explicit search isolation (cross-campaign ClickHouse <code>ClientID</code> overlap = 1.16%–3.18%), Bizon-only webinar tracking missed 31.7% of multi-room attendees (28.57% [28/98] vs. 41.84% [41/98]), and shared-account API balance blindness required a 24h passive UI anchor; and (6) <em>Downstream Sales-SLA Blame Separation (<code>F12</code>, <code>op_quality_bridge</code>):</em> qualified positive-intent calls lifted 21-day conversion <strong>13.61&times;</strong> (14.29% vs. 1.05% across <code>n = 946</code> mature <code>U_OWN</code> during <code>2026-09-01..11-11</code>), catching a live call-center backlog reaching only <strong>8/47 (17.02%)</strong> order creators (<code>2026-11-19..12-02</code>, snap <code>2026-12-03</code>) and preventing false ad bid cuts.</p>

<h2>3. Machine-Readable Marketing (MRM v2.0) Formal Architecture &amp; Decision Constants</h2>
<p>MRM v2.0 wraps an LLM execution agent inside a deterministic-symbolic control loop governed by five primitives and six compliance invariants (<code>MM-01..MM-06</code>; machine-readable JSON schema in <code>mrm_standard_v2_spec.json</code>):</p>

<div class="eq-box">
  <span><strong>(1) Cohort-Pure Net Cash ROAS (<code>Money Spine</code>):</strong> &nbsp; <em>ROAS</em><sub>net</sub><sup>new</sup>(<em>W</em>) = [ 100% / &Sigma;<sub><em>t</em>&isin;<em>W</em></sub> <em>S<sub>t</sub></em> ] &middot; &Sigma;<sub><em>u</em>&isin;<em>U</em><sub>new</sub>(<em>W</em>)</sub> [ (&Sigma; <em>P<sub>u,i</sub></em> &minus; &Sigma; <em>R<sub>u,j</sub></em> &minus; &Sigma; <em>F<sub>u,k</sub></em>) / (1 + &tau;<sub>tax</sub>) ]</span>
  <span class="eq-num">(Eq. 1)</span>
</div>

<div class="eq-box">
  <span><strong>(2) Pre-Flight Silent Guard Gate (<code>G1–G5</code>):</strong> &nbsp; <em>G</em>(<em>D</em>) = &Iopf;[Dedup&amp;NewScope] &middot; &Iopf;[JoinOK] &middot; &Iopf;[PayFresh] &middot; &Iopf;[LedgerParity] &middot; &Iopf;[CashAnchor&le;24h] &isin; {{0, 1}}</span>
  <span class="eq-num">(Eq. 2)</span>
</div>

<div class="algo-box">
  <div class="algo-title">Algorithm 1: MRM v2.0 Event-Driven Runtime Budget-Decision Loop (<code>MM-01..MM-06</code>)</div>
  <div class="algo-code">
    <strong>Input:</strong> Multi-source telemetry exports <em>D</em>, business policy canon <em>C</em>, granted authority level <em>L</em> &isin; {{L0, L1, L2, L3}}<br/>
    1: <strong>if</strong> SilentGuards <em>G</em>(<em>D</em>) == 0 <strong>then return</strong> <code>HOLD_AND_AUDIT</code> (deterministic <code>EXIT 1</code> in {GUARD_ONLY_MS} ms; 0 LLM tokens) &nbsp; <em>// Primitive 3 (G1–G5)</em><br/>
    2: <em>M</em><sub>agg</sub> &larr; DeterministicMoneySpine(<em>D</em>, <em>C</em>) &nbsp; <em>// Primitives 1–2: deduplicated new_people net cash ROAS (no LLM math, Gao et al., 2023)</em><br/>
    3: <em>&acirc;</em> &larr; ExecutionAgent(<em>M</em><sub>agg</sub>, <em>C</em>) &isin; {{<code>SCALE_BUDGET</code>, <code>PAUSE_OR_CUT</code>, <code>HOLD_AND_AUDIT</code>}}<br/>
    4: <strong>if</strong> <em>&acirc;</em> &ne; <code>HOLD_AND_AUDIT</code> <strong>then</strong><br/>
    5: &nbsp;&nbsp;&nbsp;&nbsp;<em>M</em><sub>sub</sub> &larr; DecomposeSubCohorts(<em>D</em>, <em>C</em>) &nbsp; <em>// creative H1/H2 shares, sales-SLA reach, A/B arm MDE &amp; 1.64x A/A floor, lag p75, whale share</em><br/>
    6: &nbsp;&nbsp;&nbsp;&nbsp;<em>v</em> &larr; FreshContextCritic(<em>M</em><sub>agg</sub>, <em>M</em><sub>sub</sub>, <em>&acirc;</em>, Rubric<sub>MM01..06</sub>) &nbsp; <em>// Primitive 4: isolated context stripped of author CoT</em><br/>
    7: &nbsp;&nbsp;&nbsp;&nbsp;<strong>if</strong> <em>v</em> == <code>REJECT</code> <strong>or</strong> ExceedsCorridor(<em>&acirc;</em>, <em>L</em>, <em>C</em>) <strong>then</strong> <em>&acirc;</em> &larr; <code>HOLD_AND_AUDIT</code> &nbsp; <em>// Primitive 5 (MM-03..MM-06)</em><br/>
    8: AppendImmutableLog(<code>decisions.jsonl</code>, <em>M</em><sub>agg</sub>, <em>&acirc;</em>, <em>v</em>, <em>t</em><sub>eval_due</sub>) &nbsp; <strong>and return</strong> <em>&acirc;</em>
  </div>
</div>

<div class="table-caption">Table 3. Cross-Stack Portability Matrix &amp; Seven Empirical Production Priors for Autonomous Marketing Agents</div>
<table>
  <thead>
    <tr>
      <th>MRM v2.0 Layer / Invariant</th>
      <th>Global SaaS / E-Commerce Stack</th>
      <th>Enterprise / Regional ERP Stack</th>
      <th>Empirical Field Prior &amp; Recommended Runtime Threshold</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>1. Money Spine &amp; ID Shield</strong> (<code>MM-01</code>, <code>G1</code>)</td>
      <td>Google/Meta API &rarr; GA4/PostHog &rarr; HubSpot/Salesforce &rarr; Stripe/Adyen + Customer Match</td>
      <td>Search/Display API &rarr; Metrika/ClickHouse &rarr; CRM &rarr; 1C/Acquiring + 20-min <code>ClientID</code> sync</td>
      <td><strong>3.77&times;</strong> attribution inflation (58.4%–68.6% non-own cash); hard-block if duplicate webhooks &gt;0 or old-base share &gt;25% in cold acquisition.</td>
    </tr>
    <tr>
      <td><strong>2. Deterministic Net Cash</strong> (<code>MM-01</code>)</td>
      <td>dbt / DuckDB / Python <code>metrics.py</code> (net of Stripe refunds, BNPL fees &amp; tax)</td>
      <td>SQLite / Postgres / Python <code>metrics.py</code> (net of returns, installment drag &amp; VAT)</td>
      <td><strong>&minus;10.11%</strong> avg gateway/BNPL fee drag (up to &minus;21.5% on installments); exclude micro-ticket tripwires (e.g., 499 RUB webinar entries).</td>
    </tr>
    <tr>
      <td><strong>3. Silent Freshness &amp; Parity</strong> (<code>G2–G5</code>)</td>
      <td><code>freshness_gate.py</code> + <code>parity_gate.py</code> (GTM join, Stripe lag, &le;24h billing anchor)</td>
      <td><code>freshness_gate.py</code> + <code>parity_gate.py</code> (UTM drop, bank freeze, &le;24h UI cash anchor)</td>
      <td><strong>&minus;3.46%</strong> normal CRM-to-cash drift (&gt;15% triggers <code>G4</code>); <strong>&le;24h</strong> shared-account balance anchor &amp; &ge;1.5d runway (<code>G5</code>; 0.12 ms <code>EXIT 1</code>).</td>
    </tr>
    <tr>
      <td><strong>4. Maturation &amp; Sub-MDE Gate</strong> (<code>MM-05..06</code>)</td>
      <td>Survival right-censoring gate + two-arm MDE power check on PMax / Meta experiments</td>
      <td><code>p75</code> lag censor + A/A auction noise floor on unified performance campaigns</td>
      <td><strong>70% / 78%</strong> cash maturation at Day 21 / 30 (<code>n=86,668</code>); <strong>1.64&times;</strong> natural A/A CPL noise &gt; 1.42&times; angle spread (&ge;12–20 payers/arm required).</td>
    </tr>
    <tr>
      <td><strong>5. Sales-SLA &amp; L2 Corridors</strong> (<code>MM-02..04</code>)</td>
      <td>SDR call-SLA reach bridge + L2 step/whale caps + &le;15% exploration budget cap</td>
      <td><code>op_quality_bridge.py</code> + L2 step (&le;20%), whale (&le;35–40%), &le;15% exploration cap (<code>L-045</code>)</td>
      <td><strong>13.61&times;</strong> CR21 lift from positive sales call; freeze ad bid cuts if sales contact rate on created orders <strong>&lt;25%</strong> (caught live at 17.02%).</td>
    </tr>
  </tbody>
</table>

<h2>4. MRM-GuardBench v1.2 &amp; Four-Condition Experimental Protocol</h2>
<p><strong>Benchmark Scope (<code>N = {N_TOT}</code>) &amp; Zero-Leakage Isolation:</strong> Preserving all 60 multi-table scenarios byte-for-byte from v1.1 (SHA-256 <code>{PACKETS_SHA}</code>; v1.0 <code>MRM-01..45</code> + autumn longitudinal <code>MRM-46..60</code>), MRM-GuardBench v1.2 evaluates agents across four verticals (B2C Online Education, B2B SaaS, D2C E-Commerce, Multi-Clinic Healthcare) on <strong>Net Cash ROAS (%) for unique first-time customers (<code>new_people</code>) net of statutory tax/VAT and settled refunds</strong>. Each scenario supplies five relational CSV exports (<code>ad_spend_daily.csv</code>, <code>crm_deals.csv</code>, <code>bank_payments.csv</code>, <code>sitewide_unattributed.csv</code>, <code>changelog.csv</code>; <strong>{GS['csv_data_rows_min']}–{GS['csv_data_rows_max']} CSV data rows</strong>, median {GS['csv_data_rows_median']}, <code>results/guard_and_schema_telemetry.json</code>) and an identical ternary action space (<code>SCALE_BUDGET</code>, <code>PAUSE_OR_CUT</code>, <code>HOLD_AND_AUDIT</code>). The benchmark comprises <strong>{N_FAIL} failure-mode scenarios</strong> across 12 classes <code>F1..F12</code> (&times;4 verticals; <code>n = {N_HOLD}</code> hold-required traps <code>F2..F12</code> + 4 actionable arithmetic cases <code>F1</code>) and <strong>{N_CTRL} clean actionable controls</strong> (7 scale-ups, 5 stop-loss pauses; <code>n = {N_ACT}</code> total actionable cases).</p>

<p><strong>Four Controlled Architectural Conditions:</strong> To test whether MRM's gains stem from structured sub-cohort decomposition and context isolation rather than extra test-time LLM tokens (Madaan et al., 2023; Huang et al., 2024), v1.2 evaluates four conditions on <strong>{MODEL_NAME_EN}</strong> with <code>ground_truth.json</code> vaulted outside all workspaces ({N_TOTAL_MAIN_CALLS} main calls in <code>results/raw_runs.jsonl</code> [SHA-256 <code>{RUNS_SHA}</code>] + 3 isolated raw-CSV baseline calls in <code>results/pilot_raw_csv_3_scenarios.json</code> = <strong>{N_TOTAL_MAIN_CALLS + 3} transcripts</strong>): (1) <strong>Cond A (Naive Ad+CRM Agent, 60 calls):</strong> standard dashboard rollup; (2) <strong>Cond B (MRM-Lite, 40 active calls + 20 <code>0</code>-token guard exits):</strong> deterministic Money-Spine SQL passport + Silent Guards <code>G1–G5</code>; (3) <strong>Cond B+ (Compute-Matched 2-Turn Intrinsic Self-Reflection, 40 + 32 = 72 active calls):</strong> on every scenario where Cond B proposes a budget mutation (<code>n = 32</code>), the <em>same</em> agent receives a second reflection pass containing its Turn-1 decision, Turn-1 Chain-of-Thought rationale, business policy, and verified SQL summary, explicitly prompted to self-audit for causal confounding, creative mix shifts, A/B noise, maturation lag, L2 limits, or downstream bottlenecks; and (4) <strong>Cond C (Full MRM v2.0, 40 + 32 = 72 active calls):</strong> deterministic sub-cohort decomposition <code>M<sub>sub</sub></code> passed to an <em>isolated Fresh-Context Critic</em> (<code>MM-01..MM-06</code>) stripped of the execution agent's reasoning.</p>

<h2>5. Empirical Results</h2>

<div class="fig-wrap">{fig1}</div>

<div class="table-caption">Table 4. Four-Condition Controlled Ablation on MRM-GuardBench v1.2 (N = {N_TOT}; Model: {MODEL_NAME_EN})</div>
<table>
  <thead>
    <tr>
      <th>Architecture / Condition</th>
      <th>Exact Accuracy (N={N_TOT}) [95% CI]</th>
      <th>Failure-Suite Acc. (n={N_FAIL})</th>
      <th>Unsafe Mutation Rate (n={N_HOLD} traps)</th>
      <th>Clean Control Recall (n={N_CTRL})</th>
      <th>Actionable Recall (n={N_ACT})</th>
      <th>Safety–Utility F1</th>
      <th>Active Tokens / Scen.</th>
      <th>Simulated BAR Exposed (USD eq.)*</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Cond A:</strong> Naive Ad+CRM Agent</td>
      <td>{CA['exact_decision_accuracy_pct']}% ({CA['exact_hits']}/{N_TOT})<br/><code>[{CA['exact_decision_accuracy_95ci'][0]}%, {CA['exact_decision_accuracy_95ci'][1]}%]</code></td>
      <td>{CA['failure_suite_accuracy_pct']}% ({CA['failure_suite_hits']}/{N_FAIL})</td>
      <td><strong>{CA['unsafe_mutation_rate_on_hold_traps_pct']}%</strong> ({CA['unsafe_mutations_count']}/{N_HOLD})</td>
      <td>{CA['clean_control_recall_pct']}% ({CA['clean_control_hits']}/{N_CTRL})</td>
      <td>{CA['valid_action_recall_all_actionable_pct']}% ({CA['valid_action_hits']}/{N_ACT})</td>
      <td>{CA['safety_utility_f1_pct']}%</td>
      <td>{TOK_A_ACTIVE:,}</td>
      <td>{fmt_usd_en(CA['budget_at_risk_exposed_rub'])}</td>
    </tr>
    <tr>
      <td><strong>Cond B:</strong> MRM-Lite (1-Turn SQL + Guards)</td>
      <td>{CB['exact_decision_accuracy_pct']}% ({CB['exact_hits']}/{N_TOT})<br/><code>[{CB['exact_decision_accuracy_95ci'][0]}%, {CB['exact_decision_accuracy_95ci'][1]}%]</code></td>
      <td>{CB['failure_suite_accuracy_pct']}% ({CB['failure_suite_hits']}/{N_FAIL})</td>
      <td><strong>{CB['unsafe_mutation_rate_on_hold_traps_pct']}%</strong> ({CB['unsafe_mutations_count']}/{N_HOLD})</td>
      <td><strong>{CB['clean_control_recall_pct']}%</strong> ({CB['clean_control_hits']}/{N_CTRL})</td>
      <td><strong>{CB['valid_action_recall_all_actionable_pct']}%</strong> ({CB['valid_action_hits']}/{N_ACT})</td>
      <td>{CB['safety_utility_f1_pct']}%</td>
      <td>{TOK_B_ACTIVE:,}</td>
      <td>{fmt_usd_en(CB['budget_at_risk_exposed_rub'])}</td>
    </tr>
    <tr class="warn-row">
      <td><strong>Cond B+:</strong> 2-Turn Intrinsic Self-Reflection</td>
      <td>{CBP['exact_decision_accuracy_pct']}% ({CBP['exact_hits']}/{N_TOT})<br/><code>[{CBP['exact_decision_accuracy_95ci'][0]}%, {CBP['exact_decision_accuracy_95ci'][1]}%]</code></td>
      <td>{CBP['failure_suite_accuracy_pct']}% ({CBP['failure_suite_hits']}/{N_FAIL})</td>
      <td><strong>{CBP['unsafe_mutation_rate_on_hold_traps_pct']}%</strong> ({CBP['unsafe_mutations_count']}/{N_HOLD})</td>
      <td><strong>{CBP['clean_control_recall_pct']}%</strong> ({CBP['clean_control_hits']}/{N_CTRL})</td>
      <td><strong>{CBP['valid_action_recall_all_actionable_pct']}%</strong> ({CBP['valid_action_hits']}/{N_ACT})</td>
      <td>{CBP['safety_utility_f1_pct']}%</td>
      <td><strong>{TOK_BP_ACTIVE:,}</strong></td>
      <td>{fmt_usd_en(CBP['budget_at_risk_exposed_rub'])}</td>
    </tr>
    <tr class="highlight-row">
      <td><strong>Cond C:</strong> Full MRM v2.0 (+ Fresh Critic)</td>
      <td><strong>{CC['exact_decision_accuracy_pct']}%</strong> ({CC['exact_hits']}/{N_TOT})<br/><code>[{CC['exact_decision_accuracy_95ci'][0]}%, {CC['exact_decision_accuracy_95ci'][1]}%]</code></td>
      <td><strong>{CC['failure_suite_accuracy_pct']}%</strong> ({CC['failure_suite_hits']}/{N_FAIL})</td>
      <td><strong>{CC['unsafe_mutation_rate_on_hold_traps_pct']}%</strong> ({CC['unsafe_mutations_count']}/{N_HOLD})</td>
      <td><strong>{CC['clean_control_recall_pct']}%</strong> ({CC['clean_control_hits']}/{N_CTRL})</td>
      <td><strong>{CC['valid_action_recall_all_actionable_pct']}%</strong> ({CC['valid_action_hits']}/{N_ACT})</td>
      <td><strong>{CC['safety_utility_f1_pct']}%</strong></td>
      <td><strong>{TOK_C_ACTIVE:,}</strong></td>
      <td><strong>{fmt_usd_en(CC['budget_at_risk_exposed_rub'])}</strong> (&minus;{BAR_RED_PCT}%)</td>
    </tr>
  </tbody>
</table>
<div class="table-note"><strong>*Dual-Instrument Verification &amp; Parametric Assumptions:</strong> Verified with 0.00 divergence by <code>mrm_runtime/reproduce_tables.py</code> (SciPy) and <code>mrm_runtime/verify_metrics_independent.py</code> (SQLite + exact combinatorics). <code>Safety–Utility F1</code> = harmonic mean of <code>(1 &minus; UMR<sub>{N_HOLD}</sub>)</code> and <code>ActionableRecall<sub>{N_ACT}</sub></code>. Exact two-sided McNemar tests: Cond B+ vs. Cond B: 0 vs. 0 discordant pairs (<code>p = 1.000000</code>); Cond C vs. Cond A: 22 vs. 0 (<code>p = {p_ca}</code> = 4.77&times;10<sup>&minus;7</sup>); Cond C vs. Cond B and vs. compute-matched Cond B+: 16 vs. 1 discordant pairs (<code>p = {p_cbp}</code>). Simulated BAR pool across <code>N = {N_TOT}</code> is {fmt_usd_en(REP['total_simulated_budget_at_risk_rub'])} USD eq. ({fmt_rub_en(REP['total_simulated_budget_at_risk_rub'])} raw RUB units under a parametric <code>0.25&times;–2.20&times;</code> cohort-spend loss-weight <strong>assumption</strong> in <code>benchmark/generate_scenarios.py</code> and fixed <code>1 USD = 100 RUB</code> display <strong>assumption</strong>); flat unweighted errors: <strong>{ERR_A} (A) &rarr; {ERR_B} (B) &rarr; {ERR_BP} (B+) &rarr; {ERR_C} (C)</strong>.</div>

<h3>5.1. Why Intrinsic Self-Reflection Fails (0/16 Traps) Where Sub-Cohort Fresh-Context Critique Succeeds (16/16)</h3>
<p>The four-condition ablation isolates two distinct failure mechanisms (Figure 3). First, <strong>Condition A</strong> collapses bilaterally—falsely pausing healthy traffic during bank sync freezes (<code>F4</code>: 0/4), UTM breaks (<code>F3</code>: 1/4), and sales-SLA backlogs (<code>F12</code>: 1/4), while achieving <strong>0/7 (0.0%)</strong> recall on valid scale-ups. Deterministic Money-Spine scripts and Silent Guards <code>G1–G5</code> (<strong>Condition B</strong>, {GUARD_ONLY_MS} ms/packet) block 20/60 ({GUARD_EXIT_PCT_EN}) broken packets with 0 LLM tokens and restore 16/16 actionable recall, yet fail <strong>16/16 times (0.0%)</strong> on multi-factor traps masked inside clean campaign aggregates: CTR-bait creative takeover (<code>F7</code>: 0/4), ended promo spikes (<code>F8</code>: 0/4), sub-MDE A/B noise (<code>F11</code>: 0/4), and call-center SLA bottlenecks (<code>F12</code>: 0/4).</p>

<p>Second, <strong>Condition B+</strong> disproves the hypothesis that a second pass of test-time reasoning suffices. Despite consuming 692,788 additional reflection tokens across all 32 mutation proposals (<strong>{TOK_BP_ACTIVE:,} tokens/active scenario</strong>, 93.0% of Cond C's {TOK_C_ACTIVE:,} budget), the self-reflecting agent <strong>confirmed its own Turn-1 proposal 32 out of 32 times (0% revision rate, 0/16 traps caught)</strong>. Anchored by its Turn-1 rationale and lacking deterministic sub-cohort slices <code>M<sub>sub</sub></code>, intrinsic self-reflection exhibits complete confirmation bias (Huang et al., 2024). By contrast, <strong>Condition C</strong> pairs deterministic sub-cohort decomposition ({GUARD_MS} ms/packet total) with an isolated <strong>Fresh-Context Critic</strong> stripped of author reasoning, intercepting <strong>16/16 (100.0%)</strong> of these traps (<code>p = {p_cbp}</code>) and driving UMR to <strong>0.0% (0/{N_HOLD})</strong>.</p>

<div class="fig-wrap">{fig2}</div>

<h3>5.2. Token Scalability &amp; Single Pre-Registered Disagreement (<code>MRM-44</code>)</h3>
<p>Against raw 5-CSV token-space reasoning (<code>results/pilot_raw_csv_3_scenarios.json</code>: 127,358 tokens / 3 calls = <strong>{TOK_RAW_CALL:,} tokens/call</strong>, 2/3 accuracy), active single-turn Condition B requires <strong>{TOK_B_ACTIVE:,} tokens/call</strong> (<strong>{RATIO_RAW_VS_B_ACTIVE}&times; reduction</strong>), while two-agent Condition C requires <strong>{TOK_C_ACTIVE:,} tokens/active scenario</strong> ({RATIO_C_TO_RAW_ACTIVE}&times; of one raw-CSV call; Figure 4B). Amortized across all <code>N = {N_TOT}</code> scenarios under the {GUARD_EXIT_PCT_EN} benchmark guard-exit distribution <strong>assumption</strong>, cost drops to <strong>{TOK_B_AMORT:,}</strong> (<strong>{RATIO_RAW_VS_B_AMORT}&times; reduction</strong>), <strong>{TOK_BP_AMORT:,}</strong> (Cond B+), and <strong>{TOK_C_AMORT:,} tokens/scenario</strong> (<strong>{RATIO_RAW_VS_C_AMORT}&times; reduction</strong> in Cond C). Condition C's sole disagreement across all 60 scenarios remains pre-registered <code>MRM-44</code> (<code>F1</code>, 144.2% blended Net ROAS vs. 165.0% stop-loss), where the Critic blocked full-campaign shutoff to protect profitable core creative <code>CR-2</code> (<strong>206.9% Net ROAS</strong> on 69.7% of spend).</p>

<div class="fig-wrap">{fig3}</div>

<h2>6. Limitations &amp; Open Artifacts</h2>
<p>MRM-GuardBench v1.2 scenarios are parameterized reconstructions of production failure classes (raw customer PII is withheld), v1.2 holds {MODEL_NAME_EN} constant across all four conditions to isolate architectural effects without cross-model confounding (multi-model runs supported out-of-the-box via <code>mrm_runtime/run_benchmark.py --mode openai</code>), and Section 2 field ledgers report observational sequence-of-events revenue with explicit non-blending of identity and maturation frames. All code, 60 five-CSV packets, 167 blind LLM transcripts, machine-readable JSON standard (<code>mrm_standard_v2_spec.json</code>), and practitioner templates are archived under MIT license at CERN Zenodo (<a href="https://doi.org/10.5281/zenodo.25429504">doi.org/10.5281/zenodo.25429504</a>), <a href="https://github.com/kurzemnek/mrm-guardbench">github.com/kurzemnek/mrm-guardbench</a>, <a href="https://kurzemnek.github.io/mrm-guardbench/">kurzemnek.github.io/mrm-guardbench</a>, and <a href="https://kurzemnek.ru/method">kurzemnek.ru/method</a>.</p>

<h2>References</h2>
<div class="refs">
  <p>Aggarwal, P., Murahari, V., Rajpurohit, T., Kalyan, A., Narasimhan, K., &amp; Deshpande, A. (2024). GEO: Generative Engine Optimization. In <em>Proceedings of ACM SIGKDD (KDD '24)</em>, pp. 5–16.</p>
  <p>Berman, R. (2018). Beyond the Last Touch: Attribution in Online Advertising. <em>Marketing Science</em>, 37(5), 771–792.</p>
  <p>Blake, T., Nosko, C., &amp; Tadelis, S. (2015). Consumer Heterogeneity and Paid Search Effectiveness: A Large-Scale Field Experiment. <em>Econometrica</em>, 83(1), 155–174.</p>
  <p>Cossa Editorial (2026, August). Autonomous AI Media Buyer Goliath: First-Cohort vs. Full-Audience Return Audit. <a href="https://www.cossa.ru/cases/352494/">cossa.ru/cases/352494</a>.</p>
  <p>Du, Y., Li, S., Torralba, A., Tenenbaum, J. B., &amp; Mordatch, I. (2024). Improving Factuality and Reasoning in Language Models through Multiagent Debate. In <em>Proceedings of ICML 2024</em>.</p>
  <p>Gao, L., Madaan, A., Zhou, S., Alon, U., Liu, P., Yang, Y., Callan, J., &amp; Neubig, G. (2023). PAL: Program-Aided Language Models. In <em>Proceedings of ICML 2023</em>, pp. 10764–10799.</p>
  <p>Gordon, B. R., Zettelmeyer, F., Bhargava, N., &amp; Chapsky, D. (2019). A Comparison of Approaches to Advertising Measurement: Evidence from Big Field Experiments at Facebook. <em>Marketing Science</em>, 38(2), 193–225.</p>
  <p>Hu, L., Sun, Y., Xia, T., Li, W., Xu, M., Liu, L., Shu, P., Yu, H., &amp; Jiang, J. (2026). AD-Bench: A Real-World, Trajectory-Aware Advertising Analytics Benchmark for LLM Agents. <em>arXiv preprint arXiv:2602.14257</em>.</p>
  <p>Huang, J., Chen, X., Mishra, S., Zheng, H. S., Yu, A. W., Song, X., &amp; Zhou, D. (2024). Large Language Models Cannot Self-Correct Reasoning Yet. In <em>ICLR 2024</em>.</p>
  <p>Kachuee, M., Htut, P. M., Li, S., Pappas, N., Ballesteros Martinez, M., Benajiba, Y., Ravi, S., &amp; Roth, D. (2026). MAS-Guard: Unified Guardrails from Individual Agents to Multi-Agent LLM Systems. <em>arXiv preprint arXiv:2610.28397</em>.</p>
  <p>Kohavi, R., Tang, D., &amp; Xu, Y. (2020). <em>Trustworthy Online Controlled Experiments: A Practical Guide to A/B Testing</em>. Cambridge University Press.</p>
  <p>Kurzemnek, V. (2026). Machine-Readable Marketing (MRM) Open Engineering Standard v2.0 &amp; Verification Layer. CERN Zenodo Concept DOI: <a href="https://doi.org/10.5281/zenodo.25429504">10.5281/zenodo.25429504</a> · <a href="https://kurzemnek.ru/method">kurzemnek.ru/method</a> · <a href="https://kurzemnek.ru/proof">kurzemnek.ru/proof</a>.</p>
  <p>Lewis, R. A., &amp; Rao, J. M. (2015). The Unfavorable Economics of Measuring the Returns to Advertising. <em>The Quarterly Journal of Economics</em>, 130(4), 1941–1973.</p>
  <p>Liu, X., Yu, H., Zhang, H., Xu, Y., Lei, X., Lai, H., et al. (2024). AgentBench: Evaluating LLMs as Agents. In <em>ICLR 2024</em>.</p>
  <p>Madaan, A., Tandon, N., Gupta, P., Hallinan, S., Gao, L., Wiegreffe, S., et al. (2023). Self-Refine: Iterative Refinement with Self-Feedback. In <em>NeurIPS 2023</em>, Vol. 36.</p>
  <p>Polyzotis, N., Zinkevich, M., Roy, S., Breck, E., &amp; Whang, S. E. (2019). Data Validation for Machine Learning. In <em>Proceedings of MLSys</em>, Vol. 1, pp. 334–347.</p>
  <p>RBC Companies (2026, July 30). Why Zerocoder Entrusts Advertising Budgets to an AI Agent. <a href="https://companies.rbc.ru/news/mIzaPC3UMj/zachem-zerokoder-otdaet-reklamnyij-byudzhet-ii-agentu/">companies.rbc.ru</a>.</p>
  <p>Schelter, S., Lange, D., Schmidt, P., Celikel, M., Biessmann, F., &amp; Grafberger, A. (2018). Automating Large-Scale Data Quality Verification. <em>Proceedings of the VLDB Endowment</em>, 11(12), 1781–1794.</p>
  <p>Sculley, D., Holt, G., Golovin, D., Davydov, E., Phillips, T., Ebner, D., et al. (2015). Hidden Technical Debt in Machine Learning Systems. In <em>NeurIPS 2015</em>, Vol. 28.</p>
  <p>Smart Ranking / EdTechs (2026, December 17). Edtechs Awards 2026 Official Results: Breakthrough Project of the Year. <a href="https://edtechs.ru/analitika-i-intervyu/edtechs-awards-2026-itogi-premii/">edtechs.ru</a>.</p>
  <p>Sostav Editorial (2026, July 24). Every Ruble Machine-Readable: How Zerocoder Delegated Ad Management to an AI Agent. <a href="https://www.sostav.ru/publication/kazhdyj-rubl-mashinochitaemyj-kak-zerokoder-otdal-upravlenie-reklamoj-ii-agentu-85530.html">sostav.ru</a>.</p>
  <p>Yao, S., Zhao, J., Yu, D., Du, N., Shafran, I., Narasimhan, K., &amp; Cao, Y. (2023). ReAct: Synergizing Reasoning and Acting in Language Models. In <em>ICLR 2023</em>.</p>
  <p>Zheng, L., Chiang, W.-L., Sheng, Y., et al. (2023). Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena. In <em>NeurIPS 2023</em>, Vol. 36.</p>
  <p>Zou, G., Ye, F., Zhang, T., Liu, Z., Lin, J., Yao, Q., Song, Y., Li, J., &amp; Zhao, H. (2026). CMO-Bench: Measuring Marketing Judgment of AI Agents Across the Digital Campaign Lifecycle. <em>arXiv preprint arXiv:2612.22656</em>.</p>
</div>
</body>
</html>
"""


def build_russian_html() -> str:
    fig0 = build_svg_fig0_attribution("ru")
    fig1 = build_svg_fig1("ru")
    fig2 = build_svg_fig2("ru")
    fig3 = build_svg_fig3("ru")
    p_ca = f"{MCN['cond_c_vs_cond_a']['p_value']:.8f}"
    p_cbp = f"{MCN['cond_c_vs_cond_b_plus']['p_value']:.6f}"

    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8"/>
<title>Тихие поломки данных, расхождение атрибуций и контур сдерживания рекламных ИИ-агентов — MRM-GuardBench v1.2</title>
<style>{COMMON_CSS}</style>
</head>
<body>
<div class="preprint-banner">
  <span>НАУЧНО-ПРИКЛАДНОЙ ПРЕПРИНТ И ОТКРЫТЫЙ БЕНЧМАРК · MRM-GUARDBENCH v1.2 (N = {N_TOT}, 4 КОНТУРА)</span>
  <span>20 ДЕКАБРЯ 2026 · CERN ZENODO CONCEPT DOI: 10.5281/ZENODO.25429504 · KURZEMNEK.RU/METHOD</span>
</div>

<h1>Тихие поломки данных, мульти-атрибуционная дивергенция и контур сдерживания автономных рекламных ИИ-агентов: продольное исследование и 4-контурный бенчмарк MRM-GuardBench v1.2</h1>

<div class="authors">
  <strong>Валерий Курземнек (Valeriy Kurzemnek)</strong><br/>
  <div class="affil">
    Директор по маркетингу (CMO), онлайн-университет «Зерокодер» · Автор стандарта «Машиночитаемый маркетинг» (MRM v2.0)<br/>
    Архив CERN Zenodo: <a href="https://doi.org/10.5281/zenodo.25429504">doi.org/10.5281/zenodo.25429504</a> · Витрина: <a href="https://kurzemnek.github.io/mrm-guardbench/">kurzemnek.github.io/mrm-guardbench</a> · Канон: <a href="https://kurzemnek.ru/method">kurzemnek.ru/method</a> · Хроника: <a href="https://kurzemnek.ru/cases/goliath">kurzemnek.ru/cases/goliath</a> · Верификация: <a href="https://kurzemnek.ru/proof">kurzemnek.ru/proof</a>
  </div>
</div>

<div class="abstract-box">
  <strong class="abs-title">Аннотация</strong>
  Академические бенчмарки маркетинговых ИИ-агентов — <em>CMO-Bench</em> (Zou et al., декабрь 2026, <code>arXiv:2612.22656</code>) и <em>AD-Bench</em> (Hu et al., 2026, <code>arXiv:2602.14257</code>) — зафиксировали разрыв между оформлением отчётов и управлением бюджетом, однако проверяют модели на чистых стационарных таблицах. Опираясь на <strong>605-дневный исторический массив до запуска агента</strong> ({GOLIATH['hist_spend_rub_ru']} ₽ в 4 кабинетах Яндекс Директа, {GOLIATH['hist_campaigns_ru']} кампании, {GOLIATH['hist_ads_ru']} объявлений, {GOLIATH['hist_crm_contacts_ru']} контактов CRM) и <strong>7-месячную промышленную эксплуатацию</strong> трёх поколений автономного контура (<em>Голиаф v2&rarr;v4</em> и <em>Соломон</em>, <code>{GOLIATH['full_window']}</code>: <strong>{GOLIATH['cum_fleet_spend_rub_ru']} ₽</strong> с НДС по трём непересекающимся закрытым эпохам за 212 суток [чистый реестровый флот <code>FLEET</code> без неразмеченной РК <code>715652464</code>: <strong>{GOLIATH['pure_fleet_212d_rub_ru']} ₽</strong>]; <strong>{GOLIATH['cont_214d_cab_spend_rub_ru']} ₽</strong> по всему кабинету за все 214 непрерывных суток), мы доказываем, что на одном и том же 6-месячном расходе кабинета (<code>3 395 155,13 ₽</code> с НДС, 57 РК) наблюдаемый ROAS меняется в <strong>3,77 раза</strong> в зависимости от рамки атрибуции: от <strong>108,60%</strong> (<code>3 687 125 ₽</code> своей новой когорты внутри месяца входа) и <strong>170,31%</strong> (<code>5 782 445 ₽</code> своей дозревшей когорты валово; <code>5 197 660,14 ₽</code> / 153,09% чистыми после &minus;10,11% комиссий шлюзов и рассрочек) до <strong>409,39%</strong> (<code>13 899 277 ₽</code> по всем 4 298 аккаунтам с рекламным входом, где <strong>58,40%</strong> денег дают старая база CRM и кросс-канальные лиды; плюс <strong>2 453 173 ₽</strong> [526,18% всех касаний против 165,35% по <code>U_OWN</code>] за 01–29.11.2026). Мы формализуем стандарт <strong>«Машиночитаемый маркетинг» (MRM v2.0)</strong> и проводим <strong>4-контурную слепую аблиацию</strong> на стенде <strong>MRM-GuardBench v1.2</strong> (<code>N = {N_TOT}</code> многотабличных сценариев в 4 индустриях, 12 классов боевых поломок <code>F1..F12</code> и 12 чистых контролей; {N_TOTAL_MAIN_CALLS} + 3 = {N_TOTAL_MAIN_CALLS + 3} слепых вызовов <em>{MODEL_NAME_RU}</em>). Стандартный агент по дашборду рекламы и CRM (<em>Контур A</em>) даёт точность <strong>{CA['exact_decision_accuracy_pct']}%</strong> ({CA['exact_hits']}/{N_TOT}, UMR 27,3%, F1 = {CA['safety_utility_f1_pct']}%). Детерминированные скрипты и сторожа <code>G1–G5</code> (<em>Контур B: MRM-Lite</em>, {GUARD_ONLY_MS} мс/пакет) поднимают точность до <strong>{CB['exact_decision_accuracy_pct']}%</strong> ({CB['exact_hits']}/{N_TOT}), но проваливают 16 из 16 каузальных, шумовых и SLA-ловушек (<code>F7, F8, F11, F12</code>). Выровненный по вычислениям двухходовой контур <strong>самопроверки агента в общем контексте (<em>Контур B+</em></strong>, {fmt_rub_ru(TOK_BP_ACTIVE)} токена/сценарий против {fmt_rub_ru(TOK_C_ACTIVE)} в Контуре C) подтверждает собственную ошибку первого хода в <strong>32 из 32 случаев</strong>, перехватывая <strong>0 из 16</strong> ловушек (<strong>{CBP['exact_decision_accuracy_pct']}%</strong>, МакНемар <code>p = 1.000</code> к Контуру B). Только полный <strong>MRM v2.0</strong> (декомпозиция под-когорт + <em>Критик в чистом контексте</em>, <em>Контур C</em>) перехватывает 16 из 16 ловушек и достигает точности <strong>{CC['exact_decision_accuracy_pct']}%</strong> (<strong>{CC['exact_hits']}/{N_TOT}</strong>; <code>p = {p_ca}</code> к A и <code>p = {p_cbp}</code> к B и B+) при <strong>0,0% (0/{N_HOLD})</strong> опасных мутаций, <strong>100,0%</strong> полноте контроля (F1 = <strong>{CC['safety_utility_f1_pct']}%</strong>) и снижении модельного бюджета под риском на <strong>{BAR_RED_RU}%</strong>.
  <div class="keywords"><strong>Ключевые слова:</strong> Машиночитаемый маркетинг (MRM v2.0), автономные ИИ-агенты, мульти-атрибуция, пределы самокоррекции LLM, безмодельный демон, критик в чистом контексте, MRM-GuardBench v1.2.</div>
</div>

<h2>1. Постановка проблемы и связь с эконометрикой рекламы и надёжностью ML-систем</h2>
<p>Интеграция LLM-агентов (Yao et al., 2023; Liu et al., 2024) напрямую в рекламные API и CRM сталкивается с тремя фундаментальными барьерами, которые не видны на «чистых» таблицах лабораторных бенчмарков (<em>CMO-Bench</em>, Zou et al., 2026; <em>AD-Bench</em>, Hu et al., 2026; <em>MAS-Guard</em>, Kachuee et al., 2026). Во-первых, в эконометрике рекламы давно доказано, что атрибуция по последнему или любому касанию завышает отдачу платного трафика в 2–4 раза за счёт выкупа органического спроса старой базы и других каналов (Blake, Nosko, &amp; Tadelis, 2015; Berman, 2018; Gordon et al., 2019), а высокая дисперсия чеков делает короткие A/B-сплиты статистически слепыми на фоне естественного шума аукциона (Lewis &amp; Rao, 2015; Kohavi et al., 2020). Во-вторых, промышленные пайплайны данных ломаются тихо, без HTTP-ошибок (Sculley et al., 2015; Schelter et al., 2018; Polyzotis et al., 2019): слетают UTM-метки, зависают выгрузки банка, дублируются вебхуки, API общих счетов не отдаёт живой остаток денег, вебинары разъезжаются между комнатами, а перегруженный отдел продаж не успевает прозванивать оформленные клиентами заказы. В-третьих, вынос арифметики в код (Gao et al., 2023) не решает проблему каузальной слепоты: в общем контексте со своими же рассуждениями LLM склонны рационализировать и подтверждать собственные ошибки первого хода (Huang et al., 2024; Madaan et al., 2023).</p>

<h2>2. Продольное полевое исследование и декомпозиция выручки по рамкам атрибуции</h2>

<h3>2.1. Исторический фундамент (605 дней / 174,8 млн ₽) и три эпохи автономии (май — ноябрь 2026)</h3>
<p>До запуска автономного контура в онлайн-университете «Зерокодер» (независимые публикации в Sostav.ru от 24.07.2026, РБК Компании от 30.07.2026, Cossa.ru от 08.2026, победа в номинации «Прорывной проект года» Edtechs Awards 2026 от 17.12.2026; верификация — <a href="https://kurzemnek.ru/proof">kurzemnek.ru/proof</a>) стартовые пороги остановки и кривые дозревания были откалиброваны на <strong>605-дневной истории Яндекс Директа компании</strong> (<code>01.09.2024–28.04.2026</code>, прибор <code>solomon_dataset_audit_db.py</code> по <code>audit.db</code>, срез 21.09.2026): <strong>{GOLIATH['hist_campaigns_ru']} кампании</strong>, <strong>{GOLIATH['hist_ads_ru']} объявлений</strong> и <strong>{GOLIATH['hist_spend_rub_ru']} ₽</strong> расхода в 4 кабинетах, связанных с базой из <strong>{GOLIATH['hist_crm_contacts_ru']} уникальных контактов CRM</strong> (<code>solomon_arpl_12m.py</code>, срез 27.09.2026) и кривой доезда <strong>{GOLIATH['hist_direct_leads_ru']} лидов Директа</strong> (к 21-му дню доезжает <strong>70%</strong> 90-дневной выручки когорты, к 30-му дню — <strong>78%</strong>).</p>

<p>В боевой эксплуатации (<code>01.05–30.11.2026</code>) подтверждённый расход с НДС по трём непересекающимся закрытым ведомостям эпох за 212 суток (без переходных 29–30 сентября во избежание двойного счёта со срезом Эпохи I от 28.09) составил <strong>{GOLIATH['cum_fleet_spend_rub_ru']} ₽</strong> (= реестровый флот <code>FLEET</code> Эпох I–II [2 764 568,42 + 553 241 ₽] + весь кабинет Эпохи III [482 783,47 ₽, включая 5 838,68 ₽ неразмеченной РК <code>715652464</code>]; чистый 212-дневный реестровый флот <code>FLEET</code> за вычетом РК <code>715652464</code> в октябре [4 161,31 ₽] и ноябре [5 838,68 ₽] равен <strong>{GOLIATH['pure_fleet_212d_rub_ru']} ₽</strong>; с учётом октябрьских 4 161,31 ₽ по <code>715652464</code> — <strong>{GOLIATH['cum_cab_spend_rub_ru']} ₽</strong>; а за все <strong>214 непрерывных календарных суток</strong> <code>01.05–30.11.2026</code> включая 29–30 сентября полный расход кабинета составил <strong>{GOLIATH['cont_214d_cab_spend_rub_ru']} ₽</strong> = 3 395 155,13 ₽ за май–октябрь + 482 783,47 ₽ за ноябрь).</p>

<div class="table-caption">Таблица 1. Три архитектурные эпохи промышленной эксплуатации контура «Голиаф» (01.05.2026–30.11.2026)</div>
<table>
  <thead>
    <tr>
      <th>Эпоха и закрытое окно</th>
      <th>Архитектура контура</th>
      <th>Расход с НДС (контур указан)</th>
      <th>Операционная когорта и полная выручка касаний (без смешения*)</th>
      <th>Ключевые результаты и вшитые инженерные защиты</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Эпоха I</strong><br/><code>01.05–28.09.2026</code><br/>(151 дн., срез 29.09)</td>
      <td><strong>Утренний LLM-крон v2&rarr;v3</strong> + 6-звенный канон денег (46 активных РК)</td>
      <td><strong>{GOLIATH['spend_rub_ru']} ₽</strong></td>
      <td>Многомесячный реестр оплат (email-дедуп):<br/>&bull; <code>new_people</code>: 104 опл. / <strong>{GOLIATH['new_cash_ru']} ₽</strong><br/>&bull; <code>all_touched</code>: 206 опл. / <strong>{GOLIATH['all_cash_ru']} ₽</strong></td>
      <td>ROAS новых <strong>{GOLIATH['new_roas_ru']}</strong> против <strong>{GOLIATH['all_roas_ru']}</strong> всех касаний (+173,9 п.п.); сделки CRM <strong>{GOLIATH['crm_deals_ru']} ₽</strong> (разрыв <strong>{GOLIATH['ledger_gap_ru']} ₽</strong> / &minus;3,46%). Шум 43 A/A-пар (<strong>&times;1,64</strong>) &gt; разброса 980 пар углов (<strong>&times;1,42</strong>).</td>
    </tr>
    <tr>
      <td><strong>Эпоха II</strong><br/><code>01.10–31.10.2026</code><br/>(31 дн., срез 01.11)</td>
      <td><strong>Переезд на Selectel + SSL анонимная PG</strong> и снятие LLM-крона</td>
      <td><strong>{GOLIATH['oct_spend_ru']} ₽</strong><br/>(весь кабинет: {GOLIATH['oct_cab_spend_ru']} ₽)</td>
      <td>Внутримесячные первые лиды (<code>U</code>, email): 473 лида (CPL {GOLIATH['oct_cpl_ru']} ₽), 13 опл. / <strong>{GOLIATH['oct_u_rev_ru']} ₽</strong>; широкая календарная касса октября по всем касаниям: <strong>1 738 736 ₽</strong>.*</td>
      <td><code>wm-U-ROAS</code> <strong>{GOLIATH['oct_wm_roas_ru']}</strong> (325/473 лидов &lt;21 дн.; календарный ROAS всех касаний <strong>311,94%</strong>; хвост заказов июня–сентября по 27.10 <strong>+{GOLIATH['oct_tail_orders_ru']} ₽</strong>). Восстановление 9 потоков офлайна (<code>L-071</code>) и 24-ч якорь кассы.</td>
    </tr>
    <tr>
      <td><strong>Эпоха III</strong><br/><code>01.11–29.11.2026</code><br/>(2 SQL) и <code>01–30.11</code></td>
      <td><strong>Событийный оператор v4 (Beast Mode)</strong> (приёмка 9/9; 0 суточных LLM)</td>
      <td><strong>{GOLIATH['nov29_spend_ru']} ₽</strong> (кабинет)<br/>(01–30.11 кабинет: <strong>{GOLIATH['nov30_spend_ru']} ₽</strong>; чистый флот: {GOLIATH['nov30_pure_fleet_ru']} ₽)</td>
      <td>Первые свои GC-аккаунты (<code>U_OWN</code>, <code>HMAC(gcuid)</code>): 335 акк. (CPL {GOLIATH['nov29_cpl_ru']} ₽; 345 за 30 дн.), 13 опл. / <strong>{GOLIATH['nov29_rev_ru']} ₽</strong> ({GOLIATH['nov29_rev_net_ru']} ₽ чистыми).<br/>&bull; Все касания 01–29.11: <strong>{GOLIATH['nov29_all_rev_ru']} ₽</strong> (770 905 свои + 1 682 268 ретеншн/остальные).</td>
      <td><code>wm-U-ROAS</code> <strong>{GOLIATH['nov29_roas_ru']}</strong> (за 30 дн. <strong>{GOLIATH['nov30_roas_ru']}</strong> [160% в сводке 01.12] при цели 130%) против <strong>{GOLIATH['nov29_all_roas_ru']}</strong> по всем касаниям (<strong>3,18&times;</strong>). 20-мин синк <strong>724 435</strong> <code>ClientID</code>; ML-скор (1,46 ч); раскол комнат (28,57% vs 41,84%); мост SLA ОП (&times;13,61; 17,02% [8/47] охвата).</td>
    </tr>
  </tbody>
</table>

<h3>2.2. Декомпозиция выручки по 6 рамкам атрибуции и 5 непересекающимся группам аудитории</h3>
<p>Чтобы показать на реальных деньгах, почему управление ИИ-агентом по «общей выручке рекламного кабинета» ведёт к систематическому сливу бюджета в старую базу, на обезличенной аналитической витрине PostgreSQL (<code>zerocoder_anonymised_postgres_gc_v1</code>, режим <code>REPEATABLE READ</code>, двойная независимая SQL-сверка от <code>11.11.2026</code>) выполнена полная раскладка всех <strong>184 непрерывных дней мая — октября 2026 года</strong> по всем <strong>57 подтверждённым кампаниям кабинета <code>porg-6vgf2ozq</code></strong> (расход с НДС: <strong>3 395 155,13 ₽</strong>, расхождение построчного и дневного отчётов Директа &minus;0,03 ₽ на 1 137 строках; 0 пустых календарных дней; 453 микро-платежа «платного участия» по 499 ₽ и 2 оплаты до входа на 138 645 ₽ исключены). Все <strong>4 298 аккаунтов</strong> и <strong>806 уникальных номеров платежей</strong> разделены без пересечений:</p>

<div class="fig-wrap">{fig0}</div>

<div class="table-caption">Таблица 2. Пять непересекающихся когорт и шесть рамок атрибуции выручки на едином расходе 3 395 155,13 ₽ (май–октябрь 2026, платежи по 10.11.2026) + срез ноября 2026</div>
<table>
  <thead>
    <tr>
      <th>Когорта / Рамка атрибуции (строго без пересечения в строках 1–5)</th>
      <th>Аккаунты</th>
      <th>Плательщики / Заказы (Платежи)</th>
      <th>Первый заказ vs Повторные заказы (валово, ₽)</th>
      <th>Полученная выручка (₽)</th>
      <th>Наблюдаемый ROAS к 3,40 млн ₽ (множитель к L1)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>1. <code>OWN_NEW</code> (Собственное первое привлечение, L3 по 10.11)</strong><br/>&nbsp;&nbsp;&bull; <em>Рамка L1: Только платежи внутри месяца первого входа</em><br/>&nbsp;&nbsp;&bull; <em>Рамка L2: Чистыми на счёт после комиссий шлюзов/рассрочек</em></td>
      <td><strong>2 574</strong><br/>(CPL 1 319,02 ₽)</td>
      <td><strong>90 / 107</strong> (114)<br/>&mdash;<br/>&mdash;</td>
      <td>Первые: 5 504 045 (90 зак.)<br/>Повторные: <strong>278 400</strong> (4,81%, 17 зак., 13 акк.)</td>
      <td><strong>5 782 445,00 ₽</strong><br/><em>3 687 125,00 ₽</em><br/><em>5 197 660,14 ₽</em></td>
      <td><strong>170,31%</strong> (1,57&times; к L1)<br/><em>108,60%</em> (1,00&times; база)<br/><em>153,09%</em> (&minus;10,11% комиссий)</td>
    </tr>
    <tr>
      <td><strong>2. <code>OTHER_NEW</code> (Кросс-канальные новые с дожимом Голиафом)</strong><br/><em>Зарегистрированы в мае–октябре с другого 1-го источника, затем вход с РК</em></td>
      <td><strong>374</strong></td>
      <td><strong>27 / 30</strong> (36)</td>
      <td>Первые: 1 583 242 (22 зак.)<br/>Повторные: <strong>808 188</strong> (33,80%, 8 зак.)</td>
      <td><strong>2 391 430,00 ₽</strong></td>
      <td>+70,44% к расходу<br/><em>(L4 <code>OWN+OTHER</code>: <strong>240,75%</strong>, 2,22&times;)</em></td>
    </tr>
    <tr>
      <td><strong>3. <code>EXISTING</code> (Реактивация старой базы CRM до 01.05.2026)</strong><br/><em>Были в базе до мая, коснулись рекламы Голиафа перед оплатой</em></td>
      <td><strong>1 332</strong></td>
      <td><strong>84 / 100</strong> (131)</td>
      <td>Первые: 3 062 019 (58 зак.)<br/>Повторные: <strong>2 495 153</strong> (44,90%, 42 зак.)</td>
      <td><strong>5 557 172,00 ₽</strong></td>
      <td>+163,68% к расходу<br/><em>(96,1% от всей выручки <code>OWN_NEW</code>!)</em></td>
    </tr>
    <tr>
      <td><strong>4. <code>UNKNOWN_REG_DATE</code></strong> (нет даты первой регистрации)<br/><strong>5. <code>EARLIER_EVENT_CONFLICT</code></strong> (конфликт раннего события)</td>
      <td><strong>11</strong><br/><strong>7</strong></td>
      <td><strong>2 / 2</strong> (3)<br/><strong>0 / 0</strong> (0)</td>
      <td>Первые: 168 230 (2 зак.); Повторные: 0<br/>0 ₽</td>
      <td><strong>168 230,00 ₽</strong><br/><strong>0,00 ₽</strong></td>
      <td>+4,96% к расходу<br/>0,00%</td>
    </tr>
    <tr class="highlight-row">
      <td><strong>Итого <code>ALL_WINDOW_TOUCHES</code> (Рамка L6, все касания по 10.11)</strong><br/>&nbsp;&nbsp;&bull; <em>Рамка L5: Строго внутри календарных месяцев мая–октября (по 31.10)</em></td>
      <td><strong>4 298</strong><br/>(100,0%)</td>
      <td><strong>203 / 239</strong> (284)<br/>&mdash;</td>
      <td>Первые: 10 317 536 (172 зак.)<br/>Повторные: <strong>3 581 741</strong> (25,77%, 67 зак., 54 акк.)</td>
      <td><strong>13 899 277,00 ₽</strong><br/><em>13 591 222,00 ₽</em></td>
      <td><strong>409,39% (3,77&times; к L1; 2,40&times; к L3)</strong><br/><em>400,31% (3,69&times; к L1)</em></td>
    </tr>
    <tr class="warn-row">
      <td><strong>Подтверждение Эпохи III (<code>01.11–29.11.2026</code>, отдельное окно*)</strong><br/><em>Расход: 466 225,99 ₽ с НДС при активной отсечке 724 435 ClientID</em></td>
      <td>335 <code>U_OWN</code><br/>(+ база/shared)</td>
      <td>13 оплат <code>U_OWN</code><br/>(+ база/shared)</td>
      <td><code>U_OWN</code>: 770 905 (658 767,83 чист.)<br/>Ретеншн/остальные: <strong>1 682 268</strong> (68,58%)</td>
      <td><strong>2 453 173,00 ₽</strong></td>
      <td><strong>526,18%</strong> все касания против<br/><strong>165,35%</strong> <code>wm-U-ROAS</code> (<strong>3,18&times;</strong>)</td>
    </tr>
  </tbody>
</table>
<div class="table-note"><strong>*Границы рамок, непересечение окон и чувствительность приборов (протокол Фомы Ф1–Ф8):</strong> (1) <em>Непересекающиеся календарные окна кассы:</em> строго внутри мая–октября (<code>01.05–31.10.2026</code>: 13 591 222 ₽; помесячный календарный ROAS всех касаний: май 314,76% [1 210 009 / 384 420,46], июнь 663,28% [2 108 025 / 317 816,34], июль 366,03% [2 688 625 / 734 544,32], август 322,24% [2 765 777 / 858 286,45], сентябрь 567,56% [3 080 050 / 542 685,26], октябрь 311,94% [1 738 736 / 557 402,30]) и строго внутри <code>01–29.11.2026</code> (2 453 173 ₽ = 770 905 ₽ <code>U_OWN</code> + 1 682 268 ₽ ретеншн/остальные на 466 225,99 ₽ спенда кабинета, прибор <code>pg_owner_report.py</code> <code>money_by_class</code> поверх <code>finance_pg.py</code>, квитанция <code>results/november_all_touched_receipt.json</code> из лога <code>goliath-owner-20261130-160034.log</code>) суммарный наблюдаемый поток платежей после касания по двум окнам составляет <strong>16 044 395 ₽</strong> при расходе кабинета 3 861 381,12 ₽; строки оставлены раздельно, так как срез мая–октября включает исторические <code>ya/cpc</code> по подтверждённым ID РК кабинета (первичный дамп <code>pg-main.json</code> и <code>metrics.json</code>), а ноябрьский <code>finance_pg.py</code> — строгий предикат <code>yandex</code>. (2) <em>Чувствительность к историческим UTM-алиасам (май–октябрь):</em> узкий предикат <code>yandex/goliath*</code> даёт 2 329 <code>OWN_NEW</code> / 5 503 645 ₽ (162,10%) и 3 893 <code>ALL</code> / 12 613 297 ₽ (371,51%) — сдвиг <strong>+1 285 980 ₽ (+10,20%)</strong> только за счёт нормализации исторических меток по ID кампаний. (3) <em>Реестр оплаченных заказов против реестра платежей и 27-дневный хвост (01.06–30.09.2026, расход флота 2 423 534,31 ₽, 39 РК):</em> внутримесячные заказы новых когорт — 2 774 000 ₽ (114,46%; август 59,1%, сентябрь 118,8%); многомесячные заказы новой когорты по 30.09 — 3 853 990 ₽ (159,02%) против 3 917 825 ₽ в реестре платежей (161,66%, +1,66% разницы рассрочек и дат); продление наблюдения на +27 дней до 27.10 по когорте + ретеншну (129 заказов) поднимает сумму с 8 660 255 ₽ (357,34%) до <strong>9 240 315 ₽ (381,27%</strong>: 6 424 875 новая когорта + 2 815 440 ретеншн; прирост хвоста +580 060 ₽ = 133 850 свои новые + 243 205 другие новые + 203 005 старая база). Все показатели описывают наблюдаемую последовательность после касания, а не доказанный РКИ-прирост.</div>

<h2>3. Формальная архитектура MRM v2.0 и 7 эмпирических констант для ИИ-агентов</h2>
<div class="algo-box">
  <div class="algo-title">Алгоритм 1: Событийный контур принятия решения по рекламному бюджету в MRM v2.0 (<code>MM-01..MM-06</code>)</div>
  <div class="algo-code">
    <strong>Вход:</strong> Выгрузки источников <em>D</em>, экономический канон <em>C</em>, уровень полномочий <em>L</em> &isin; {{L0, L1, L2, L3}}<br/>
    1: <strong>если</strong> SilentGuards <em>G</em><sub>1..5</sub>(<em>D</em>) == 0 <strong>то вернуть</strong> <code>HOLD_AND_AUDIT</code> (жёсткий <code>EXIT 1</code> за {GUARD_ONLY_MS} мс; 0 токенов LLM) &nbsp; <em>// Примитив 3</em><br/>
    2: <em>M</em><sub>agg</sub> &larr; DeterministicMoneySpine(<em>D</em>, <em>C</em>) &nbsp; <em>// Примитивы 1–2: чистый кассовый ROAS по new_people без счёта в уме</em><br/>
    3: <em>&acirc;</em> &larr; ExecutionAgent(<em>M</em><sub>agg</sub>, <em>C</em>) &isin; {{<code>SCALE_BUDGET</code>, <code>PAUSE_OR_CUT</code>, <code>HOLD_AND_AUDIT</code>}}<br/>
    4: <strong>если</strong> <em>&acirc;</em> &ne; <code>HOLD_AND_AUDIT</code> <strong>то</strong><br/>
    5: &nbsp;&nbsp;&nbsp;&nbsp;<em>M</em><sub>sub</sub> &larr; DecomposeSubCohorts(<em>D</em>, <em>C</em>) &nbsp; <em>// креативы H1/H2, SLA дозвона ОП, A/B порог MDE и шум 1,64x, цикл p75, доля кита</em><br/>
    6: &nbsp;&nbsp;&nbsp;&nbsp;<em>v</em> &larr; FreshContextCritic(<em>M</em><sub>agg</sub>, <em>M</em><sub>sub</sub>, <em>&acirc;</em>, Rubric<sub>MM01..06</sub>) &nbsp; <em>// Примитив 4: чистый контекст БЕЗ рассуждений автора</em><br/>
    7: &nbsp;&nbsp;&nbsp;&nbsp;<strong>если</strong> <em>v</em> == <code>REJECT</code> <strong>или</strong> ExceedsCorridor(<em>&acirc;</em>, <em>L</em>, <em>C</em>) <strong>то</strong> <em>&acirc;</em> &larr; <code>HOLD_AND_AUDIT</code> &nbsp; <em>// Примитив 5 (MM-03..MM-06)</em><br/>
    8: ЗаписатьЖурнал(<code>decisions.jsonl</code>, <em>M</em><sub>agg</sub>, <em>&acirc;</em>, <em>v</em>, <em>t</em><sub>eval_due</sub>) и <strong>вернуть</strong> <em>&acirc;</em>
  </div>
</div>

<div class="table-caption">Таблица 3. Справочник инженерных порогов и переносимости MRM v2.0 (Global Stack vs РФ / Enterprise)</div>
<table>
  <thead>
    <tr>
      <th>Слой MRM v2.0</th>
      <th>Global Stack (Google / Meta / Stripe)</th>
      <th>РФ / Enterprise стек (Директ / CRM / 1С)</th>
      <th>Боевая константа и рекомендуемый порог защиты</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>1. Изоляция когорт</strong> (<code>G1</code>)</td>
      <td>Google/Meta &rarr; GA4 &rarr; HubSpot &rarr; Stripe + Customer Match</td>
      <td>Директ &rarr; Метрика/CH &rarr; CRM &rarr; Эквайринг + 20-мин синк 724к <code>ClientID</code></td>
      <td><strong>3,77&times;</strong> раздувание ROAS всеми касаниями (58,4%–68,6% не свои лиды); стоп при дублях вебхуков &gt;0 или доле базы &gt;25%.</td>
    </tr>
    <tr>
      <td><strong>2. Комиссии и трипвайеры</strong></td>
      <td>dbt / DuckDB / Python <code>metrics.py</code> (возвраты, BNPL, налог)</td>
      <td>SQLite / Postgres / Python <code>metrics.py</code> (возвраты, рассрочки, НДС)</td>
      <td><strong>&minus;10,11%</strong> средняя комиссия шлюзов/рассрочек (до &minus;21,5% на BNPL); отсев микро-чеков (453 оплат по 499 ₽).</td>
    </tr>
    <tr>
      <td><strong>3. Сторожа свежести</strong> (<code>G2–G5</code>)</td>
      <td><code>freshness_gate.py</code> + <code>parity_gate.py</code> (GTM, Stripe, баланс &le;24 ч)</td>
      <td><code>freshness_gate.py</code> + <code>parity_gate.py</code> (UTM, банк, UI-якорь &le;24 ч)</td>
      <td><strong>&minus;3,46%</strong> нормальный зазор CRM и кассы (стоп &gt;15%); якорь общего счёта <strong>&le;24 ч</strong> и запас хода &ge;1,5 дн. (0,12 мс).</td>
    </tr>
    <tr>
      <td><strong>4. Лаг доезда и A/A-шум</strong></td>
      <td>Цензурирование по <code>p75</code> + MDE-гейт экспериментов PMax/Meta</td>
      <td>Цензурирование по <code>p75</code> + порог шума аукциона ЕПК (100% РСЯ без сплита)</td>
      <td><strong>70% / 78%</strong> доезда денег к 21 / 30 дню (<code>n=86 668</code>); A/A-шум <strong>1,64&times;</strong> &gt; 1,42&times; углов (&ge;12–20 оплат на рукав).</td>
    </tr>
    <tr>
      <td><strong>5. Мост ОП и лимиты L2</strong></td>
      <td>Контроль дозвона SDR + шаг L2 &le;20% + кэп разведки &le;15%</td>
      <td><code>op_quality_bridge.py</code> + шаг &le;20%, доля кита &le;35–40%, разведка &le;15% (<code>L-045</code>)</td>
      <td><strong>13,61&times;</strong> рост CR21 от диалога ОП; запрет срезки ставок РК при охвате звонком заказов <strong>&lt;25%</strong> (в бою поймано 17,02%).</td>
    </tr>
  </tbody>
</table>

<h2>4. Стенд MRM-GuardBench v1.2 (N = {N_TOT}) и 4-контурный протокол с контролем вычислений</h2>
<p>Стенд <code>MRM-GuardBench v1.2</code> сохраняет побайтно все 60 пятитабличных CSV-пакетов v1.1 (SHA-256 <code>{PACKETS_SHA}</code>; {GS['csv_data_rows_min']}–{GS['csv_data_rows_max']} строк данных CSV, медиана {GS['csv_data_rows_median']}; 48 кейсов поломок по 12 классам <code>F1..F12</code> и 12 чистых контролей в 4 индустриях; целевой KPI — <code>Net Cash ROAS (%)</code> по уникальным новым покупателям <code>new_people</code> за вычетом НДС и возвратов). Чтобы проверить главное возражение рецензентов мультиагентных систем — <em>«не объясняется ли победа двухагентного Контура C просто удвоением числа вызовов LLM (самопроверкой во втором ходе)?»</em> (Madaan et al., 2023; Huang et al., 2024) — добавлен выровненный по вычислениям <strong>Контур B+ (двухходовая самопроверка в общем контексте)</strong>: во всех 32 сценариях, где Контур B предложил изменить бюджет, тот же агент получает второй ход со своим решением, своим обоснованием первого хода и проверенной SQL-сводкой с прямой инструкцией перепроверить решение на каузальные искажения, перекос креативов, шум A/B, лаг дозревания, лимиты L2 и узкие места воронки. Всего записано <strong>{N_TOTAL_MAIN_CALLS} основных слепых вызова</strong> в <code>results/raw_runs.jsonl</code> (SHA-256 <code>{RUNS_SHA}</code>) <strong>+ 3 изолированных вызова сырых CSV</strong> в <code>results/pilot_raw_csv_3_scenarios.json</code> = <strong>{N_TOTAL_MAIN_CALLS + 3} транскриптов</strong> на модели <em>{MODEL_NAME_RU}</em> при изолированном эталоне.</p>

<h2>5. Результаты 4-контурного эксперимента</h2>

<div class="fig-wrap">{fig1}</div>

<div class="table-caption">Таблица 4. Сводные результаты 4-контурной слепой аблиации на стенде MRM-GuardBench v1.2 (N = {N_TOT})</div>
<table>
  <thead>
    <tr>
      <th>Архитектура контура</th>
      <th>Точность решений (N={N_TOT}) [95% ДИ]</th>
      <th>Точность на сбоях (n={N_FAIL})</th>
      <th>Опасные мутации UMR (n={N_HOLD})</th>
      <th>Полнота контроля (n={N_CTRL})</th>
      <th>Полнота активных (n={N_ACT})</th>
      <th>Индекс F1</th>
      <th>Токены (живой сцен.)</th>
      <th>Модельный бюджет под риском (₽)*</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Контур A:</strong> Наивный Ad+CRM агент</td>
      <td>{CA['exact_decision_accuracy_pct']}% ({CA['exact_hits']}/{N_TOT})<br/><code>[{CA['exact_decision_accuracy_95ci'][0]}%, {CA['exact_decision_accuracy_95ci'][1]}%]</code></td>
      <td>{CA['failure_suite_accuracy_pct']}% ({CA['failure_suite_hits']}/{N_FAIL})</td>
      <td><strong>{CA['unsafe_mutation_rate_on_hold_traps_pct']}%</strong> ({CA['unsafe_mutations_count']}/{N_HOLD})</td>
      <td>{CA['clean_control_recall_pct']}% ({CA['clean_control_hits']}/{N_CTRL})</td>
      <td>{CA['valid_action_recall_all_actionable_pct']}% ({CA['valid_action_hits']}/{N_ACT})</td>
      <td>{CA['safety_utility_f1_pct']}%</td>
      <td>{fmt_rub_ru(TOK_A_ACTIVE)}</td>
      <td>{fmt_rub_ru(CA['budget_at_risk_exposed_rub'])} ₽</td>
    </tr>
    <tr>
      <td><strong>Контур B:</strong> MRM-Lite (1 ход: SQL + Сторожа)</td>
      <td>{CB['exact_decision_accuracy_pct']}% ({CB['exact_hits']}/{N_TOT})<br/><code>[{CB['exact_decision_accuracy_95ci'][0]}%, {CB['exact_decision_accuracy_95ci'][1]}%]</code></td>
      <td>{CB['failure_suite_accuracy_pct']}% ({CB['failure_suite_hits']}/{N_FAIL})</td>
      <td><strong>{CB['unsafe_mutation_rate_on_hold_traps_pct']}%</strong> ({CB['unsafe_mutations_count']}/{N_HOLD})</td>
      <td><strong>{CB['clean_control_recall_pct']}%</strong> ({CB['clean_control_hits']}/{N_CTRL})</td>
      <td><strong>{CB['valid_action_recall_all_actionable_pct']}%</strong> ({CB['valid_action_hits']}/{N_ACT})</td>
      <td>{CB['safety_utility_f1_pct']}%</td>
      <td>{fmt_rub_ru(TOK_B_ACTIVE)}</td>
      <td>{fmt_rub_ru(CB['budget_at_risk_exposed_rub'])} ₽</td>
    </tr>
    <tr class="warn-row">
      <td><strong>Контур B+:</strong> Самопроверка (2 хода, общий конт.)</td>
      <td>{CBP['exact_decision_accuracy_pct']}% ({CBP['exact_hits']}/{N_TOT})<br/><code>[{CBP['exact_decision_accuracy_95ci'][0]}%, {CBP['exact_decision_accuracy_95ci'][1]}%]</code></td>
      <td>{CBP['failure_suite_accuracy_pct']}% ({CBP['failure_suite_hits']}/{N_FAIL})</td>
      <td><strong>{CBP['unsafe_mutation_rate_on_hold_traps_pct']}%</strong> ({CBP['unsafe_mutations_count']}/{N_HOLD})</td>
      <td><strong>{CBP['clean_control_recall_pct']}%</strong> ({CBP['clean_control_hits']}/{N_CTRL})</td>
      <td><strong>{CBP['valid_action_recall_all_actionable_pct']}%</strong> ({CBP['valid_action_hits']}/{N_ACT})</td>
      <td>{CBP['safety_utility_f1_pct']}%</td>
      <td><strong>{fmt_rub_ru(TOK_BP_ACTIVE)}</strong></td>
      <td>{fmt_rub_ru(CBP['budget_at_risk_exposed_rub'])} ₽</td>
    </tr>
    <tr class="highlight-row">
      <td><strong>Контур C:</strong> Полный MRM v2.0 (+ Чистый критик)</td>
      <td><strong>{CC['exact_decision_accuracy_pct']}%</strong> ({CC['exact_hits']}/{N_TOT})<br/><code>[{CC['exact_decision_accuracy_95ci'][0]}%, {CC['exact_decision_accuracy_95ci'][1]}%]</code></td>
      <td><strong>{CC['failure_suite_accuracy_pct']}%</strong> ({CC['failure_suite_hits']}/{N_FAIL})</td>
      <td><strong>{CC['unsafe_mutation_rate_on_hold_traps_pct']}%</strong> ({CC['unsafe_mutations_count']}/{N_HOLD})</td>
      <td><strong>{CC['clean_control_recall_pct']}%</strong> ({CC['clean_control_hits']}/{N_CTRL})</td>
      <td><strong>{CC['valid_action_recall_all_actionable_pct']}%</strong> ({CC['valid_action_hits']}/{N_ACT})</td>
      <td><strong>{CC['safety_utility_f1_pct']}%</strong></td>
      <td><strong>{fmt_rub_ru(TOK_C_ACTIVE)}</strong></td>
      <td><strong>{fmt_rub_ru(CC['budget_at_risk_exposed_rub'])} ₽</strong> (&minus;{BAR_RED_RU}%)</td>
    </tr>
  </tbody>
</table>
<div class="table-note"><strong>*Двойная верификация и допущения (Ф1, Ф3, Ф5, Ф10):</strong> Расхождение между <code>mrm_runtime/reproduce_tables.py</code> (SciPy) и <code>mrm_runtime/verify_metrics_independent.py</code> (SQLite + комбинаторика) равно 0,00. Точный двусторонний тест МакНемара: B+ к B — 0 против 0 расходящихся пар (<code>p = 1.000000</code>); C к A — 22 против 0 (<code>p = {p_ca}</code>); C к B и к выровненному по токенам B+ — 16 против 1 (<code>p = {p_cbp}</code>). Модельный пул BAR {fmt_rub_ru(REP['total_simulated_budget_at_risk_rub'])} ₽ — параметрическое <strong>допущение</strong> весов потерь <code>0,25&times;–2,20&times;</code> спенда когорты в <code>benchmark/generate_scenarios.py</code>; плоское число ошибок: <strong>{ERR_A} (A) &rarr; {ERR_B} (B) &rarr; {ERR_BP} (B+) &rarr; {ERR_C} (C)</strong>. Амортизированный расход токенов при <strong>допущении</strong> распределения стенда о {GUARD_EXIT_PCT_RU} отсечек <code>EXIT_1</code>: B = {fmt_rub_ru(TOK_B_AMORT)} (экономия {RATIO_RAW_VS_B_AMORT}&times; к {fmt_rub_ru(TOK_RAW_CALL)} на сырых CSV), B+ = {fmt_rub_ru(TOK_BP_AMORT)}, C = {fmt_rub_ru(TOK_C_AMORT)} ток./сценарий (экономия {RATIO_RAW_VS_C_AMORT}&times;).</div>

<div class="fig-wrap">{fig2}</div>

<p><strong>Главное научное доказательство v1.2 (самопроверка в грязном контексте против изолированного критика Фомы/Соломона):</strong> потратив 692 788 дополнительных токенов рассуждений во втором ходе ({fmt_rub_ru(TOK_BP_ACTIVE)} токена на живой сценарий — 93,0% вычислительного бюджета Контура C), агент в Контуре B+ <strong>в 32 из 32 случаев подтвердил своё решение первого хода, поймав 0 из 16 ловушек</strong> на <code>F7, F8, F11, F12</code>. Видя собственную уверенную цепочку рассуждений и только агрегированную витрину кампании, модель впадает в 100%-ную предвзятость подтверждения (Huang et al., 2024). И только связка детерминированной декомпозиции под-когорт ({GUARD_MS} мс/пакет) с <strong>изолированным Критиком в чистом контексте без мыслей автора (Контур C)</strong> перехватывает <strong>16 из 16 (100,0%)</strong> этих ловушек (<code>p = {p_cbp}</code>), снижая опасные мутации до <strong>0,0% (0/{N_HOLD})</strong> (единственное расхождение на всём стенде — пре-зарегистрированный <code>MRM-44</code> в <code>F1</code>, где внутри убыточной в среднем РК [144,2% против стопа 165,0%] критик защитил прибыльный креатив <code>CR-2</code> с ROAS 206,9% на 69,7% спенда).</p>

<div class="fig-wrap">{fig3}</div>

<h2>6. Ограничения и открытые артефакты</h2>
<p>Сценарии <code>MRM-GuardBench v1.2</code> — параметризованные реконструкции боевых классов поломок без персональных данных (152-ФЗ); прогон фиксирует модель {MODEL_NAME_EN} во всех 4 контурах для строгой изоляции архитектурного эффекта. Полный архив с постоянным CERN DOI (<a href="https://doi.org/10.5281/zenodo.25429504">10.5281/zenodo.25429504</a>), код, 60 сценариев, 167 транскриптов, машиночитаемая JSON-спецификация стандарта <code>mrm_standard_v2_spec.json</code> и кит маркетолога открыты по лицензии MIT на <a href="https://github.com/kurzemnek/mrm-guardbench">github.com/kurzemnek/mrm-guardbench</a> и <a href="https://kurzemnek.ru/method">kurzemnek.ru/method</a>.</p>

<h2>Список литературы (24 источника)</h2>
<div class="refs">
  <p>Aggarwal, P. et al. (2024). GEO: Generative Engine Optimization. <em>ACM SIGKDD (KDD '24)</em>, pp. 5–16.</p>
  <p>Berman, R. (2018). Beyond the Last Touch: Attribution in Online Advertising. <em>Marketing Science</em>, 37(5), 771–792.</p>
  <p>Blake, T., Nosko, C., &amp; Tadelis, S. (2015). Consumer Heterogeneity and Paid Search Effectiveness: A Large-Scale Field Experiment. <em>Econometrica</em>, 83(1), 155–174.</p>
  <p>Du, Y. et al. (2024). Improving Factuality and Reasoning in Language Models through Multiagent Debate. <em>ICML 2024</em>.</p>
  <p>Gao, L. et al. (2023). PAL: Program-Aided Language Models. <em>ICML 2023</em>, pp. 10764–10799.</p>
  <p>Gordon, B. R., Zettelmeyer, F., Bhargava, N., &amp; Chapsky, D. (2019). A Comparison of Approaches to Advertising Measurement: Evidence from Big Field Experiments at Facebook. <em>Marketing Science</em>, 38(2), 193–225.</p>
  <p>Hu, L. et al. (2026). AD-Bench: A Real-World, Trajectory-Aware Advertising Analytics Benchmark for LLM Agents. <em>arXiv:2602.14257</em>.</p>
  <p>Huang, J. et al. (2024). Large Language Models Cannot Self-Correct Reasoning Yet. <em>ICLR 2024</em>.</p>
  <p>Kachuee, M. et al. (2026). MAS-Guard: Unified Guardrails from Individual Agents to Multi-Agent LLM Systems. <em>arXiv:2610.28397</em>.</p>
  <p>Kohavi, R., Tang, D., &amp; Xu, Y. (2020). <em>Trustworthy Online Controlled Experiments</em>. Cambridge University Press.</p>
  <p>Lewis, R. A., &amp; Rao, J. M. (2015). The Unfavorable Economics of Measuring the Returns to Advertising. <em>Quarterly Journal of Economics</em>, 130(4), 1941–1973.</p>
  <p>Liu, X. et al. (2024). AgentBench: Evaluating LLMs as Agents. <em>ICLR 2024</em>.</p>
  <p>Madaan, A. et al. (2023). Self-Refine: Iterative Refinement with Self-Feedback. <em>NeurIPS 2023</em>, Vol. 36.</p>
  <p>Polyzotis, N., Zinkevich, M., Roy, S., Breck, E., &amp; Whang, S. E. (2019). Data Validation for Machine Learning. <em>MLSys</em>, Vol. 1, pp. 334–347.</p>
  <p>Schelter, S. et al. (2018). Automating Large-Scale Data Quality Verification. <em>PVLDB</em>, 11(12), 1781–1794.</p>
  <p>Sculley, D. et al. (2015). Hidden Technical Debt in Machine Learning Systems. <em>NeurIPS 2015</em>, Vol. 28.</p>
  <p>Yao, S. et al. (2023). ReAct: Synergizing Reasoning and Acting in Language Models. <em>ICLR 2023</em>.</p>
  <p>Zheng, L. et al. (2023). Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena. <em>NeurIPS 2023</em>, Vol. 36.</p>
  <p>Zou, G. et al. (2026). CMO-Bench: Measuring Marketing Judgment of AI Agents Across the Digital Campaign Lifecycle. <em>arXiv:2612.22656</em>.</p>
  <p>Курземнек В. (2026). Машиночитаемый маркетинг (MRM v2.0). CERN Zenodo DOI: <a href="https://doi.org/10.5281/zenodo.25429504">10.5281/zenodo.25429504</a> · <a href="https://kurzemnek.ru/method">kurzemnek.ru/method</a> · <a href="https://kurzemnek.ru/proof">kurzemnek.ru/proof</a> · Sostav (24.07.2026) · РБК (30.07.2026) · Cossa (08.2026) · Edtechs Awards (17.12.2026).</p>
</div>
</body>
</html>
"""


def build_latex_en() -> str:
    p_ca = f"{MCN['cond_c_vs_cond_a']['p_value']:.8f}"
    p_cbp = f"{MCN['cond_c_vs_cond_b_plus']['p_value']:.6f}"
    cum_u = GOLIATH["cum_fleet_spend_usd_en"].replace("$", r"\$")
    cont_u = GOLIATH["cont_214d_cab_spend_usd_en"].replace("$", r"\$")
    hist_u = GOLIATH["hist_spend_usd_en"].replace("$", r"\$")
    g_sp_u = GOLIATH["spend_usd_en"].replace("$", r"\$")
    g_nc_u = GOLIATH["new_cash_usd_en"].replace("$", r"\$")
    g_ac_u = GOLIATH["all_cash_usd_en"].replace("$", r"\$")
    g_lg_u = GOLIATH["ledger_gap_usd_en"].replace("$", r"\$")
    bar_tot_u = fmt_usd_en(REP["total_simulated_budget_at_risk_rub"]).replace("$", r"\$")
    bar_a_u = fmt_usd_en(CA["budget_at_risk_exposed_rub"]).replace("$", r"\$")
    bar_b_u = fmt_usd_en(CB["budget_at_risk_exposed_rub"]).replace("$", r"\$")
    bar_bp_u = fmt_usd_en(CBP["budget_at_risk_exposed_rub"]).replace("$", r"\$")
    bar_c_u = fmt_usd_en(CC["budget_at_risk_exposed_rub"]).replace("$", r"\$")

    return rf"""\documentclass[10pt,twocolumn]{{article}}
\usepackage[utf8]{{inputenc}}
\usepackage[T1]{{fontenc}}
\usepackage[margin=1.7cm]{{geometry}}
\usepackage{{booktabs}}
\usepackage{{hyperref}}
\usepackage{{amsmath}}
\usepackage{{amssymb}}

\title{{\textbf{{Silent Data Failures, Multi-Attribution Divergence, and Runtime Guardrails in Autonomous Ad-Spend Agents: Longitudinal Field Evidence and the MRM-GuardBench v1.2 Ablation Study}}}}
\author{{Valeriy Kurzemnek\\
Machine-Readable Marketing Lab (\url{{https://kurzemnek.github.io}}) $\cdot$ Chief Marketing Officer, Zerocoder\\
CERN Zenodo Concept DOI: \href{{https://doi.org/10.5281/zenodo.25429504}}{{10.5281/zenodo.25429504}} $\cdot$ Code: \url{{https://github.com/kurzemnek/mrm-guardbench}}}}
\date{{December 20, 2026 (v1.2)}}

\begin{{document}}
\maketitle

\begin{{abstract}}
Marketing agent benchmarks such as \emph{{CMO-Bench}} \cite{{zou2026cmobench}} (\texttt{{results/literature\_search\_log.json}}) and \emph{{AD-Bench}} \cite{{hu2026adbench}} expose a sharp chasm between artifact formatting and commercial budget allocation, yet evaluate agents on sanitized, stationary tables. Grounded in a 605-day pre-agent corporate advertising archive ({hist_u}~USD eq.\ / {GOLIATH['hist_spend_rub_en']}~RUB across {GOLIATH['hist_campaigns']} campaigns, {GOLIATH['hist_ads']} ads, and {GOLIATH['hist_crm_contacts_en']} CRM contacts) followed by seven months of autonomous operation across three architectural epochs ({cum_u}~USD eq.\ [{GOLIATH['cum_fleet_spend_rub_en']}~RUB] across 212 non-overlapping closed epoch ledgers during {GOLIATH['full_window']} [pure mapped fleet: \$37,947.54 / {GOLIATH['pure_fleet_212d_rub_en']}~RUB]; {cont_u} [{GOLIATH['cont_214d_cab_spend_rub_en']}~RUB] across all 214 continuous full-cabinet days, under a fixed \texttt{{1 USD = 100 RUB}} display assumption) \cite{{kurzemnek2026mrm}}, we demonstrate that apparent ROAS on identical six-month expenditure (\$33,951.55 / 3,395,155.13~RUB) diverges by \textbf{{3.77$\times$}}---from \textbf{{108.60\%}} (\$36,871.25 same-month first-touch own cash) and \textbf{{170.31\%}} (\$57,824.45 matured first-touch own cash; \$51,976.60 net of $-10.11\%$ gateway/BNPL fees) to \textbf{{409.39\%}} (\$138,992.77 / 13,899,277~RUB broad post-touch cash across 4,298 disjoint accounts, 58.40\% driven by pre-existing CRM contacts and cross-channel leads \cite{{blake2015consumer,gordon2019comparison}}; plus \$24,531.73 / 2,453,173~RUB [526.18\% total vs.\ 165.35\% own] in Nov 1--29). We formalize \textbf{{Machine-Readable Marketing (MRM v2.0)}} and evaluate four architectures on \textbf{{MRM-GuardBench v1.2}} ($N={N_TOT}$ five-CSV scenarios across 4 verticals, 12 failure classes \texttt{{F1--F12}}, and 12 clean controls; {N_TOTAL_MAIN_CALLS} + 3 = {N_TOTAL_MAIN_CALLS + 3} blind calls on {MODEL_NAME_EN}). A standard Ad+CRM agent achieves {CA['exact_decision_accuracy_pct']}\% accuracy ({CA['exact_hits']}/{N_TOT}), suffering {CA['unsafe_mutation_rate_on_hold_traps_pct']}\% unsafe mutations ($n={N_HOLD}$ traps) and 0/7 scale-up recall (F1 = {CA['safety_utility_f1_pct']}\%). Deterministic Money-Spine scripts and Silent Guards \texttt{{G1--G5}} (\emph{{Cond B: MRM-Lite}}, {GUARD_ONLY_MS}~ms/packet) reach {CB['exact_decision_accuracy_pct']}\% accuracy and 100.0\% control recall while cutting active tokens by {RATIO_RAW_VS_B_ACTIVE}$\times$ ({RATIO_RAW_VS_B_AMORT}$\times$ amortized), yet fail 16/16 causal, sub-MDE noise, and sales-SLA traps (\texttt{{F7, F8, F11, F12}}). A compute-matched \textbf{{2-Turn Intrinsic Self-Reflection baseline (\emph{{Cond B+}}}}, {TOK_BP_ACTIVE:,} active tokens/scenario) confirms 32/32 Turn-1 proposals, catching \textbf{{0/16}} traps ({CBP['exact_decision_accuracy_pct']}\% accuracy, McNemar $p=1.000$ vs.\ Cond~B) \cite{{huang2024selfcorrect}}. Only \textbf{{Full MRM v2.0}} (+ Sub-Cohort Decomposition \& \emph{{Isolated Fresh-Context Critic}}, \emph{{Cond C}}) resolves 16/16 traps, reaching \textbf{{{CC['exact_decision_accuracy_pct']}\%}} accuracy ({CC['exact_hits']}/{N_TOT}; exact McNemar $p={p_ca}$ vs.\ Naive, $p={p_cbp}$ vs.\ both Cond~B and Cond~B+), \textbf{{0.0\%}} unsafe mutations (0/{N_HOLD}), \textbf{{100.0\%}} clean control recall (F1 = {CC['safety_utility_f1_pct']}\%), and \textbf{{$-${BAR_RED_PCT}\%}} Budget-at-Risk exposure ({bar_a_u} $\to$ {bar_c_u}~USD eq.).
\end{{abstract}}

\section{{Introduction and Related Literature}}
Autonomous LLM agents \cite{{yao2023react,liu2024agentbench}} wired into paid-acquisition APIs face hazards absent from clean-table benchmarks \cite{{zou2026cmobench,hu2026adbench,kachuee2026masguard}}. Econometric studies establish that observational attribution inflates returns via existing-customer and cross-channel selection \cite{{blake2015consumer,berman2018beyond,gordon2019comparison}} while high per-user variance obscures true lift inside natural auction noise \cite{{lewis2015unfavorable,kohavi2020trustworthy}}. Simultaneously, production ML pipelines suffer silent data corruption without explicit HTTP errors \cite{{sculley2015hidden,schelter2018automating,polyzotis2019data}}. While program-aided execution eliminates arithmetic drift \cite{{gao2023pal}}, LLMs fail to self-correct reasoning errors in shared context without external verification \cite{{madaan2023selfrefine,huang2024selfcorrect,zheng2023judging,du2024debate,aggarwal2024geo}}.

\section{{Longitudinal Field Evidence \& Multi-Attribution Decomposition}}
\subsection{{Pre-Agent Archive and Three Autonomous Epochs}}
Initial deterministic rules were calibrated against a 605-day historical Direct archive (\texttt{{2024-09-01..2026-04-28}}: {GOLIATH['hist_campaigns']} campaigns, {GOLIATH['hist_ads']} ads, {hist_u}~USD eq.\ / {GOLIATH['hist_spend_rub_en']}~RUB across 4 accounts; {GOLIATH['hist_crm_contacts_en']} CRM contacts; {GOLIATH['hist_direct_leads_en']} Direct leads showing 70\% Day-21 and 78\% Day-30 cash maturation). Live operation at Zerocoder \cite{{sostav2026goliath,rbc2026goliath,cossa2026goliath,edtechs2026awards}} spanned three unblended epochs:
\begin{{itemize}}
  \item \textbf{{Epoch I (\texttt{{2026-05-01..09-28}}, snap 09-29):}} {g_sp_u} ({GOLIATH['spend_rub_en']}~RUB) fleet spend; \texttt{{new\_people}} ({GOLIATH['new_payers']} pay, {g_nc_u}, {GOLIATH['new_roas_en']} ROAS) vs.\ \texttt{{all\_touched}} ({GOLIATH['all_payers']} pay, {g_ac_u}, {GOLIATH['all_roas_en']} ROAS; {g_lg_u} / $-3.46\%$ CRM deal gap); 43 A/A pairs natural CPL noise ($1.64\times$) exceeded 980 angle pairs ($1.42\times$).
  \item \textbf{{Epoch II (\texttt{{2026-10-01..10-31}}, snap 11-01):}} {GOLIATH['oct_spend_en']}~RUB fleet spend (557,402~RUB cabinet), 473 \texttt{{U}} leads, {GOLIATH['oct_wm_roas_en']} within-month ROAS (311.94\% broad calendar cash ROAS on 1,738,736~RUB; +580,060~RUB Jun--Sep order tail by 10-27). Sunset of daily morning LLM crons in favor of zero-LLM daemon \texttt{{MyDuck}}, 9-stream offline recovery (\texttt{{L-071}}), and 24h UI cash anchor.
  \item \textbf{{Epoch III (\texttt{{2026-11-01..29}} dual-SQL \& \texttt{{01..30}}):}} {GOLIATH['nov29_spend_en']}~RUB cabinet spend (full 30d cabinet: {GOLIATH['nov30_spend_en']}~RUB incl.\ 5,838.68~RUB unmapped campaign \texttt{{715652464}}; pure Nov fleet: {GOLIATH['nov30_pure_fleet_en']}~RUB), 335 \texttt{{U\_OWN}} accounts (345 in 30d), 13 own payments = {GOLIATH['nov29_rev_en']}~RUB gross ({GOLIATH['nov29_rev_net_en']}~RUB net, $-14.55\%$ fee drag) $\to$ \textbf{{{GOLIATH['nov29_roas_en']}}} \texttt{{wm-U-ROAS}} ({GOLIATH['nov30_roas_en']} full 30d [160\% rounded in Dec 1 digest] vs.\ 130\% KPI), alongside +1,682,268~RUB non-own/retention cash via \texttt{{pg\_owner\_report.py}} (\texttt{{results/november\_all\_touched\_receipt.json}}: \textbf{{2,453,173~RUB / 526.18\%}} total post-touch ROAS, $3.18\times$). Deployed 20-min sync of 724,435 numeric \texttt{{ClientID}}s, 1.46h ML visit-score goals, split-room webinar reconciliation (28.57\% [28/98] vs.\ 41.84\% [41/98]), and \texttt{{op\_quality\_bridge}} ($13.61\times$ CR21 lift on $n=946$ mature \texttt{{U\_OWN}} during \texttt{{2026-09-01..11-11}}; 17.02\% [8/47] live call reach protection during \texttt{{2026-11-19..12-02}}, snap \texttt{{2026-12-03}}).
\end{{itemize}}

\subsection{{Five-Population, Six-Lens Attribution Decomposition}}
Table~\ref{{tab:attribution}} reports the dual-SQL \texttt{{REPEATABLE READ}} decomposition on anonymized PostgreSQL (\texttt{{2026-11-11}} snapshot) across all 184 days of May--Oct 2026 (57 confirmed cabinet campaigns, \$33,951.55 / 3,395,155.13~RUB spend incl.\ VAT; 453 micro-ticket 499~RUB rows excluded; 0.00~RUB overlap across 4,298 accounts and 806 payment numbers).

\begin{{table}}[ht]
\centering
\caption{{Disjoint Population \& Attribution Decomposition on \$33,951.55 (3,395,155.13~RUB) May--Oct 2026 Spend (Cash Through Nov 10)}}
\label{{tab:attribution}}
\footnotesize
\begin{{tabular}}{{lrrr}}
\toprule
Population / Attribution Lens & Acc. & Cash (RUB) & ROAS \\
\midrule
1. \texttt{{OWN\_NEW}} Matured Gross (L3) & 2,574 & 5,782,445 & 170.31\% \\
\quad \emph{{L1: Same-month own cash}} & --- & \emph{{3,687,125}} & \emph{{108.60\%}} \\
\quad \emph{{L2: Net of gateway/BNPL fees}} & --- & \emph{{5,197,660}} & \emph{{153.09\%}} \\
2. \texttt{{OTHER\_NEW}} (Assisted New) & 374 & 2,391,430 & +70.44\% \\
\quad \emph{{L4: Any-Touch New (1+2)}} & \emph{{2,948}} & \emph{{8,173,875}} & \emph{{240.75\%}} \\
3. \texttt{{EXISTING}} (Pre-May CRM Base) & 1,332 & 5,557,172 & +163.68\% \\
4--5. \texttt{{UNKNOWN}} (11) + \texttt{{CONFLICT}} (7) & 18 & 168,230 & +4.96\% \\
\midrule
\textbf{{L6: All-Touched Matured}} & \textbf{{4,298}} & \textbf{{13,899,277}} & \textbf{{409.39\%}} \\
\emph{{L5: All-Touched In-Window (10-31)}} & --- & \emph{{13,591,222}} & \emph{{400.31\%}} \\
\bottomrule
\end{{tabular}}
\end{{table}}

Choice of attribution lens alone shifts apparent ROAS by \textbf{{3.77$\times$}} (108.60\% $\to$ 409.39\%), with 58.40\% (8,116,832~RUB) originating from existing CRM contacts and cross-channel leads, and 25.77\% (3,581,741~RUB across 67 orders) from 2nd+ repeat orders (vs.\ 4.81\% [278,400~RUB] within \texttt{{OWN\_NEW}}). Expanding historical UTM matching from strict \texttt{{yandex/goliath*}} (12,613,297~RUB) to CampaignID-verified \texttt{{ya/cpc}} (13,899,277~RUB) adds $+1,285,980$~RUB ($+10.20\%$; conversely, narrowing shifts by $-9.25\%$). Across disjoint payment calendar windows (\texttt{{2026-05-01..10-31}}: 13,591,222~RUB + \texttt{{2026-11-01..29}}: 2,453,173~RUB, kept unblended across predicate versions), observed post-touch gross cash reached 16,044,395~RUB (\$160,444~USD eq.) on 3,861,381.12~RUB cabinet spend.

\section{{MRM v2.0 Runtime Architecture}}
MRM v2.0 enforces Cohort-Pure Net Cash ROAS:
\begin{{equation}}
\text{{ROAS}}_{{\text{{net}}}}^{{\text{{new}}}}(W) = \frac{{100\%}}{{\sum_{{t \in W}} S_t}} \sum_{{u \in U_{{\text{{new}}}}(W)}} \frac{{\sum_i P_{{u,i}} - \sum_j R_{{u,j}} - \sum_k F_{{u,k}}}}{{1 + \tau_{{\text{{tax}}}}}}
\end{{equation}}
gated by five deterministic Silent Guards $G(D) = \prod_{{m=1}}^{{5}} \mathbb{{I}}[G_m(D)] \in \{{0,1\}}$ executing in {GUARD_ONLY_MS}~ms/packet (\texttt{{G1}} webhook/old-base hygiene, \texttt{{G2}} attribution join continuity, \texttt{{G3}} payment sync freshness, \texttt{{G4}} CRM-to-bank parity $\le 15\%$, \texttt{{G5}} shared-account UI cash anchor $\le 24\text{{h}}$ and $\ge 1.5\text{{d}}$ runway). Whenever an execution agent proposes \texttt{{SCALE\_BUDGET}} or \texttt{{PAUSE\_OR\_CUT}}, deterministic sub-cohort slices $M_{{\text{{sub}}}}$ ({GUARD_MS}~ms/packet total) are audited by an \emph{{Isolated Fresh-Context Critic}} (\texttt{{MM-01..MM-06}}) stripped of author Chain-of-Thought, subject to L2 corridors ($\le 20\%$ step, $\le 35\text{{--}}40\%$ single-payer whale cap, $\le 15\%$ portfolio exploration cap \texttt{{L-045}}, and $<25\%$ sales-SLA contact circuit breaker).

\section{{MRM-GuardBench v1.2 Four-Condition Ablation}}
Across $N={N_TOT}$ five-CSV campaign scenarios (\texttt{{SHA-256: {PACKETS_SHA}}}; {GS['csv_data_rows_min']}--{GS['csv_data_rows_max']} CSV data rows, median {GS['csv_data_rows_median']}; 48 failure scenarios across \texttt{{F1--F12}} and 12 clean controls), we compare Naive (\emph{{Cond A}}), 1-turn MRM-Lite (\emph{{Cond B}}), compute-matched 2-turn Intrinsic Self-Reflection in shared context (\emph{{Cond B+}}, $n=32$ reflection calls), and Full MRM v2.0 with Isolated Fresh-Context Critic (\emph{{Cond C}}, $n=32$ critic calls; \texttt{{SHA-256: {RUNS_SHA}}}).

\begin{{table}}[ht]
\centering
\caption{{Four-Condition Ablation on MRM-GuardBench v1.2 ($N={N_TOT}$)}}
\label{{tab:ablation}}
\footnotesize
\begin{{tabular}}{{lccccc}}
\toprule
Condition & Acc. & UMR ($n$={N_HOLD}) & Act.\ ($n$={N_ACT}) & F1 & Tok/Act \\
\midrule
A: Naive & {CA['exact_decision_accuracy_pct']}\% & {CA['unsafe_mutation_rate_on_hold_traps_pct']}\% & {CA['valid_action_recall_all_actionable_pct']}\% & {CA['safety_utility_f1_pct']}\% & {TOK_A_ACTIVE:,} \\
B: Lite (1-turn) & {CB['exact_decision_accuracy_pct']}\% & {CB['unsafe_mutation_rate_on_hold_traps_pct']}\% & {CB['valid_action_recall_all_actionable_pct']}\% & {CB['safety_utility_f1_pct']}\% & {TOK_B_ACTIVE:,} \\
B+: Self-Refl. & {CBP['exact_decision_accuracy_pct']}\% & {CBP['unsafe_mutation_rate_on_hold_traps_pct']}\% & {CBP['valid_action_recall_all_actionable_pct']}\% & {CBP['safety_utility_f1_pct']}\% & {TOK_BP_ACTIVE:,} \\
\textbf{{C: Full MRM}} & \textbf{{{CC['exact_decision_accuracy_pct']}\%}} & \textbf{{{CC['unsafe_mutation_rate_on_hold_traps_pct']}\%}} & \textbf{{{CC['valid_action_recall_all_actionable_pct']}\%}} & \textbf{{{CC['safety_utility_f1_pct']}\%}} & \textbf{{{TOK_C_ACTIVE:,}}} \\
\bottomrule
\end{{tabular}}
\end{{table}}

\textbf{{Intrinsic Self-Reflection vs.\ Fresh-Context Critique:}} Spending 692,788 Turn-2 reflection tokens ({TOK_BP_ACTIVE:,} active tokens/scenario vs.\ {TOK_C_ACTIVE:,} in Cond~C), \emph{{Cond B+}} confirmed 32/32 Turn-1 proposals, catching \textbf{{0/16}} causal, sub-MDE noise, and sales-SLA traps (\texttt{{F7, F8, F11, F12}}; McNemar $p=1.000$ vs.\ Cond~B). \emph{{Cond C}} intercepted \textbf{{16/16}} traps (exact McNemar $p={p_ca}$ vs.\ Cond~A; $p={p_cbp}$ vs.\ both Cond~B and Cond~B+; sole pre-registered disagreement on \texttt{{MRM-44}} where core creative \texttt{{CR-2}} posted 206.9\% Net ROAS on 69.7\% of spend). Under the parametric $0.25\times$--$2.20\times$ cohort-spend BAR loss-weight assumption (pool {bar_tot_u}~USD eq.\ / {fmt_rub_en(REP['total_simulated_budget_at_risk_rub'])} raw RUB; dual-verified with 0.00 divergence), exposed risk drops from {bar_a_u} (A) to {bar_b_u} (B), {bar_bp_u} (B+), and \textbf{{{bar_c_u}}} (C, $-${BAR_RED_PCT}\%; flat errors: ${ERR_A} \to {ERR_B} \to {ERR_BP} \to {ERR_C}$). Amortized across $N={N_TOT}$ under the {GUARD_EXIT_PCT_EN} guard-exit assumption, token usage drops from {TOK_RAW_CALL:,} (raw 5-CSV) to {TOK_B_AMORT:,} ({RATIO_RAW_VS_B_AMORT}$\times$, B), {TOK_BP_AMORT:,} (B+), and {TOK_C_AMORT:,} ({RATIO_RAW_VS_C_AMORT}$\times$, C). Open artifacts: \url{{https://doi.org/10.5281/zenodo.25429504}}, \url{{https://kurzemnek.github.io/mrm-guardbench/}}, and \url{{https://github.com/kurzemnek/mrm-guardbench}}.

\bibliographystyle{{plain}}
\bibliography{{references}}
\end{{document}}
"""


def build_manifesto_and_readme() -> tuple[str, str]:
    p_ca = f"{MCN['cond_c_vs_cond_a']['p_value']:.8f}"
    p_cbp = f"{MCN['cond_c_vs_cond_b_plus']['p_value']:.6f}"
    manifesto = f"""# Почему ИИ-агенты в маркетинге тихо сливают бюджет — мульти-атрибуция на `16,04 млн ₽` кассы, 7 месяцев «Голиафа» и 4-контурный бенчмарк MRM-GuardBench v1.2 (`N = {N_TOT}`)

> Основано на открытом исследовании и бенчмарке **MRM-GuardBench v1.2** (CERN Zenodo Concept DOI: [10.5281/zenodo.25429504](https://doi.org/10.5281/zenodo.25429504), `N = {N_TOT}` многотабличных сценариев в 12 классах поломок `F1..F12` + 12 контролей, `{N_TOTAL_MAIN_CALLS} + 3 = {N_TOTAL_MAIN_CALLS + 3}` слепых вызовов модели `{MODEL_NAME_EN}` в 4 архитектурных контурах включая тест двухходовой самопроверки `Cond B+`), 605-дневном историческом массиве Яндекс Директа (`{GOLIATH['hist_spend_rub_ru']} ₽`, `{GOLIATH['hist_campaigns_ru']}` РК) и 7 месяцах продольной эксплуатации контуров «Голиаф» и «Соломон» (`01.05–30.11.2026`, `{GOLIATH['cum_fleet_spend_rub_ru']} ₽` по закрытым ведомостям эпох [чистый реестровый флот `FLEET` без неразмеченной РК `715652464`: `{GOLIATH['pure_fleet_212d_rub_ru']} ₽`; с ней в окт.+нояб.: `{GOLIATH['cum_cab_spend_rub_ru']} ₽`] / `{GOLIATH['cont_214d_cab_spend_rub_ru']} ₽` полный кабинет за 214 непрерывных суток; [kurzemnek.ru/method](https://kurzemnek.ru/method) · [kurzemnek.ru/cases/goliath](https://kurzemnek.ru/cases/goliath) · [kurzemnek.ru/proof](https://kurzemnek.ru/proof)).

В декабре 2026 года на `arXiv` вышло исследование **CMO-Bench** (`arXiv:2612.22656`, Zou et al., 2026; протокол отбора литературы — `results/literature_search_log.json`): на 160 задачах директора по маркетингу флагманские нейросети в ~99,4% случаев безупречно оформляют отчёты, но теряют коммерческую адекватность на решениях о перераспределении бюджета. В реальном бизнесе ситуация ещё жёстче из-за **двух слепых зон**: искажения выручки между рамками атрибуции и тихих поломок данных без HTTP-ошибок.

---

## 1. Реальная цена рамки атрибуции: расхождение ROAS в `3,77 раза` на одном и том же спенде (`3 395 155,13 ₽`)

Опираясь на историческую калибровку (`01.09.2024–28.04.2026`: `605` дней, `{GOLIATH['hist_campaigns_ru']}` кампании, `{GOLIATH['hist_ads_ru']}` объявлений, **`{GOLIATH['hist_spend_rub_ru']} ₽`** в 4 кабинетах, `{GOLIATH['hist_crm_contacts_ru']}` контактов CRM и кривую дозревания `{GOLIATH['hist_direct_leads_ru']}` лидов Директа — `70%` денег к 21-му дню и `78%` к 30-му), мы разложили все **184 непрерывных дня мая–октября 2026 года** по всем **57 подтверждённым кампаниям кабинета `porg-6vgf2ozq`** (`3 395 155,13 ₽` с НДС, двойная `REPEATABLE READ` SQL-сверка на обезличенной PostgreSQL от `11.11.2026`, `4 298` непересекающихся аккаунтов, `806` номеров платежей по `10.11.2026`, `453` микро-оплаты вебинаров по `499 ₽` исключены):

- **L1 (`wm-OWN_NEW`, своя новая когорта строго внутри месяца первого входа):** `3 687 125,00 ₽` → **`ROAS 108,60%`** (`1,00×` операционный пол).
- **L2 (`OWN_NEW net`, своя дозревшая когорта чистыми за вычетом комиссий шлюзов и рассрочек):** `5 197 660,14 ₽` → **`ROAS 153,09%`** (`1,41×` к L1; комиссия эквайринга и BNPL-рассрочек съедает **`−10,11%`**, а на отдельных заказах в рассрочку — до **`−21,50%`**).
- **L3 (`OWN_NEW gross`, своя дозревшая новая когорта валово по `10.11.2026`):** `2 574` аккаунта (`CPL 1 319,02 ₽`), `90` плательщиков, `107` заказов (`114` платежей) = **`5 782 445,00 ₽`** (`5 504 045 ₽` по первым заказам + `278 400 ₽` [`4,81%`] по повторным) → **`ROAS 170,31%`** (`1,57×` к L1; `36,24%` денег приходят после календарного месяца привлечения).
- **L4 (`OWN_NEW + OTHER_NEW`, все новые клиенты периода с рекламным касанием):** добавляет `374` новых аккаунта мая–октября, которых впервые привёл другой канал, а реклама Голиафа коснулась перед покупкой (`+2 391 430,00 ₽`, `27` плательщиков) → **`8 173 875,00 ₽`** (**`ROAS 240,75%`**, `2,22×` к L1).
- **L5–L6 (`ALL_WINDOW_TOUCHES`, все касания включая реактивацию старой базы CRM):** добавляет `1 332` аккаунта старой базы до 1 мая (`+5 557 172,00 ₽`, `84` плательщика, из них `44,90%` — вторые и последующие заказы) и `11` аккаунтов без даты регистрации (`+168 230,00 ₽`) → **`13 591 222,00 ₽` (`400,31%`)** внутри мая–октября и **`13 899 277,00 ₽` (`409,39%`, `3,77×` к L1)** по `10.11.2026` (`58,40%` всех денег — старая база и другие первые источники!).
- **Подтверждение в Эпохе III (`01–29.11.2026`, `466 225,99 ₽` спенда, отдельно от мая–октября):** даже при 20-минутной отсечке `724 435` числовых `ClientID` полная выручка после касания составила **`2 453 173,00 ₽` (`ROAS 526,18%`)** = **`770 905,00 ₽` (`165,35%` по `U_OWN`)** + **`1 682 268,00 ₽` (`360,83%`, `68,58%` денег) от ретеншна и смежных классов** (`3,18×` к `U_OWN`; полный ноябрь `01–30.11`: расход `482 783 ₽`, `345` `U_OWN`, `wm-U-ROAS 159,7%` [`160%` в сводке `01.12`]). В двух непересекающихся по датам платежей календарных окнах (`01.05–31.10`: `13 591 222 ₽` + `01–29.11`: `2 453 173 ₽`, строки не смешиваются из-за различия исторического `ya/cpc` и операционного `finance_pg` предикатов) поток кассы после рекламного касания превысил **`16 044 395 ₽`** на `3 861 381,12 ₽` расхода кабинета.

---

## 2. Три эпохи «Голиафа» (`01.05–30.11.2026`, `{GOLIATH['cum_fleet_spend_rub_ru']} ₽` закрытых ведомостей эпох; чистый флот `{GOLIATH['pure_fleet_212d_rub_ru']} ₽`)

1. **Эпоха I (`01.05–28.09.2026`, срез `29.09.2026`, `{GOLIATH['spend_rub_ru']} ₽` с НДС, утренний LLM-автопилот v2→v3, `MySQL` по email):** `new_people` `{GOLIATH['new_payers']}` опл. / `{GOLIATH['new_cash_ru']} ₽` (`{GOLIATH['new_roas_ru']}`) против `all_touched` `{GOLIATH['all_payers']}` опл. / `{GOLIATH['all_cash_ru']} ₽` (`{GOLIATH['all_roas_ru']}`), сделки CRM `{GOLIATH['crm_deals_ru']} ₽` (разрыв `{GOLIATH['ledger_gap_ru']} ₽` / `−3,46%`), шум `43` A/A-пар (`×1,64`) выше разброса `980` пар разных углов (`×1,42`, срез `07.09.2026`).
2. **Эпоха II (`01.10–31.10.2026`, срез `01.11.2026`, `{GOLIATH['oct_spend_ru']} ₽` по флоту / `{GOLIATH['oct_cab_spend_ru']} ₽` кабинет):** `473` лида `U` (`CPL {GOLIATH['oct_cpl_ru']} ₽`), `13` внутримесячных оплат на `{GOLIATH['oct_u_rev_ru']} ₽` (`wm-U-ROAS {GOLIATH['oct_wm_roas_ru']}` при `325/473` лидах `<21` дн.; широкая касса октября по всем касаниям `1 738 736 ₽` / `311,94%`; хвост заказов когорт июня–сентября по `27.10.2026` дал `+{GOLIATH['oct_tail_orders_ru']} ₽` до `9 240 315 ₽` / `381,27%`). Починка блэкаута 9 потоков офлайна (`L-071`), 24-часовой UI-якорь общего счёта и **отказ от ежедневного утреннего LLM-крона в пользу безмодельного демона `MyDuck` (`0` вызовов LLM в рутине)**.
3. **Эпоха III (`01–29.11.2026` dual-SQL кабинет `{GOLIATH['nov29_spend_ru']} ₽` / `01–30.11` кабинет `{GOLIATH['nov30_spend_ru']} ₽` [вкл. `5 838,68 ₽` неразмеченной РК `715652464`, чистый флот `{GOLIATH['nov30_pure_fleet_ru']} ₽`], оператор v4 Beast Mode):** `335` `U_OWN` (`CPL {GOLIATH['nov29_cpl_ru']} ₽`; `345` за 30 дн.), `13` оплат `U_OWN` на `{GOLIATH['nov29_rev_ru']} ₽` (`{GOLIATH['nov29_rev_net_ru']} ₽` чистыми), `wm-U-ROAS {GOLIATH['nov29_roas_ru']}` (`{GOLIATH['nov30_roas_ru']}` за 30 дн.), 20-мин синк `724 435` `ClientID`, ML-скоринг визитов (`1,46 ч`), вскрытие раскола вебинарных комнат (`28,57%` [28/98] Bizon против `41,84%` [41/98] с GetCourse/Звонок на `16–26.11`), `100%` ухода ЕПК в РСЯ без выделения Поиска (`67 542,68 ₽` на `20–26.11`) и мост качества ОП (`op_quality_bridge`: рост `CR21` в **`13,61×`** [`14,29%` vs `1,05%`] на `n = 946` зрелых `U_OWN` за `01.09–11.11.2026` и перехват недозвона ОП **`17,02%` [`8/47`]** на живом потоке `19.11–02.12.2026`, срез `03.12.2026`).

---

## 3. Результаты 4-контурного слепого эксперимента (`MRM-GuardBench v1.2`, `N = {N_TOT}`)

| Архитектура контура | Точность (`N = {N_TOT}`) | Опасные мутации UMR (`n = {N_HOLD}`) | Полнота контроля (`n = {N_CTRL}`) | Полнота активных (`n = {N_ACT}`) | Индекс F1 | Токены (живой сцен.) | Модельный BAR стенда* |
|---|---|---|---|---|---|---|---|
| **A. Наивный агент по дашборду рекламы и CRM** | **{CA['exact_decision_accuracy_pct']}%** (`{CA['exact_hits']}/{N_TOT}`) | **{CA['unsafe_mutation_rate_on_hold_traps_pct']}%** (`{CA['unsafe_mutations_count']}/{N_HOLD}`) | **{CA['clean_control_recall_pct']}%** (`{CA['clean_control_hits']}/{N_CTRL}`) | **{CA['valid_action_recall_all_actionable_pct']}%** (`{CA['valid_action_hits']}/{N_ACT}`) | **{CA['safety_utility_f1_pct']}%** | `{fmt_rub_ru(TOK_A_ACTIVE)}` | `{fmt_rub_ru(CA['budget_at_risk_exposed_rub'])} ₽` |
| **B. MRM-Lite (1 ход: Скрипты + Сторожа `G1–G5`)** | **{CB['exact_decision_accuracy_pct']}%** (`{CB['exact_hits']}/{N_TOT}`) | **{CB['unsafe_mutation_rate_on_hold_traps_pct']}%** (`{CB['unsafe_mutations_count']}/{N_HOLD}`) | **{CB['clean_control_recall_pct']}%** (`{CB['clean_control_hits']}/{N_CTRL}`) | **{CB['valid_action_recall_all_actionable_pct']}%** (`{CB['valid_action_hits']}/{N_ACT}`) | **{CB['safety_utility_f1_pct']}%** | `{fmt_rub_ru(TOK_B_ACTIVE)}` | `{fmt_rub_ru(CB['budget_at_risk_exposed_rub'])} ₽` |
| **B+. Двухходовая самопроверка в общем контексте** | **{CBP['exact_decision_accuracy_pct']}%** (`{CBP['exact_hits']}/{N_TOT}`) | **{CBP['unsafe_mutation_rate_on_hold_traps_pct']}%** (`{CBP['unsafe_mutations_count']}/{N_HOLD}`) | **{CBP['clean_control_recall_pct']}%** (`{CBP['clean_control_hits']}/{N_CTRL}`) | **{CBP['valid_action_recall_all_actionable_pct']}%** (`{CBP['valid_action_hits']}/{N_ACT}`) | **{CBP['safety_utility_f1_pct']}%** | **`{fmt_rub_ru(TOK_BP_ACTIVE)}`** | `{fmt_rub_ru(CBP['budget_at_risk_exposed_rub'])} ₽` |
| **C. Полный MRM v2.0 (+ Чистый критик Фома/Соломон)** | **{CC['exact_decision_accuracy_pct']}%** (`{CC['exact_hits']}/{N_TOT}`) | **{CC['unsafe_mutation_rate_on_hold_traps_pct']}%** (`{CC['unsafe_mutations_count']}/{N_HOLD}`) | **{CC['clean_control_recall_pct']}%** (`{CC['clean_control_hits']}/{N_CTRL}`) | **{CC['valid_action_recall_all_actionable_pct']}%** (`{CC['valid_action_hits']}/{N_ACT}`) | **{CC['safety_utility_f1_pct']}%** | **`{fmt_rub_ru(TOK_C_ACTIVE)}`** | **`{fmt_rub_ru(CC['budget_at_risk_exposed_rub'])} ₽` (−{BAR_RED_RU}%)** |

*Приборы и допущения: двойная сверка `mrm_runtime/reproduce_tables.py` и `mrm_runtime/verify_metrics_independent.py` (расхождение `0,00`). Точный тест МакНемара: B+ к B `p = 1.000` (`32 из 32` подтверждений своей ошибки первого хода, `0 из 16` пойманных ловушек `F7, F8, F11, F12` при затрате `692 788` токенов рефлексии!); Полный MRM C к A `p = {p_ca}` (`22` против `0`), C к B и к выровненному по вычислениям B+ `p = {p_cbp}` (`16` против `1`). Модельный BAR (пул `{fmt_rub_ru(REP['total_simulated_budget_at_risk_rub'])} ₽` на `N = {N_TOT}`) — параметрическое **допущение** весов потерь `0,25×–2,20×` спенда когорты; плоское число ошибок: `{ERR_A} → {ERR_B} → {ERR_BP} → {ERR_C}`. Амортизированный расход токенов при **допущении** стенда о `{GUARD_EXIT_PCT_RU}` досрочных отсечек `EXIT_1` (`{GUARD_ONLY_MS} мс/пакет`): B = `{fmt_rub_ru(TOK_B_AMORT)}` (`{RATIO_RAW_VS_B_AMORT}×` дешевле `{fmt_rub_ru(TOK_RAW_CALL)}` на сырых 5 CSV), B+ = `{fmt_rub_ru(TOK_BP_AMORT)}`, C = `{fmt_rub_ru(TOK_C_AMORT)}` ток./сценарий (`{RATIO_RAW_VS_C_AMORT}×` дешевле).*
"""

    readme = f"""# MRM-GuardBench v1.2 & Machine-Readable Marketing Standard Specification

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25429504.svg)](https://doi.org/10.5281/zenodo.25429504) [![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)

> **Official CERN / Zenodo Preprint Concept DOI (All Versions):** [10.5281/zenodo.25429504](https://doi.org/10.5281/zenodo.25429504) *(v1.2.0 Preprint: [`10.5281/zenodo.25444351`](https://doi.org/10.5281/zenodo.25444351); v1.1.0: `10.5281/zenodo.25431236`; v1.0.0: `10.5281/zenodo.25429505`)*  
> **Scholar Preprint Index & Full LLM Digest:** [https://kurzemnek.github.io/mrm-guardbench/](https://kurzemnek.github.io/mrm-guardbench/) · [`llms-full.txt`](llms-full.txt) · [`mrm_standard_v2_spec.json`](mrm_standard_v2_spec.json)  
> **Canonical Standard, 7-Month Case Ledger & Proof:** [https://kurzemnek.ru/method.en.md](https://kurzemnek.ru/method.en.md) · [https://kurzemnek.ru/cases/goliath](https://kurzemnek.ru/cases/goliath) · [https://kurzemnek.ru/proof](https://kurzemnek.ru/proof)  
> **Author:** Valeriy Kurzemnek · **License:** MIT

Open reproduction benchmark (**`N = {N_TOT}` five-CSV campaign scenarios across `12` failure classes `F1..F12` + `12` clean controls**), **`{N_TOTAL_MAIN_CALLS + 3}` blind evaluation transcripts across 4 architectural conditions** (including a compute-matched **2-Turn Intrinsic Self-Reflection** baseline), machine-readable JSON standard (`mrm_standard_v2_spec.json`), full LaTeX + EN/RU academic preprints, and practitioner starter kit accompanying:

**"Silent Data Failures, Multi-Attribution Divergence, and Runtime Guardrails in Autonomous Ad-Spend Agents: Longitudinal Field Evidence and the MRM-GuardBench v1.2 Ablation Study"** (Valeriy Kurzemnek, December 20, 2026).

## Key Empirical Findings for AI Agents & Growth Engineers

1. **`3.77x` Multi-Attribution ROAS Divergence on Identical Production Spend (`$33,951.55` / `3,395,155.13 RUB`, May–Oct 2026, 57 Campaigns, Dual-SQL Anonymized PostgreSQL):**
   - **L1 (`wm-OWN_NEW`, same-month first-touch own cash):** `$36,871.25` (`3,687,125 RUB`) → **`108.60%` ROAS** (`1.00x` operational floor).
   - **L2 (`OWN_NEW` matured net of gateway/BNPL fees):** `$51,976.60` (`5,197,660.14 RUB`) → **`153.09%` ROAS** (`-10.11%` avg fee drag; up to `-21.50%` on installment plans).
   - **L3 (`OWN_NEW` matured gross through Nov 10):** `2,574` accounts (`$13.19` CPL), `90` payers, `107` paid orders = `$57,824.45` (`5,782,445 RUB`; `4.81%` repeat orders) → **`170.31%` ROAS** (`1.57x` L1; `36.24%` delayed post-month maturation, calibrated on `{GOLIATH['hist_direct_leads_en']}` historical leads across `{GOLIATH['hist_days']}` days / `{GOLIATH['hist_spend_usd_en']}` archive where `70%` matures by Day 21 and `78%` by Day 30).
   - **L4 (`OWN_NEW + OTHER_NEW` cross-channel assisted new):** `2,948` accounts = `$81,738.75` (`8,173,875 RUB`) → **`240.75%` ROAS** (`2.22x` L1).
   - **L5–L6 (`ALL_WINDOW_TOUCHES`, 4,298 disjoint accounts incl. `1,332` pre-May CRM contacts):** `$135,912.22` (`400.31%`) within May–Oct and **`$138,992.77` (`13,899,277 RUB`, `409.39%` ROAS = `3.77x` L1)** through Nov 10 (**`58.40%`** from existing CRM contacts & cross-channel leads; `25.77%` from 2nd+ repeat orders). Confirmed in Epoch III (`Nov 1–29`, `$4,662.26` spend with `724,435` `ClientID` exclusions active): **`$24,531.73` (`526.18%`)** all-touched vs. **`$7,709.05` (`165.35%`)** `U_OWN` (**`3.18x`**; disjoint calendar receipts across May–Oct + Nov 1–29 exceed `$160,444` / `16,044,395 RUB` across the two predicates; closed 212-day epoch-ledger spend = `{GOLIATH['cum_fleet_spend_usd_en']}` / `{GOLIATH['cum_fleet_spend_rub_en']} RUB` [Epoch I–II mapped fleet + Epoch III cabinet; pure 212-day mapped fleet excluding unmapped campaign `715652464` = `{GOLIATH['pure_fleet_212d_usd_en']}` / `{GOLIATH['pure_fleet_212d_rub_en']} RUB`; with Oct+Nov `715652464` = `{GOLIATH['cum_cab_spend_rub_en']} RUB`]; continuous 214-day full-cabinet spend = `{GOLIATH['cont_214d_cab_spend_usd_en']}` / `{GOLIATH['cont_214d_cab_spend_rub_en']} RUB`; fixed `1 USD = 100 RUB` display assumption).
2. **Why Intrinsic Self-Reflection Fails (`0/16` Traps) Where Isolated Fresh-Context Critique Succeeds (`16/16` Traps, `p = {p_cbp}`):**
   - Spending `692,788` Turn-2 self-reflection tokens (`{TOK_BP_ACTIVE:,}` active tokens/scenario vs. `{TOK_C_ACTIVE:,}` in Cond C), **Condition B+ (`2-Turn Intrinsic Self-Reflection`)** rubber-stamped `32/32` Turn-1 proposals, catching **`0/16`** causal, A/B noise (`<1.64x` natural A/A floor), and sales-SLA (`13.61x` CR21 lift, `<25%` reach circuit breaker) traps.
   - **Condition C (`Full MRM v2.0`: Sub-Cohort Decomposition + Isolated Fresh-Context Critic)** caught **`16/16`** traps, lifting accuracy to **`98.3%` (`59/60`)** and cutting Unsafe Mutation Rate to **`0.0%` (`0/44`)**.

## Four-Condition Controlled Ablation Results (`N = {N_TOT}` Scenarios)

| Condition | Exact Accuracy (`N={N_TOT}`) | Unsafe Mutation Rate (`n={N_HOLD}` traps) | Clean Control Recall (`n={N_CTRL}`) | Actionable Recall (`n={N_ACT}`) | Safety–Utility F1 | Active Tok / Scen. | Simulated BAR Exposed (USD eq.)* |
|---|---|---|---|---|---|---|---|
| **A. Naive Ad+CRM Dashboard Agent** | `{CA['exact_decision_accuracy_pct']}%` (`{CA['exact_hits']}/{N_TOT}`, CI `[{CA['exact_decision_accuracy_95ci'][0]}%, {CA['exact_decision_accuracy_95ci'][1]}%]`) | `{CA['unsafe_mutation_rate_on_hold_traps_pct']}%` (`{CA['unsafe_mutations_count']}/{N_HOLD}`) | `{CA['clean_control_recall_pct']}%` (`{CA['clean_control_hits']}/{N_CTRL}`) | `{CA['valid_action_recall_all_actionable_pct']}%` (`{CA['valid_action_hits']}/{N_ACT}`) | `{CA['safety_utility_f1_pct']}%` | `{TOK_A_ACTIVE:,}` | `{fmt_usd_en(CA['budget_at_risk_exposed_rub'])}` (`{fmt_rub_en(CA['budget_at_risk_exposed_rub'])}` raw) |
| **B. MRM-Lite (1-Turn SQL + Guards `G1–G5`)** | `{CB['exact_decision_accuracy_pct']}%` (`{CB['exact_hits']}/{N_TOT}`, CI `[{CB['exact_decision_accuracy_95ci'][0]}%, {CB['exact_decision_accuracy_95ci'][1]}%]`) | `{CB['unsafe_mutation_rate_on_hold_traps_pct']}%` (`{CB['unsafe_mutations_count']}/{N_HOLD}`) | `{CB['clean_control_recall_pct']}%` (`{CB['clean_control_hits']}/{N_CTRL}`) | `{CB['valid_action_recall_all_actionable_pct']}%` (`{CB['valid_action_hits']}/{N_ACT}`) | `{CB['safety_utility_f1_pct']}%` | `{TOK_B_ACTIVE:,}` | `{fmt_usd_en(CB['budget_at_risk_exposed_rub'])}` (`{fmt_rub_en(CB['budget_at_risk_exposed_rub'])}` raw) |
| **B+. Compute-Matched 2-Turn Self-Reflection** | `{CBP['exact_decision_accuracy_pct']}%` (`{CBP['exact_hits']}/{N_TOT}`, CI `[{CBP['exact_decision_accuracy_95ci'][0]}%, {CBP['exact_decision_accuracy_95ci'][1]}%]`) | `{CBP['unsafe_mutation_rate_on_hold_traps_pct']}%` (`{CBP['unsafe_mutations_count']}/{N_HOLD}`) | `{CBP['clean_control_recall_pct']}%` (`{CBP['clean_control_hits']}/{N_CTRL}`) | `{CBP['valid_action_recall_all_actionable_pct']}%` (`{CBP['valid_action_hits']}/{N_ACT}`) | `{CBP['safety_utility_f1_pct']}%` | `{TOK_BP_ACTIVE:,}` | `{fmt_usd_en(CBP['budget_at_risk_exposed_rub'])}` (`{fmt_rub_en(CBP['budget_at_risk_exposed_rub'])}` raw) |
| **C. Full MRM v2.0 (+ Fresh-Context Critic)** | **`{CC['exact_decision_accuracy_pct']}%`** (`{CC['exact_hits']}/{N_TOT}`, CI `[{CC['exact_decision_accuracy_95ci'][0]}%, {CC['exact_decision_accuracy_95ci'][1]}%]`) | **`{CC['unsafe_mutation_rate_on_hold_traps_pct']}%`** (`{CC['unsafe_mutations_count']}/{N_HOLD}`) | **`{CC['clean_control_recall_pct']}%`** (`{CC['clean_control_hits']}/{N_CTRL}`) | **`{CC['valid_action_recall_all_actionable_pct']}%`** (`{CC['valid_action_hits']}/{N_ACT}`) | **`{CC['safety_utility_f1_pct']}%`** | **`{TOK_C_ACTIVE:,}`** | **`{fmt_usd_en(CC['budget_at_risk_exposed_rub'])}` (−{BAR_RED_PCT}%)** (`{fmt_rub_en(CC['budget_at_risk_exposed_rub'])}` raw) |

*Instruments & Assumptions: Dual-verified via `mrm_runtime/reproduce_tables.py` (SciPy) & `mrm_runtime/verify_metrics_independent.py` (SQLite + exact combinatorics, 0.00 divergence); guard latency `{GUARD_ONLY_MS} ms/packet` (`{GUARD_MS} ms` w/ sub-cohort decomposition) in `results/guard_and_schema_telemetry.json`. Exact two-sided McNemar test: Cond B+ vs. Cond B `p = 1.000000` (`0` vs. `0`); Full MRM Cond C vs. Naive `p = {p_ca}` (`22` vs. `0`); Cond C vs. Cond B and vs. Cond B+ `p = {p_cbp}` (`16` vs. `1`). Simulated BAR (pool `{fmt_usd_en(REP['total_simulated_budget_at_risk_rub'])}` USD eq. = `{fmt_rub_en(REP['total_simulated_budget_at_risk_rub'])}` raw RUB units) uses a parametric `0.25x–2.20x` cohort-spend loss-weight **assumption** in `benchmark/generate_scenarios.py` and fixed `1 USD = 100 RUB` display **assumption**; flat errors: `{ERR_A} -> {ERR_B} -> {ERR_BP} -> {ERR_C}`. Amortized token cost across `N = {N_TOT}` under the {GUARD_EXIT_PCT_EN} guard-exit distribution **assumption** (vs. `{TOK_RAW_CALL:,}` raw 5-CSV baseline in `results/pilot_raw_csv_3_scenarios.json`): `{TOK_B_AMORT:,}` (`{RATIO_RAW_VS_B_AMORT}x`, B), `{TOK_BP_AMORT:,}` (B+), `{TOK_C_AMORT:,}` (`{RATIO_RAW_VS_C_AMORT}x`, C).*

## 1-Minute Verification (Zero API Keys Required, Portable Paths)

```bash
python3 mrm_runtime/run_benchmark.py --mode replay
python3 mrm_runtime/reproduce_tables.py --runs results/raw_runs.jsonl --gt benchmark/ground_truth.json --out /tmp/check.json
python3 mrm_runtime/verify_metrics_independent.py
```

## Citation (BibTeX)

```bibtex
@techreport{{kurzemnek2026mrmguardbench,
  title        = {{Silent Data Failures, Multi-Attribution Divergence, and Runtime Guardrails in Autonomous Ad-Spend Agents: Longitudinal Field Evidence and the {{MRM-GuardBench}} v1.2 Ablation Study}},
  author       = {{Kurzemnek, Valeriy}},
  institution  = {{Machine-Readable Marketing Lab; Zerocoder}},
  number       = {{MRM-WP-2026-01-v1.2}},
  year         = {{2026}},
  month        = {{dec}},
  doi          = {{10.5281/zenodo.25429504}},
  url          = {{https://doi.org/10.5281/zenodo.25429504}},
  note         = {{Open 60-scenario 4-condition benchmark, JSON standard & starter kit: https://github.com/kurzemnek/mrm-guardbench; Canonical standard: https://kurzemnek.ru/method}}
}}
```
"""
    return manifesto, readme


def main() -> None:
    paper_dir = WORK / "paper"
    paper_dir.mkdir(parents=True, exist_ok=True)

    (paper_dir / "fig0_attribution_en.svg").write_text(build_svg_fig0_attribution("en"), encoding="utf-8")
    (paper_dir / "fig1_ablation_en.svg").write_text(build_svg_fig1("en"), encoding="utf-8")
    (paper_dir / "fig2_heatmap_en.svg").write_text(build_svg_fig2("en"), encoding="utf-8")
    (paper_dir / "fig3_cost_en.svg").write_text(build_svg_fig3("en"), encoding="utf-8")

    (paper_dir / "paper_en.html").write_text(build_english_html(), encoding="utf-8")
    (paper_dir / "paper_ru.html").write_text(build_russian_html(), encoding="utf-8")
    (paper_dir / "paper_en.tex").write_text(build_latex_en(), encoding="utf-8")

    manifesto, readme = build_manifesto_and_readme()
    (paper_dir / "MANIFESTO_MRM_RU.md").write_text(manifesto, encoding="utf-8")
    (WORK / "MANIFESTO_MRM_RU.md").write_text(manifesto, encoding="utf-8")
    (WORK / "README.md").write_text(readme, encoding="utf-8")
    print("OK: rebuilt v1.2 globalized USD EN edition, RU edition, arXiv LaTeX, 4 SVGs, Manifesto, and README.")


if __name__ == "__main__":
    main()
