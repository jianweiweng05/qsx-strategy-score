"""Rendering.

`render_unified_text(report)` -> a terminal-friendly box (no third-party deps).
`render_unified_png(report, returns, out)` -> a single shareable PNG report card.
`render_free_pdf(report, returns, out)` -> a three-page free diagnostic PDF.
matplotlib is imported lazily inside the renderers so the core package stays
pandas-only.
"""
from __future__ import annotations

import re
import textwrap
from typing import Optional

import pandas as pd

from .i18n import has_message, localize_cap_reason, t, unavailable_reason
from .metrics import equity_curve
from .scoring import comparison_text, fixed_exposure_detail

DISCLAIMER = (
    "This score measures historical backtest QUALITY, not future performance, "
    "and is not investment advice.\nIt is computed from the return series alone "
    "— it CANNOT detect look-ahead, survivorship, unrealistic fills or "
    "in-sample selection."
)
DEEP_DIVE_CTA = (
    "Paid deep-dive: MTM drawdown, costs/slippage, out-of-sample robustness and forward-survival odds"
)


# --------------------------------------------------------------------------- #
# terminal
# --------------------------------------------------------------------------- #
def _bar(v: float, width: int = 10) -> str:
    n = int(round(max(0.0, min(100.0, v)) / 100 * width))
    return "█" * n + "░" * (width - n)


# --------------------------------------------------------------------------- #
# PNG card
# --------------------------------------------------------------------------- #
def _maybe_cjk_font(plt, *texts, pdf: bool = False) -> None:
    """Choose a script-aware font for the current card render.

    Matplotlib rcParams are process-global, so a previous CJK render can leak its
    font into later Spanish/Portuguese cards. Reset Latin cards explicitly.
    """
    plt.rcParams["axes.unicode_minus"] = False
    plt.rcParams["mathtext.fontset"] = "dejavusans"
    # Prefer TrueType for PDF; some macOS CFF collections advertise .ttc but
    # cannot be embedded as Type 42. Extraction alone does not catch blank glyphs.
    plt.rcParams["pdf.fonttype"] = 42
    plt.rcParams["ps.fonttype"] = 42
    chars = "".join(str(t) for t in texts if t)
    from matplotlib import font_manager

    def _set_first_available(candidates) -> None:
        for name in candidates:
            try:
                path = font_manager.findfont(name, fallback_to_default=False)
            except Exception:  # noqa: BLE001
                continue
            plt.rcParams["font.family"] = "sans-serif"
            plt.rcParams["font.sans-serif"] = list(dict.fromkeys([
                name,
                "DejaVu Sans",
                "Arial Unicode MS",
                "Arial",
                "Helvetica",
                "Liberation Sans",
            ]))
            if pdf:
                from fontTools.ttLib import TTFont
                with TTFont(path, fontNumber=0) as font:
                    if "CFF " in font or "CFF2" in font:
                        # Matplotlib 3.11 sizes PDF glyph subsets using ps.fonttype.
                        plt.rcParams["pdf.fonttype"] = 3
                        plt.rcParams["ps.fonttype"] = 3
            return
        plt.rcParams["font.family"] = "sans-serif"
        plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Helvetica", "Liberation Sans"]

    if not any(ord(ch) >= 0x3000 for ch in chars):
        _set_first_available(("DejaVu Sans", "Arial Unicode MS", "Arial", "Helvetica", "Liberation Sans"))
        return
    has_hangul = any(0xAC00 <= ord(ch) <= 0xD7AF for ch in chars)
    has_kana = any(0x3040 <= ord(ch) <= 0x30FF for ch in chars)
    if has_hangul:
        candidates = (
            "Apple SD Gothic Neo", "Nanum Gothic", "AppleGothic", "Arial Unicode MS",
            # Noto Sans CJK is pan-CJK (every face carries full Hangul); on Linux
            # (Debian) matplotlib enumerates only the JP face, so without it Korean
            # renders as tofu boxes on a server.
            "Noto Sans CJK KR", "Noto Sans CJK JP", "Noto Sans CJK SC", "Microsoft YaHei", "SimHei",
        )
    elif has_kana:
        candidates = (
            "Hiragino Sans", "YuGothic", "Hiragino Maru Gothic Pro",
            "Arial Unicode MS", "Noto Sans CJK JP", "Noto Sans CJK SC",
            "Microsoft YaHei", "SimHei",
        )
    else:
        candidates = (
            "PingFang SC", "Hiragino Sans GB", "Arial Unicode MS", "PingFang HK",
            "Heiti SC", "Heiti TC", "Songti SC", "STHeiti",
            # Linux (Debian fonts-noto-cjk): matplotlib enumerates only the JP face
            # of the .ttc, which still covers ~all simplified glyphs — without it a
            # Linux server renders Chinese as tofu boxes.
            "Noto Sans CJK SC", "Noto Sans CJK JP", "Noto Sans CJK TC",
            "Microsoft YaHei", "SimHei",
        )
    if pdf:
        candidates = ("Arial Unicode MS",) + candidates
    _set_first_available(candidates)


# =========================================================================== #
# Unified report card (the merged 4-question product)
# =========================================================================== #
_CARD_BG = "#07090b"
_CARD_PANEL = "#111317"
_CARD_PANEL_2 = "#0c0f12"
_CARD_BORDER = "#2a2f38"
_CARD_TEXT = "#f4f4f5"
_CARD_MUTED = "#9ca3af"
_CARD_FAINT = "#6b7280"
_CARD_GREEN = "#34d399"
_CARD_AMBER = "#fbbf24"
_CARD_BLUE = "#60a5fa"
_CARD_RED = "#fb7185"

_EDGE_TEXT = {
    "beat": "beats hold + random timing",
    "hold_only": "beats buy & hold; random control unavailable",
    "lost": "did NOT beat buy & hold",
    "random_fail": "no edge over random timing",
    "marginal": "only a marginal edge",
    "luck_unclear": "hard to tell from luck — add the asset",
    "not_evaluated": "add the asset's K-line to evaluate",
}
# terminal/Streamlit edge icons (the PNG card builds its own glyphs in _png_edge_summary).
_EDGE_ICON_EMOJI = {"beat": "✅", "hold_only": "\U0001F7E1", "lost": "\U0001F534", "random_fail": "\U0001F534",
                    "marginal": "\U0001F7E1", "luck_unclear": "\U0001F7E1", "not_evaluated": "➖"}


def _unified_status(report):
    """(emoji, hex, verdict_word) from judgement + tier."""
    if report.judgement == "FLAGGED":
        return "\U0001F534", "#d62728", "FLAGGED"
    if report.judgement == "CAUTION":
        return "\U0001F7E0", "#e08214", "NEEDS WORK"
    if report.grade == "PROVISIONAL":
        return "\U0001F7E1", "#fbbf24", "PROVISIONAL"
    if report.tier in ("GOLD", "SILVER"):
        return "\U0001F7E2", "#1a9850", "PASS"
    if report.tier == "BRONZE":
        return "\U0001F7E1", "#91cf60", "PASS"
    return "⚪", "#9aa0a6", "OK"


def _grade_color(v: float) -> str:
    """Grade-scale color zones (used for the total and the pillar bars). RED below
    60 (below passing) so a weak pillar is clearly distinct from a good one."""
    if v >= 90:
        return "#1a9850"   # green   — excellent (A)
    if v >= 80:
        return "#66bd63"   # l.green — good (B)
    if v >= 70:
        return "#fee08b"   # yellow  — fair (C)
    if v >= 60:
        return "#fc8d59"   # orange  — passing-ish (D)
    return "#d73027"       # red     — below passing / alarming (F)


def _risk_color(v: float) -> str:
    """Low risk is green; high risk is red, unlike the grade-scale palette."""
    if v <= 30:
        return "#1a9850"
    if v <= 60:
        return "#fee08b"
    return "#d73027"


def _edge_phrase(report, lang: str = "en") -> str:
    e = report.lights.get("edge", "not_evaluated")
    # A 'too good to be true' strategy beats everything PRECISELY because it is
    # probably overfit / look-ahead — so 'beats hold+random' is suspicion, not proof.
    if report.judgement == "FLAGGED":
        if e in ("beat", "marginal"):
            return ("⚠ 'beats hold + random' — but the equity is implausibly clean, "
                    "so that 'edge' is the red flag, not proof")
        return "⚠ edge is unreliable until the backtest is verified"
    if report.lights.get("hold"):
        return comparison_text(report.lights, lang)
    txt = t(f"edge.{e}", lang) if lang != "en" else _EDGE_TEXT.get(e, "")
    rp = report.meta.get("random_p")
    if e in ("beat", "random_fail") and rp is not None:
        txt += f" (p={rp:.2f})"
    icon = _EDGE_ICON_EMOJI.get(e, "")
    return f"{icon} {txt}"


def _png_edge_summary(report, lang: str = "en") -> tuple[str, str, str]:
    """Natural-language edge line for the share card.

    The text is deliberately NOT built as "NO " + "no edge..."; share cards need
    one clear sentence, not a terminal-style status token plus a repeated denial.
    Returns (label, text, color).
    """
    e = report.lights.get("edge", "not_evaluated")
    if report.judgement == "FLAGGED":
        text = {
            "zh": "先验证回测真实性，再判断优势。",
            "ja": "まずバックテストの信頼性を検証してください。",
            "ko": "먼저 백테스트 신뢰성을 검증해야 합니다.",
            "es": "Primero verifica la integridad del backtest.",
            "pt-BR": "Verifique primeiro a integridade do backtest.",
        }.get(lang, "Verify backtest integrity before trusting the edge.")
        return _png_label("skill_luck", lang), text, _CARD_RED
    if report.lights.get("hold"):
        color = _CARD_GREEN if e == "beat" else _CARD_RED if e in {"lost", "random_fail"} else _CARD_AMBER
        return _png_label("skill_luck", lang), t("hold." + report.lights["hold"], lang), color
    labels = {
        "beat": {
            "en": "Passed hold and random-timing checks.",
            "zh": "通过持有与随机择时检验。",
            "ja": "保有・ランダム売買の検査を通過。",
            "ko": "보유 및 랜덤 타이밍 검사를 통과.",
            "es": "Supera hold y timing aleatorio.",
            "pt-BR": "Supera hold e timing aleatório.",
        },
        "hold_only": {
            "en": "Beat buy and hold; random control unavailable.",
            "zh": "跑赢买入持有；随机对照不可用。",
            "ja": "買い持ちを上回るが、ランダム対照は不可。",
            "ko": "매수 보유는 상회, 랜덤 대조 불가.",
            "es": "Supera buy-and-hold; control aleatorio no disponible.",
            "pt-BR": "Supera buy-and-hold; controle aleatório indisponível.",
        },
        "lost": {
            "en": "Did not beat buy and hold.",
            "zh": "未跑赢买入持有。",
            "ja": "買い持ちを上回っていません。",
            "ko": "매수 보유를 이기지 못했습니다.",
            "es": "No supera comprar y mantener.",
            "pt-BR": "Não supera comprar e manter.",
        },
        "random_fail": {
            "en": "Timing edge not proven.",
            "zh": "未证明择时优势。",
            "ja": "タイミング優位性は未証明。",
            "ko": "타이밍 우위가 입증되지 않았습니다.",
            "es": "No demuestra ventaja de timing.",
            "pt-BR": "Vantagem de timing não comprovada.",
        },
        "marginal": {
            "en": "Weak edge; needs more evidence.",
            "zh": "优势偏弱，需要更多证据。",
            "ja": "優位性は弱く、追加証拠が必要。",
            "ko": "우위가 약해 추가 증거가 필요합니다.",
            "es": "Ventaja débil; necesita más evidencia.",
            "pt-BR": "Vantagem fraca; precisa de mais evidência.",
        },
        "luck_unclear": {
            "en": "Hard to separate skill from luck.",
            "zh": "暂难区分本事和运气。",
            "ja": "スキルと運の区別が難しい。",
            "ko": "실력과 운을 구분하기 어렵습니다.",
            "es": "Difícil separar habilidad de suerte.",
            "pt-BR": "Difícil separar habilidade de sorte.",
        },
        "not_evaluated": {
            "en": "Add asset benchmark to test skill vs luck.",
            "zh": "加入资产基准后再判断本事/运气。",
            "ja": "資産ベンチマークを追加して検証。",
            "ko": "자산 벤치마크를 추가해 검증하세요.",
            "es": "Agrega benchmark para separar habilidad y suerte.",
            "pt-BR": "Adicione benchmark para separar habilidade e sorte.",
        },
    }
    color = {
        "beat": _CARD_GREEN,
        "hold_only": _CARD_AMBER,
        "lost": _CARD_RED,
        "random_fail": _CARD_RED,
        "marginal": _CARD_AMBER,
        "luck_unclear": _CARD_AMBER,
        "not_evaluated": _CARD_FAINT,
    }.get(e, _CARD_FAINT)
    rp = report.meta.get("random_p")
    suffix = f" p={rp:.2f}" if e in ("beat", "random_fail") and rp is not None else ""
    return _png_label("skill_luck", lang), labels.get(e, labels["not_evaluated"]).get(lang, labels[e]["en"]) + suffix, color


def _png_sample_summary(report, lang: str = "en") -> tuple[str, str, str]:
    m = report.meta
    n = m.get("n")
    unit = m.get("sample_unit", "bars")
    ok = bool(m.get("sample_ok", True))
    low_frequency = bool(m.get("low_frequency"))
    unit_txt = t(unit, lang) if unit in ("bars", "trades") else unit
    if ok and low_frequency and unit == "trades":
        text = {
            "zh": f"事件样本 ({n} {unit_txt})",
            "ja": f"イベント標本 ({n} {unit_txt})",
            "ko": f"이벤트 표본 ({n} {unit_txt})",
            "es": f"Muestra de eventos ({n} {unit_txt})",
            "pt-BR": f"Amostra de eventos ({n} {unit_txt})",
        }.get(lang, f"Event sample ({n} {unit_txt})")
        return _png_label("sample", lang), text, _CARD_AMBER
    if ok:
        text = {
            "zh": f"样本充足 ({n} {unit_txt})",
            "ja": f"サンプル十分 ({n} {unit_txt})",
            "ko": f"표본 충분 ({n} {unit_txt})",
            "es": f"Muestra suficiente ({n} {unit_txt})",
            "pt-BR": f"Amostra suficiente ({n} {unit_txt})",
        }.get(lang, f"Adequate sample ({n} {unit_txt})")
        return _png_label("sample", lang), text, _CARD_GREEN
    text = {
        "zh": f"样本偏薄 ({n} {unit_txt})",
        "ja": f"サンプル不足 ({n} {unit_txt})",
        "ko": f"표본 부족 ({n} {unit_txt})",
        "es": f"Muestra limitada ({n} {unit_txt})",
        "pt-BR": f"Amostra limitada ({n} {unit_txt})",
    }.get(lang, f"Thin sample ({n} {unit_txt})")
    return _png_label("sample", lang), text, _CARD_AMBER


def _png_card_headline(report, lang: str = "en") -> str:
    """Short headline for the shareable PNG.

    The terminal report can afford a full sentence with caveats. The PNG is a
    compact social/share card, so the protagonist line must be short enough to
    survive fixed-size rendering without clipping.
    """
    if (report.lights.get("static_reference") == "not_beaten"
            and report.headline == comparison_text(report.lights, "en")):
        return t("static.not_beaten", lang)
    if lang != "en":
        return _localized_headline(report, lang)
    edge = report.lights.get("edge")
    if report.judgement == "FLAGGED":
        return "Looks too good to be true. Verify methodology first."
    if report.meta.get("cagr", 0.0) <= 0:
        return "Not profitable over the full sample."
    if not report.meta.get("sample_ok", True):
        return "Sample is thin. Treat this score as provisional."
    if report.lights.get("hold"):
        return report.headline
    if edge == "beat":
        return "Passed daily proxy comparisons; timing is not certified."
    if edge == "hold_only":
        return "Beat buy & hold. Random timing control not available."
    if edge == "lost":
        return "Did not beat buy & hold on a risk-adjusted basis."
    if edge == "random_fail":
        return "No proven timing edge versus random timing."
    if edge == "marginal":
        return "Weak edge. Needs more evidence before trusting it."
    if edge == "luck_unclear":
        return "Hard to separate skill from luck so far."
    return "Add the traded asset benchmark to test skill vs luck."


def _short_png_value(text: str, max_chars: int = 24) -> str:
    """Compact dynamic labels for small PNG check cells."""
    replacements = {
        "Passed hold and random-timing checks.": "Passed checks",
        "Beat buy and hold; random control unavailable.": "Hold passed only",
        "跑赢买入持有；随机对照不可用。": "仅持有对照通过",
        "Timing edge not proven.": "Not proven",
        "Did not beat buy and hold.": "Lost to hold",
        "Weak edge; needs more evidence.": "Weak edge",
        "Hard to separate skill from luck.": "Unclear",
        "Add asset benchmark to test skill vs luck.": "Add benchmark",
        "Verify backtest integrity before trusting the edge.": "Verify first",
        "Adequate sample": "Sample",
    }
    out = text or ""
    for src, dst in replacements.items():
        out = out.replace(src, dst)
    out = out.replace("(", "").replace(")", "")
    if len(out) <= max_chars:
        return out
    return out[: max_chars - 3].rstrip(" .,;:-") + "..."


def _sample_phrase(report, lang: str = "en") -> str:
    m = report.meta
    ok = m.get("sample_ok", True)
    n, unit, eff = m.get("n"), m.get("sample_unit", "bars"), m.get("effective_n")
    mark = "✅" if ok else "⚠"
    unit_txt = t(unit, lang) if unit in ("bars", "trades") else unit
    if ok and m.get("low_frequency") and unit == "trades":
        label = {
            "zh": "事件样本",
            "ja": "イベント標本",
            "ko": "이벤트 표본",
            "es": "muestra de eventos",
            "pt-BR": "amostra de eventos",
        }.get(lang, "event sample")
        return f"{mark} {label} ({n} {unit_txt})"
    if ok:
        return f"{mark} {t('sample_adequate', lang)} ({n} {unit_txt})"
    if lang == "zh":
        eff_txt = f"，约 {eff:.0f} 个有效样本" if eff else ""
        return f"{mark} {t('sample_thin', lang)}（{n} {unit_txt}{eff_txt}），结论暂定"
    eff_txt = f", ~{eff:.0f} effective" if eff else ""
    return f"{mark} {t('sample_thin', lang)} ({n} {unit_txt}{eff_txt}) - provisional"


def _png_grade(grade: str, lang: str) -> str:
    if lang == "zh":
        return {"GOLD": "金牌", "SILVER": "银牌", "BRONZE": "铜牌", "PROVISIONAL": "暂定", "NEEDS WORK": "需改进", "FLAGGED": "存疑"}.get(grade, grade)
    if lang == "ja":
        return {"GOLD": "ゴールド", "SILVER": "シルバー", "BRONZE": "ブロンズ", "PROVISIONAL": "暫定", "NEEDS WORK": "要改善", "FLAGGED": "要検証"}.get(grade, grade)
    if lang == "ko":
        return {"GOLD": "골드", "SILVER": "실버", "BRONZE": "브론즈", "PROVISIONAL": "잠정", "NEEDS WORK": "개선 필요", "FLAGGED": "검증 필요"}.get(grade, grade)
    if lang == "es":
        return {"GOLD": "Oro", "SILVER": "Plata", "BRONZE": "Bronce", "PROVISIONAL": "Provisional", "NEEDS WORK": "Necesita trabajo", "FLAGGED": "Sospechoso"}.get(grade, grade)
    if lang == "pt-BR":
        return {"GOLD": "Ouro", "SILVER": "Prata", "BRONZE": "Bronze", "PROVISIONAL": "Provisória", "NEEDS WORK": "Precisa melhorar", "FLAGGED": "Sinalizado"}.get(grade, grade)
    return grade


def _png_status_word(word: str, lang: str) -> str:
    if lang == "zh":
        return {"PASS": "通过", "PROVISIONAL": "暂定", "NEEDS WORK": "需改进", "FLAGGED": "存疑", "OK": "可参考"}.get(word, word)
    if lang == "ja":
        return {"PASS": "合格", "PROVISIONAL": "暫定", "NEEDS WORK": "要改善", "FLAGGED": "要検証", "OK": "参考"}.get(word, word)
    if lang == "ko":
        return {"PASS": "통과", "PROVISIONAL": "잠정", "NEEDS WORK": "개선 필요", "FLAGGED": "검증 필요", "OK": "참고"}.get(word, word)
    if lang == "es":
        return {"PASS": "Aprobado", "PROVISIONAL": "Provisional", "NEEDS WORK": "Mejorar", "FLAGGED": "Sospechoso", "OK": "Revisar"}.get(word, word)
    if lang == "pt-BR":
        return {"PASS": "Aprovado", "PROVISIONAL": "Provisória", "NEEDS WORK": "Melhorar", "FLAGGED": "Sinalizado", "OK": "Revisar"}.get(word, word)
    return word


def _png_label(key: str, lang: str) -> str:
    labels = {
        "en": {
            "status": "Status",
            "score": "Strategy score",
            "pillars": "Why this score",
            "equity": "Equity curve",
            "drawdown": "Drawdown",
            "issues": "Key issues",
            "skill_luck": "Skill vs luck",
            "sample": "Sample",
            "overfit": "Overfit",
            "risk": "Risk",
            "scorecard": "Strategy Scorecard",
            "diagnostics": "Diagnostics",
            "period": "Period",
            "score_line": "Free strategy scorecard",
            "dependency": "Dependency",
            "evidence": "Evidence",
            "return_quality": "Return quality",
            "overfit_risk": "Overfit risk",
            "maxdd": "MaxDD",
            "calmar": "Calmar",
            "historical_path": "historical path",
            "risk_adjusted_return": "risk-adjusted return",
            "strategy": "Strategy",
            "buy_hold": "Buy & Hold",
            "no_issues": "No major issue surfaced in the free scorecard.",
            "note": "Free historical backtest-quality scorecard. Not investment advice.",
            "audit_report_cta": "Full audit report: quantscopex.com/report",
        },
        "zh": {
            "status": "结论",
            "score": "策略评分",
            "pillars": "为什么是这个分数",
            "equity": "净值曲线",
            "drawdown": "回撤",
            "max": "最大",
            "issues": "主要问题",
            "skill_luck": "本事/运气",
            "sample": "样本",
            "overfit": "过拟合",
            "risk": "风险",
            "scorecard": "策略评分卡",
            "diagnostics": "诊断",
            "period": "区间",
            "score_line": "免费策略评分卡",
            "dependency": "依赖扫描",
            "evidence": "证据",
            "return_quality": "收益质量",
            "overfit_risk": "过拟合风险",
            "maxdd": "最大回撤",
            "calmar": "卡玛比率",
            "historical_path": "历史路径",
            "risk_adjusted_return": "风险调整收益",
            "strategy": "策略",
            "buy_hold": "买入持有",
            "no_issues": "免费评分卡未发现特别突出的主要问题。",
            "note": "免费历史回测质量评分卡，不构成投资建议。",
            "audit_report_cta": "完整审计报告：quantscopex.com/report",
        },
        "ja": {
            "status": "判定",
            "score": "戦略スコア",
            "pillars": "スコア理由",
            "equity": "エクイティ曲線",
            "drawdown": "ドローダウン",
            "issues": "主な問題",
            "skill_luck": "スキル/運",
            "sample": "サンプル",
            "overfit": "過剰最適化",
            "risk": "リスク",
            "scorecard": "戦略スコアカード",
            "diagnostics": "診断",
            "period": "期間",
            "score_line": "無料戦略スコアカード",
            "dependency": "依存度",
            "evidence": "証拠",
            "return_quality": "リターン品質",
            "overfit_risk": "過剰最適化リスク",
            "maxdd": "最大DD",
            "calmar": "Calmar",
            "historical_path": "過去パス",
            "risk_adjusted_return": "リスク調整リターン",
            "strategy": "戦略",
            "buy_hold": "買い持ち",
            "no_issues": "無料スコアカードでは大きな問題は見つかりませんでした。",
            "note": "過去バックテスト品質の無料スコアカード。投資助言ではありません。",
            "audit_report_cta": "完全監査レポート: quantscopex.com/report",
        },
        "ko": {
            "status": "판정",
            "score": "전략 점수",
            "pillars": "점수 이유",
            "equity": "에쿼티 곡선",
            "drawdown": "드로다운",
            "issues": "주요 문제",
            "skill_luck": "실력/운",
            "sample": "표본",
            "overfit": "과최적화",
            "risk": "리스크",
            "scorecard": "전략 점수 카드",
            "diagnostics": "진단",
            "period": "기간",
            "score_line": "무료 전략 점수 카드",
            "dependency": "의존도",
            "evidence": "증거",
            "return_quality": "수익 품질",
            "overfit_risk": "과최적화 리스크",
            "maxdd": "최대낙폭",
            "calmar": "Calmar",
            "historical_path": "과거 경로",
            "risk_adjusted_return": "위험조정 수익",
            "strategy": "전략",
            "buy_hold": "매수 보유",
            "no_issues": "무료 점수 카드에서 큰 문제는 발견되지 않았습니다.",
            "note": "과거 백테스트 품질 무료 점수 카드이며 투자 조언이 아닙니다.",
            "audit_report_cta": "전체 감사 보고서: quantscopex.com/report",
        },
        "es": {
            "status": "Veredicto",
            "score": "Puntuación",
            "pillars": "Por qué",
            "equity": "Curva de capital",
            "drawdown": "Caída",
            "issues": "Problemas clave",
            "skill_luck": "Habilidad/suerte",
            "sample": "Muestra",
            "overfit": "Sobreajuste",
            "risk": "Riesgo",
            "scorecard": "Scorecard de estrategia",
            "diagnostics": "Diagnóstico",
            "period": "Periodo",
            "score_line": "Scorecard gratuito",
            "dependency": "Dependencia",
            "evidence": "Evidencia",
            "return_quality": "Calidad retorno",
            "overfit_risk": "Riesgo sobreajuste",
            "maxdd": "MaxDD",
            "calmar": "Calmar",
            "historical_path": "ruta histórica",
            "risk_adjusted_return": "retorno ajustado",
            "strategy": "Estrategia",
            "buy_hold": "Buy & Hold",
            "no_issues": "El scorecard gratuito no encontró un problema principal claro.",
            "note": "Scorecard histórico gratuito; no es asesoría de inversión.",
            "audit_report_cta": "Informe completo: quantscopex.com/report",
        },
        "pt-BR": {
            "status": "Veredito",
            "score": "Pontuação",
            "pillars": "Por quê",
            "equity": "Curva de capital",
            "drawdown": "Queda",
            "issues": "Principais problemas",
            "skill_luck": "Habilidade/sorte",
            "sample": "Amostra",
            "overfit": "Sobreajuste",
            "risk": "Risco",
            "scorecard": "Scorecard de estratégia",
            "diagnostics": "Diagnóstico",
            "period": "Período",
            "score_line": "Scorecard gratuito",
            "dependency": "Dependência",
            "evidence": "Evidência",
            "return_quality": "Qualidade retorno",
            "overfit_risk": "Risco sobreajuste",
            "maxdd": "MaxDD",
            "calmar": "Calmar",
            "historical_path": "trajeto histórico",
            "risk_adjusted_return": "retorno ajustado",
            "strategy": "Estratégia",
            "buy_hold": "Buy & Hold",
            "no_issues": "O scorecard gratuito não encontrou um problema principal claro.",
            "note": "Scorecard histórico gratuito; não é recomendação de investimento.",
            "audit_report_cta": "Relatório completo: quantscopex.com/report",
        },
    }
    return labels.get(lang, labels["en"]).get(key, labels["en"][key])


def _cap_note(report, lang: str = "en") -> str:
    m = report.meta
    if not m.get("capped"):
        return ""
    if report.judgement == "FLAGGED":
        return t("flagged_clean", lang)
    reasons = m.get("cap_reasons") or []
    reasons = [localize_cap_reason(str(x), lang) for x in reasons]
    if not reasons:
        return ""
    separator = "：" if lang == "zh" else " — "
    return f"{t('score_capped', lang)}{separator}{reasons[0]} ({t('pillars_avg', lang)} {m.get('uncapped_score', 0):.0f})"


def _localized_issue(it: dict, lang: str) -> tuple[str, str]:
    if lang == "zh":
        return it.get("problem_zh") or it.get("problem", ""), it.get("direction_zh") or it.get("direction", "")
    code = it.get("code")
    if code and has_message(f"issue.{code}.problem", lang):
        return t(f"issue.{code}.problem", lang), t(f"issue.{code}.direction", lang)
    return it.get("problem", ""), it.get("direction", "")


def _localized_headline(report, lang: str) -> str:
    if report.meta.get("descriptive_only"):
        return t("account_path_required", lang)
    if lang == "zh":
        return report.meta.get("headline_zh") or report.headline
    if lang == "en":
        return report.headline
    if report.lights.get("hold") and report.headline == comparison_text(report.lights, "en"):
        return comparison_text(report.lights, lang)
    if report.judgement == "FLAGGED":
        return t("headline.flagged", lang)
    if report.meta.get("cagr", 0.0) <= 0:
        return t("headline.negative", lang)
    if not report.meta.get("sample_ok", True):
        return t("headline.sample", lang)
    edge = report.lights.get("edge")
    if edge == "beat":
        return t("headline.edge_beat", lang)
    if edge == "hold_only":
        return t("headline.edge_hold_only", lang)
    if edge == "lost":
        return t("headline.edge_lost", lang)
    if edge == "random_fail":
        return t("headline.edge_random_fail", lang)
    if edge == "marginal":
        return t("headline.edge_marginal", lang)
    return t("headline.edge_unknown", lang)


def method_note(report, lang="en") -> str:
    trials = report.meta.get("n_trials")
    dsr = report.meta.get("dsr")
    return t("search_method", lang, trials=trials if trials is not None else t("search_unknown", lang),
             dsr=f"{dsr:.1%}" if dsr is not None else "N/A")


def descriptive_lines(report, lang="en", triage=None) -> list:
    x = report.meta["trade_summary"]
    lines = [t("trade_only_title", lang), t("trade_count_win", lang, n=x["n_trades"], win=x["win_rate"]),
            t("trade_return_stats", lang, mean=x["mean_return"], median=x["median_return"],
              best=x["best_return"], worst=x["worst_return"])]
    dependency = (triage or {}).get("dependency_lite", {})
    if dependency.get("type") == "trade_dependency_scan":
        lines.insert(1, dependency["reason"])
    lines.append(t("account_path_required", lang))
    return lines


def _render_descriptive_artifact(report, out_path, lang, triage):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    lines = descriptive_lines(report, lang, triage)
    _maybe_cjk_font(plt, *lines, pdf=str(out_path).lower().endswith(".pdf"))
    fig = plt.figure(figsize=(16, 9), facecolor="#101c24")
    y = 0.84
    for i, line in enumerate(lines):
        wrapped = "\n".join(textwrap.wrap(line, width=55 if lang in {"zh", "ja", "ko"} else 95))
        fig.text(0.07, y, wrapped, color="#eef4f6", fontsize=23 if i == 0 else 16, va="top")
        y -= 0.13 + 0.06 * wrapped.count("\n")
    fig.text(0.07, 0.06, "QSX Strategy Score · " + report.meta["core_version"], color="#90a6b5", fontsize=12)
    fig.savefig(out_path, dpi=100, facecolor=fig.get_facecolor())
    plt.close(fig)
    return out_path


def render_unified_text(report, *, lang: str = "en", triage: Optional[dict] = None) -> str:
    if report.meta.get("descriptive_only"):
        return "QSX Strategy Score\n" + "\n".join(descriptive_lines(report, lang, triage))
    from .coaching import coaching as _coaching, follow_up
    co = _coaching(report)
    emoji, _c, _w = _unified_status(report)
    L = ["=" * 64, "  QSX Strategy Score"]
    headline = _localized_headline(report, lang)
    for ln in textwrap.wrap(headline, width=58):
        L.append("  " + ln)
    L.append(f"  {t('historical_path_score', lang):<28} {report.display:5.1f} / 100   {emoji} {_png_grade(report.grade, lang)}")
    cn = _cap_note(report, lang)
    if cn:
        L.append("  (" + cn + ")")
    L.append("=" * 64)

    def _pillar(name, s, hint):
        if s is None or s.value is None:
            L.append(f"  {name:<19} {'·' * 10}   n/a")
        else:
            L.append(f"  {name:<19} {_bar(s.value)} {s.value:4.0f}   {hint}")
    rq, cr, rk = report.return_quality, report.credibility, report.risk
    _pillar(t("return_quality", lang), rq, f"Sharpe {rq.raw.get('sharpe', 0):.2f}")
    _pillar(t("credibility", lang), cr, t("overfit_hint", lang))
    _pillar(t("drawdown_control", lang), rk, f"MaxDD {rk.raw.get('mdd', 0) * 100:.0f}%")
    L.append(f"  {t('edge_label', lang):<19} {_edge_phrase(report, lang=lang)}")
    if report.edge is not None and report.lights.get("hold"):
        raw = report.edge.raw
        L.append(f"    CAGR {raw['strat_cagr']:.2%} / {raw['bnh_cagr']:.2%}   "
                 f"MaxDD {raw['strat_mdd']:.2%} / {raw['bnh_mdd']:.2%}  ({t('comparison.order', lang)})")
    L.append(f"  {t('sample', lang):<19} {_sample_phrase(report, lang=lang)}")
    if triage:
        ep = triage.get("edge_persistence") or {}
        ev = triage.get("evidence_confidence") or {}
        dep = triage.get("dependency_lite") or {}
        L.append(f"  {t('edge_persistence', lang):<19} {ep.get('label_local') or ep.get('label') or 'n/a'}")
        L.append(f"  {t('evidence_confidence', lang):<19} {ev.get('level_local') or ev.get('level') or 'n/a'}")
        dep_label = dep.get("label_local") or dep.get("label")
        dep_txt = dep_label if dep.get("available") else t("unavailable", lang)
        L.append(f"  {t('dependency_lite', lang):<19} {dep_txt}")
        evidence = report.meta.get("evidence") or {}
        L.append(f"  {t('evidence_status', lang):<19} {t('evidence.' + evidence.get('status', 'insufficient'), lang)}")
        step = triage.get("next_step") or {}
        if step.get("title"):
            L.append(f"  {t('next_step', lang):<19} {step['title']}")
            for ln in textwrap.wrap(step.get("body", ""), width=56):
                L.append("     " + ln)
    L.append("-" * 64)
    if co["issues"]:
        L.append(f"  {t('what_to_look_at', lang)}:")
        for it in co["issues"]:
            problem, direction = _localized_issue(it, lang)
            L.append("   • " + problem)
            for ln in textwrap.wrap(direction, width=56):
                L.append("     " + ln)
    pro_cta = (triage or {}).get("pro_unlock_map", {}).get("cta") or t("pro_cta", lang)
    for ln in textwrap.wrap(pro_cta, width=60):
        L.append("  " + ln)
    L.append("  " + follow_up(report, lang))
    if triage:
        L.append("-" * 64)
        L.append("  " + ((triage.get("pro_unlock_map") or {}).get("headline") or t("pro_unlocks_short", lang)))
    L.append("-" * 64)
    L.append("  " + (t("free_triage", lang) if lang != "en" else DISCLAIMER.replace("\n", "\n  ")))
    L.append("  " + method_note(report, lang))
    if report.lights.get("static_reference") != "not_beaten" and report.meta.get("random_control_unavailable_reason"):
        L.append("  " + t("random_na", lang) + " — " + unavailable_reason(report.meta["random_control_unavailable_reason"], lang))
    L.append("  " + t("proxy_scope", lang))
    L.append("=" * 64)
    return "\n".join(L)


def render_unified_png(report, returns: pd.Series, out_path: str, *,
                       brand: str = "QSX Strategy Scorecard",
                       cta: Optional[str] = None,
                       bench: Optional[dict] = None, lang: str = "en",
                       triage: Optional[dict] = None) -> str:
    if report.meta.get("descriptive_only"):
        return _render_descriptive_artifact(report, out_path, lang, triage)
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import matplotlib.dates as mdates
        from matplotlib.patches import FancyBboxPatch
        from matplotlib.ticker import NullFormatter
    except ImportError as e:  # pragma: no cover
        raise ImportError("render_unified_png needs matplotlib: pip install 'qsx-score-free[card]'") from e
    from .coaching import coaching as _coaching
    headline = _png_card_headline(report, lang)
    _maybe_cjk_font(plt, "QSX Strategy Score", brand, headline, cta)
    co = _coaching(report)
    r = returns.astype(float)
    eq = equity_curve(r)
    m = report.meta
    _emoji, status_color, word = _unified_status(report)

    def tone() -> str:
        if report.judgement == "FLAGGED":
            return "#ef4444"
        if report.grade == "PROVISIONAL":
            return "#fbbf24"
        if report.grade == "NEEDS WORK":
            return "#f59e0b"
        if report.grade == "BRONZE":
            return "#60a5fa"
        return "#59c85f"

    accent = tone()

    def axis_box(bounds, *, face=_CARD_PANEL, edge=_CARD_BORDER, radius=0.026, lw=1.5):
        ax = fig.add_axes(bounds)
        ax.set_xlim(0, 1); ax.set_ylim(0, 1)
        ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.set_facecolor("none")
        ax.add_patch(FancyBboxPatch(
            (0, 0), 1, 1, transform=ax.transAxes,
            boxstyle=f"round,pad=0.012,rounding_size={radius}",
            facecolor=face, edgecolor=edge, linewidth=lw, clip_on=False, zorder=-10,
        ))
        return ax

    def wrap_lines(text: str, width: int, max_lines: int = 2) -> list[str]:
        if not text:
            return []
        if " " not in text and len(text) > width:
            lines = [text[i:i + width] for i in range(0, len(text), width)]
        else:
            lines = textwrap.wrap(text, width=width)
        lines = lines[:max_lines]
        if len(lines) == max_lines and len(" ".join(lines)) < len(text):
            lines[-1] = lines[-1].rstrip(".,;: ") + "..."
        return lines

    def add_wrapped(ax, x, y, text, *, width, max_lines=2, fontsize=18,
                    color=_CARD_TEXT, weight="normal", lineheight=0.13):
        for line in wrap_lines(text, width, max_lines):
            ax.text(x, y, line, transform=ax.transAxes, fontsize=fontsize,
                    color=color, fontweight=weight, va="top")
            y -= lineheight
        return y

    def metric_box(bounds, label: str, value: str, color: str, note: str = ""):
        ax = axis_box(bounds, face="#111820", edge="#2a3647", radius=0.022, lw=1.2)
        ax.text(0.075, 0.78, label.upper(), fontsize=9.6, color=_CARD_MUTED,
                fontweight="bold", va="top")
        ax.text(0.075, 0.43, value, fontsize=23, color=color,
                fontweight="bold", va="center")
        if note:
            ax.text(0.075, 0.12, note, fontsize=8.2, color=_CARD_FAINT, va="bottom")
        return ax

    def compact_issue_text(item: dict) -> str:
        problem, direction = _localized_issue(item, lang)
        code = item.get("code")
        short_by_lang = {
            "en": {
                "TOO_GOOD_TO_BE_TRUE": "Looks too good to be true.",
                "FORWARD_LOOKING_INPUT": "Input may contain future data.",
                "NEGATIVE_RETURN": "Not profitable over the full sample.",
                "INSUFFICIENT_SAMPLE": "Too few observations.",
                "LOW_FREQUENCY": "Few trades — analyze further.",
                "BACKGROUND_REQUIRED": "Return scale is unusually large.",
                "OOS_NEGATIVE_RETURN": "Lost money out-of-sample.",
                "UNDERPERFORMS_HOLD_RISKADJ": "Did not beat buy-and-hold.",
                "RANDOM_CONTROL_NOT_BEATEN": "No proven timing edge.",
                "OVERFIT_SUSPECT_HOLDOUT": "Later period is weaker.",
                "RANDOM_CONTROL_WEAK_EDGE": "Only weak edge vs random timing.",
                "RANDOM_CONTROL_UNAVAILABLE": "Random control unavailable.",
                "EDGE_HARD_TO_DISTINGUISH_FROM_LUCK": "Hard to separate skill from luck.",
                "DSR_FAIL": "Approximate DSR below 50%.",
                "DSR_OVERFIT_RISK": "Sharpe weak after search penalty.",
                "SHORT_TRACK_RECORD": "Track record is under 2 years.",
                "LOW_EFFECTIVE_SAMPLE": "Profit is concentrated.",
            },
            "zh": {
                "TOO_GOOD_TO_BE_TRUE": "结果好得不真实。",
                "FORWARD_LOOKING_INPUT": "输入可能含未来数据。",
                "NEGATIVE_RETURN": "全样本未盈利。",
                "INSUFFICIENT_SAMPLE": "观测太少。",
                "LOW_FREQUENCY": "成交数偏少，建议进一步分析。",
                "BACKGROUND_REQUIRED": "收益规模异常大。",
                "OOS_NEGATIVE_RETURN": "样本外亏损。",
                "UNDERPERFORMS_HOLD_RISKADJ": "未跑赢买入持有。",
                "RANDOM_CONTROL_NOT_BEATEN": "未证明择时优势。",
                "OVERFIT_SUSPECT_HOLDOUT": "后段表现变弱。",
                "RANDOM_CONTROL_WEAK_EDGE": "相对随机择时优势弱。",
                "RANDOM_CONTROL_UNAVAILABLE": "随机对照未运行。",
                "EDGE_HARD_TO_DISTINGUISH_FROM_LUCK": "难以区分实力和运气。",
                "DSR_FAIL": "近似 DSR 低于 50%。",
                "DSR_OVERFIT_RISK": "搜索惩罚后 Sharpe 偏弱。",
                "SHORT_TRACK_RECORD": "记录不足两年。",
                "LOW_EFFECTIVE_SAMPLE": "利润过于集中。",
            },
            "ja": {
                "TOO_GOOD_TO_BE_TRUE": "結果が良すぎます。",
                "FORWARD_LOOKING_INPUT": "未来データの疑い。",
                "NEGATIVE_RETURN": "全期間で非収益。",
                "INSUFFICIENT_SAMPLE": "観測数が不足。",
                "LOW_FREQUENCY": "取引が少ない、要追加分析。",
                "BACKGROUND_REQUIRED": "リターン規模が異常。",
                "OOS_NEGATIVE_RETURN": "OOSで損失。",
                "UNDERPERFORMS_HOLD_RISKADJ": "Buy & hold未満。",
                "RANDOM_CONTROL_NOT_BEATEN": "タイミング優位性なし。",
                "OVERFIT_SUSPECT_HOLDOUT": "後半が弱い。",
                "RANDOM_CONTROL_WEAK_EDGE": "ランダム比の優位性が弱い。",
                "RANDOM_CONTROL_UNAVAILABLE": "ランダム対照なし。",
                "EDGE_HARD_TO_DISTINGUISH_FROM_LUCK": "運との区別が難しい。",
                "DSR_FAIL": "近似DSRが50%未満。",
                "DSR_OVERFIT_RISK": "補正後Sharpeが弱い。",
                "SHORT_TRACK_RECORD": "2年未満の実績。",
                "LOW_EFFECTIVE_SAMPLE": "利益が集中。",
            },
            "ko": {
                "TOO_GOOD_TO_BE_TRUE": "결과가 지나치게 좋습니다.",
                "FORWARD_LOOKING_INPUT": "미래 데이터 의심.",
                "NEGATIVE_RETURN": "전체 구간 비수익.",
                "INSUFFICIENT_SAMPLE": "관측치 부족.",
                "LOW_FREQUENCY": "거래 적음, 추가 분석 권장.",
                "BACKGROUND_REQUIRED": "수익 규모가 비정상적.",
                "OOS_NEGATIVE_RETURN": "OOS 손실.",
                "UNDERPERFORMS_HOLD_RISKADJ": "Buy & hold 미달.",
                "RANDOM_CONTROL_NOT_BEATEN": "타이밍 우위 미입증.",
                "OVERFIT_SUSPECT_HOLDOUT": "후반 성과 약화.",
                "RANDOM_CONTROL_WEAK_EDGE": "랜덤 대비 우위 약함.",
                "RANDOM_CONTROL_UNAVAILABLE": "랜덤 대조 불가.",
                "EDGE_HARD_TO_DISTINGUISH_FROM_LUCK": "운과 구분 어려움.",
                "DSR_FAIL": "근사 DSR 50% 미만.",
                "DSR_OVERFIT_RISK": "보정 후 Sharpe 약함.",
                "SHORT_TRACK_RECORD": "2년 미만 기록.",
                "LOW_EFFECTIVE_SAMPLE": "수익 집중.",
            },
            "es": {
                "TOO_GOOD_TO_BE_TRUE": "Demasiado bueno.",
                "FORWARD_LOOKING_INPUT": "Posible dato futuro.",
                "NEGATIVE_RETURN": "No rentable.",
                "INSUFFICIENT_SAMPLE": "Muestra insuficiente.",
                "LOW_FREQUENCY": "Pocas ops.; analizar más.",
                "BACKGROUND_REQUIRED": "Retorno inusualmente grande.",
                "OOS_NEGATIVE_RETURN": "Pierde fuera de muestra.",
                "UNDERPERFORMS_HOLD_RISKADJ": "No supera buy-and-hold.",
                "RANDOM_CONTROL_NOT_BEATEN": "Sin edge de timing.",
                "OVERFIT_SUSPECT_HOLDOUT": "La parte final es débil.",
                "RANDOM_CONTROL_WEAK_EDGE": "Edge débil vs aleatorio.",
                "RANDOM_CONTROL_UNAVAILABLE": "Control aleatorio no disponible.",
                "EDGE_HARD_TO_DISTINGUISH_FROM_LUCK": "Difícil separar de suerte.",
                "DSR_FAIL": "DSR aproximado inferior al 50%.",
                "DSR_OVERFIT_RISK": "Sharpe débil tras penalización.",
                "SHORT_TRACK_RECORD": "Menos de 2 años.",
                "LOW_EFFECTIVE_SAMPLE": "Beneficio concentrado.",
            },
            "pt-BR": {
                "TOO_GOOD_TO_BE_TRUE": "Bom demais.",
                "FORWARD_LOOKING_INPUT": "Possível dado futuro.",
                "NEGATIVE_RETURN": "Não lucrativo.",
                "INSUFFICIENT_SAMPLE": "Amostra insuficiente.",
                "LOW_FREQUENCY": "Poucas ops.; analise mais.",
                "BACKGROUND_REQUIRED": "Retorno incomum.",
                "OOS_NEGATIVE_RETURN": "Perde fora da amostra.",
                "UNDERPERFORMS_HOLD_RISKADJ": "Não supera buy-and-hold.",
                "RANDOM_CONTROL_NOT_BEATEN": "Sem edge de timing.",
                "OVERFIT_SUSPECT_HOLDOUT": "Trecho final fraco.",
                "RANDOM_CONTROL_WEAK_EDGE": "Edge fraco vs aleatório.",
                "RANDOM_CONTROL_UNAVAILABLE": "Controle aleatório indisponível.",
                "EDGE_HARD_TO_DISTINGUISH_FROM_LUCK": "Difícil separar de sorte.",
                "DSR_FAIL": "DSR aproximado abaixo de 50%.",
                "DSR_OVERFIT_RISK": "Sharpe fraco após penalidade.",
                "SHORT_TRACK_RECORD": "Menos de 2 anos.",
                "LOW_EFFECTIVE_SAMPLE": "Lucro concentrado.",
            },
        }
        short = short_by_lang.get(lang, short_by_lang["en"]).get(code)
        if short:
            return short
        text = problem or direction or ""
        text = text.replace("On this asset your results are ", "Results are ")
        text = text.replace("The return scale is unusually large.", "Return scale is unusually large.")
        text = text.replace("Results look too good to be true.", "Looks too good to be true.")
        return text

    fig = plt.figure(figsize=(16, 9), facecolor=_CARD_BG)
    canvas = fig.add_axes([0, 0, 1, 1], zorder=0)
    canvas.set_xlim(0, 1); canvas.set_ylim(0, 1); canvas.axis("off")

    # Header: one stable text object. Do not split the brand glyph; font metrics
    # vary by platform and previously caused visible misalignment.
    fig.text(0.045, 0.925, "QSX Strategy Score", fontsize=28, fontweight="bold",
             color=_CARD_TEXT, va="center")
    fig.text(0.82, 0.925, _png_label("scorecard", lang).upper(),
             fontsize=13, color=_CARD_MUTED, fontweight="bold", va="center")
    fig.text(0.045, 0.885,
             f"{_png_label('period', lang)} {str(m.get('start',''))[:10]} -> {str(m.get('end',''))[:10]} · n={m.get('n')}",
             fontsize=10.5, color=_CARD_FAINT, va="center")
    canvas.plot([0.045, 0.955], [0.855, 0.855], color=_CARD_GREEN, lw=3.0,
                solid_capstyle="butt")

    # Score + verdict.
    score_ax = axis_box([0.045, 0.63, 0.205, 0.205], face="#111820", edge="#2a3647")
    score_ax.text(0.09, 0.82, t("historical_path_score", lang), fontsize=10.5, color=_CARD_MUTED,
                  fontweight="bold", va="top")
    score_ax.text(0.09, 0.47, f"{report.display:.1f}", fontsize=42,
                  fontweight="bold", color=accent, va="center", family="monospace")
    score_ax.text(0.92, 0.38, "/100", fontsize=15, color=_CARD_MUTED, ha="right", va="center")
    score_ax.add_patch(FancyBboxPatch(
        (0.09, 0.08), 0.72, 0.18, transform=score_ax.transAxes,
        boxstyle="round,pad=0.012,rounding_size=0.045",
        facecolor=accent, edgecolor=accent, linewidth=1.0,
    ))
    score_ax.text(0.45, 0.17, _png_grade(report.grade, lang), fontsize=12.0,
                  color="#071014", fontweight="bold", va="center", ha="center")

    verdict_ax = axis_box([0.275, 0.63, 0.68, 0.205], face="#111820", edge="#2a3647")
    verdict_ax.text(0.035, 0.82, _png_status_word(word, lang).upper(), fontsize=13.5,
                    color=status_color if report.judgement != "OK" else accent,
                    fontweight="bold", va="top")
    add_wrapped(verdict_ax, 0.035, 0.62, headline, width=54 if lang == "en" else 30,
                max_lines=2, fontsize=19 if lang == "en" else 17,
                color=_CARD_TEXT, weight="bold", lineheight=0.18)
    edge_label, edge_text, edge_color = _png_edge_summary(report, lang)
    sample_label, sample_text, sample_color = _png_sample_summary(report, lang)
    checks = [
        (edge_label, _short_png_value(edge_text, 24), edge_color),
        (sample_label, _short_png_value(sample_text, 24), sample_color),
        (
            _png_label("evidence", lang),
            _short_png_value(
                ((triage or {}).get("next_step") or {}).get("title")
                or t("evidence." + (report.meta.get("evidence") or {}).get("status", "insufficient"), lang),
                24,
            ),
            _CARD_AMBER if report.grade == "PROVISIONAL" else _CARD_GREEN,
        ),
    ]
    for i, (label, value, color) in enumerate(checks):
        x = 0.035 + i * 0.315
        verdict_ax.text(x, 0.22, label.upper(), fontsize=8.3, color=_CARD_MUTED,
                        fontweight="bold", va="bottom")
        verdict_ax.text(x, 0.07, "\n".join(wrap_lines(value, 25, 1)), fontsize=10.8,
                        color=color, fontweight="bold", va="bottom")

    # Four summary metrics.
    mdd = float(report.risk.raw.get("mdd") or 0.0)
    mdd_abs = abs(mdd)
    calmar_text = f"{float(m.get('cagr') or 0.0) / mdd_abs:.2f}" if mdd_abs > 1e-12 else "N/A"
    metric_y, metric_h, gap = 0.49, 0.115, 0.017
    metric_w = (0.91 - 3 * gap) / 4
    overfit_risk = report.path_risk
    metrics = [
        (_png_label("return_quality", lang), f"{report.return_quality.value:.0f}/100", _grade_color(report.return_quality.value), ""),
        (t("path_risk", lang), f"{overfit_risk:.0f}/100", _risk_color(overfit_risk), ""),
        (_png_label("maxdd", lang), f"{mdd * 100:.0f}%", _CARD_TEXT, _png_label("historical_path", lang)),
        (_png_label("calmar", lang), calmar_text, _CARD_TEXT, _png_label("risk_adjusted_return", lang)),
    ]
    for i, item in enumerate(metrics):
        metric_box([0.045 + i * (metric_w + gap), metric_y, metric_w, metric_h], *item)

    # Equity path + key issues.
    chart_ax = axis_box([0.045, 0.18, 0.565, 0.25], face="#0d131b", edge="#2a3647", radius=0.02)
    chart_ax.text(0.025, 0.91, _png_label("equity", lang), fontsize=10.5,
                  color=_CARD_MUTED, fontweight="bold", va="top", transform=chart_ax.transAxes)
    def draw_chart_legend(items: list[tuple[str, str]]) -> None:
        x = 0.18 if lang == "en" else 0.16
        y = 0.91
        for label, color in items:
            chart_ax.plot([x, x + 0.035], [y - 0.015, y - 0.015],
                          transform=chart_ax.transAxes, color=color, lw=3.2,
                          solid_capstyle="round", clip_on=False)
            chart_ax.text(x + 0.045, y - 0.015, label, transform=chart_ax.transAxes,
                          fontsize=9.2, color=_CARD_TEXT, fontweight="bold",
                          va="center")
            x += 0.20 if lang == "en" else 0.16

    inset = fig.add_axes([0.065, 0.205, 0.525, 0.175], facecolor="#0d131b")
    if bench and bench.get("bnh_curve") is not None and report.judgement != "FLAGGED":
        sc, bc = bench["strat_curve"], bench["bnh_curve"]
        draw_chart_legend([
            (_png_label("strategy", lang), _CARD_GREEN),
            (_png_label("buy_hold", lang), _CARD_AMBER),
        ])
        inset.plot(sc.index, sc.values, color=_CARD_GREEN, lw=2.8)
        inset.plot(bc.index, bc.values, color=_CARD_AMBER, lw=2.0, alpha=0.95)
        if bool((sc.values > 0).all() and (bc.values > 0).all()):
            inset.set_yscale("log")
    else:
        draw_chart_legend([(_png_label("strategy", lang), accent)])
        inset.plot(eq.index, eq.values, color=accent, lw=2.8)
        if bool((eq.values > 0).all()):
            inset.set_yscale("log")
    inset.grid(color="white", alpha=0.08, linewidth=0.8)
    inset.xaxis.set_major_formatter(NullFormatter())
    inset.xaxis.set_minor_formatter(NullFormatter())
    inset.yaxis.set_major_formatter(NullFormatter())
    inset.yaxis.set_minor_formatter(NullFormatter())
    inset.tick_params(left=False, bottom=False, labelleft=False, labelbottom=False)
    for sp in inset.spines.values():
        sp.set_visible(False)

    issues_ax = axis_box([0.635, 0.18, 0.32, 0.25], face="#0d131b", edge="#2a3647", radius=0.02)
    issues_ax.text(0.055, 0.86, _png_label("issues", lang), fontsize=12,
                   color=_CARD_TEXT, fontweight="bold", va="top")
    y = 0.66
    rc_reason = report.meta.get("random_control_unavailable_reason")
    if co["issues"]:
        for issue in co["issues"][:2 if rc_reason else 3]:
            issues_ax.scatter([0.065], [y - 0.01], s=24, color=accent,
                              transform=issues_ax.transAxes, clip_on=False)
            add_wrapped(issues_ax, 0.105, y, compact_issue_text(issue),
                        width=44 if lang == "en" else 20, max_lines=1,
                        fontsize=10.5 if lang == "en" else 10,
                        color=_CARD_TEXT, lineheight=0.12)
            y -= 0.20
    if rc_reason:
        detail = fixed_exposure_detail(report, lang) or (t("random_na", lang) + " — " + unavailable_reason(rc_reason, lang))
        add_wrapped(issues_ax, 0.055, y, detail,
                    width=45 if lang == "en" else 22, max_lines=3 if co["issues"] else 4,
                    fontsize=9.5 if co["issues"] else 10.5, color=_CARD_AMBER, lineheight=0.10)
    elif not co["issues"]:
        issues_ax.scatter([0.065], [y - 0.01], s=24, color=_CARD_GREEN,
                          transform=issues_ax.transAxes, clip_on=False)
        add_wrapped(issues_ax, 0.105, y, _png_label("no_issues", lang),
                    width=44 if lang == "en" else 20, max_lines=2,
                    fontsize=10.5, color=_CARD_TEXT, lineheight=0.12)

    fig.text(0.045, 0.085, t("proxy_scope", lang), fontsize=9.5,
             color=_CARD_FAINT, va="center")
    fig.text(0.68, 0.085, cta or _png_label("audit_report_cta", lang), fontsize=12,
             color=_CARD_GREEN, fontweight="bold", va="center")

    fig.text(0.045, 0.040, method_note(report, lang), fontsize=7.5, color=_CARD_MUTED, va="center")
    fig.text(0.955, 0.020, "core " + report.meta["core_version"], fontsize=7, color=_CARD_FAINT, ha="right")
    fig.savefig(out_path, dpi=100, facecolor=_CARD_BG)
    plt.close(fig)
    return out_path


def render_free_pdf(report, returns: pd.Series, out_path: str, *,
                    bench: Optional[dict] = None, lang: str = "en",
                    triage: Optional[dict] = None) -> str:
    """Render a free diagnostic; trade logs receive one descriptive page."""
    if report.meta.get("descriptive_only"):
        return _render_descriptive_artifact(report, out_path, lang, triage)
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import matplotlib.dates as mdates
        from matplotlib.backends.backend_pdf import PdfPages
        from matplotlib.font_manager import FontProperties
        from matplotlib.patches import FancyBboxPatch
    except ImportError as e:  # pragma: no cover
        raise ImportError("render_free_pdf needs matplotlib: pip install 'qsx-score-free[card]'") from e

    from . import metrics
    from .coaching import coaching as _coaching

    en = {
        "title": "Free strategy diagnostic", "subtitle": "Historical backtest screening",
        "score": "QSX score", "evidence": "Evidence status", "why": "Capability pillars",
        "metrics": "Core metrics", "path": "Equity path", "drawdown": "Drawdown",
        "mc": "Monte Carlo range", "findings": "What needs attention",
        "next": "Recommended next step", "boundary": "What this free report does not test",
        "boundary_body": "Execution costs and slippage, crisis/regime behavior, peer-universe ranking, capacity, and live-deployment readiness require deeper due diligence.",
        "footer": "Free historical screening, not investment advice. quantscopex.com/score",
        "none": "No clear hard failure in the free screening.", "strategy": "Strategy",
        "hold": "Buy & hold", "prob_profit": "Probability of profit", "worst": "Worst 5% MaxDD",
    }
    zh = {
        "title": "免费策略诊断", "subtitle": "历史回测初步筛查", "score": "QSX 评分",
        "evidence": "证据状态", "why": "能力支柱", "metrics": "核心指标",
        "path": "净值路径", "drawdown": "回撤路径", "mc": "蒙特卡洛区间",
        "findings": "需要重点关注", "next": "建议下一步", "boundary": "免费报告未覆盖",
        "boundary_body": "交易成本与滑点、危机与市场环境表现、同类策略排名、容量和实盘放行仍需更深入的尽调。",
        "footer": "免费历史筛查，不构成投资建议。quantscopex.com/zh/score",
        "none": "免费筛查未发现明确硬伤。", "strategy": "策略", "hold": "买入持有",
        "prob_profit": "盈利概率", "worst": "最差 5% 最大回撤",
    }
    ja = {
        "title": "無料戦略診断", "subtitle": "過去バックテストの初期スクリーニング", "score": "QSX スコア",
        "evidence": "証拠ステータス", "why": "評価の柱", "metrics": "主要指標",
        "path": "エクイティ推移", "drawdown": "ドローダウン", "mc": "モンテカルロ範囲",
        "findings": "注意すべき点", "next": "推奨する次のステップ", "boundary": "無料レポートで未検証の項目",
        "boundary_body": "約定コストとスリッページ、危機・市場環境別の挙動、同種戦略内ランキング、キャパシティ、実運用準備度には、より深いデューデリジェンスが必要です。",
        "footer": "無料の過去データ診断。投資助言ではありません。quantscopex.com/score",
        "none": "無料スクリーニングでは明確な重大問題は見つかりませんでした。", "strategy": "戦略",
        "hold": "買い持ち", "prob_profit": "利益確率", "worst": "最悪 5% の最大ドローダウン",
    }
    ko = {
        "title": "무료 전략 진단", "subtitle": "과거 백테스트 1차 선별", "score": "QSX 점수",
        "evidence": "증거 상태", "why": "평가 항목", "metrics": "핵심 지표",
        "path": "에쿼티 경로", "drawdown": "드로다운", "mc": "몬테카를로 범위",
        "findings": "주의가 필요한 항목", "next": "권장 다음 단계", "boundary": "무료 보고서에서 검증하지 않는 항목",
        "boundary_body": "체결 비용과 슬리피지, 위기·시장 국면별 성과, 동종 전략 순위, 수용 규모와 실전 배포 준비도는 더 깊은 실사가 필요합니다.",
        "footer": "무료 과거 데이터 선별이며 투자 조언이 아닙니다. quantscopex.com/score",
        "none": "무료 선별에서 명확한 중대 결함은 발견되지 않았습니다.", "strategy": "전략",
        "hold": "매수 후 보유", "prob_profit": "수익 확률", "worst": "최악 5% 최대 드로다운",
    }
    es = {
        "title": "Diagnóstico gratuito de estrategia", "subtitle": "Evaluación inicial del backtest histórico",
        "score": "Puntuación QSX", "evidence": "Estado de la evidencia", "why": "Pilares de evaluación",
        "metrics": "Métricas principales", "path": "Trayectoria del capital", "drawdown": "Drawdown",
        "mc": "Rango Monte Carlo", "findings": "Aspectos que requieren atención",
        "next": "Siguiente paso recomendado", "boundary": "Lo que no evalúa este informe gratuito",
        "boundary_body": "Los costes de ejecución y el slippage, el comportamiento en crisis y regímenes, el ranking entre estrategias comparables, la capacidad y la preparación para producción requieren un análisis más profundo.",
        "footer": "Evaluación histórica gratuita; no es asesoramiento financiero. quantscopex.com/score",
        "none": "La evaluación gratuita no detectó ningún fallo grave claro.", "strategy": "Estrategia",
        "hold": "Comprar y mantener", "prob_profit": "Probabilidad de beneficio", "worst": "Peor MaxDD del 5%",
    }
    pt = {
        "title": "Diagnóstico gratuito de estratégia", "subtitle": "Triagem inicial do backtest histórico",
        "score": "Pontuação QSX", "evidence": "Status da evidência", "why": "Pilares de avaliação",
        "metrics": "Métricas principais", "path": "Trajetória do patrimônio", "drawdown": "Drawdown",
        "mc": "Faixa de Monte Carlo", "findings": "Pontos que exigem atenção",
        "next": "Próximo passo recomendado", "boundary": "O que este relatório gratuito não testa",
        "boundary_body": "Custos de execução e slippage, comportamento em crises e regimes, ranking entre estratégias comparáveis, capacidade e prontidão para produção exigem uma diligência mais profunda.",
        "footer": "Triagem histórica gratuita; não é recomendação de investimento. quantscopex.com/score",
        "none": "A triagem gratuita não encontrou nenhuma falha grave clara.", "strategy": "Estratégia",
        "hold": "Comprar e manter", "prob_profit": "Probabilidade de lucro", "worst": "Pior MaxDD de 5%",
    }
    copy = {"en": en, "zh": zh, "ja": ja, "ko": ko, "es": es, "pt-BR": pt}.get(lang, en)
    r = returns.dropna().astype(float)
    ppy = float(report.meta.get("ppy") or 252.0)
    eq = metrics.equity_curve(r)
    dd = eq.div(eq.cummax()).sub(1.0)
    mc = metrics.monte_carlo(r, ppy)
    issues = (_coaching(report).get("issues") or [])[:3]
    evidence = report.meta.get("evidence") or {}
    from .triage import next_step as choose_next_step
    next_step = (triage or {}).get("next_step") or choose_next_step(report, lang=lang)
    status_color = _CARD_AMBER if report.grade == "PROVISIONAL" else (
        _CARD_RED if report.judgement == "FLAGGED" else _CARD_GREEN)
    _maybe_cjk_font(plt, *copy.values(), _localized_headline(report, lang), pdf=True)

    def new_page():
        fig = plt.figure(figsize=(8.27, 11.69), facecolor=_CARD_BG)
        canvas = fig.add_axes([0, 0, 1, 1]); canvas.set_axis_off()
        fig.text(0.065, 0.955, "QUANTSCOPEX", color=_CARD_GREEN, fontsize=9.5, fontweight="bold")
        score_tag = {
            "zh": "免费评分", "ja": "無料スコア", "ko": "무료 점수",
            "es": "PUNTUACIÓN GRATIS", "pt-BR": "PONTUAÇÃO GRÁTIS",
        }.get(lang, "FREE SCORE")
        fig.text(0.935, 0.955, score_tag,
                 color=_CARD_FAINT, fontsize=8.5, ha="right")
        note = "\n".join(textwrap.wrap(method_note(report, lang) + " " + t("proxy_scope", lang), width=62 if lang in {"zh", "ja", "ko"} else 110))
        fig.text(0.065, 0.085, note, color=_CARD_MUTED, fontsize=6.5, va="top")
        fig.text(0.065, 0.035, copy["footer"] + " · core " + report.meta["core_version"], color=_CARD_FAINT, fontsize=7.0)
        return fig

    def panel(fig, bounds, *, face=_CARD_PANEL, edge=_CARD_BORDER):
        ax = fig.add_axes(bounds); ax.set_axis_off()
        ax.add_patch(FancyBboxPatch(
            (0, 0), 1, 1, transform=ax.transAxes,
            boxstyle="round,pad=0.012,rounding_size=0.025",
            facecolor=face, edgecolor=edge, linewidth=1.0, clip_on=False,
        ))
        return ax

    def wrap_render_text(ax, value, *, max_width=0.9, fontsize=9.0,
                         fontweight="normal", max_lines=3):
        """Wrap by measured renderer width, not character count.

        A CJK glyph is substantially wider than an ASCII character, so
        ``textwrap`` alone lets Chinese copy escape the PDF panel. Tokenize
        Latin words but keep CJK/punctuation breakable at character boundaries.
        """
        text = str(value or "").strip()
        if not text:
            return ""
        renderer = ax.figure.canvas.get_renderer()
        available = ax.get_window_extent(renderer).width * max_width
        props = FontProperties(size=fontsize, weight=fontweight)

        def text_width(value):
            return renderer.get_text_width_height_descent(value, props, ismath=False)[0]

        tokens = re.findall(r"[A-Za-z0-9][A-Za-z0-9%+/_.,:;!?()\-]*|\s+|.", text)
        closing_punctuation = set("，。；：！？、）》】}］〕〉》」』”’％,.!?:;)%]")
        opening_punctuation = set("（《【{［〔〈《「『“‘(")
        lines = []
        current = ""
        for token in tokens:
            candidate = current + token
            if current and text_width(candidate) > available:
                clean_token = token.strip()
                if clean_token and clean_token[0] in closing_punctuation:
                    current = candidate
                    continue
                if current[-1] in opening_punctuation:
                    opener = current[-1]
                    previous = current[:-1].rstrip()
                    if previous:
                        lines.append(previous)
                    current = opener + token.lstrip()
                else:
                    lines.append(current.rstrip())
                    current = token.lstrip()
            else:
                current = candidate
        if current:
            lines.append(current.rstrip())

        if len(lines) <= max_lines:
            return "\n".join(lines)
        kept = lines[:max_lines]
        tail = kept[-1]
        while tail and text_width(tail + "...") > available:
            tail = tail[:-1]
        kept[-1] = (tail.rstrip() + "...") if tail else "..."
        return "\n".join(kept)

    def metric(ax, x, label, value, note="", value_size=16, label_width=0.42):
        ax.text(x, 0.73, wrap_render_text(ax, label, max_width=label_width,
                                          fontsize=8.2, fontweight="bold", max_lines=2),
                color=_CARD_MUTED, fontsize=8.2, fontweight="bold", va="top")
        ax.text(x, 0.42, value, color=_CARD_TEXT, fontsize=value_size, fontweight="bold", va="top")
        if note:
            ax.text(x, 0.15, note, color=_CARD_FAINT, fontsize=7.2, va="top")

    with PdfPages(out_path) as pdf:
        # Page 1: verdict and evidence.
        fig = new_page()
        fig.text(0.065, 0.89, copy["title"], color=_CARD_TEXT, fontsize=25, fontweight="bold")
        fig.text(0.065, 0.858, copy["subtitle"], color=_CARD_MUTED, fontsize=10)
        score_ax = panel(fig, [0.065, 0.64, 0.87, 0.17])
        score_ax.text(0.04, 0.77, t("historical_path_score", lang), color=_CARD_MUTED, fontsize=9, fontweight="bold")
        score_ax.text(0.04, 0.18, f"{report.display:.1f}", color=status_color, fontsize=48, fontweight="bold")
        score_ax.text(0.23, 0.25, "/ 100", color=_CARD_MUTED, fontsize=13)
        score_ax.text(0.38, 0.70, _png_grade(report.grade, lang),
                      color=status_color, fontsize=14, fontweight="bold")
        score_ax.text(0.38, 0.48, wrap_render_text(
            score_ax, _localized_headline(report, lang), max_width=0.56,
            fontsize=11, max_lines=3),
                      color=_CARD_TEXT, fontsize=11, va="top", linespacing=1.45)
        ev_label = t(f"evidence.{evidence.get('status', 'insufficient')}", lang)
        score_ax.text(0.38, 0.13, f"{copy['evidence']}: {ev_label}", color=_CARD_MUTED, fontsize=8.8)

        pillars_ax = panel(fig, [0.065, 0.315, 0.87, 0.27])
        pillars_ax.text(0.04, 0.88, copy["why"], color=_CARD_TEXT, fontsize=12, fontweight="bold")
        rows = [
            (t("return_quality", lang), report.return_quality.value, _grade_color(report.return_quality.value)),
            (t("path_risk", lang), report.path_risk, _risk_color(report.path_risk)),
            (t("drawdown_control", lang), report.risk.value, _grade_color(report.risk.value)),
        ]
        if report.edge is not None:
            rows.append((t("edge_label", lang), report.edge.value, _grade_color(report.edge.value)))
        for idx, (label, value, color) in enumerate(rows):
            y = 0.70 - idx * 0.17
            pillars_ax.text(0.04, y, label, color=_CARD_MUTED, fontsize=8.5, va="center")
            pillars_ax.plot([0.33, 0.86], [y, y], color="#252b35", lw=7, solid_capstyle="round")
            pillars_ax.plot([0.33, 0.33 + 0.53 * max(0, min(100, value)) / 100], [y, y],
                            color=color, lw=7, solid_capstyle="round")
            pillars_ax.text(0.93, y, f"{value:.0f}", color=_CARD_TEXT, fontsize=9, ha="right", va="center")
        pillars_ax.set_xlim(0, 1); pillars_ax.set_ylim(0, 1)

        meta_ax = panel(fig, [0.065, 0.105, 0.87, 0.15], face=_CARD_PANEL_2)
        start = str(report.meta.get("start") or "")[:10]
        end = str(report.meta.get("end") or "")[:10]
        metric(meta_ax, 0.04, _png_label("period", lang), f"{start}  →  {end}", value_size=11)
        sample_unit = report.meta.get("sample_unit", "bars")
        years_label = {"zh": "年", "ja": "年", "ko": "년", "es": "años", "pt-BR": "anos"}.get(lang, "years")
        metric(meta_ax, 0.55, t("sample", lang),
               f"{report.meta.get('n', len(r))} {t(sample_unit, lang)}",
               f"{float(report.meta.get('span_years') or 0):.2f} {years_label}",
               value_size=12)
        pdf.savefig(fig, facecolor=_CARD_BG); plt.close(fig)

        # Page 2: metrics and paths.
        fig = new_page()
        fig.text(0.065, 0.89, copy["metrics"], color=_CARD_TEXT, fontsize=22, fontweight="bold")
        metrics_ax = panel(fig, [0.065, 0.69, 0.87, 0.14])
        metric_names = {
            "zh": ["年化收益率", "夏普比率", "索提诺比率", "卡玛比率", "最大回撤", "条件风险价值 5%"],
            "ja": ["年率リターン", "シャープ比", "ソルティノ比", "カルマー比", "最大ドローダウン", "条件付きVaR 5%"],
            "ko": ["연환산 수익률", "샤프 비율", "소르티노 비율", "칼마 비율", "최대 드로다운", "조건부 VaR 5%"],
            "es": ["CAGR", "Ratio Sharpe", "Ratio Sortino", "Ratio Calmar", "MaxDD", "CVaR 5%"],
            "pt-BR": ["CAGR", "Índice Sharpe", "Índice Sortino", "Índice Calmar", "MaxDD", "CVaR 5%"],
        }.get(lang, ["CAGR", "Sharpe", "Sortino", "Calmar", "MaxDD", "CVaR 5%"])
        values = list(zip(metric_names, [
            f"{metrics.cagr(r, ppy) * 100:.1f}%",
            f"{metrics.sharpe(r, ppy):.2f}",
            f"{metrics.sortino(r, ppy):.2f}",
            f"{metrics.calmar(r, ppy):.2f}",
            f"{metrics.max_drawdown(eq) * 100:.1f}%",
            f"{metrics.cvar(r, 0.05) * 100:.1f}%",
        ]))
        for idx, (label, value) in enumerate(values):
            metric(metrics_ax, 0.035 + idx * 0.16, label, value, label_width=0.13)

        eq_ax = fig.add_axes([0.10, 0.43, 0.80, 0.20], facecolor=_CARD_PANEL)
        eq_ax.plot(eq.index, eq.values, color=_CARD_GREEN, lw=1.8, label=copy["strategy"])
        if bench:
            eq_ax.plot(bench["bnh_curve"].index, bench["bnh_curve"].values,
                       color=_CARD_AMBER, lw=1.3, label=copy["hold"])
        eq_ax.set_title(copy["path"], color=_CARD_TEXT, fontsize=10, loc="left", pad=10)
        eq_ax.tick_params(colors=_CARD_FAINT, labelsize=6); eq_ax.grid(color="#252b35", alpha=0.7, linewidth=0.5)
        for spine in eq_ax.spines.values(): spine.set_color(_CARD_BORDER)
        eq_ax.legend(frameon=False, labelcolor=_CARD_MUTED, fontsize=7, loc="upper left")

        dd_ax = fig.add_axes([0.10, 0.18, 0.37, 0.18], facecolor=_CARD_PANEL)
        dd_ax.fill_between(dd.index, dd.values * 100, 0, color=_CARD_RED, alpha=0.25)
        dd_ax.plot(dd.index, dd.values * 100, color=_CARD_RED, lw=1.0)
        dd_ax.set_title(copy["drawdown"], color=_CARD_TEXT, fontsize=9, loc="left", pad=8)
        dd_ax.xaxis.set_major_locator(mdates.AutoDateLocator(minticks=3, maxticks=5))
        dd_ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(dd_ax.xaxis.get_major_locator()))
        dd_ax.tick_params(colors=_CARD_FAINT, labelsize=6); dd_ax.grid(color="#252b35", alpha=0.7, linewidth=0.5)
        for spine in dd_ax.spines.values(): spine.set_color(_CARD_BORDER)

        mc_ax = fig.add_axes([0.53, 0.18, 0.37, 0.18], facecolor=_CARD_PANEL)
        if mc:
            x = range(len(mc["band_mid"]))
            mc_ax.fill_between(x, mc["band_lo"], mc["band_hi"], color=_CARD_BLUE, alpha=0.20)
            mc_ax.plot(x, mc["band_mid"], color=_CARD_BLUE, lw=1.2)
            mc_ax.text(0.03, 0.91, f"{t('bootstrap_profit_share', lang)}: {(1 - mc['prob_loss']) * 100:.0f}%",
                       transform=mc_ax.transAxes, color=_CARD_MUTED, fontsize=7.2, va="top")
            mc_ax.text(0.03, 0.80, f"{copy['worst']}: {mc['maxdd_worst5'] * 100:.1f}%",
                       transform=mc_ax.transAxes, color=_CARD_MUTED, fontsize=7.2, va="top")
        else:
            mc_ax.text(0.03, 0.80, "N/A: " + str(metrics.monte_carlo_unavailable_reason(r, ppy) or "unavailable"),
                       transform=mc_ax.transAxes, color=_CARD_MUTED, fontsize=7.2, va="top", wrap=True)
        mc_ax.set_title(copy["mc"], color=_CARD_TEXT, fontsize=9, loc="left", pad=8)
        mc_ax.tick_params(colors=_CARD_FAINT, labelsize=6); mc_ax.grid(color="#252b35", alpha=0.7, linewidth=0.5)
        for spine in mc_ax.spines.values(): spine.set_color(_CARD_BORDER)
        pdf.savefig(fig, facecolor=_CARD_BG); plt.close(fig)

        # Page 3: findings and next action.
        fig = new_page()
        fig.text(0.065, 0.89, copy["findings"], color=_CARD_TEXT, fontsize=22, fontweight="bold")
        findings_ax = panel(fig, [0.065, 0.52, 0.87, 0.31])
        rc_reason = report.meta.get("random_control_unavailable_reason")
        if report.lights.get("static_reference") == "not_beaten" and not issues:
            findings_ax.text(0.045, 0.82, t("comparison.order", lang), color=_CARD_MUTED, fontsize=10, va="top")
            pair = report.edge.raw
            for y, label, strategy, hold in (
                (0.59, metric_names[0], pair["strat_cagr"], pair["bnh_cagr"]),
                (0.35, metric_names[4], pair["strat_mdd"], pair["bnh_mdd"]),
            ):
                findings_ax.text(0.045, y, label, color=_CARD_MUTED, fontsize=10)
                findings_ax.text(0.47, y, f"{strategy:.2%}   /   {hold:.2%}", color=_CARD_TEXT, fontsize=12)
        elif rc_reason and not issues:
            detail = t("random_na", lang) + " — " + unavailable_reason(rc_reason, lang)
            findings_ax.text(0.045, 0.82, wrap_render_text(findings_ax, detail, max_width=0.9,
                             fontsize=11, max_lines=5), color=_CARD_AMBER, fontsize=11, va="top")
        elif not issues:
            findings_ax.text(0.045, 0.82, copy["none"], color=_CARD_GREEN, fontsize=11, fontweight="bold")
            ep = (triage or {}).get("edge_persistence") or {}
            ev = (triage or {}).get("evidence_confidence") or {}
            dep = (triage or {}).get("dependency_lite") or {}
            summaries = [
                (t("edge_persistence", lang), ep.get("label_local") or ep.get("label") or t("unavailable", lang)),
                (t("evidence_confidence", lang), ev.get("level_local") or ev.get("level") or t("unavailable", lang)),
                (t("dependency_lite", lang), dep.get("label_local") or dep.get("label") or t("unavailable", lang)),
            ]
            for idx, (label, value) in enumerate(summaries):
                y = 0.60 - idx * 0.16
                findings_ax.text(0.045, y, label, color=_CARD_MUTED, fontsize=8.5, va="center")
                findings_ax.text(0.42, y, str(value), color=_CARD_TEXT, fontsize=9.5,
                                 fontweight="bold", va="center")
        else:
            y = 0.82
            for idx, issue in enumerate(issues, 1):
                problem, direction = _localized_issue(issue, lang)
                findings_ax.text(0.045, y, str(idx), color=_CARD_GREEN, fontsize=12, fontweight="bold", va="top")
                problem_text = wrap_render_text(findings_ax, problem, max_width=0.84,
                                                fontsize=10.2, fontweight="bold", max_lines=2)
                direction_text = wrap_render_text(findings_ax, direction, max_width=0.84,
                                                  fontsize=8.2, max_lines=3)
                findings_ax.text(0.10, y, problem_text, color=_CARD_TEXT, fontsize=10.2,
                                 fontweight="bold", va="top", linespacing=1.35)
                findings_ax.text(0.10, y - 0.10, direction_text, color=_CARD_MUTED,
                                 fontsize=8.2, va="top", linespacing=1.35)
                problem_lines = problem_text.count("\n") + 1
                direction_lines = direction_text.count("\n") + 1
                y -= max(0.25, 0.07 * problem_lines + 0.055 * direction_lines + 0.08)

        step_ax = panel(fig, [0.065, 0.285, 0.87, 0.17], face="#0c1713", edge="#1d5c46")
        step_ax.text(0.045, 0.75, copy["next"], color=_CARD_GREEN, fontsize=9, fontweight="bold")
        step_ax.text(0.045, 0.53, wrap_render_text(
            step_ax, next_step.get("title") or t("next_step.pro_title", lang),
            max_width=0.90, fontsize=12, fontweight="bold", max_lines=2),
                     color=_CARD_TEXT, fontsize=12, fontweight="bold", va="top")
        step_ax.text(0.045, 0.26, wrap_render_text(
            step_ax, next_step.get("body") or t("next_step.pro_body", lang),
            max_width=0.90, fontsize=8.5, max_lines=4),
                     color=_CARD_MUTED, fontsize=8.5, va="top")

        boundary_ax = panel(fig, [0.065, 0.105, 0.87, 0.12], face=_CARD_PANEL_2)
        boundary_ax.text(0.045, 0.68, copy["boundary"], color=_CARD_MUTED, fontsize=8.5, fontweight="bold")
        boundary_ax.text(0.045, 0.42, wrap_render_text(
            boundary_ax, copy["boundary_body"], max_width=0.90,
            fontsize=8, max_lines=4),
                         color=_CARD_FAINT, fontsize=8, va="top", linespacing=1.35)
        pdf.savefig(fig, facecolor=_CARD_BG); plt.close(fig)

        info = pdf.infodict()
        info["Title"] = {
            "zh": "QuantScopeX 免费策略诊断", "ja": "QuantScopeX 無料戦略診断",
            "ko": "QuantScopeX 무료 전략 진단", "es": "Diagnóstico gratuito de estrategia QuantScopeX",
            "pt-BR": "Diagnóstico gratuito de estratégia QuantScopeX",
        }.get(lang, "QuantScopeX Free Strategy Diagnostic")
        info["Author"] = "QuantScopeX"
        info["Subject"] = {
            "zh": "历史策略筛查", "ja": "過去戦略のスクリーニング", "ko": "과거 전략 선별",
            "es": "Evaluación histórica de estrategias", "pt-BR": "Triagem histórica de estratégias",
        }.get(lang, "Historical strategy screening")
    return out_path
