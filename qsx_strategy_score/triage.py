"""Free due-diligence-lite diagnostics.

These helpers deliberately stop short of the proprietary Pro stack. They answer
"is this strategy worth a deeper audit?" using only the uploaded return path and
safe metadata.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import numpy as np
import pandas as pd

from . import metrics
from .scoring import fixed_exposure_detail
from .i18n import unavailable_reason, t


@dataclass
class TriageDiagnostics:
    edge_persistence: dict
    evidence_confidence: dict
    dependency_lite: dict
    pro_unlock_map: dict
    next_step: dict

    def to_dict(self) -> dict:
        return {
            "edge_persistence": self.edge_persistence,
            "evidence_confidence": self.evidence_confidence,
            "dependency_lite": self.dependency_lite,
            "pro_unlock_map": self.pro_unlock_map,
            "next_step": self.next_step,
        }


def _finite_series(r: pd.Series) -> pd.Series:
    return pd.Series(r).astype(float).replace([np.inf, -np.inf], np.nan).dropna()


def edge_persistence_lite(returns: pd.Series, ppy: float, *, lang: str = "en") -> dict:
    """Compare the recent third of the track record with the earlier sample."""
    r = _finite_series(returns)
    if len(r) < 120:
        return {
            "label": "unavailable",
            "label_local": t("unavailable", lang),
            "score": None,
            "reason": "Need at least 120 observations for a meaningful recent-vs-prior read.",
            "recent_sharpe": None,
            "prior_sharpe": None,
        }
    cut = max(int(len(r) * 0.67), len(r) - max(40, int(len(r) * 0.33)))
    prior = r.iloc[:cut]
    recent = r.iloc[cut:]
    if len(prior) < 60 or len(recent) < 40:
        return {
            "label": "unavailable",
            "label_local": t("unavailable", lang),
            "score": None,
            "reason": "Recent window is too short for a stable read.",
            "recent_sharpe": None,
            "prior_sharpe": None,
        }
    prior_sharpe = metrics.sharpe(prior, ppy)
    recent_sharpe = metrics.sharpe(recent, ppy)
    recent_cagr = metrics.cagr(recent, ppy)
    prior_cagr = metrics.cagr(prior, ppy)
    delta = recent_sharpe - prior_sharpe
    if recent_cagr <= 0 or delta <= -1.0:
        label = "deteriorating"
        score = 35
    elif delta <= -0.35:
        label = "weakening"
        score = 60
    else:
        label = "stable"
        score = 80
    return {
        "label": label,
        "label_local": t(label, lang),
        "score": score,
        "reason": (
            f"Recent Sharpe {recent_sharpe:.2f} vs prior {prior_sharpe:.2f}; "
            f"recent CAGR {recent_cagr * 100:.1f}% vs prior {prior_cagr * 100:.1f}%."
        ),
        "recent_sharpe": round(float(recent_sharpe), 3),
        "prior_sharpe": round(float(prior_sharpe), 3),
        "recent_cagr": round(float(recent_cagr), 4),
        "prior_cagr": round(float(prior_cagr), 4),
    }


def evidence_confidence(returns: pd.Series, meta: Optional[dict] = None, *,
                        benchmark_available: bool = False, lang: str = "en") -> dict:
    meta = dict(meta or {})
    n = int(len(pd.Series(returns).dropna()))
    input_type = str(meta.get("input_type") or "returns")
    span_years = float(meta.get("span_years") or 0.0)
    is_trade_log = input_type == "trade_log" or meta.get("caliber") == "closed_trade"
    points = 0
    reasons = []
    if n >= 500:
        points += 2
        reasons.append("long return path")
    elif n >= 120:
        points += 1
        reasons.append("usable sample")
    else:
        reasons.append("short sample")
    if span_years >= 2.0:
        points += 2
    elif span_years >= 1.0:
        points += 1
    if benchmark_available:
        points += 1
        reasons.append("asset benchmark available")
    if is_trade_log:
        reasons.append("closed-trade path only; intra-trade MTM is not visible")
    else:
        points += 1
        reasons.append("bar-level return/equity path")
    if is_trade_log:
        points = min(points, 2)
    if points >= 5:
        level = "high"
    elif points >= 3:
        level = "medium"
    elif points >= 2:
        level = "limited"
    else:
        level = "low"
    return {
        "level": level,
        "level_local": t(level, lang),
        "score": min(100, points * 18),
        "reason": "; ".join(reasons),
        "input_type": input_type,
        "observations": n,
        "span_years": round(span_years, 2),
        "benchmark_available": bool(benchmark_available),
    }


def trade_dependency_scan(returns: pd.Series, meta: Optional[dict] = None, *,
                          lang: str = "en") -> dict:
    meta = dict(meta or {})
    r = _finite_series(returns)
    is_trade_log = meta.get("caliber") == "closed_trade" or meta.get("input_type") == "trade_log"
    if not is_trade_log:
        return {
            "available": False,
            "type": "returns_dependency_lite",
            "reason": "Trade dependency scan is available for trade logs. For return series, use concentration and edge persistence.",
        }
    pos = r[r > 0].sort_values(ascending=False)
    total_pos = float(pos.sum()) if len(pos) else 0.0
    def positive_share(k: int) -> Optional[float]:
        return float(pos.iloc[:k].sum() / total_pos) if total_pos > 0 else None

    top3 = positive_share(3)
    gross_gain = float(r[r > 0].sum())
    gross_loss = float(abs(r[r < 0].sum()))
    profit_factor = gross_gain / gross_loss if gross_loss > 0 else float("inf")
    label = "unavailable"
    if top3 is not None:
        label = "high" if top3 >= 0.70 else "medium" if top3 >= 0.45 else "low"
    return {
        "available": top3 is not None,
        "type": "trade_dependency_scan",
        "label": label,
        "label_local": t(label, lang),
        "n_trades": int(len(r)),
        "win_rate": round(float((r > 0).mean()), 4) if len(r) else None,
        "profit_factor": round(float(profit_factor), 3) if np.isfinite(profit_factor) else None,
        "top1_positive_pnl_share": positive_share(1),
        "top3_positive_pnl_share": top3,
        "top5_positive_pnl_share": positive_share(5),
        "descriptive_only": True,
        "share_basis": "sum of positive trade percentage returns, not account PnL",
        "reason": (
            t("concentration.none", lang) if top3 is None
            else t("concentration.share", lang, share=f"{top3:.1%}")
        ),
    }


def dependency_lite(returns: pd.Series, meta: Optional[dict] = None,
                    benchmark: Optional[dict] = None, *, lang: str = "en") -> dict:
    trade_scan = trade_dependency_scan(returns, meta, lang=lang)
    if trade_scan["type"] == "trade_dependency_scan":
        return trade_scan
    if benchmark is None or benchmark.get("strat") is None or benchmark.get("bnh") is None:
        return {
            "available": False,
            "type": "returns_dependency_lite",
            "reason": "Add the traded asset K-line to estimate beta/correlation vs hold.",
        }
    joined, reason = metrics.paired_daily_returns(benchmark["strat_curve"], benchmark["bnh_curve"], min_periods=40)
    if reason or joined["asset"].std(ddof=1) == 0:
        return {"available": False, "type": "returns_dependency_lite", "reason": reason or "ZERO_BENCHMARK_VARIANCE"}
    joined = joined.rename(columns={"strat": "strategy", "asset": "hold"})
    corr = float(joined["strategy"].corr(joined["hold"]))
    beta = float(joined["strategy"].cov(joined["hold"]) / joined["hold"].var(ddof=1))
    label = "low" if abs(corr) < 0.25 else "medium" if abs(corr) < 0.55 else "high"
    return {
        "available": True,
        "type": "benchmark_beta_lite",
        "label": label,
        "label_local": t(label, lang),
        "correlation_to_hold": round(corr, 4),
        "beta_to_hold": round(beta, 4),
        "observations": int(len(joined)),
        "reason": f"Correlation to buy & hold is {corr:+.2f}; beta is {beta:+.2f}.",
    }


def pro_unlock_map(meta: Optional[dict] = None, *, dependency_available: bool = False,
                   benchmark_available: bool = False, lang: str = "en") -> dict:
    meta = dict(meta or {})
    is_trade_log = meta.get("caliber") == "closed_trade" or meta.get("input_type") == "trade_log"
    unlocks = [
        {
            "module": "HCRI Home Field",
            "why": "Maps when the strategy historically works or fails across market weather.",
            "requires": "strategy returns plus QuantScopeX Pro regime data",
            "free_status": "preview_only",
        },
        {
            "module": "Exposure X-Ray",
            "why": "Separates real alpha from dressed-up BTC/ETH/liquidity beta.",
            "requires": "daily return/equity path and Pro factor library",
            "free_status": "lite_available" if dependency_available else "locked",
        },
        {
            "module": "Black Swan Database",
            "why": "Checks behavior through named crisis windows, not just generic drawdown.",
            "requires": "dated strategy path and Pro event registry",
            "free_status": "locked",
        },
        {
            "module": "Cost & True MTM",
            "why": "Tests costs, slippage, and intra-trade mark-to-market drawdown.",
            "requires": "trade log plus bar data / execution assumptions",
            "free_status": "locked" if is_trade_log else "partially_visible",
        },
    ]
    return {
        "headline": t("pro_unlocks_short", lang),
        "cta": t("pro_cta", lang),
        "benchmark_available": bool(benchmark_available),
        "modules": unlocks,
    }


def next_step(report, *, lang: str = "en") -> dict:
    """Choose one user action from the score engine's evidence state."""
    evidence = dict(getattr(report, "meta", {}).get("evidence") or {})
    status = evidence.get("status", "insufficient")
    reasons = list(evidence.get("reason_codes") or [])
    if getattr(report, "meta", {}).get("descriptive_only"):
        return dict(route="collect_evidence", reason_codes=reasons,
                    primary_action={"id": "add_account_path", "label": t("upload_account_path", lang)},
                    secondary_action=None, title=t("trade_only_title", lang), body=t("account_path_required", lang))
    rc_reason = report.meta.get("random_control_unavailable_reason")
    detail = fixed_exposure_detail(report, lang)
    if detail:
        return dict(route="collect_evidence", reason_codes=reasons,
                    primary_action={"id": "review_comparison_limits", "label": t("static.title", lang)},
                    secondary_action=None, title=t("static.title", lang),
                    body=detail)
    if status != "qualified" and evidence.get("benchmark_available") and rc_reason:
        return dict(route="collect_evidence", reason_codes=reasons,
                    primary_action={"id": "review_comparison_limits", "label": t("review_comparison_limits", lang)},
                    secondary_action=None, title=t("random_na", lang),
                    body=unavailable_reason(rc_reason, lang) + " " + t("proxy_scope", lang))
    if status != "qualified":
        return {
            "route": "collect_evidence",
            "reason_codes": reasons,
            "primary_action": {"id": "add_benchmark", "label": t("next_step.collect_evidence", lang)},
            "secondary_action": None,
            "title": t("next_step.collect_evidence_title", lang),
            "body": t("next_step.collect_evidence_body", lang),
        }

    mdd = abs(float(getattr(report, "risk", None).raw.get("mdd", 0.0)))
    if mdd >= 0.25 or float(getattr(report, "risk", None).value or 0.0) < 80:
        return {
            "route": "overlay",
            "reason_codes": ["RISK_PATH_NEEDS_REVIEW"],
            "primary_action": {"id": "open_overlay", "label": t("next_step.overlay", lang)},
            "secondary_action": {"id": "open_pro", "label": t("next_step.pro", lang)},
            "title": t("next_step.overlay_title", lang),
            "body": t("next_step.overlay_body", lang),
        }

    return {
        "route": "pro",
        "reason_codes": ["FREE_SCREENING_COMPLETE"],
        "primary_action": {"id": "open_pro", "label": t("next_step.pro", lang)},
        "secondary_action": {"id": "open_overlay", "label": t("next_step.overlay", lang)},
        "title": t("next_step.pro_title", lang),
        "body": t("next_step.pro_body", lang),
    }


def build_triage_diagnostics(returns: pd.Series, report, meta: Optional[dict] = None,
                             benchmark: Optional[dict] = None, *, lang: str = "en") -> TriageDiagnostics:
    meta = dict(meta or {})
    if report.meta.get("descriptive_only"):
        meta.update(caliber="closed_trade", input_type="trade_log")
    ppy = float((meta or {}).get("ppy") or getattr(report, "meta", {}).get("ppy") or 252.0)
    dep = dependency_lite(returns, meta, benchmark, lang=lang)
    ev = evidence_confidence(returns, meta, benchmark_available=benchmark is not None, lang=lang)
    if report.meta.get("descriptive_only"):
        ep = dict(label="unavailable", label_local=t("unavailable", lang), score=None,
                  reason=t("account_path_required", lang))
    else:
        ep = edge_persistence_lite(returns, ppy, lang=lang)
    unlocks = pro_unlock_map(
        meta,
        dependency_available=bool(dep.get("available")),
        benchmark_available=benchmark is not None,
        lang=lang,
    )
    return TriageDiagnostics(ep, ev, dep, unlocks, next_step(report, lang=lang))
