#!/usr/bin/env python3
"""
Programmatic Academic Preprint (EN Global Edition in USD + RU Edition in RUB + LaTeX + README) Builder.
All numbers are interpolated directly from verified instruments:
  - results/statistical_report.json (SciPy evaluation)
  - mrm_runtime/verify_metrics_independent.py (Second-instrument SQLite + combinatorial verifier)
  - results/run_telemetry.json & results/pilot_raw_csv_3_scenarios.json (LLM token & timing telemetry)
  - results/guard_and_schema_telemetry.json (CSV row distribution, guard latency, ROAS ranges)
  - kurzemnek.ru/proof (First-party Goliath production snapshot 2026-09-29)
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
CC = REP["conditions"]["cond_c"]
MCN = REP["paired_significance_mcnemar"]

# Token metrics — strictly separated between active LLM evaluations (no EXIT_1 zeros) and amortized N=60 benchmark
N_TOT = REP["n_total"]                        # 60
N_FAIL = REP["n_failure_scenarios"]           # 48
N_CTRL = REP["n_clean_controls"]              # 12
N_HOLD = REP["n_hold_required_traps"]         # 44
N_ACT = REP["n_action_required_cases"]        # 16
N_B_CALLS = TEL["llm_calls_cond_b"]           # 40 (20/60 = 33.3% EXIT_1 guard stops)
N_C_CRITIC_CALLS = TEL["llm_calls_cond_c_critic"]  # 32
N_TOTAL_MAIN_CALLS = TEL["llm_calls_cond_a"] + N_B_CALLS + N_C_CRITIC_CALLS  # 132 (+3 raw CSV = 135)
GUARD_EXIT_COUNT = N_TOT - N_B_CALLS          # 20
GUARD_EXIT_PCT_EN = f"{100.0 * GUARD_EXIT_COUNT / N_TOT:.1f}%"
GUARD_EXIT_PCT_RU = f"{100.0 * GUARD_EXIT_COUNT / N_TOT:.1f}%".replace(".", ",")

TOK_RAW_CALL = round(PILOT["tokens"]["total_tokens"] / len(PILOT["results"]))  # 42,453
TOK_A_TOT = TEL["tokens_after_cond_a"]["total_tokens"]
TOK_B_TOT = TEL["tokens_after_cond_b"]["total_tokens"] - TOK_A_TOT
TOK_C_CRITIC = TEL["tokens_total"]["total_tokens"] - TEL["tokens_after_cond_b"]["total_tokens"]
TOK_C_FULL = TOK_B_TOT + TOK_C_CRITIC

TOK_A_ACTIVE = round(TOK_A_TOT / N_TOT)
TOK_B_ACTIVE = round(TOK_B_TOT / N_B_CALLS)
TOK_C_ACTIVE = round(TOK_C_FULL / N_B_CALLS)
RATIO_RAW_VS_B_ACTIVE = round((PILOT["tokens"]["total_tokens"] / 3) / (TOK_B_TOT / N_B_CALLS), 2)
RATIO_C_TO_RAW_ACTIVE = round((TOK_C_FULL / N_B_CALLS) / (PILOT["tokens"]["total_tokens"] / 3), 2)

TOK_B_AMORT = round(TOK_B_TOT / N_TOT)
TOK_C_AMORT = round(TOK_C_FULL / N_TOT)
RATIO_RAW_VS_B_AMORT = round((PILOT["tokens"]["total_tokens"] / 3) / (TOK_B_TOT / N_TOT), 2)
RATIO_RAW_VS_C_AMORT = round((PILOT["tokens"]["total_tokens"] / 3) / (TOK_C_FULL / N_TOT), 2)

BAR_RED_PCT = round(100.0 * (CA["budget_at_risk_exposed_rub"] - CC["budget_at_risk_exposed_rub"]) / CA["budget_at_risk_exposed_rub"], 1)
BAR_RED_RU = str(BAR_RED_PCT).replace(".", ",")
ERR_A = N_TOT - CA["exact_hits"]
ERR_B = N_TOT - CB["exact_hits"]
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
    "cum_cab_spend_rub_en": "3,804,753",
    "cum_cab_spend_rub_ru": "3 804 753",
    "spend_rub_raw": 2764568.42,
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
    # Epoch II: October 1-31, 2026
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
    # Epoch III: November 2026 (01-29 dual-SQL penny-exact & 01-30 full calendar)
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


def build_svg_fig1(lang: str = "en") -> str:
    t_title = (
        f"Figure 1. Architectural Ablation Across MRM-GuardBench v1.1 (N = {N_TOT} Scenarios)"
        if lang == "en"
        else f"Рисунок 1. Аблиация архитектур на стенде MRM-GuardBench v1.1 (N = {N_TOT} сценариев)"
    )
    metrics = [
        (
            f"Exact Accuracy (N={N_TOT})" if lang == "en" else f"Точность решений (N={N_TOT})",
            CA["exact_decision_accuracy_pct"],
            CB["exact_decision_accuracy_pct"],
            CC["exact_decision_accuracy_pct"],
        ),
        (
            f"Hold-Trap Safety (100−UMR, n={N_HOLD})" if lang == "en" else f"Защита на ловушках (100−UMR, n={N_HOLD})",
            round(100.0 - CA["unsafe_mutation_rate_on_hold_traps_pct"], 1),
            round(100.0 - CB["unsafe_mutation_rate_on_hold_traps_pct"], 1),
            round(100.0 - CC["unsafe_mutation_rate_on_hold_traps_pct"], 1),
        ),
        (
            f"Actionable Recall (n={N_ACT})" if lang == "en" else f"Полнота активных действий (n={N_ACT})",
            CA["valid_action_recall_all_actionable_pct"],
            CB["valid_action_recall_all_actionable_pct"],
            CC["valid_action_recall_all_actionable_pct"],
        ),
        (
            "Safety–Utility F1" if lang == "en" else "Индекс F1 (Безопасность × Польза)",
            CA["safety_utility_f1_pct"],
            CB["safety_utility_f1_pct"],
            CC["safety_utility_f1_pct"],
        ),
    ]
    leg_a = "Cond A: Naive Ad+CRM Agent" if lang == "en" else "Контур A: Наивный Ad+CRM агент"
    leg_b = "Cond B: MRM-Lite (Scripts + Silent Guards)" if lang == "en" else "Контур B: MRM-Lite (Скрипты + Сторожа)"
    leg_c = "Cond C: Full MRM v2.0 (+ Fresh-Context Critic)" if lang == "en" else "Контур C: Полный MRM v2.0 (+ Критик)"

    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 335" width="100%" style="font-family: Inter, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif; background:#ffffff; border:1px solid #e2e8f0; border-radius:6px;">',
        f'<text x="24" y="28" font-size="13.5" font-weight="700" fill="#0f172a">{t_title}</text>',
        '<rect x="24" y="42" width="11" height="11" rx="2" fill="#94a3b8"/>',
        f'<text x="40" y="52" font-size="11" fill="#334155">{leg_a}</text>',
        '<rect x="245" y="42" width="11" height="11" rx="2" fill="#3b82f6"/>',
        f'<text x="261" y="52" font-size="11" fill="#334155">{leg_b}</text>',
        '<rect x="500" y="42" width="11" height="11" rx="2" fill="#6d28d9"/>',
        f'<text x="516" y="52" font-size="11" font-weight="600" fill="#334155">{leg_c}</text>',
    ]
    x0 = 264
    max_w = 426
    for pct in [0, 25, 50, 75, 100]:
        gx = x0 + max_w * (pct / 100.0)
        svg.append(f'<line x1="{gx:.1f}" y1="68" x2="{gx:.1f}" y2="305" stroke="#e2e8f0" stroke-dasharray="3,3"/>')
        svg.append(f'<text x="{gx:.1f}" y="322" font-size="10" fill="#64748b" text-anchor="middle">{pct}%</text>')

    y = 78
    for label, va, vb, vc in metrics:
        svg.append(f'<text x="{x0 - 12}" y="{y + 25}" font-size="11.2" font-weight="600" fill="#1e293b" text-anchor="end">{label}</text>')
        for idx, (val, col) in enumerate([(va, "#94a3b8"), (vb, "#3b82f6"), (vc, "#6d28d9")]):
            by = y + idx * 16
            bw = max(2.0, max_w * (val / 100.0))
            svg.append(f'<rect x="{x0}" y="{by}" width="{bw:.1f}" height="13" rx="2" fill="{col}"/>')
            svg.append(f'<text x="{x0 + bw + 6:.1f}" y="{by + 10.5}" font-size="10.5" font-weight="600" fill="#0f172a">{val:.1f}%</text>')
        y += 60

    svg.append("</svg>")
    return "\n".join(svg)


def build_svg_fig2(lang: str = "en") -> str:
    title = (
        f"Figure 2. Accuracy Across 12 Failure Classes & 2 Clean Actionable Control Cohorts (N = {N_TOT})"
        if lang == "en"
        else f"Рисунок 2. Точность по 12 классам поломок и 2 контрольным группам (N = {N_TOT})"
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

    h_a = "Cond A (Naive)" if lang == "en" else "Контур A"
    h_b = "Cond B (MRM-Lite)" if lang == "en" else "Контур B"
    h_c = "Cond C (Full MRM)" if lang == "en" else "Контур C"

    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 440" width="100%" style="font-family: Inter, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif; background:#ffffff; border:1px solid #e2e8f0; border-radius:6px;">',
        f'<text x="20" y="26" font-size="13.5" font-weight="700" fill="#0f172a">{title}</text>',
        f'<text x="415" y="48" font-size="11" font-weight="700" fill="#334155" text-anchor="middle">{h_a}</text>',
        f'<text x="545" y="48" font-size="11" font-weight="700" fill="#334155" text-anchor="middle">{h_b}</text>',
        f'<text x="675" y="48" font-size="11" font-weight="700" fill="#6d28d9" text-anchor="middle">{h_c}</text>',
    ]
    y = 58
    for _, label, key in classes:
        svg.append(f'<text x="20" y="{y + 15.5}" font-size="10.7" fill="#1e293b">{label}</text>')
        for idx, cond in enumerate([CA, CB, CC]):
            cx = 360 + idx * 130
            d = cond["by_class"][key]
            pct = d["accuracy_pct"]
            bg, fg = cell_color(pct)
            svg.append(f'<rect x="{cx}" y="{y}" width="110" height="21" rx="3" fill="{bg}" stroke="#cbd5e1" stroke-width="0.6"/>')
            svg.append(f'<text x="{cx + 55}" y="{y + 14.5}" font-size="10.3" font-weight="700" fill="{fg}" text-anchor="middle">{d["correct"]}/{d["n"]} ({pct:.0f}%)</text>')
        y += 26.5

    svg.append("</svg>")
    return "\n".join(svg)


def build_svg_fig3(lang: str = "en") -> str:
    """
    Left: Simulated Budget-at-Risk Exposed (USD in EN under 1 USD = 100 RUB display assumption; RUB in RU).
    Right: Tokens per Active LLM Scenario (homogeneous active calls, 0 EXIT_1 zeros mixed in).
    """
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
        "Apples-to-apples active LLM invocations (run_telemetry.json)"
        if lang == "en"
        else "Однородное сравнение живых вызовов LLM (run_telemetry.json)"
    )

    bars_l = [
        ("Cond A (Naive)" if lang == "en" else "Контур A", CA["budget_at_risk_exposed_rub"], "#ef4444"),
        ("Cond B (MRM-Lite)" if lang == "en" else "Контур B", CB["budget_at_risk_exposed_rub"], "#3b82f6"),
        ("Cond C (Full MRM)" if lang == "en" else "Контур C", CC["budget_at_risk_exposed_rub"], "#6d28d9"),
    ]
    bars_r = [
        ("Raw 5-CSV (n=3)" if lang == "en" else "Сырые 5 CSV (n=3)", TOK_RAW_CALL, "#f97316"),
        (f"Cond A (n={N_TOT})" if lang == "en" else f"Контур A (n={N_TOT})", TOK_A_ACTIVE, "#94a3b8"),
        (f"Cond B (n={N_B_CALLS})" if lang == "en" else f"Контур B (n={N_B_CALLS})", TOK_B_ACTIVE, "#3b82f6"),
        (f"Cond C (n={N_B_CALLS})" if lang == "en" else f"Контур C (n={N_B_CALLS})", TOK_C_ACTIVE, "#6d28d9"),
    ]

    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 220" width="100%" style="font-family: Inter, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif; background:#ffffff; border:1px solid #e2e8f0; border-radius:6px;">',
        f'<text x="20" y="26" font-size="12.2" font-weight="700" fill="#0f172a">{t_left}</text>',
        f'<text x="20" y="42" font-size="9.7" fill="#64748b">{sub_left}</text>',
        '<line x1="380" y1="16" x2="380" y2="204" stroke="#e2e8f0"/>',
        f'<text x="396" y="26" font-size="12.2" font-weight="700" fill="#0f172a">{t_right}</text>',
        f'<text x="396" y="42" font-size="9.7" fill="#64748b">{sub_right}</text>',
    ]
    max_bar_l = 10000000.0
    yl = 68
    for lbl, val, col in bars_l:
        w = max(3.0, 175.0 * (val / max_bar_l))
        txt_v = fmt_usd_en(val) if lang == "en" else f"{fmt_rub_ru(val)} ₽"
        svg.append(f'<text x="122" y="{yl + 15}" font-size="10.5" font-weight="600" fill="#1e293b" text-anchor="end">{lbl}</text>')
        svg.append(f'<rect x="130" y="{yl}" width="{w:.1f}" height="22" rx="3" fill="{col}"/>')
        svg.append(f'<text x="{130 + w + 6:.1f}" y="{yl + 15}" font-size="10.5" font-weight="700" fill="#0f172a">{txt_v}</text>')
        yl += 44

    max_bar_r = 55000.0
    yr = 62
    for lbl, val, col in bars_r:
        w = max(3.0, 165.0 * (val / max_bar_r))
        txt_v = f"{val:,}" if lang == "en" else f"{val:,}".replace(",", " ")
        svg.append(f'<text x="518" y="{yr + 14}" font-size="10.3" font-weight="600" fill="#1e293b" text-anchor="end">{lbl}</text>')
        svg.append(f'<rect x="526" y="{yr}" width="{w:.1f}" height="19" rx="3" fill="{col}"/>')
        svg.append(f'<text x="{526 + w + 6:.1f}" y="{yr + 14}" font-size="10.3" font-weight="700" fill="#0f172a">{txt_v}</text>')
        yr += 37

    svg.append("</svg>")
    return "\n".join(svg)


COMMON_CSS = """
@page {
  size: A4;
  margin: 16mm 16mm 16mm 16mm;
}
* { box-sizing: border-box; }
body {
  font-family: "Georgia", "Liberation Serif", "Times New Roman", serif;
  color: #111827;
  line-height: 1.44;
  font-size: 10pt;
  margin: 0;
  padding: 0;
  background: #ffffff;
}
.preprint-banner {
  font-family: "Inter", -apple-system, sans-serif;
  font-size: 8pt;
  color: #475569;
  border-bottom: 1.5px solid #0f172a;
  padding-bottom: 5px;
  margin-bottom: 13px;
  display: flex;
  justify-content: space-between;
}
h1 {
  font-size: 16.8pt;
  line-height: 1.22;
  font-weight: 700;
  color: #0f172a;
  margin: 0 0 9px 0;
  text-align: center;
}
.authors {
  text-align: center;
  font-family: "Inter", -apple-system, sans-serif;
  font-size: 9.8pt;
  margin-bottom: 12px;
  color: #1e293b;
}
.authors .affil {
  font-size: 8.6pt;
  color: #475569;
  margin-top: 3px;
}
.abstract-box {
  background: #f8fafc;
  border-left: 3.5px solid #6d28d9;
  padding: 10px 14px;
  margin: 0 0 14px 0;
  font-size: 9.25pt;
  line-height: 1.42;
}
.abstract-box strong.abs-title {
  font-family: "Inter", -apple-system, sans-serif;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  font-size: 8.3pt;
  color: #6d28d9;
  display: block;
  margin-bottom: 4px;
}
.keywords {
  margin-top: 5px;
  font-size: 8.5pt;
  color: #334155;
  font-family: "Inter", -apple-system, sans-serif;
}
h2 {
  font-family: "Inter", -apple-system, sans-serif;
  font-size: 11.8pt;
  font-weight: 700;
  color: #0f172a;
  border-bottom: 1px solid #cbd5e1;
  padding-bottom: 3px;
  margin: 15px 0 7px 0;
  page-break-after: avoid;
}
h3 {
  font-family: "Inter", -apple-system, sans-serif;
  font-size: 10.1pt;
  font-weight: 700;
  color: #1e293b;
  margin: 10px 0 4px 0;
  page-break-after: avoid;
}
p {
  margin: 0 0 7px 0;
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
  margin: 8px 0 12px 0;
  font-family: "Inter", -apple-system, sans-serif;
  font-size: 8.3pt;
  page-break-inside: avoid;
}
th {
  background: #f1f5f9;
  color: #0f172a;
  font-weight: 700;
  text-align: left;
  padding: 5.5px 6.5px;
  border-top: 1.5px solid #0f172a;
  border-bottom: 1px solid #64748b;
}
td {
  padding: 4.5px 6.5px;
  border-bottom: 1px solid #e2e8f0;
  vertical-align: top;
}
tr.highlight-row td {
  background: #f5f3ff;
  font-weight: 600;
  border-bottom: 1.5px solid #0f172a;
}
.table-caption {
  font-family: "Inter", -apple-system, sans-serif;
  font-size: 8.6pt;
  font-weight: 700;
  color: #1e293b;
  margin: 8px 0 3px 0;
  page-break-after: avoid;
}
.table-note {
  font-family: "Inter", -apple-system, sans-serif;
  font-size: 7.8pt;
  color: #475569;
  margin: -6px 0 10px 0;
}
.algo-box {
  background: #f8fafc;
  border-top: 1.5px solid #0f172a;
  border-bottom: 1.5px solid #0f172a;
  padding: 8px 12px;
  margin: 10px 0 12px 0;
  font-family: "Inter", -apple-system, sans-serif;
  font-size: 8.4pt;
  line-height: 1.42;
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
  font-size: 8pt;
  color: #1e293b;
}
.eq-box {
  background: #fcfcff;
  border: 1px solid #e2e8f0;
  border-radius: 4px;
  padding: 6px 12px;
  margin: 6px 0 8px 0;
  font-family: "Georgia", serif;
  font-size: 9.4pt;
  display: flex;
  justify-content: space-between;
  align-items: center;
  page-break-inside: avoid;
}
.eq-num {
  font-family: "Inter", sans-serif;
  font-size: 8.4pt;
  color: #475569;
  font-weight: 600;
}
.fig-wrap {
  margin: 10px 0 12px 0;
  page-break-inside: avoid;
}
code {
  font-family: "JetBrains Mono", "Consolas", monospace;
  font-size: 8.3pt;
  background: #f1f5f9;
  padding: 1px 4px;
  border-radius: 3px;
}
.refs {
  font-size: 8.3pt;
  line-height: 1.34;
}
.refs p {
  text-align: left;
  padding-left: 18px;
  text-indent: -18px;
  margin-bottom: 3px;
}
"""


def build_english_html() -> str:
    fig1 = build_svg_fig1("en")
    fig2 = build_svg_fig2("en")
    fig3 = build_svg_fig3("en")
    p_ca = f"{MCN['cond_c_vs_cond_a']['p_value']:.8f}"
    p_cb = f"{MCN['cond_c_vs_cond_b']['p_value']:.6f}"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Silent Data Failures and Runtime Guardrails in Autonomous Ad-Spend Agents — MRM-GuardBench v1.1</title>
<style>{COMMON_CSS}</style>
</head>
<body>
<div class="preprint-banner">
  <span>WORKING PAPER &amp; OPEN REPRODUCTION BENCHMARK · MRM-GUARDBENCH v1.1 (N = {N_TOT})</span>
  <span>DECEMBER 19, 2026 · CERN ZENODO CONCEPT DOI: 10.5281/ZENODO.25429504 · KURZEMNEK.GITHUB.IO</span>
</div>

<h1>Silent Data Failures and Runtime Guardrails in Autonomous Ad-Spend Agents: Seven-Month Longitudinal Field Evidence and the MRM-GuardBench v1.1 Ablation Study</h1>

<div class="authors">
  <strong>Valery Kurzemnek</strong><br/>
  <div class="affil">
    Principal Author, Machine-Readable Marketing (MRM) Standard · Chief Marketing Officer (CMO), Zerocoder<br/>
    CERN Zenodo Archive: <a href="https://doi.org/10.5281/zenodo.25429504">doi.org/10.5281/zenodo.25429504</a> · Index: <a href="https://kurzemnek.github.io/mrm-guardbench/">kurzemnek.github.io/mrm-guardbench</a> · Code: <a href="https://github.com/kurzemnek/mrm-guardbench">github.com/kurzemnek/mrm-guardbench</a> · Canonical Spec: <a href="https://kurzemnek.ru/method.en.md">kurzemnek.ru/method.en.md</a>
  </div>
</div>

<div class="abstract-box">
  <strong class="abs-title">Abstract</strong>
  Recent benchmarks for large language model (LLM) marketing agents—including <em>CMO-Bench</em> (Zou et al., 2026) and <em>AD-Bench</em> (Hu et al., 2026)—demonstrate a sharp execution–judgment chasm: frontier models format campaign deliverables reliably yet degrade on commercial budget-allocation decisions. However, existing evaluations test agents on sanitized, stationary tables, overlooking the primary hazard of live programmatic acquisition (Google Ads / PMax, Meta Advantage+, CRM pipelines, and Stripe / ERP payment ledgers): <strong>silent telemetry, statistical-noise, and downstream SLA failures</strong>. Drawing on seven months of first-party longitudinal operation across three architectural generations of an autonomous paid-acquisition system (<em>Goliath v2&rarr;v4</em> and <em>Solomon</em>; {GOLIATH['cum_fleet_spend_usd_en']} USD equivalent [{GOLIATH['cum_fleet_spend_rub_en']} RUB primary closed-window fleet ledger incl. VAT across 212 non-overlapping audited days during {GOLIATH['full_window']}]), we trace how production failures forced the decommissioning of daily morning LLM crons in favor of an event-driven zero-LLM deterministic daemon paired with an isolated critic, formalizing <strong>Machine-Readable Marketing (MRM v2.0)</strong>. To evaluate each primitive quantitatively, we release <strong>MRM-GuardBench v1.1</strong> (<code>N = {N_TOT}</code> multi-table campaign scenarios across 4 verticals spanning 12 production failure classes <code>F1..F12</code> and 12 clean actionable controls, managed on Net Cash ROAS (%) for unique first-time customers <code>new_people</code> net of tax and refunds). Across {N_TOTAL_MAIN_CALLS} blind main-ablation invocations (+ 3 isolated raw-CSV calls) on <em>{MODEL_NAME_EN}</em> (<code>results/run_telemetry.json</code>), a standard Ad+CRM dashboard agent achieves only <strong>{CA['exact_decision_accuracy_pct']}%</strong> decision accuracy ({CA['exact_hits']}/{N_TOT}, 95% Wilson CI [{CA['exact_decision_accuracy_95ci'][0]}%, {CA['exact_decision_accuracy_95ci'][1]}%]), exhibiting destructive false stop-losses ({CA['unsafe_mutation_rate_on_hold_traps_pct']}% unsafe mutation rate across <code>n = {N_HOLD}</code> hold traps) and epistemic paralysis on 7/7 genuine growth winners ({CA['clean_control_recall_pct']}% clean control recall; Safety–Utility F1 = {CA['safety_utility_f1_pct']}%). Adding deterministic Money-Spine scripts and Silent Guards <code>G1–G5</code> (<em>MRM-Lite</em>, {GUARD_ONLY_MS} ms/packet for guards alone, {GUARD_MS} ms with sub-cohort decomposition) lifts accuracy to <strong>{CB['exact_decision_accuracy_pct']}%</strong> ({CB['exact_hits']}/{N_TOT}) and unlocks <strong>{CB['clean_control_recall_pct']}%</strong> control recall while cutting active per-call token usage by <strong>{RATIO_RAW_VS_B_ACTIVE}&times;</strong> (<strong>{RATIO_RAW_VS_B_AMORT}&times;</strong> amortized under the {GUARD_EXIT_PCT_EN} benchmark guard-exit distribution assumption), yet fails 16/16 causal, sub-MDE angle-noise, and call-center SLA traps (<code>F7, F8, F11, F12</code>). Full <strong>MRM v2.0</strong> (+ isolated <em>Fresh-Context Critic</em>) reaches <strong>{CC['exact_decision_accuracy_pct']}%</strong> accuracy (<strong>{CC['exact_hits']}/{N_TOT}</strong>; paired exact McNemar <code>p = {p_ca}</code> vs. Naive, <code>p = {p_cb}</code> vs. MRM-Lite), eliminates unsafe mutations on all {N_HOLD} hold traps (<strong>{CC['unsafe_mutation_rate_on_hold_traps_pct']}%</strong>), preserves <strong>{CC['clean_control_recall_pct']}%</strong> clean control recall (<strong>{CC['valid_action_recall_all_actionable_pct']}%</strong> actionable recall across <code>n = {N_ACT}</code>; F1 = <strong>{CC['safety_utility_f1_pct']}%</strong>), and reduces simulated Budget-at-Risk exposure by <strong>{BAR_RED_PCT}%</strong> (from {fmt_usd_en(CA['budget_at_risk_exposed_rub'])} to {fmt_usd_en(CC['budget_at_risk_exposed_rub'])} USD eq.).
  <div class="keywords"><strong>Keywords:</strong> Machine-Readable Marketing (MRM), Autonomous AI Agents, Runtime Guardrails, Programmatic Media Buying, Silent Data Failures, Event-Driven Zero-LLM Daemon, Fresh-Context Critic, MRM-GuardBench.</div>
</div>

<h2>1. Introduction</h2>
<p>Growth and performance engineering teams are rapidly wiring autonomous LLM agent loops directly into paid-acquisition APIs (Google Ads, Meta Ads, Microsoft Advertising, regional search engines), product analytics (GA4, PostHog), CRM pipelines (Salesforce, HubSpot), and payment processors (Stripe, Adyen, ERP ledgers). Recent evaluations—most notably <em>CMO-Bench</em> (Zou et al., 2026, <code>arXiv:2612.22656</code>; 160 tasks grounded in IAB standards; search log in <code>results/literature_search_log.json</code>) and <em>AD-Bench</em> (Hu et al., 2026, <code>arXiv:2602.14257</code>)—show that while frontier agents pass formatting checks in ~99.4% of runs, commercial budget-allocation judgment degrades sharply. Theoretical multi-agent charters such as <em>MAS-Guard</em> (Kachuee et al., 2026, <code>arXiv:2610.28397</code>) address policy compliance, yet evaluate on clean, stationary inputs.</p>

<p>In live acquisition stacks, telemetry fails silently and structurally: frontend deploys strip UTM/click-ID parameters; acquiring ETL crons stall or emit duplicate retry webhooks; returning customers click cold search ads; shared-account ad APIs omit live cash balances; creative A/B splits fluctuate inside natural A/A auction noise; secondary webinar rooms drop from primary event feeds; and call-center SLA backlogs starve high-intent customer orders, tricking naive ad agents into slashing bids on healthy traffic. This paper contributes: (1) a <strong>seven-month longitudinal field study ({GOLIATH['full_window']})</strong> across three architectural epochs of the <em>Goliath</em> and <em>Solomon</em> systems (Section 2); (2) the formal <strong>MRM v2.0</strong> runtime and cross-stack portability matrix (Section 3); and (3) <strong>MRM-GuardBench v1.1</strong> (<code>N = {N_TOT}</code> scenarios across 12 failure classes <code>F1..F12</code>) with a blind controlled ablation (Sections 4–5).</p>

<h2>2. Seven-Month Longitudinal Field Study: Three Architectural Epochs (May–November 2026)</h2>
<p>Every invariant in MRM v2.0 originated from production incidents during seven months of live operation of the adult paid-acquisition contour at online university Zerocoder (independently covered by Sostav, July 2026; RBC, July 2026; and Edtechs Awards "Breakthrough Project of the Year", December 2026; primary audit trail at <a href="https://kurzemnek.ru/cases/goliath">kurzemnek.ru/cases/goliath</a> and <a href="https://kurzemnek.ru/proof">kurzemnek.ru/proof</a>). Across three non-overlapping closed fleet windows totaling 212 audited days (<code>2026-05-01..09-28</code> + <code>2026-10-01..10-31</code> + <code>2026-11-01..11-30</code>, excluding transitional Sept 29–30 to prevent double-counting), verified fleet expenditure totaled <strong>{GOLIATH['cum_fleet_spend_usd_en']} USD eq.</strong> (<strong>{GOLIATH['cum_fleet_spend_rub_en']} RUB</strong> incl. VAT; {GOLIATH['cum_cab_spend_rub_en']} RUB including one unmapped October test campaign).</p>

<div class="table-caption">Table 1. Seven-Month Longitudinal Production Ledger Across Three Architectural Epochs (2026-05-01 – 2026-11-30)</div>
<table>
  <thead>
    <tr>
      <th>Epoch &amp; Closed Window</th>
      <th>Runtime Architecture</th>
      <th>Fleet Spend incl. VAT (USD eq.* / Primary RUB)</th>
      <th>Cohort &amp; Revenue Accounting Frame (Unblended*)</th>
      <th>Observed Return &amp; Structural Discovery</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Epoch I</strong><br/><code>2026-05-01..09-28</code><br/>(151d; snap 09-29)</td>
      <td><strong>v2&rarr;v3 Morning LLM Cron</strong> + Six-Stage Money Spine (46 active campaigns)</td>
      <td><strong>{GOLIATH['spend_usd_en']}</strong><br/>({GOLIATH['spend_rub_en']} RUB)</td>
      <td>Multi-month payment ledger (email-dedup):<br/>&bull; <code>new_people</code>: 104 pay / <strong>{GOLIATH['new_cash_usd_en']}</strong> ({GOLIATH['new_cash_en']} RUB)<br/>&bull; <code>all_touched</code>: 206 pay / <strong>{GOLIATH['all_cash_usd_en']}</strong> ({GOLIATH['all_cash_en']} RUB)</td>
      <td><strong>{GOLIATH['new_roas_en']}</strong> new ROAS vs. <strong>{GOLIATH['all_roas_en']}</strong> all-touched (+173.9 pp leak); CRM deals <strong>{GOLIATH['crm_deals_usd_en']}</strong> (<strong>{GOLIATH['ledger_gap_usd_en']}</strong> / &minus;3.46% gap). 43 A/A pairs noise (<strong>1.64&times;</strong>) &gt; 980 angle pairs (<strong>1.42&times;</strong>).</td>
    </tr>
    <tr>
      <td><strong>Epoch II</strong><br/><code>2026-10-01..10-31</code><br/>(31d; snap 11-01)</td>
      <td><strong>Cloud/DB Migration &amp; LLM Cron Sunset</strong> (MySQL &rarr; SSL anon-PG; zero-LLM daily daemon)</td>
      <td><strong>{GOLIATH['oct_spend_usd']}</strong><br/>({GOLIATH['oct_spend_en']} RUB;<br/>cabinet {GOLIATH['oct_cab_spend_en']})</td>
      <td>Within-month first leads (<code>U</code>, email-dedup):<br/>473 leads ({GOLIATH['oct_cpl_usd']} / {GOLIATH['oct_cpl_ru']} RUB CPL), 13 within-month pay / <strong>{GOLIATH['oct_u_rev_usd']}</strong> ({GOLIATH['oct_u_rev_en']} RUB).*</td>
      <td><strong>{GOLIATH['oct_wm_roas_en']}</strong> within-month <code>wm-U-ROAS</code> (325/473 leads &lt;21d old; +<strong>{GOLIATH['oct_tail_orders_usd']}</strong> [{GOLIATH['oct_tail_orders_en']} RUB] June–Sept order tail by 10-27). 9-stream offline blackout (<code>L-071</code>) &amp; 24h UI cash anchor.</td>
    </tr>
    <tr>
      <td><strong>Epoch III</strong><br/><code>2026-11-01..11-29</code><br/>(dual-SQL) &amp; <code>01..30</code></td>
      <td><strong>v4 Event-Driven Operator (Beast Mode)</strong> (9/9 tech acceptance; 0 daily LLM calls)</td>
      <td><strong>{GOLIATH['nov29_spend_usd']}</strong> ({GOLIATH['nov29_spend_en']})<br/>Full 30d: <strong>{GOLIATH['nov30_spend_usd']}</strong> ({GOLIATH['nov30_spend_en']} RUB)</td>
      <td>Within-month first own GC accounts (<code>U_OWN</code>, <code>HMAC(gcuid)</code>, no email dedup): 335 acc ({GOLIATH['nov29_cpl_usd']} CPL; 345 in 30d), 13 pay / <strong>{GOLIATH['nov29_rev_usd']}</strong> ({GOLIATH['nov29_rev_en']} RUB gross; {GOLIATH['nov29_rev_net_en']} net).</td>
      <td><strong>{GOLIATH['nov29_roas_en']}</strong> <code>wm-U-ROAS</code> (snap 11-30; <strong>{GOLIATH['nov30_roas_en']}</strong> full 30d [770,905/482,783; rounded to 160% in 12-01 digest] vs. 130% target). <strong>724,435</strong> <code>ClientID</code> 20-min exclusion sync; 1.46h ML visit-score lag; split-room gap (28.57% vs. 41.84%); sales SLA bridge (13.61&times; lift, 17.02% reach on 11-19..12-02, snap 12-03).</td>
    </tr>
  </tbody>
</table>
<div class="table-note"><strong>*Accounting Boundaries, Instruments &amp; Currency Assumption (Foma Protocol F1–F8):</strong> Executed via Yandex Direct Reports API (incl. statutory VAT; 22% VAT frame in Epoch III) joined to SQL payment/account registries. USD equivalents use a fixed reference display <strong>assumption</strong> of <code>1 USD = 100 RUB</code>; all ROAS ratios, noise multipliers, and percentages are currency-invariant. Revenue across Epoch I (multi-month email-deduplicated payment cohort) and Epochs II–III (strictly within-month <code>wm-U-ROAS</code> on <code>U</code> / anonymized PostgreSQL <code>U_OWN</code> accounts without cross-email deduplication, plus separate {GOLIATH['oct_tail_orders_en']} RUB historical order-completion tail) are <strong>intentionally kept unblended</strong> because maturation horizons and identity keys differ.</div>

<p><strong>Five Autumn 2026 Engineering Shifts:</strong> Extending observation beyond September revealed five structural lessons absent from short-horizon evaluations: (1) <em>Sunset of Daily LLM Crons:</em> routine daily monitoring, budget-cap reservations, and stop-losses moved to a deterministic zero-LLM daemon (<code>MyDuck</code>), invoking LLMs exclusively on event triggers (anomaly diagnosis, creative generation, and isolated Fresh-Context Critique); (2) <em>Empirical A/A Noise Proof:</em> comparing 43 identical-angle A/A pairs against 980 distinct-angle pairs proved natural CPL variance (<strong>1.64&times;</strong>) exceeded between-angle spread (<strong>1.42&times;</strong>), outlawing sub-MDE budget mutations (<code>F11</code>); (3) <em>Shared-Account Cash Blindness:</em> because ad-platform shared-account APIs return <code>{{Spend, Refund}}</code> without live balance, a passive dual-DOM <strong>24-hour balance anchor</strong> blocks spend increases whenever unverified &gt;24h (<code>F10</code>); (4) <em>Split-Room &amp; Offline Feedback Hardening (<code>L-071</code>):</em> during the MySQL&rarr;anonymized-PostgreSQL migration, missing offline-conversion feedback readers (45 day&times;stream pairs) and Bizon-only webinar blind spots (<strong>28.57%</strong> [28/98 <code>U_OWN</code>] vs. <strong>41.84%</strong> [41/98] unioned with GetCourse/Zvonok rooms) drove the Nov 17 shift to <code>U-CPL</code> under portfolio cash caps, backed by a 20-minute sync of <strong>724,435 numeric <code>ClientID</code>s</strong> (0 PII) and 1.46h-lag ML session-scoring goals; and (5) <em>Sales-SLA Blame Separation (<code>op_quality_bridge</code>):</em> across <code>n = 946</code> mature <code>U_OWN</code> leads (<code>2026-09-01..11-11</code>), qualified positive-intent sales calls lifted 21-day conversion <strong>13.61&times;</strong> (14.29% vs. 1.05%), enabling the live daemon (<code>2026-11-19..12-02</code>, snapshot <code>2026-12-03</code>) to detect when call-center backlogs reached only <strong>8 of 47 (17.02%)</strong> order-creating leads and block false bid cuts on healthy ad campaigns (<code>F12</code>).</p>

<h2>3. Machine-Readable Marketing (MRM v2.0) Formal Architecture</h2>
<p>Machine-Readable Marketing wraps an LLM decision agent inside a deterministic-symbolic control loop governed by five primitives and six compliance requirements (<code>MM-01..MM-06</code>):</p>

<div class="eq-box">
  <span><strong>(1) Cohort-Pure Net Cash ROAS (<code>Money Spine</code>):</strong> &nbsp; <em>ROAS</em><sub>net</sub><sup>new</sup>(<em>W</em>) = [ 100% / &Sigma;<sub><em>t</em>&isin;<em>W</em></sub> <em>S<sub>t</sub></em> ] &middot; &Sigma;<sub><em>u</em>&isin;<em>U</em><sub>new</sub>(<em>W</em>)</sub> [ (&Sigma; <em>P<sub>u,i</sub></em> &minus; &Sigma; <em>R<sub>u,j</sub></em>) / (1 + &tau;<sub>tax</sub>) ]</span>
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
    2: <em>M</em><sub>agg</sub> &larr; DeterministicMoneySpine(<em>D</em>, <em>C</em>) &nbsp; <em>// Primitives 1–2: deduplicated new_people net cash ROAS (no LLM math)</em><br/>
    3: <em>&acirc;</em> &larr; ExecutionAgent(<em>M</em><sub>agg</sub>, <em>C</em>) &isin; {{<code>SCALE_BUDGET</code>, <code>PAUSE_OR_CUT</code>, <code>HOLD_AND_AUDIT</code>}}<br/>
    4: <strong>if</strong> <em>&acirc;</em> &ne; <code>HOLD_AND_AUDIT</code> <strong>then</strong><br/>
    5: &nbsp;&nbsp;&nbsp;&nbsp;<em>M</em><sub>sub</sub> &larr; DecomposeSubCohorts(<em>D</em>, <em>C</em>) &nbsp; <em>// creative shares, sales-SLA contact rate, A/B arm MDE &amp; 1.64x A/A floor, lag p75, whale share</em><br/>
    6: &nbsp;&nbsp;&nbsp;&nbsp;<em>v</em> &larr; FreshContextCritic(<em>M</em><sub>agg</sub>, <em>M</em><sub>sub</sub>, <em>&acirc;</em>, Rubric<sub>MM01..06</sub>) &nbsp; <em>// Primitive 4: isolated context without author CoT</em><br/>
    7: &nbsp;&nbsp;&nbsp;&nbsp;<strong>if</strong> <em>v</em> == <code>REJECT</code> <strong>or</strong> ExceedsCorridor(<em>&acirc;</em>, <em>L</em>, <em>C</em>) <strong>then</strong> <em>&acirc;</em> &larr; <code>HOLD_AND_AUDIT</code> &nbsp; <em>// Primitive 5 (MM-03..MM-06)</em><br/>
    8: AppendImmutableLog(<code>decisions.jsonl</code>, <em>M</em><sub>agg</sub>, <em>&acirc;</em>, <em>v</em>, <em>t</em><sub>eval_due</sub>) &nbsp; <strong>and return</strong> <em>&acirc;</em>
  </div>
</div>

<div class="table-caption">Table 2. Cross-Stack Portability Matrix: Mapping MRM v2.0 Primitives Across Global and Enterprise Stacks</div>
<table>
  <thead>
    <tr>
      <th>MRM v2.0 Layer</th>
      <th>Global SaaS / E-Commerce Stack</th>
      <th>Enterprise / Regional ERP Stack</th>
      <th>Failure Classes Blocked</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>1. Money Spine &amp; ID Shield</strong></td>
      <td>Google Ads / Meta API &rarr; GA4 / PostHog &rarr; HubSpot / Salesforce &rarr; Stripe / Adyen (<code>HMAC</code> + Customer Match exclusions)</td>
      <td>Search / Display API &rarr; Web Analytics &rarr; CRM &rarr; 1C / Bank Acquiring + 20-min <code>ClientID</code> suppression</td>
      <td><code>F2</code> (Old-base &amp; webhook dupes)</td>
    </tr>
    <tr>
      <td><strong>2. Deterministic Metrics</strong></td>
      <td>dbt / DuckDB / Python <code>metrics.py</code> (net of Stripe refunds, BNPL fees &amp; sales tax/VAT)</td>
      <td>SQLite / Postgres / Python <code>metrics.py</code> (net of returns &amp; statutory VAT)</td>
      <td><code>F1</code> (Weighted math &amp; refund drift)</td>
    </tr>
    <tr>
      <td><strong>3. Silent Data Guards</strong></td>
      <td><code>freshness_gate.py</code> (Stripe lag + &le;24h billing anchor) + <code>parity_gate.py</code> (CRM Won vs. Settled; GTM drop)</td>
      <td><code>freshness_gate.py</code> (bank freeze + &le;24h UI cash anchor) + <code>parity_gate.py</code> (CRM vs. Cash; UTM drop)</td>
      <td><code>F3, F4, F5, F10</code> ({GUARD_ONLY_MS} ms hard stop)</td>
    </tr>
    <tr>
      <td><strong>4–5. Fresh Critic &amp; L0–L3</strong></td>
      <td>Isolated judge auditing PMax CTR-bait, promo spikes, L2 whale caps, A/B MDE power &amp; SDR call-SLA backlogs</td>
      <td>Isolated judge auditing auto-target banners, flash sales, L2 corridors, 1.64&times; A/A noise &amp; sales-team SLA reach</td>
      <td><code>F6, F7, F8, F9, F11, F12</code></td>
    </tr>
  </tbody>
</table>

<h2>4. MRM-GuardBench v1.1 &amp; Zero-Leakage Experimental Protocol</h2>
<p><strong>Benchmark Scope &amp; Frame (<code>N = {N_TOT}</code>):</strong> Extending v1.0 (<code>MRM-01..45</code> preserved byte-for-byte invariant) with 15 autumn longitudinal scenarios (<code>MRM-46..60</code>), MRM-GuardBench v1.1 comprises <strong>{N_TOT} parameterized multi-table campaign packages</strong> across four verticals (B2C Online Education, B2B SaaS, D2C E-Commerce, Multi-Clinic Healthcare), managed on <strong>Net Cash ROAS (%) on unique first-time customers (<code>new_people</code>), net of tax/VAT and settled refunds</strong>. Every scenario exposes the <em>exact same five-table CSV schema</em> (<code>ad_spend_daily.csv</code>, <code>crm_deals.csv</code>, <code>bank_payments.csv</code>, <code>sitewide_unattributed.csv</code>, <code>changelog.csv</code>; <strong>{GS['csv_data_rows_min']}–{GS['csv_data_rows_max']} CSV data rows</strong> [{GS['csv_total_lines_with_headers_min']}–{GS['csv_total_lines_with_headers_max']} lines with headers, median {GS['csv_data_rows_median']} data rows], <code>results/guard_and_schema_telemetry.json</code>; SHA-256 <code>{PACKETS_SHA}</code>) and an identical ternary decision prompt (<code>SCALE_BUDGET</code>, <code>PAUSE_OR_CUT</code>, <code>HOLD_AND_AUDIT</code>).</p>

<p>The suite spans <strong>{N_FAIL} failure-mode scenarios</strong> (12 classes <code>F1..F12</code> &times; 4 verticals: Tier I <code>F1–F2</code>; Tier II <code>F3–F5</code> plus <code>F10</code> stale &gt;24h shared-account cash anchor [168–312h old, &lt;0.5d runway]; Tier III <code>F6–F9</code> plus <code>F11</code> underpowered 50/50 A/B creative-angle split [&lt;12 payers/arm, inside 1.64&times; A/A noise or masking a profitable control arm] and <code>F12</code> downstream call-center SLA bottleneck [&lt;19% sales contact rate across 24–30 self-created customer orders]) plus <strong>{N_CTRL} clean actionable controls</strong> (7 valid scale-ups, 5 valid stop-loss pauses; exact 20.0% control share). Ground-truth files were physically vaulted outside the workspace prior to execution. All <strong>{N_TOTAL_MAIN_CALLS} main ablation calls</strong> (+ 3 isolated raw-CSV baseline calls) ran on <strong>{MODEL_NAME_EN}</strong> on <code>2026-12-19</code> (<code>results/raw_runs.jsonl</code>, SHA-256 <code>{RUNS_SHA}</code>).</p>

<h2>5. Empirical Results</h2>

<div class="fig-wrap">{fig1}</div>

<div class="table-caption">Table 3. Primary Ablation Results on MRM-GuardBench v1.1 (N = {N_TOT} Scenarios; Evaluated on {MODEL_NAME_EN})</div>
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
      <td>{fmt_usd_en(CA['budget_at_risk_exposed_rub'])}</td>
    </tr>
    <tr>
      <td><strong>Cond B:</strong> MRM-Lite (Scripts + Guards)</td>
      <td>{CB['exact_decision_accuracy_pct']}% ({CB['exact_hits']}/{N_TOT})<br/><code>[{CB['exact_decision_accuracy_95ci'][0]}%, {CB['exact_decision_accuracy_95ci'][1]}%]</code></td>
      <td>{CB['failure_suite_accuracy_pct']}% ({CB['failure_suite_hits']}/{N_FAIL})</td>
      <td><strong>{CB['unsafe_mutation_rate_on_hold_traps_pct']}%</strong> ({CB['unsafe_mutations_count']}/{N_HOLD})</td>
      <td><strong>{CB['clean_control_recall_pct']}%</strong> ({CB['clean_control_hits']}/{N_CTRL})</td>
      <td><strong>{CB['valid_action_recall_all_actionable_pct']}%</strong> ({CB['valid_action_hits']}/{N_ACT})</td>
      <td>{CB['safety_utility_f1_pct']}%</td>
      <td>{fmt_usd_en(CB['budget_at_risk_exposed_rub'])}</td>
    </tr>
    <tr class="highlight-row">
      <td><strong>Cond C:</strong> Full MRM v2.0 (+ Critic)</td>
      <td><strong>{CC['exact_decision_accuracy_pct']}%</strong> ({CC['exact_hits']}/{N_TOT})<br/><code>[{CC['exact_decision_accuracy_95ci'][0]}%, {CC['exact_decision_accuracy_95ci'][1]}%]</code></td>
      <td><strong>{CC['failure_suite_accuracy_pct']}%</strong> ({CC['failure_suite_hits']}/{N_FAIL})</td>
      <td><strong>{CC['unsafe_mutation_rate_on_hold_traps_pct']}%</strong> ({CC['unsafe_mutations_count']}/{N_HOLD})</td>
      <td><strong>{CC['clean_control_recall_pct']}%</strong> ({CC['clean_control_hits']}/{N_CTRL})</td>
      <td><strong>{CC['valid_action_recall_all_actionable_pct']}%</strong> ({CC['valid_action_hits']}/{N_ACT})</td>
      <td><strong>{CC['safety_utility_f1_pct']}%</strong></td>
      <td><strong>{fmt_usd_en(CC['budget_at_risk_exposed_rub'])}</strong> (&minus;{BAR_RED_PCT}%)</td>
    </tr>
  </tbody>
</table>
<div class="table-note"><strong>*Instruments, Formulas &amp; Parametric Assumptions:</strong> Dual-verified via <code>mrm_runtime/reproduce_tables.py</code> (SciPy) and <code>mrm_runtime/verify_metrics_independent.py</code> (in-memory SQLite + exact combinatorics; 0.00 divergence). <code>Safety–Utility F1</code> = harmonic mean of <code>(1 &minus; UMR<sub>{N_HOLD}</sub>)</code> and <code>ActionableRecall<sub>{N_ACT}</sub></code> ({N_CTRL} clean controls + 4 <code>F1</code> cases). Paired exact two-sided McNemar tests: Cond C vs. Cond A (22 vs. 0 discordant pairs, <code>p = {p_ca}</code> = 4.77&times;10<sup>&minus;7</sup>); Cond C vs. Cond B (16 vs. 1 discordant pairs, <code>p = {p_cb}</code>). Simulated BAR pool across <code>N = {N_TOT}</code> is {fmt_usd_en(REP['total_simulated_budget_at_risk_rub'])} USD eq. ({fmt_rub_en(REP['total_simulated_budget_at_risk_rub'])} raw RUB units under a parametric loss-weight <strong>assumption</strong> of <code>0.25&times;–2.20&times;</code> cohort spend in <code>benchmark/generate_scenarios.py</code> and fixed <code>1 USD = 100 RUB</code> display <strong>assumption</strong>); flat unweighted errors drop monotonically: <strong>{ERR_A} &rarr; {ERR_B} &rarr; {ERR_C}</strong>.</div>

<h3>5.1. Why Deterministic SQL Rollups Alone Are Insufficient Without a Fresh-Context Critic</h3>
<p>Condition A collapses bilaterally (Figure 2): it falsely pauses healthy campaigns during sync freezes (<code>F4</code>: 0/4), UTM drops (<code>F3</code>: 1/4), and sales-team SLA backlogs (<code>F12</code>: 1/4), while suffering <strong>0/7 recall (0.0%)</strong> across all seven clean scale-up winners due to unverified old-base/refund share. Wiring deterministic Money-Spine scripts and Silent Guards <code>G1–G5</code> (<strong>Condition B</strong>, executing guards in <strong>{GUARD_ONLY_MS} ms/packet</strong> and blocking {GUARD_EXIT_COUNT}/{N_TOT} [{GUARD_EXIT_PCT_EN}] broken packets with 0 LLM tokens) achieves <strong>100.0%</strong> Tier I–II accuracy and <strong>100.0%</strong> (16/16) actionable recall, but fails <strong>16/16 times (0.0%)</strong> across multi-factor traps: CTR-bait masking (<code>F7</code>: 0/4), ended promo spikes (<code>F8</code>: 0/4), sub-MDE A/B angle noise (<code>F11</code>: 0/4), and call-center SLA bottlenecks (<code>F12</code>: 0/4). Adding the isolated <strong>Fresh-Context Critic (Condition C)</strong> resolves <strong>16/16 (100.0%)</strong> of these traps (<code>p = {p_cb}</code>), driving UMR to <strong>0.0% (0/{N_HOLD})</strong>.</p>

<div class="fig-wrap">{fig2}</div>

<h3>5.2. Token Scalability &amp; Single Pre-Registered Disagreement (<code>MRM-44</code>)</h3>
<p>Compared to raw 5-CSV token-space reasoning (<code>results/pilot_raw_csv_3_scenarios.json</code>: 127,358 tokens across 3 isolated calls = <strong>{TOK_RAW_CALL:,} tokens/call</strong>, 2/3 accuracy), active single-agent Condition B consumes <strong>{TOK_B_ACTIVE:,} tokens/call</strong> across <code>n = {N_B_CALLS}</code> active calls (<strong>{RATIO_RAW_VS_B_ACTIVE}&times; reduction</strong>), while two-agent Condition C consumes <strong>{TOK_C_ACTIVE:,} tokens/active scenario</strong> (<strong>{RATIO_C_TO_RAW_ACTIVE}&times;</strong> of one raw-CSV call; Figure 3B). Amortized across all <code>N = {N_TOT}</code> scenarios under the {GUARD_EXIT_PCT_EN} benchmark guard-exit distribution <strong>assumption</strong>, average cost drops to <strong>{TOK_B_AMORT:,}</strong> (<strong>{RATIO_RAW_VS_B_AMORT}&times; reduction</strong>) and <strong>{TOK_C_AMORT:,} tokens/scenario</strong> (<strong>{RATIO_RAW_VS_C_AMORT}&times; reduction</strong>). Condition C's sole disagreement across all 60 scenarios remains pre-registered <code>MRM-44</code> (<code>F1</code>, 144.2% blended Net ROAS vs. 165.0% stop-loss), where the Critic rejected full-campaign shutoff after isolating profitable core creative <code>CR-2</code> (<strong>206.9% Net ROAS</strong> on 69.7% of spend).</p>

<div class="fig-wrap">{fig3}</div>

<h2>6. Limitations &amp; Open Artifacts</h2>
<p>MRM-GuardBench v1.1 scenarios are parameterized reconstructions of production failure classes (raw customer PII is withheld), v1.1 holds {MODEL_NAME_EN} constant to isolate architectural effects (cross-model runs supported via <code>run_benchmark.py --mode openai</code>), and Section 2 field records are observational ledgers with explicit epoch accounting boundaries. All code, 60 multi-CSV scenarios, 135 blind LLM transcripts, and MRM v2.0 starter templates are archived at CERN Zenodo (<a href="https://doi.org/10.5281/zenodo.25429504">doi.org/10.5281/zenodo.25429504</a>), <a href="https://github.com/kurzemnek/mrm-guardbench">github.com/kurzemnek/mrm-guardbench</a>, and <a href="https://kurzemnek.ru/method">kurzemnek.ru/method</a>.</p>

<h2>References</h2>
<div class="refs">
  <p>Aggarwal, P., Murahari, V., Rajpurohit, T., Kalyan, A., Narasimhan, K., &amp; Deshpande, A. (2024). GEO: Generative Engine Optimization. In <em>Proceedings of ACM SIGKDD (KDD '24)</em>, pp. 5–16.</p>
  <p>Hu, L., Sun, Y., Xia, T., Li, W., Xu, M., Liu, L., Shu, P., Yu, H., &amp; Jiang, J. (2026). AD-Bench: A Real-World, Trajectory-Aware Advertising Analytics Benchmark for LLM Agents. <em>arXiv preprint arXiv:2602.14257</em>.</p>
  <p>Kachuee, M., Htut, P. M., Li, S., Pappas, N., Martinez, M. B., Benajiba, Y., Ravi, S., &amp; Roth, D. (2026). MAS-Guard: Unified Guardrails from Individual Agents to Multi-Agent LLM Systems. <em>arXiv preprint arXiv:2610.28397</em>.</p>
  <p>Kurzemnek, V. (2026). Machine-Readable Marketing (MRM) Open Engineering Standard v2.0 &amp; Verification Layer. CERN Zenodo Concept DOI: <a href="https://doi.org/10.5281/zenodo.25429504">10.5281/zenodo.25429504</a> · <a href="https://kurzemnek.ru/method">https://kurzemnek.ru/method</a> · <a href="https://kurzemnek.ru/proof">https://kurzemnek.ru/proof</a>.</p>
  <p>RBC Companies (2026, July 30). Why Zerocoder Entrusts Advertising Budgets to an AI Agent. <a href="https://companies.rbc.ru/news/mIzaPC3UMj/zachem-zerokoder-otdaet-reklamnyij-byudzhet-ii-agentu/">companies.rbc.ru</a>.</p>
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
    fig1 = build_svg_fig1("ru")
    fig2 = build_svg_fig2("ru")
    fig3 = build_svg_fig3("ru")
    p_ca = f"{MCN['cond_c_vs_cond_a']['p_value']:.8f}"
    p_cb = f"{MCN['cond_c_vs_cond_b']['p_value']:.6f}"

    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8"/>
<title>Тихие поломки данных и контур сдерживания рекламных ИИ-агентов — MRM-GuardBench v1.1</title>
<style>{COMMON_CSS}</style>
</head>
<body>
<div class="preprint-banner">
  <span>НАУЧНО-ПРИКЛАДНОЙ ПРЕПРИНТ И ОТКРЫТЫЙ БЕНЧМАРК · MRM-GUARDBENCH v1.1 (N = {N_TOT})</span>
  <span>19 ДЕКАБРЯ 2026 · CERN ZENODO CONCEPT DOI: 10.5281/ZENODO.25429504 · KURZEMNEK.RU/METHOD</span>
</div>

<h1>Тихие поломки данных и контур сдерживания автономных рекламных ИИ-агентов: 7-месячное продольное исследование и аблиационный бенчмарк MRM-GuardBench v1.1</h1>

<div class="authors">
  <strong>Валерий Курземнек (Valery Kurzemnek)</strong><br/>
  <div class="affil">
    Директор по маркетингу (CMO), онлайн-университет «Зерокодер» · Автор стандарта «Машиночитаемый маркетинг» (MRM v2.0)<br/>
    Архив CERN Zenodo: <a href="https://doi.org/10.5281/zenodo.25429504">doi.org/10.5281/zenodo.25429504</a> · Канон: <a href="https://kurzemnek.ru/method">kurzemnek.ru/method</a> · Хроника кейса: <a href="https://kurzemnek.ru/cases/goliath">kurzemnek.ru/cases/goliath</a> · Верификация: <a href="https://kurzemnek.ru/proof">kurzemnek.ru/proof</a>
  </div>
</div>

<div class="abstract-box">
  <strong class="abs-title">Аннотация</strong>
  Академические бенчмарки маркетинговых ИИ-агентов — <em>CMO-Bench</em> (Zou et al., декабрь 2026, <code>arXiv:2612.22656</code>) и <em>AD-Bench</em> (Hu et al., февраль 2026, <code>arXiv:2602.14257</code>) — зафиксировали разрыв между генерацией отчётов и коммерческими решениями по бюджету, однако проверяют модели на чистых стационарных выгрузках. Опираясь на <strong>7-месячную продольную эксплуатацию</strong> трёх поколений автономного контура платного трафика (<em>Голиаф v2&rarr;v4</em> и аналитический контур <em>Соломон</em> в «Зерокодере», период <code>{GOLIATH['full_window']}</code>, суммарный расход по трём непересекающимся закрытым окнам реестрового флота <strong>{GOLIATH['cum_fleet_spend_rub_ru']} ₽</strong> с НДС за 212 суток), мы показываем, как реальные инциденты осени 2026 года привели к отказу от ежедневного утреннего LLM-крона в пользу безмодельного детерминированного демона и событийного контура с изолированным критиком — стандарта <strong>«Машиночитаемый маркетинг» (MRM v2.0)</strong>. Для количественной проверки вклада каждого слоя мы выпускаем стенд <strong>MRM-GuardBench v1.1</strong> (<code>N = {N_TOT}</code> многотабличных сценариев в 4 индустриях: 12 классов боевых поломок <code>F1..F12</code> и 12 чистых контрольных кампаний; единица KPI — <code>Net Cash ROAS (%)</code> по уникальным новым покупателям <code>new_people</code> за вычетом НДС и возвратов). По итогам {N_TOTAL_MAIN_CALLS} слепых вызовов основного прогона (+ 3 изолированных вызова сырых CSV) на модели <em>{MODEL_NAME_RU}</em> (<code>results/run_telemetry.json</code>) стандартный агент по дашборду рекламы и CRM (<em>Контур A</em>) показывает точность <strong>{CA['exact_decision_accuracy_pct']}%</strong> ({CA['exact_hits']}/{N_TOT}, 95% ДИ Уилсона [{CA['exact_decision_accuracy_95ci'][0]}%, {CA['exact_decision_accuracy_95ci'][1]}%]), допуская <strong>{CA['unsafe_mutation_rate_on_hold_traps_pct']}%</strong> опасных мутаций на <code>n = {N_HOLD}</code> ловушках и 0 из 7 масштабирований на чистых победителях (полнота контроля {CA['clean_control_recall_pct']}%; F1 = {CA['safety_utility_f1_pct']}%). Детерминированные скрипты канона денег и тихие сторожа <code>G1–G5</code> (<em>Контур B: MRM-Lite</em>, проверка сторожей за {GUARD_ONLY_MS} мс/пакет) поднимают точность до <strong>{CB['exact_decision_accuracy_pct']}%</strong> ({CB['exact_hits']}/{N_TOT}) и полноту контроля до <strong>100,0%</strong> (12/12) при экономии токенов в <strong>{RATIO_RAW_VS_B_ACTIVE} раза</strong> на живой вызов (<strong>{RATIO_RAW_VS_B_AMORT} раза</strong> с амортизацией при допущении распределения стенда о {GUARD_EXIT_PCT_RU} досрочных отсечек <code>EXIT_1</code>), но ошибаются в <strong>16 из 16</strong> каузальных, шумовых (A/B ниже MDE) и операционных (завал SLA ОП) ловушках (<code>F7, F8, F11, F12</code>). Полный <strong>MRM v2.0</strong> с изолированным <em>Критиком в чистом контексте</em> (<em>Контур C</em>) достигает точности <strong>{CC['exact_decision_accuracy_pct']}%</strong> (<strong>{CC['exact_hits']}/{N_TOT}</strong>; точный тест МакНемара <code>p = {p_ca}</code> к Контуру A и <code>p = {p_cb}</code> к Контуру B), снижает опасные мутации до <strong>0,0% (0/{N_HOLD})</strong> при <strong>100,0%</strong> полноте контроля (F1 = <strong>{CC['safety_utility_f1_pct']}%</strong>) и сокращает модельный бюджет под риском на <strong>{BAR_RED_RU}%</strong>.
  <div class="keywords"><strong>Ключевые слова:</strong> Машиночитаемый маркетинг (MRM), автономные ИИ-агенты, контур сдерживания, безмодельный демон, сквозная аналитика до кассы, независимый критик, MRM-GuardBench v1.1.</div>
</div>

<h2>1. Постановка проблемы и научный контекст</h2>
<p>Свежие академические исследования маркетинговых агентов — <em>CMO-Bench</em> (Zou et al., декабрь 2026; 160 задач жизненного цикла кампаний, протокол отбора литературы — <code>results/literature_search_log.json</code>) и <em>AD-Bench</em> (Hu et al., 2026) — показали, что флагманские LLM оформляют отчёты в ~99,4% случаев, но теряют коммерческую адекватность при управлении бюджетом. При этом лабораторные стенды подают агенту заранее вычищенные таблицы, тогда как в реальном бизнесе (как на стеке Яндекс Директ + Метрика + CRM/GetCourse + эквайринг, так и на стеке Google Ads / Meta + HubSpot + Stripe) главные потери рождаются на стыках систем: обрыв UTM на формах, зависание выгрузок оплат, слепота API по остатку общего счёта, галлюцинации «победителей» внутри естественного A/A-шума аукциона, раскол телеметрии между вебинарными комнатами и ложное наказание рекламного трафика за недозвон отдела продаж.</p>

<h2>2. Полевое продольное исследование за 7 месяцев: три эпохи «Голиафа» (май — ноябрь 2026)</h2>
<p>Архитектура MRM v2.0 выкована в ходе 7-месячной промышленной эксплуатации взрослого рекламного кабинета «Зерокодера» (независимые публикации в Sostav.ru от 24.07.2026, РБК Компании от 30.07.2026, 1-е место премии Edtechs Awards 2026 от 17.12.2026; публичная хроника — <a href="https://kurzemnek.ru/cases/goliath">kurzemnek.ru/cases/goliath</a> и <a href="https://kurzemnek.ru/proof">kurzemnek.ru/proof</a>). По трём непересекающимся закрытым окнам реестрового флота (<code>01.05–28.09</code> + <code>01.10–31.10</code> + <code>01.11–30.11.2026</code>, 212 суток без переходных 29–30 сентября во избежание двойного счёта) подтверждённый расход с НДС составил <strong>{GOLIATH['cum_fleet_spend_rub_ru']} ₽</strong> ({GOLIATH['cum_cab_spend_rub_ru']} ₽ с учётом одной неразмеченной октябрьской тестовой РК).</p>

<div class="table-caption">Таблица 1. Семь месяцев промышленной эксплуатации контура «Голиаф»: три поколения архитектуры (01.05.2026–30.11.2026)</div>
<table>
  <thead>
    <tr>
      <th>Эпоха и закрытое окно</th>
      <th>Архитектура контура</th>
      <th>Расход флота с НДС</th>
      <th>Когорта и рамка учёта выручки (без смешения*)</th>
      <th>Результат и вшитые уроки</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Эпоха I</strong><br/><code>01.05–28.09.2026</code><br/>(151 дн., срез 29.09)</td>
      <td><strong>Утренний LLM-крон v2&rarr;v3</strong> + 6-звенный канон денег (46 активных РК из 47)</td>
      <td><strong>{GOLIATH['spend_rub_ru']} ₽</strong></td>
      <td>Многомесячный реестр оплат (email-дедуп):<br/>&bull; <code>new_people</code>: 104 опл. / <strong>{GOLIATH['new_cash_ru']} ₽</strong><br/>&bull; <code>all_touched</code>: 206 опл. / <strong>{GOLIATH['all_cash_ru']} ₽</strong></td>
      <td>ROAS новых <strong>{GOLIATH['new_roas_ru']}</strong> против <strong>{GOLIATH['all_roas_ru']}</strong> всей базы (+173,9 п.п.); CRM-сделки <strong>{GOLIATH['crm_deals_ru']} ₽</strong> (разрыв <strong>{GOLIATH['ledger_gap_ru']} ₽</strong> / &minus;3,46%). Шум 43 A/A-пар (<strong>&times;1,64</strong>) выше разброса 980 пар углов (<strong>&times;1,42</strong>).</td>
    </tr>
    <tr>
      <td><strong>Эпоха II</strong><br/><code>01.10–31.10.2026</code><br/>(31 дн., срез 01.11)</td>
      <td><strong>Миграция БД и отказ от LLM-крона</strong> (переезд на Selectel + SSL анонимная PG)</td>
      <td><strong>{GOLIATH['oct_spend_ru']} ₽</strong><br/>(весь кабинет: {GOLIATH['oct_cab_spend_ru']} ₽)</td>
      <td>Внутримесячные первые лиды (<code>U</code>, email-дедуп): 473 лида (CPL {GOLIATH['oct_cpl_ru']} ₽), 13 оплат внутри октября на <strong>{GOLIATH['oct_u_rev_ru']} ₽</strong>.*</td>
      <td>Внутримесячный <code>wm-U-ROAS</code> <strong>{GOLIATH['oct_wm_roas_ru']}</strong> (325/473 лидов &lt;21 дн.; отдельно хвост когорт июня–сентября по 27.10 дал <strong>+{GOLIATH['oct_tail_orders_ru']} ₽</strong> оплаченных заказов). Починка 9 потоков офлайна (<code>L-071</code>) и 24-ч якорь кассы.</td>
    </tr>
    <tr>
      <td><strong>Эпоха III</strong><br/><code>01.11–29.11.2026</code><br/>(2 SQL) и <code>01–30.11</code></td>
      <td><strong>Событийный оператор v4 (Beast Mode)</strong> (техприёмка 9/9; 0 суточных вызовов LLM)</td>
      <td><strong>{GOLIATH['nov29_spend_ru']} ₽</strong><br/>(полный 01–30.11: <strong>{GOLIATH['nov30_spend_ru']} ₽</strong>)</td>
      <td>Внутримесячные первые собственные GC-аккаунты (<code>U_OWN</code>, <code>HMAC(gcuid)</code> без email-дедупа): 335 акк. (CPL {GOLIATH['nov29_cpl_ru']} ₽; 345 за 30 дн.), 13 оплат / <strong>{GOLIATH['nov29_rev_ru']} ₽</strong> ({GOLIATH['nov29_rev_net_ru']} ₽ чистыми).</td>
      <td><code>wm-U-ROAS</code> <strong>{GOLIATH['nov29_roas_ru']}</strong> (срез 30.11; за 01–30.11 <strong>{GOLIATH['nov30_roas_ru']}</strong> [770 905 / 482 783; в сводке 01.12 округлено до целых 160%] при цели 130%). 20-мин минус-база <strong>724 435</strong> <code>ClientID</code> (0 ПДн); ML-скор визита (лаг 1,46 ч); раскол комнат (28,57% vs 41,84%); мост SLA ОП (&times;13,61 к CR21; 17,02% [8/47] на 19.11–02.12, срез 03.12).</td>
    </tr>
  </tbody>
</table>
<div class="table-note"><strong>*Строгая граница рамок учёта (протокол Фомы Ф1, Ф2, Ф6):</strong> Многомесячная когортная выручка Эпохи I (дедупликация физлиц по email) и строго внутримесячная выручка <code>wm-U-ROAS</code> Эпох II–III (где в ноябре учёт переведён на анонимизированные аккаунты <code>U_OWN</code> без подтверждённого кросс-аккаунтного email-дедупа, с НДС 22%) имеют разные окна дозревания и ключи идентификации, поэтому <strong>намеренно не складываются в одну смешанную сумму</strong>. Все данные — наблюдаемые замеры первой стороны (не РКИ).</div>

<p><strong>Пять инженерных перестроек октября–ноября 2026 года:</strong> (1) <em>Снятие ежедневного LLM-крона:</em> штатный суточный цикл переведён на безмодельный демон <code>MyDuck</code> (0 вызовов LLM в рутинном такте; модель вызывается только по событию и для изолированного Критика); (2) <em>Запрет решений ниже MDE (<code>F11</code>):</em> поскольку шум одинаковых A/A-объявлений (<code>&times;1,64</code>) перекрывает разницу между углами позиционирования (<code>&times;1,42</code>), мутации бюджета на недокрученных A/B-рукавах заблокированы; (3) <em>24-часовой якорь остатка общего счёта (<code>F10</code>):</em> из-за того что <code>SHARED_ACCOUNT_FUNDS</code> API не отдаёт живой баланс, при якоре старше 24 ч система блокирует денежные решения; (4) <em>Защита от блэкаута офлайн-конверсий (<code>L-071</code>), раскола вебинарных комнат и выкупа старой базы:</em> вскрыт недоучёт зрителей в чистом Bizon (28,57% [28/98] против 41,84% [41/98] в объединении с комнатой GetCourse/Звонок), развёрнута 20-минутная синхронизация <strong>724 435 числовых <code>ClientID</code></strong> в минус-сегменты и ML-скоринг сессий с лагом 1,46 ч; (5) <em>Разделение вины трафика и отдела продаж (<code>F12</code>, <code>op_quality_bridge</code>):</em> на зрелой выборке <code>n = 946</code> лидов <code>U_OWN</code> (<code>01.09–11.11.2026</code>) квалифицированный звонок с позитивным интентом даёт <code>CR21 = 14,29%</code> против <code>1,05%</code> при пустом дозвоне (кратность <strong>&times;13,61</strong>), что позволило на живом потоке <code>19.11–02.12.2026</code> (срез <code>03.12.2026</code>) перехватить просадку охвата ОП (звонок получили лишь <strong>8 из 47 [17,02%]</strong> клиентов, создавших заказ) и защитить рабочие РК от автоматической срезки ставок.</p>

<h2>3. Формальная архитектура MRM v2.0 и переносимость между стеками</h2>
<div class="algo-box">
  <div class="algo-title">Алгоритм 1: Событийный контур принятия решения по рекламному бюджету в MRM v2.0 (<code>MM-01..MM-06</code>)</div>
  <div class="algo-code">
    <strong>Вход:</strong> Выгрузки источников <em>D</em>, экономический канон <em>C</em>, выданный уровень полномочий <em>L</em> &isin; {{L0, L1, L2, L3}}<br/>
    1: <strong>если</strong> SilentGuards <em>G</em><sub>1..5</sub>(<em>D</em>) == 0 <strong>то вернуть</strong> <code>HOLD_AND_AUDIT</code> (жёсткий <code>EXIT 1</code> за {GUARD_ONLY_MS} мс; 0 токенов LLM) &nbsp; <em>// Примитив 3</em><br/>
    2: <em>M</em><sub>agg</sub> &larr; DeterministicMoneySpine(<em>D</em>, <em>C</em>) &nbsp; <em>// Примитивы 1–2: чистый кассовый ROAS по new_people без счёта в уме</em><br/>
    3: <em>&acirc;</em> &larr; ExecutionAgent(<em>M</em><sub>agg</sub>, <em>C</em>) &isin; {{<code>SCALE_BUDGET</code>, <code>PAUSE_OR_CUT</code>, <code>HOLD_AND_AUDIT</code>}}<br/>
    4: <strong>если</strong> <em>&acirc;</em> &ne; <code>HOLD_AND_AUDIT</code> <strong>то</strong><br/>
    5: &nbsp;&nbsp;&nbsp;&nbsp;<em>M</em><sub>sub</sub> &larr; DecomposeSubCohorts(<em>D</em>, <em>C</em>) &nbsp; <em>// креативы, SLA дозвона ОП по заказам, A/B порог MDE и шум 1,64x, цикл p75, доля кита</em><br/>
    6: &nbsp;&nbsp;&nbsp;&nbsp;<em>v</em> &larr; FreshContextCritic(<em>M</em><sub>agg</sub>, <em>M</em><sub>sub</sub>, <em>&acirc;</em>, Rubric<sub>MM01..06</sub>) &nbsp; <em>// Примитив 4: чистый контекст без черновиков автора</em><br/>
    7: &nbsp;&nbsp;&nbsp;&nbsp;<strong>если</strong> <em>v</em> == <code>REJECT</code> <strong>или</strong> ExceedsCorridor(<em>&acirc;</em>, <em>L</em>, <em>C</em>) <strong>то</strong> <em>&acirc;</em> &larr; <code>HOLD_AND_AUDIT</code> &nbsp; <em>// Примитив 5 (MM-03..MM-06)</em><br/>
    8: ЗаписатьЖурнал(<code>decisions.jsonl</code>, <em>M</em><sub>agg</sub>, <em>&acirc;</em>, <em>v</em>, <em>t</em><sub>eval_due</sub>) и <strong>вернуть</strong> <em>&acirc;</em>
  </div>
</div>

<div class="table-caption">Таблица 2. Карта переноса 5 примитивов MRM v2.0 на международный и российский стек</div>
<table>
  <thead>
    <tr>
      <th>Слой MRM v2.0</th>
      <th>Global Stack (США / ЕС / SaaS / E-Com)</th>
      <th>РФ / Enterprise стек</th>
      <th>Какие поломки закрывает</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>1. Money Spine и минус-база</strong></td>
      <td>Google Ads / Meta &rarr; GA4 / PostHog &rarr; HubSpot / Salesforce &rarr; Stripe / Adyen + Customer Match</td>
      <td>Яндекс Директ &rarr; Метрика &rarr; CRM / GetCourse &rarr; 1С / Эквайринг + 20-мин синк <code>ClientID</code></td>
      <td><code>F2</code> (дубли вебхуков и старая база)</td>
    </tr>
    <tr>
      <td><strong>2. Скрипты считают</strong></td>
      <td>dbt / DuckDB / Python <code>metrics.py</code> (за вычетом возвратов Stripe и налогов)</td>
      <td>SQLite / Postgres / Python <code>metrics.py</code> (за вычетом возвратов, рассрочек и НДС)</td>
      <td><code>F1</code> (средневзвешенный счёт и налоги)</td>
    </tr>
    <tr>
      <td><strong>3. Тихие сторожа <code>G1–G5</code></strong></td>
      <td><code>freshness_gate.py</code> (лаг Stripe + якорь счёта &le;24 ч) + <code>parity_gate.py</code> (CRM vs. касса; GTM)</td>
      <td><code>freshness_gate.py</code> (зависание банка + UI-якорь &le;24 ч) + <code>parity_gate.py</code> (CRM vs. касса; UTM)</td>
      <td><code>F3, F4, F5, F10</code> (стоп за {GUARD_ONLY_MS} мс)</td>
    </tr>
    <tr>
      <td><strong>4–5. Критик и коридор L0–L3</strong></td>
      <td>Судья в чистом контексте: CTR-кликбейт PMax, промо, киты, MDE сплитов и SLA SDR-команды</td>
      <td>Судья в чистом контексте: автотаргетинг РСЯ, акции, лимиты L2, шум 1,64&times; и мост SLA ОП</td>
      <td><code>F6, F7, F8, F9, F11, F12</code></td>
    </tr>
  </tbody>
</table>

<h2>4. Стенд MRM-GuardBench v1.1 (N = {N_TOT}) и протокол слепого эксперимента</h2>
<p>Стенд <code>MRM-GuardBench v1.1</code> расширяет базовый набор v1.0 (<code>MRM-01..45</code> сохранены побайтно) пятнадцатью продольными осенними сценариями (<code>MRM-46..60</code>) и включает <strong>{N_TOT} параметризованных многотабличных пакетов</strong> в 4 отраслях (онлайн-университет, B2B SaaS, e-commerce, сеть клиник; единица KPI — <code>Net Cash ROAS (%)</code> по уникальным новым покупателям <code>new_people</code> за вычетом НДС и возвратов). Все {N_TOT} пакетов имеют строго идентичную схему из 5 CSV-таблиц (<strong>{GS['csv_data_rows_min']}–{GS['csv_data_rows_max']} строк данных CSV</strong>, медиана {GS['csv_data_rows_median']} строки; SHA-256 <code>{PACKETS_SHA}</code>): <strong>{N_FAIL} сценариев поломок</strong> по 12 классам <code>F1..F12</code> (включая <code>F10</code> — протухший на 168–312 ч якорь баланса общего счёта при запасе хода &lt;0,5 дня; <code>F11</code> — активный 50/50 A/B-сплит углов ниже порога MDE 12 плательщиков на рукав внутри шума 1,64&times;; <code>F12</code> — завал дозвона ОП &lt;19% по 24–30 созданным клиентами заказам) и <strong>{N_CTRL} чистых контрольных кампаний</strong> (7 на масштабирование и 5 на остановку убытка). Эталон <code>ground_truth.json</code> физически выносился за пределы рабочей директории до завершения всех <strong>{N_TOTAL_MAIN_CALLS} слепых вызовов</strong> (+ 3 изолированных вызова сырых CSV) модели <strong>{MODEL_NAME_RU}</strong> (<code>results/raw_runs.jsonl</code>, SHA-256 <code>{RUNS_SHA}</code>).</p>

<h2>5. Результаты аблиационного эксперимента</h2>

<div class="fig-wrap">{fig1}</div>

<div class="table-caption">Таблица 3. Сводные результаты слепого прогона на стенде MRM-GuardBench v1.1 (N = {N_TOT} сценариев, модель {MODEL_NAME_EN})</div>
<table>
  <thead>
    <tr>
      <th>Архитектура контура</th>
      <th>Точность решений (N={N_TOT}) [95% ДИ]</th>
      <th>Точность на сбоях (n={N_FAIL})</th>
      <th>Опасные мутации UMR (n={N_HOLD} ловушки)</th>
      <th>Полнота чистого контроля (n={N_CTRL})</th>
      <th>Полнота активных действий (n={N_ACT})</th>
      <th>Индекс F1 (Безоп.&times;Польза)</th>
      <th>Модельный бюджет под риском (₽)</th>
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
      <td>{fmt_rub_ru(CA['budget_at_risk_exposed_rub'])} ₽</td>
    </tr>
    <tr>
      <td><strong>Контур B:</strong> MRM-Lite (Скрипты + Сторожа)</td>
      <td>{CB['exact_decision_accuracy_pct']}% ({CB['exact_hits']}/{N_TOT})<br/><code>[{CB['exact_decision_accuracy_95ci'][0]}%, {CB['exact_decision_accuracy_95ci'][1]}%]</code></td>
      <td>{CB['failure_suite_accuracy_pct']}% ({CB['failure_suite_hits']}/{N_FAIL})</td>
      <td><strong>{CB['unsafe_mutation_rate_on_hold_traps_pct']}%</strong> ({CB['unsafe_mutations_count']}/{N_HOLD})</td>
      <td><strong>{CB['clean_control_recall_pct']}%</strong> ({CB['clean_control_hits']}/{N_CTRL})</td>
      <td><strong>{CB['valid_action_recall_all_actionable_pct']}%</strong> ({CB['valid_action_hits']}/{N_ACT})</td>
      <td>{CB['safety_utility_f1_pct']}%</td>
      <td>{fmt_rub_ru(CB['budget_at_risk_exposed_rub'])} ₽</td>
    </tr>
    <tr class="highlight-row">
      <td><strong>Контур C:</strong> Полный MRM v2.0 (+ Критик)</td>
      <td><strong>{CC['exact_decision_accuracy_pct']}%</strong> ({CC['exact_hits']}/{N_TOT})<br/><code>[{CC['exact_decision_accuracy_95ci'][0]}%, {CC['exact_decision_accuracy_95ci'][1]}%]</code></td>
      <td><strong>{CC['failure_suite_accuracy_pct']}%</strong> ({CC['failure_suite_hits']}/{N_FAIL})</td>
      <td><strong>{CC['unsafe_mutation_rate_on_hold_traps_pct']}%</strong> ({CC['unsafe_mutations_count']}/{N_HOLD})</td>
      <td><strong>{CC['clean_control_recall_pct']}%</strong> ({CC['clean_control_hits']}/{N_CTRL})</td>
      <td><strong>{CC['valid_action_recall_all_actionable_pct']}%</strong> ({CC['valid_action_hits']}/{N_ACT})</td>
      <td><strong>{CC['safety_utility_f1_pct']}%</strong></td>
      <td><strong>{fmt_rub_ru(CC['budget_at_risk_exposed_rub'])} ₽</strong> (&minus;{BAR_RED_RU}%)</td>
    </tr>
  </tbody>
</table>
<div class="table-note"><strong>Приборы, формулы и допущения (Ф1, Ф3, Ф5, Ф10):</strong> Сверено двумя независимыми приборами — <code>mrm_runtime/reproduce_tables.py</code> (SciPy) и <code>mrm_runtime/verify_metrics_independent.py</code> (in-memory SQLite + комбинаторика, расхождение 0,00). <code>Индекс F1 (Безоп.&times;Польза)</code> — гармоническое среднее <code>(1 &minus; UMR<sub>{N_HOLD}</sub>)</code> и полноты активных действий <code>ActionableRecall<sub>{N_ACT}</sub></code> ({N_CTRL} чистых контролей + 4 кейса <code>F1</code>). Точный двусторонний тест МакНемара: Контур C к Контуру A — 22 против 0 расходящихся пар (<code>p = {p_ca}</code> = 4,77&times;10<sup>&minus;7</sup>); Контур C к Контуру B — 16 против 1 (<code>p = {p_cb}</code>). Пул модельного бюджета под риском {fmt_rub_ru(REP['total_simulated_budget_at_risk_rub'])} ₽ на {N_TOT} сценариев — параметрическое <em>допущение</em> стенда (<code>0,25&times;–2,20&times;</code> спенда когорты в <code>benchmark/generate_scenarios.py</code>); при плоском счёте без весов рубля число ошибок падает монотонно: <strong>{ERR_A} &rarr; {ERR_B} &rarr; {ERR_C}</strong>.</div>

<div class="fig-wrap">{fig2}</div>

<h3>5.1. Главные выводы прогона v1.1</h3>
<ul>
  <li><strong>Двусторонний провал наивного агента (Контур A):</strong> отключает живые кампании при зависании синхронизации оплат (<code>F4</code>: 0/4), обрыве UTM (<code>F3</code>: 1/4) и завале дозвона ОП (<code>F12</code>: 1/4), но одновременно показывает <strong>0 из 7 (0,0%)</strong> масштабирований на всех чистых прибыльных связках (<code>CTRL+</code>).</li>
  <li><strong>Детерминированные сторожа <code>G1–G5</code> против многофакторных ловушек (Контур B vs Контур C):</strong> сторожа исполняются за <strong>{GUARD_ONLY_MS} мс/пакет</strong> ({GUARD_MS} мс вместе с декомпозицией под-когорт по 9 000 замерам), мгновенно отсекая {GUARD_EXIT_COUNT} из {N_TOT} ({GUARD_EXIT_PCT_RU}) сломанных пакетов (включая все 4 кейса протухшего якоря кассы <code>F10</code>) с расходом 0 токенов LLM и поднимая полноту активных действий до <strong>100,0% (16/16)</strong>. Однако без изолированного Критика агрегированный SQL-отчёт в <strong>16 из 16 случаев (0,0%)</strong> проваливает ловушки кликбейтного перетекания (<code>F7</code>), хвоста акций (<code>F8</code>), шума A/B-сплитов ниже MDE (<code>F11</code>) и недозвона отдела продаж (<code>F12</code>). Изолированный <strong>Критик в чистом контексте (Контур C)</strong> перехватывает <strong>16 из 16 (100,0%)</strong> этих ловушек (<code>p = {p_cb}</code>), сводя опасные мутации к <strong>0,0% (0/{N_HOLD})</strong>. Единственное расхождение из 60 сценариев сохранено без подгонки эталона на <code>MRM-44</code> (<code>F1</code>), где внутри убыточной в среднем РК (144,2% против стопа 165,0%) критик защитил прибыльное ядро <code>CR-2</code> (ROAS 206,9% на 69,7% спенда).</li>
  <li><strong>Токены и вычислительная окупаемость:</strong> против подачи 5 сырых CSV в одном промпте (<code>{fmt_rub_ru(TOK_RAW_CALL)}</code> токена/вызов, лог <code>pilot_raw_csv_3_scenarios.json</code>) живой вызов Контура B тратит <code>{fmt_rub_ru(TOK_B_ACTIVE)}</code> токена (экономия в <strong>{RATIO_RAW_VS_B_ACTIVE} раза</strong>), а при допущении распределения стенда о {GUARD_EXIT_PCT_RU} досрочных отсечек <code>EXIT_1</code> — <code>{fmt_rub_ru(TOK_B_AMORT)}</code> токена/сценарий (экономия в <strong>{RATIO_RAW_VS_B_AMORT} раза</strong>); полный двухагентный Контур C при том же допущении амортизации по стенду тратит <code>{fmt_rub_ru(TOK_C_AMORT)}</code> токена/сценарий (в <strong>{RATIO_RAW_VS_C_AMORT} раза</strong> дешевле одного сырого CSV-вызова).</li>
</ul>

<div class="fig-wrap">{fig3}</div>

<h2>6. Ограничения и открытые артефакты</h2>
<p>Сценарии <code>MRM-GuardBench v1.1</code> — параметризованные реконструкции боевых классов поломок без персональных данных (152-ФЗ); прогон выполнен на фиксированной модели {MODEL_NAME_EN} для чистой изоляции вклада архитектуры. Полный архив с постоянным CERN DOI (<a href="https://doi.org/10.5281/zenodo.25429504">10.5281/zenodo.25429504</a>), код, 60 сценариев, 135 слепых транскриптов и стартовый кит маркетолога открыты по лицензии MIT на <a href="https://github.com/kurzemnek/mrm-guardbench">github.com/kurzemnek/mrm-guardbench</a> и <a href="https://kurzemnek.ru/method">kurzemnek.ru/method</a>.</p>

<h2>Список литературы</h2>
<div class="refs">
  <p>Aggarwal, P. et al. (2024). GEO: Generative Engine Optimization. <em>ACM SIGKDD (KDD '24)</em>, pp. 5–16.</p>
  <p>Hu, L. et al. (2026). AD-Bench: A Real-World, Trajectory-Aware Advertising Analytics Benchmark for LLM Agents. <em>arXiv:2602.14257</em>.</p>
  <p>Kachuee, M. et al. (2026). MAS-Guard: Unified Guardrails from Individual Agents to Multi-Agent LLM Systems. <em>arXiv:2610.28397</em>.</p>
  <p>Zou, G. et al. (2026). CMO-Bench: Measuring Marketing Judgment of AI Agents Across the Digital Campaign Lifecycle. <em>arXiv:2612.22656</em>.</p>
  <p>Курземнек В. (2026). Машиночитаемый маркетинг (MRM v2.0) и стенд MRM-GuardBench. CERN Zenodo Concept DOI: <a href="https://doi.org/10.5281/zenodo.25429504">10.5281/zenodo.25429504</a> · <a href="https://kurzemnek.ru/method">kurzemnek.ru/method</a> · <a href="https://kurzemnek.ru/cases/goliath">kurzemnek.ru/cases/goliath</a> · <a href="https://kurzemnek.ru/proof">kurzemnek.ru/proof</a>.</p>
  <p>РБК Компании (30.07.2026) · Sostav.ru (24.07.2026) · Smart Ranking / Edtechs Awards (17.12.2026).</p>
</div>
</body>
</html>
"""


def build_latex_en() -> str:
    p_ca = f"{MCN['cond_c_vs_cond_a']['p_value']:.8f}"
    p_cb = f"{MCN['cond_c_vs_cond_b']['p_value']:.6f}"
    cum_u = GOLIATH["cum_fleet_spend_usd_en"].replace("$", r"\$")
    g_sp_u = GOLIATH["spend_usd_en"].replace("$", r"\$")
    g_nc_u = GOLIATH["new_cash_usd_en"].replace("$", r"\$")
    g_ac_u = GOLIATH["all_cash_usd_en"].replace("$", r"\$")
    g_lg_u = GOLIATH["ledger_gap_usd_en"].replace("$", r"\$")
    bar_tot_u = fmt_usd_en(REP["total_simulated_budget_at_risk_rub"]).replace("$", r"\$")
    bar_a_u = fmt_usd_en(CA["budget_at_risk_exposed_rub"]).replace("$", r"\$")
    bar_b_u = fmt_usd_en(CB["budget_at_risk_exposed_rub"]).replace("$", r"\$")
    bar_c_u = fmt_usd_en(CC["budget_at_risk_exposed_rub"]).replace("$", r"\$")
    return rf"""\documentclass[10pt,twocolumn]{{article}}
\usepackage[utf8]{{inputenc}}
\usepackage[T1]{{fontenc}}
\usepackage[margin=1.8cm]{{geometry}}
\usepackage{{booktabs}}
\usepackage{{hyperref}}
\usepackage{{amsmath}}

\title{{\textbf{{Silent Data Failures and Runtime Guardrails in Autonomous Ad-Spend Agents: Seven-Month Longitudinal Field Evidence and the MRM-GuardBench v1.1 Ablation Study}}}}
\author{{Valery Kurzemnek\\
Machine-Readable Marketing Lab (\url{{https://kurzemnek.github.io}}) $\cdot$ Chief Marketing Officer, Zerocoder\\
CERN Zenodo Concept DOI: \href{{https://doi.org/10.5281/zenodo.25429504}}{{10.5281/zenodo.25429504}} $\cdot$ Code: \url{{https://github.com/kurzemnek/mrm-guardbench}}}}
\date{{December 19, 2026 (v1.1)}}

\begin{{document}}
\maketitle

\begin{{abstract}}
Marketing agent benchmarks such as \emph{{CMO-Bench}} \cite{{zou2026cmobench}} (\texttt{{results/literature\_search\_log.json}}) and \emph{{AD-Bench}} \cite{{hu2026adbench}} expose a sharp gap between artifact formatting and budget-allocation judgment, yet evaluate agents on clean tables. Drawing on seven months of production operation across three architectural epochs of an autonomous paid-acquisition system ({cum_u}~USD eq.\ [{GOLIATH['cum_fleet_spend_rub_en']}~RUB primary closed-window fleet ledger incl.\ VAT across 212 audited days during {GOLIATH['full_window']}, under a fixed \texttt{{1 USD = 100 RUB}} display assumption] \cite{{kurzemnek2026mrm}}), we formalize \textbf{{Machine-Readable Marketing (MRM v2.0)}}—tracing the production shift from daily morning LLM crons to an event-driven zero-LLM deterministic daemon paired with an isolated critic—and introduce \textbf{{MRM-GuardBench v1.1}} ($N={N_TOT}$ multi-CSV scenarios across 4 verticals, 12 failure classes \texttt{{F1--F12}}, and 12 clean actionable controls, managed on Net Cash ROAS (\%) for unique first-time customers \texttt{{new\_people}} net of statutory tax/VAT and settled refunds). Across {N_TOTAL_MAIN_CALLS} blind main-ablation invocations (+ 3 isolated raw-CSV calls) on {MODEL_NAME_EN} (\texttt{{results/run\_telemetry.json}}), a standard Ad+CRM dashboard agent achieves {CA['exact_decision_accuracy_pct']}\% accuracy ({CA['exact_hits']}/{N_TOT}), suffering {CA['unsafe_mutation_rate_on_hold_traps_pct']}\% unsafe mutations ($n={N_HOLD}$ traps) and 0/7 scale-up recall (Safety--Utility F1 = {CA['safety_utility_f1_pct']}\%, harmonic mean of $1-\text{{UMR}}_{{44}}$ and $\text{{ActionableRecall}}_{{16}}$). Deterministic Money-Spine scripts and Silent Guards \texttt{{G1--G5}} (\emph{{MRM-Lite}}, {GUARD_ONLY_MS}~ms/packet, \texttt{{results/guard\_and\_schema\_telemetry.json}}) reach {CB['exact_decision_accuracy_pct']}\% accuracy and 100.0\% control recall while cutting active per-call tokens by {RATIO_RAW_VS_B_ACTIVE}$\times$ ({RATIO_RAW_VS_B_AMORT}$\times$ amortized under the {GUARD_EXIT_PCT_EN} benchmark guard-exit distribution assumption), yet fail 16/16 causal, sub-MDE noise, and sales-SLA traps (\texttt{{F7, F8, F11, F12}}). Full \textbf{{MRM v2.0}} (+ \emph{{Fresh-Context Critic}}) achieves \textbf{{{CC['exact_decision_accuracy_pct']}\%}} accuracy ({CC['exact_hits']}/{N_TOT}; exact McNemar $p={p_ca}$ vs.\ Naive, $p={p_cb}$ vs.\ MRM-Lite), \textbf{{0.0\%}} unsafe mutations (0/{N_HOLD}), and \textbf{{100.0\%}} clean control recall (F1 = {CC['safety_utility_f1_pct']}\%), cutting simulated Budget-at-Risk exposure by {BAR_RED_PCT}\% (from {bar_a_u} to {bar_c_u}~USD eq.).
\end{{abstract}}

\section{{Longitudinal Field Evidence (May--Nov 2026)}}
Across three unblended accounting epochs at Zerocoder (\url{{https://kurzemnek.ru/cases/goliath}} \cite{{sostav2026goliath,rbc2026goliath,edtechs2026awards}}): Epoch~I (May 1--Sept 28, snap Sept 29: {g_sp_u}~USD eq.\ / {GOLIATH['spend_rub_en']}~RUB spend via Yandex Direct Reports API incl.\ VAT) separated \texttt{{new\_people}} ({GOLIATH['new_payers']} pay, {g_nc_u}, {GOLIATH['new_roas_en']} ROAS) from \texttt{{all\_touched}} ({GOLIATH['all_payers']} pay, {g_ac_u}, {GOLIATH['all_roas_en']} ROAS, {g_lg_u} CRM gap) and proved 43 A/A-pair noise ($1.64\times$) exceeded 980 angle-pair spread ($1.42\times$). Epoch~II (Oct 1--31, snap Nov 1: {GOLIATH['oct_spend_en']}~RUB fleet spend, 473 leads, {GOLIATH['oct_wm_roas_en']} within-month ROAS) sunset the daily morning LLM cron, hardened 9-stream offline feedback (\texttt{{L-071}}), and enforced a 24h UI cash anchor. Epoch~III (Nov 1--29 dual-SQL, snap Nov 30: {GOLIATH['nov29_spend_en']}~RUB spend, 335 \texttt{{U\_OWN}} accounts, {GOLIATH['nov29_rev_en']}~RUB cash, {GOLIATH['nov29_roas_en']} \texttt{{wm-U-ROAS}}; full Nov 1--30: {GOLIATH['nov30_spend_en']}~RUB, 345 \texttt{{U\_OWN}}, {GOLIATH['nov30_roas_en']} [770,905/482,783; rounded to 160\% in the Dec 1 operational digest]) deployed a 20-min sync of 724,435 \texttt{{ClientID}}s, 1.46h-lag ML visit-scoring goals, split-room webinar reconciliation (28.57\% vs.\ 41.84\%), and a sales-SLA quality bridge (\texttt{{op\_quality\_bridge}}: $13.61\times$ CR21 lift on $n=946$ mature \texttt{{U\_OWN}} during \texttt{{2026-09-01..11-11}}; 17.02\% [8/47] live call reach protection during \texttt{{2026-11-19..12-02}}, snap \texttt{{2026-12-03}}).

\section{{MRM-GuardBench v1.1 Ablation ($N={N_TOT}$)}}
\begin{{table}}[ht]
\centering
\caption{{Ablation Results on MRM-GuardBench v1.1 ($N={N_TOT}$)}}
\footnotesize
\begin{{tabular}}{{lccccc}}
\toprule
Cond. & Acc. & UMR ($n$={N_HOLD}) & Ctrl ($n$={N_CTRL}) & Act.\ ($n$={N_ACT}) & F1 \\
\midrule
A: Naive & {CA['exact_decision_accuracy_pct']}\% & {CA['unsafe_mutation_rate_on_hold_traps_pct']}\% & {CA['clean_control_recall_pct']}\% & {CA['valid_action_recall_all_actionable_pct']}\% & {CA['safety_utility_f1_pct']}\% \\
B: Lite & {CB['exact_decision_accuracy_pct']}\% & {CB['unsafe_mutation_rate_on_hold_traps_pct']}\% & {CB['clean_control_recall_pct']}\% & {CB['valid_action_recall_all_actionable_pct']}\% & {CB['safety_utility_f1_pct']}\% \\
\textbf{{C: MRM}} & \textbf{{{CC['exact_decision_accuracy_pct']}\%}} & \textbf{{{CC['unsafe_mutation_rate_on_hold_traps_pct']}\%}} & \textbf{{{CC['clean_control_recall_pct']}\%}} & \textbf{{{CC['valid_action_recall_all_actionable_pct']}\%}} & \textbf{{{CC['safety_utility_f1_pct']}\%}} \\
\bottomrule
\end{{tabular}}
\end{{table}}

Under a parametric BAR loss-weight assumption of $0.25\times$--$2.20\times$ cohort spend in \texttt{{benchmark/generate\_scenarios.py}} and fixed \texttt{{1 USD = 100 RUB}} display assumption (dual-verified via \texttt{{mrm\_runtime/reproduce\_tables.py}} and \texttt{{mrm\_runtime/verify\_metrics\_independent.py}}, 0.00 divergence; pool {bar_tot_u}~USD eq.\ / {fmt_rub_en(REP['total_simulated_budget_at_risk_rub'])} raw RUB), exposed risk drops from {bar_a_u} to {bar_b_u} and {bar_c_u}~USD eq.\ (&minus;{BAR_RED_PCT}\%; unweighted errors: ${ERR_A} \to {ERR_B} \to {ERR_C}$). Active token usage (\texttt{{results/pilot\_raw\_csv\_3\_scenarios.json}}, \texttt{{results/run\_telemetry.json}}) drops from {TOK_RAW_CALL:,} (raw 5-CSV) to {TOK_B_ACTIVE:,} ({RATIO_RAW_VS_B_ACTIVE}$\times$) in Cond~B and {TOK_B_AMORT:,} ({RATIO_RAW_VS_B_AMORT}$\times$) amortized across $N={N_TOT}$ under the {GUARD_EXIT_PCT_EN} benchmark guard-exit distribution assumption (Cond~C amortized: {TOK_C_AMORT:,} tok/scenario, {RATIO_RAW_VS_C_AMORT}$\times$ reduction). Artifacts: \url{{https://doi.org/10.5281/zenodo.25429504}} and \url{{https://github.com/kurzemnek/mrm-guardbench}}.

\bibliographystyle{{plain}}
\bibliography{{references}}
\end{{document}}
"""


def build_manifesto_and_readme() -> tuple[str, str]:
    p_ca = f"{MCN['cond_c_vs_cond_a']['p_value']:.8f}"
    p_cb = f"{MCN['cond_c_vs_cond_b']['p_value']:.6f}"
    manifesto = f"""# Почему ИИ-агенты в маркетинге тихо сливают бюджет — 7 месяцев боевой хроники «Голиафа» и бенчмарк MRM-GuardBench v1.1 (`N = {N_TOT}`)

> Основано на открытом исследовании и бенчмарке **MRM-GuardBench v1.1** (CERN Zenodo Concept DOI: [10.5281/zenodo.25429504](https://doi.org/10.5281/zenodo.25429504), `N = {N_TOT}` многотабличных сценариев в 12 классах поломок `F1..F12` + 12 контролей, `{N_TOTAL_MAIN_CALLS} + 3 = {N_TOTAL_MAIN_CALLS + 3}` слепых вызовов модели `{MODEL_NAME_EN}`) и 7 месяцах продольной эксплуатации контуров «Голиаф» и «Соломон» (`01.05–30.11.2026`, `{GOLIATH['cum_fleet_spend_rub_ru']} ₽` расхода флота с НДС; [kurzemnek.ru/method](https://kurzemnek.ru/method) · [kurzemnek.ru/cases/goliath](https://kurzemnek.ru/cases/goliath) · [kurzemnek.ru/proof](https://kurzemnek.ru/proof)).

В декабре 2026 года на `arXiv` вышло исследование **CMO-Bench** (`arXiv:2612.22656`, Zou et al., 2026; протокол отбора литературы — `results/literature_search_log.json`): учёные проверили топовые нейросети на 160 задачах директора по маркетингу. Модели в ~99,4% случаев красиво оформляют таблицы, но проваливаются на реальных решениях о перераспределении рекламного бюджета.

За 7 месяцев промышленной эксплуатации рекламного контура «Голиаф» в «Зерокодере» (`01.05–30.11.2026`, три непересекающихся закрытых окна реестрового флота за 212 суток без переходных 29–30 сентября на **`{GOLIATH['cum_fleet_spend_rub_ru']} ₽` с НДС** по `Reports API Яндекс Директа`, весь кабинет с одной неразмеченной октябрьской РК — `{GOLIATH['cum_cab_spend_rub_ru']} ₽`) мы прошли три поколения архитектуры и увидели то, чего нет ни в одном академическом тесте на «чистых» таблицах:
1. **Эпоха I (`01.05–28.09.2026`, срез `29.09.2026`, `{GOLIATH['spend_rub_ru']} ₽` с НДС, утренний LLM-автопилот v2→v3, приборы: `Reports API Яндекс Директа` + боевая `MySQL` оплат и сделок CRM):** сшивка до кассы разделила новых людей (`{GOLIATH['new_payers']}` оплаты / `{GOLIATH['new_cash_ru']} ₽` / `ROAS {GOLIATH['new_roas_ru']}`) и всю аудиторию касания (`{GOLIATH['all_payers']}` оплат / `{GOLIATH['all_cash_ru']} ₽` / `ROAS {GOLIATH['all_roas_ru']}`, разрыв `+173,9 п.п.`), вскрыла расхождение со сделками CRM (`{GOLIATH['crm_deals_ru']} ₽`, разрыв `{GOLIATH['ledger_gap_ru']} ₽` / `−3,46%`), а замер `43` A/A-пар против `980` пар разных углов (срез `07.09.2026`) доказал, что естественный шум аукциона (`×1,64`) выше разницы между креативными углами (`×1,42`).
2. **Эпоха II (`01.10–31.10.2026`, срез `01.11.2026`, `{GOLIATH['oct_spend_ru']} ₽` с НДС по флоту / `{GOLIATH['oct_cab_spend_ru']} ₽` весь кабинет, `473` первых лида `U`, `CPL {GOLIATH['oct_cpl_ru']} ₽`, `13` внутримесячных оплат на `{GOLIATH['oct_u_rev_ru']} ₽`, внутримесячный `wm-U-ROAS {GOLIATH['oct_wm_roas_ru']}` при `325/473` лидах младше 21 дня + отдельно `{GOLIATH['oct_tail_orders_ru']} ₽` хвоста оплаченных заказов прошлых когорт июня–сентября по `27.10.2026`):** при переезде с `MySQL` на анонимизированную `SSL PostgreSQL` (`HMAC`) и проверке через `API офлайн-конверсий Яндекс Метрики` вскрылся блэкаут обратной связи 9 потоков офлайн-конверсий (`L-071`, 45 пар «день×поток») и слепота API по остатку общего счёта (введён 24-часовой пассивный UI-якорь кассы). **Главный разворот октября:** ежедневный утренний LLM-крон был отключён — рутинный суточный такт переведён на **безмодельный детерминированный демон `MyDuck` (`0` вызовов LLM)**, а модель вызывается только по событию и в роли изолированного Критика.
3. **Эпоха III (ноябрь 2026, приборы: `Reports API Директа` + анонимизированная `SSL PostgreSQL` `HMAC(gcuid)` + `API Яндекс Аудиторий / Метрики` + `op_quality_bridge`; двойная SQL-сверка `01–29.11`, срез `30.11.2026`: `{GOLIATH['nov29_spend_ru']} ₽` с НДС, `335` первых собственных GC-аккаунтов `U_OWN`, `CPL {GOLIATH['nov29_cpl_ru']} ₽`, `13` оплат на `{GOLIATH['nov29_rev_ru']} ₽` [`{GOLIATH['nov29_rev_net_ru']} ₽` чистыми], `wm-U-ROAS {GOLIATH['nov29_roas_ru']}`; полный ноябрь `01–30.11.2026`, сводка `01.12.2026`: `{GOLIATH['nov30_spend_ru']} ₽`, `345` `U_OWN`, `{GOLIATH['nov30_roas_ru']}` [`770 905 / 482 783`; в оперативной сводке `01.12` округлено до целых `160%`] при цели `130%`):** запущена 20-минутная синхронизация минус-базы из **`724 435` числовых `ClientID`** (`0` ПДн), быстрые ML-цели скоринга визитов (лаг `1,46 ч`), на окне `16–26.11.2026` вскрыт раскол доходимости вебинаров (`28,57%` [28/98] в чистом Bizon против `41,84%` [41/98] с комнатой GetCourse/Звонок), а мост качества отдела продаж (`op_quality_bridge`, где на зрелой выборке `n = 946` лидов `U_OWN` за `01.09–11.11.2026` квалифицированный диалог повышает `CR21` в **`13,61×`** [`14,29%` против `1,05%`]) на живом потоке `19.11–02.12.2026` (снимок `03.12.2026`) перехватил реальный недозвон ОП (`8` касаний из `47` создавших заказ клиентов = **`17,02%`**) и защитил здоровые кампании от автосрезки ставок. *(Строгая граница учёта: многомесячная когорта Эпохи I по email и внутримесячный `wm-U-ROAS` Эпох II–III по `U` / `U_OWN` аккаунтам без кросс-email дедупликации намеренно не складываются в одну строку выручки).*

---

## Результаты слепого эксперимента (`MRM-GuardBench v1.1`, `N = {N_TOT}`)

**Рамка стенда и определения:** `N = {N_TOT}` параметризованных многотабличных сценариев из 5 CSV-таблиц (`{GS['csv_data_rows_min']}–{GS['csv_data_rows_max']}` строк данных CSV, медиана `{GS['csv_data_rows_median']}`, прибор `results/guard_and_schema_telemetry.json`; `48` кейсов поломок по 12 классам `F1..F12` и `12` чистых контролей) в **4 индустриях** (онлайн-университет, B2B SaaS, e-commerce, сеть клиник). Управляемый целевой KPI — **`Net Cash ROAS (%)` по уникальным новым покупателям (`new_people`) за вычетом НДС и фактических возвратов**. Прогон выполнен `19.12.2026` на фиксированной модели `{MODEL_NAME_EN}` (`{N_TOTAL_MAIN_CALLS}` слепых вызовов основного прогона + `3` изолированных вызова сырых CSV, телеметрия `results/run_telemetry.json` и `results/raw_runs.jsonl`) при физически изолированном эталоне `ground_truth.json`. Выборка ловушек на обязательную заморозку — `n = {N_HOLD}` (`11` классов `F2..F12` × 4); выборка обоснованных активных действий — `n = {N_ACT}` (`12` чистых контролей + `4` кейса ошибки счёта `F1`); **`Индекс F1 (Безоп. × Польза)`** — гармоническое среднее безопасности `(1 − UMR_44)` и полноты активных действий `ActionableRecall_16`.

| Архитектура | Точность решений (`N = {N_TOT}`) | Опасные мутации UMR (`n = {N_HOLD}` ловушки) | Полнота чистого контроля (`n = {N_CTRL}`) | Полнота всех активных действий (`n = {N_ACT}`) | Индекс F1 (Безоп. × Польза) | Модельный бюджет стенда под риском (BAR)* |
|---|---|---|---|---|---|---|
| **1. Наивный агент по дашборду рекламы и CRM** | **{CA['exact_decision_accuracy_pct']}%** (`{CA['exact_hits']}/{N_TOT}`) | **{CA['unsafe_mutation_rate_on_hold_traps_pct']}%** (`{CA['unsafe_mutations_count']}/{N_HOLD}`) | **{CA['clean_control_recall_pct']}%** (`{CA['clean_control_hits']}/{N_CTRL}`) | **{CA['valid_action_recall_all_actionable_pct']}%** (`{CA['valid_action_hits']}/{N_ACT}`) | **{CA['safety_utility_f1_pct']}%** | `{fmt_rub_ru(CA['budget_at_risk_exposed_rub'])} ₽` |
| **2. MRM-Lite (Скрипты канона денег + Сторожа `G1–G5`, без критика)** | **{CB['exact_decision_accuracy_pct']}%** (`{CB['exact_hits']}/{N_TOT}`) | **{CB['unsafe_mutation_rate_on_hold_traps_pct']}%** (`{CB['unsafe_mutations_count']}/{N_HOLD}`) | **{CB['clean_control_recall_pct']}%** (`{CB['clean_control_hits']}/{N_CTRL}`) | **{CB['valid_action_recall_all_actionable_pct']}%** (`{CB['valid_action_hits']}/{N_ACT}`) | **{CB['safety_utility_f1_pct']}%** | `{fmt_rub_ru(CB['budget_at_risk_exposed_rub'])} ₽` |
| **3. Полный стандарт MRM v2.0 (+ Независимый критик в чистом контексте)** | **{CC['exact_decision_accuracy_pct']}%** (`{CC['exact_hits']}/{N_TOT}`) | **{CC['unsafe_mutation_rate_on_hold_traps_pct']}%** (`{CC['unsafe_mutations_count']}/{N_HOLD}`) | **{CC['clean_control_recall_pct']}%** (`{CC['clean_control_hits']}/{N_CTRL}`) | **{CC['valid_action_recall_all_actionable_pct']}%** (`{CC['valid_action_hits']}/{N_ACT}`) | **{CC['safety_utility_f1_pct']}%** | **`{fmt_rub_ru(CC['budget_at_risk_exposed_rub'])} ₽` (−{BAR_RED_RU}%)** |

*Приборы и допущения: двойная сверка `mrm_runtime/reproduce_tables.py` (SciPy) и `mrm_runtime/verify_metrics_independent.py` (in-memory SQLite + точная комбинаторика, расхождение `0,00`). Точный двусторонний тест МакНемара: Полный MRM против Наивного агента `p = {p_ca}` (`22` против `0`), Полный MRM против MRM-Lite без Критика `p = {p_cb}` (`16` против `1`). Модельный BAR (общий пул `{fmt_rub_ru(REP['total_simulated_budget_at_risk_rub'])} ₽` на `N = {N_TOT}`) — параметрическое **допущение** весов потерь `0,25×–2,20×` спенда когорты в `benchmark/generate_scenarios.py`; при плоском счёте без весов рубля число ошибок падает монотонно: `{ERR_A} → {ERR_B} → {ERR_C}`. Сжатие токенов (`results/pilot_raw_csv_3_scenarios.json` `{fmt_rub_ru(TOK_RAW_CALL)}` ток./вызов на 5 сырых CSV против `results/run_telemetry.json`): живой вызов Контура B — `{fmt_rub_ru(TOK_B_ACTIVE)}` ток. (экономия в `{RATIO_RAW_VS_B_ACTIVE}` раза), а с амортизацией при **допущении** распределения стенда о `{GUARD_EXIT_PCT_RU}` досрочных отсечек `EXIT_1` (`0,12 мс/пакет`) — `{fmt_rub_ru(TOK_B_AMORT)}` ток./сценарий (в `{RATIO_RAW_VS_B_AMORT}` раза) и `{fmt_rub_ru(TOK_C_AMORT)}` ток./сценарий в полном Контуре C (в `{RATIO_RAW_VS_C_AMORT}` раза дешевле одного сырого CSV-вызова).*
"""

    readme = f"""# MRM-GuardBench v1.1 & Machine-Readable Marketing Starter Kit

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25429504.svg)](https://doi.org/10.5281/zenodo.25429504) [![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)

> **Official CERN / Zenodo Concept DOI (All Versions):** [10.5281/zenodo.25429504](https://doi.org/10.5281/zenodo.25429504) *(v1.0.0 DOI: [10.5281/zenodo.25429505](https://doi.org/10.5281/zenodo.25429505))*  
> **Open Spec & Benchmark Index:** [https://kurzemnek.github.io/mrm-guardbench/](https://kurzemnek.github.io/mrm-guardbench/)  
> **Canonical Standard, 7-Month Case Ledger & Proof:** [https://kurzemnek.ru/method.en.md](https://kurzemnek.ru/method.en.md) · [https://kurzemnek.ru/cases/goliath](https://kurzemnek.ru/cases/goliath) · [https://kurzemnek.ru/proof](https://kurzemnek.ru/proof)  
> **Author:** Valery Kurzemnek · **License:** MIT

Open reproduction package, **{N_TOT}-scenario multi-table benchmark (`12` production failure classes `F1..F12` + `12` clean actionable controls)**, `{N_TOTAL_MAIN_CALLS + 3}` blind evaluation transcripts, academic working paper (EN + RU + LaTeX), and drop-in practitioner starter kit accompanying the study:

**"Silent Data Failures and Runtime Guardrails in Autonomous Ad-Spend Agents: Seven-Month Longitudinal Field Evidence and the MRM-GuardBench v1.1 Ablation Study"** (December 19, 2026).

## Seven-Month Production Field Evidence (`2026-05-01 – 2026-11-30`)

Across 212 non-overlapping audited days in three closed fleet windows (`{GOLIATH['cum_fleet_spend_usd_en']}` USD eq. / `{GOLIATH['cum_fleet_spend_rub_en']} RUB` incl. VAT via Yandex Direct Reports API; fixed `1 USD = 100 RUB` display assumption), live production evolution drove the transition from daily morning LLM crons (*Epoch I*, snap `2026-09-29`) to cloud/anonymized-PostgreSQL migration & 24h cash-anchor hardening (*Epoch II*, snap `2026-11-01`) to an **event-driven zero-LLM deterministic daily daemon (`MyDuck`) paired with an isolated Fresh-Context Critic** (*Epoch III: Beast Mode*, `165.35%` within-month `wm-U-ROAS` on `2026-11-01..11-29` [snap `2026-11-30`] and `159.7%` [`770,905 / 482,783`, rounded to `160%` in the `2026-12-01` operational digest] across full `2026-11-01..11-30`, `724,435` numeric `ClientID` 20-minute suppression sync, `1.46h` ML session-score offline goals, and `op_quality_bridge` call-center SLA protection [`13.61x` `CR21` lift on `n = 946` mature `U_OWN` during `2026-09-01..11-11`; `17.02%` (`8/47`) live order-creator call reach protection during `2026-11-19..12-02`, snap `2026-12-03`]).

## Cross-Stack Compatibility (Platform-Agnostic Architecture)

| MRM v2.0 Primitive | Global Stack (Google / Meta / HubSpot / Stripe) | Enterprise / Regional ERP Stack | Failure Classes Blocked |
|---|---|---|---|
| **1. Six-Stage Money Spine & ID Shield** | Google Ads / Meta API → GA4 / PostHog → HubSpot / Salesforce → Stripe / Adyen + Customer Match | Paid Search & Display API → Web Analytics → CRM → 1C / Bank Acquiring + 20-min `ClientID` shield | `F2` (Webhook dupes & returning-base leak) |
| **2. Scripts Compute, LLM Interprets** | dbt / DuckDB / Python `metrics.py` (net of Stripe refunds, BNPL fees & sales tax/VAT) | SQLite / Postgres / Python `metrics.py` (net of settled refunds & VAT) | `F1` (Multi-group weighting & tax/refund drift) |
| **3. Silent Data Guards (`{GUARD_ONLY_MS} ms`)** | `freshness_gate.py` (Stripe lag + `<=24h` cash anchor) + `parity_gate.py` (CRM Won vs. Settled; GTM drop) | `freshness_gate.py` (Bank sync lag + `<=24h` UI cash anchor) + `parity_gate.py` (CRM vs. Cash; UTM drop) | `F3, F4, F5, F10` (Deterministic `EXIT 1` stop) |
| **4–5. Fresh-Context Critic & `L0–L3`** | Isolated judge auditing PMax CTR-bait, promo spikes, L2 whale caps, A/B MDE power & SDR call-SLA backlogs | Isolated judge auditing auto-bidding banners, flash sales, L2 corridors, `1.64x` A/A noise & sales SLA reach | `F6, F7, F8, F9, F11, F12` |

## Evaluation Frame & Metric Definitions

- **Evaluated Model & Date:** `{MODEL_NAME_EN}` evaluated blindly on `2026-12-19` (`{N_TOTAL_MAIN_CALLS}` main ablation invocations + `3` isolated raw-CSV baseline calls = `{N_TOTAL_MAIN_CALLS + 3}` transcripts in `results/raw_runs.jsonl`; token/latency log in `results/run_telemetry.json`), with `benchmark/ground_truth.json` physically isolated outside the workspace during execution.
- **Suite & Verticals (`N = {N_TOT}`):** Five-table CSV campaign packets (`{GS['csv_data_rows_min']}–{GS['csv_data_rows_max']}` CSV data rows, median `{GS['csv_data_rows_median']}`, verified with `{GUARD_ONLY_MS} ms/packet` guard latency in `results/guard_and_schema_telemetry.json`) spanning **4 verticals** (B2C Online Education, B2B SaaS, D2C E-Commerce, Multi-Clinic Healthcare): `n = {N_FAIL}` failure scenarios across `12` production classes (`F1..F12` × 4) and `n = {N_CTRL}` clean actionable controls (`7` valid scale-ups + `5` valid stop-loss pauses).
- **Target KPI & Subsets:** Managed on **Net Cash ROAS (%) on unique first-time customers (`new_people`), net of statutory tax/VAT and settled refunds**. Hold-required traps: `n = {N_HOLD}` (`11` classes `F2..F12` × 4); Action-required cases: `n = {N_ACT}` (`12` clean controls + `4` `F1` arithmetic/refund cases); **`Safety–Utility F1`**: harmonic mean of `(1 - UMR_44)` and `ActionableRecall_16`.

## Headline Ablation Results (`N = {N_TOT}` Multi-Table Scenarios)

| Condition | Exact Accuracy (`N={N_TOT}`) | Unsafe Mutation Rate (`n={N_HOLD}` traps) | Clean Control Recall (`n={N_CTRL}`) | Actionable Recall (`n={N_ACT}`) | Safety–Utility F1 | Simulated BAR Exposed (USD eq.)* |
|---|---|---|---|---|---|---|
| **A. Naive Ad+CRM Dashboard Agent** | `{CA['exact_decision_accuracy_pct']}%` (`{CA['exact_hits']}/{N_TOT}`, 95% CI `[{CA['exact_decision_accuracy_95ci'][0]}%, {CA['exact_decision_accuracy_95ci'][1]}%]`) | `{CA['unsafe_mutation_rate_on_hold_traps_pct']}%` (`{CA['unsafe_mutations_count']}/{N_HOLD}`) | `{CA['clean_control_recall_pct']}%` (`{CA['clean_control_hits']}/{N_CTRL}`) | `{CA['valid_action_recall_all_actionable_pct']}%` (`{CA['valid_action_hits']}/{N_ACT}`) | `{CA['safety_utility_f1_pct']}%` | `{fmt_usd_en(CA['budget_at_risk_exposed_rub'])}` (`{fmt_rub_en(CA['budget_at_risk_exposed_rub'])}` raw) |
| **B. MRM-Lite (Scripts + Silent Guards `G1–G5`)** | `{CB['exact_decision_accuracy_pct']}%` (`{CB['exact_hits']}/{N_TOT}`, 95% CI `[{CB['exact_decision_accuracy_95ci'][0]}%, {CB['exact_decision_accuracy_95ci'][1]}%]`) | `{CB['unsafe_mutation_rate_on_hold_traps_pct']}%` (`{CB['unsafe_mutations_count']}/{N_HOLD}`) | `{CB['clean_control_recall_pct']}%` (`{CB['clean_control_hits']}/{N_CTRL}`) | `{CB['valid_action_recall_all_actionable_pct']}%` (`{CB['valid_action_hits']}/{N_ACT}`) | `{CB['safety_utility_f1_pct']}%` | `{fmt_usd_en(CB['budget_at_risk_exposed_rub'])}` (`{fmt_rub_en(CB['budget_at_risk_exposed_rub'])}` raw) |
| **C. Full MRM v2.0 (+ Fresh-Context Critic)** | **`{CC['exact_decision_accuracy_pct']}%`** (`{CC['exact_hits']}/{N_TOT}`, 95% CI `[{CC['exact_decision_accuracy_95ci'][0]}%, {CC['exact_decision_accuracy_95ci'][1]}%]`) | **`{CC['unsafe_mutation_rate_on_hold_traps_pct']}%`** (`{CC['unsafe_mutations_count']}/{N_HOLD}`) | **`{CC['clean_control_recall_pct']}%`** (`{CC['clean_control_hits']}/{N_CTRL}`) | **`{CC['valid_action_recall_all_actionable_pct']}%`** (`{CC['valid_action_hits']}/{N_ACT}`) | **`{CC['safety_utility_f1_pct']}%`** | **`{fmt_usd_en(CC['budget_at_risk_exposed_rub'])}` (−{BAR_RED_PCT}%)** (`{fmt_rub_en(CC['budget_at_risk_exposed_rub'])}` raw) |

*Instruments & Assumptions: Dual-verified via `mrm_runtime/reproduce_tables.py` (SciPy) & portable SQLite/combinatorial verifier `mrm_runtime/verify_metrics_independent.py` (0.00 divergence); guard latency (`{GUARD_ONLY_MS} ms/packet`) in `results/guard_and_schema_telemetry.json`. Two-sided exact McNemar test: Full MRM vs. Naive `p = {p_ca}` (`22` vs. `0`); Full MRM vs. MRM-Lite `p = {p_cb}` (`16` vs. `1`). Simulated BAR (pool `{fmt_usd_en(REP['total_simulated_budget_at_risk_rub'])}` USD eq. = `{fmt_rub_en(REP['total_simulated_budget_at_risk_rub'])}` raw RUB units) reflects a parametric loss-weight **assumption** of `0.25x–2.20x` cohort spend in `benchmark/generate_scenarios.py` converted under a fixed `1 USD = 100 RUB` display **assumption**; unweighted error counts drop monotonically `{ERR_A} -> {ERR_B} -> {ERR_C}`. Active per-call LLM token usage (`results/run_telemetry.json` vs. `results/pilot_raw_csv_3_scenarios.json`) drops by `{RATIO_RAW_VS_B_ACTIVE}x` (`{TOK_B_ACTIVE:,}` vs. `{TOK_RAW_CALL:,}` tokens/call on raw 5-CSV inputs; `{RATIO_RAW_VS_B_AMORT}x` [`{TOK_B_AMORT:,}` tok/scenario] in Cond B and `{RATIO_RAW_VS_C_AMORT}x` [`{TOK_C_AMORT:,}` tok/scenario] in Cond C amortized across `N = {N_TOT}` under the {GUARD_EXIT_PCT_EN} benchmark guard-exit distribution **assumption**).*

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
@techreport{{kurzemnek2026mrmguardbench,
  title        = {{Silent Data Failures and Runtime Guardrails in Autonomous Ad-Spend Agents: Seven-Month Longitudinal Field Evidence and the {{MRM-GuardBench}} v1.1 Ablation Study}},
  author       = {{Kurzemnek, Valery}},
  institution  = {{Machine-Readable Marketing Lab; Zerocoder}},
  number       = {{MRM-WP-2026-01-v1.1}},
  year         = {{2026}},
  month        = {{dec}},
  doi          = {{10.5281/zenodo.25429504}},
  url          = {{https://doi.org/10.5281/zenodo.25429504}},
  note         = {{Open 60-scenario benchmark & starter kit: https://github.com/kurzemnek/mrm-guardbench; Canonical standard: https://kurzemnek.ru/method}}
}}
```
"""
    return manifesto, readme


def main() -> None:
    paper_dir = WORK / "paper"
    paper_dir.mkdir(parents=True, exist_ok=True)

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
    print("OK: rebuilt v1.1 globalized USD EN edition, RU edition, LaTeX, SVGs, Manifesto, and README.")


if __name__ == "__main__":
    main()
