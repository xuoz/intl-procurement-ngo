#!/usr/bin/env python3
"""QCBS Combined Technical-Financial Score Simulator & Bid/Partner-Bid/No-Bid Calculator.

Zero-dependency CLI helper for international organization tenders (UN RFP, World Bank/MDB QCBS, JICA).
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any


def compute_qcbs(
    tech_score: float,
    price: float,
    lowest_price: float,
    tech_weight: float = 0.80,
    min_tech_threshold: float = 70.0,
) -> dict[str, Any]:
    if price <= 0 or lowest_price <= 0:
        raise ValueError("Prices must be strictly positive.")
    if not (0.0 <= tech_weight <= 1.0):
        raise ValueError("tech_weight must be between 0.0 and 1.0.")

    fin_weight = round(1.0 - tech_weight, 6)
    passed_tech = tech_score >= min_tech_threshold
    effective_lowest = min(price, lowest_price)
    fin_score = 100.0 * (effective_lowest / price) if passed_tech else 0.0
    combined = (tech_weight * tech_score + fin_weight * fin_score) if passed_tech else 0.0

    return {
        "passed_technical_gate": passed_tech,
        "technical_score": round(tech_score, 2),
        "financial_score": round(fin_score, 2),
        "tech_weight": round(tech_weight, 2),
        "fin_weight": round(fin_weight, 2),
        "combined_score": round(combined, 3),
    }


def max_winning_price(
    our_tech: float,
    rival_tech: float,
    rival_price: float,
    tech_weight: float = 0.80,
) -> float | None:
    """Compute maximum price we can bid and still tie/beat rival assuming rival sets lowest_price."""
    fin_weight = 1.0 - tech_weight
    if fin_weight <= 0:
        return None
    rival_combined_if_lowest = tech_weight * rival_tech + fin_weight * 100.0
    needed_fin_contribution = rival_combined_if_lowest - (tech_weight * our_tech)
    if needed_fin_contribution <= 0:
        return float("inf")
    needed_fin_score = needed_fin_contribution / fin_weight
    if needed_fin_score > 100.0:
        # We must undercut rival_price so we become F_min (100 fin pts) and rival gets <100 fin pts
        # If we become F_min = P < rival_price:
        # our_total = wT*our_tech + wF*100
        # rival_total = wT*rival_tech + wF*100*(P / rival_price)
        # Solve our_total >= rival_total for P:
        rhs = (tech_weight * (our_tech - rival_tech) + fin_weight * 100.0) / (fin_weight * 100.0)
        if rhs <= 0:
            return 0.0
        return round(rival_price * rhs, 2)
    return round(rival_price * (100.0 / needed_fin_score), 2)


def evaluate_go_nogo(
    fit_scores: list[int],
    annual_turnover: float | None = None,
    required_turnover: float | None = None,
    mandatory_gaps: int = 0,
    partner_can_close_gaps: bool = False,
) -> dict[str, Any]:
    total_fit = sum(fit_scores)
    max_fit = len(fit_scores) * 5
    turnover_ok = True
    if annual_turnover is not None and required_turnover is not None and required_turnover > 0:
        turnover_ok = annual_turnover >= required_turnover

    reasons: list[str] = []
    if mandatory_gaps > 0 and not partner_can_close_gaps:
        verdict = "NO-BID"
        reasons.append(f"Unclosed mandatory eligibility/TOR gaps ({mandatory_gaps}) with no partner coverage.")
    elif not turnover_ok and not partner_can_close_gaps:
        verdict = "NO-BID"
        reasons.append(
            f"Annual turnover ({annual_turnover:,.0f}) is below mandatory threshold ({required_turnover:,.0f}) without JV partner."
        )
    else:
        ratio = total_fit / max_fit if max_fit else 0.0
        if (mandatory_gaps > 0 or not turnover_ok) and partner_can_close_gaps:
            verdict = "PARTNER-BID" if ratio >= 0.54 else "NO-BID"
            reasons.append("Mandatory/turnover gaps require formal JV or NGO/firm consortium (Teaming Agreement).")
        elif ratio >= 0.74:
            verdict = "BID"
            reasons.append("Strong technical/strategic fit and clean eligibility gates.")
        elif ratio >= 0.54:
            verdict = "PARTNER-BID"
            reasons.append("Moderate fit; strengthen win-rate via local NGO / specialist consortium.")
        else:
            verdict = "NO-BID"
            reasons.append("Low competitive fit score; preserve bid budget or engage upstream first.")

    return {
        "verdict": verdict,
        "fit_score": total_fit,
        "max_fit_score": max_fit,
        "turnover_gate_solo_pass": turnover_ok,
        "mandatory_gaps": mandatory_gaps,
        "partner_can_close_gaps": partner_can_close_gaps,
        "rationale": reasons,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="QCBS Score Simulator & Go/Partner-Go/No-Go Evaluator for UN/MDB/ODA bids."
    )
    parser.add_argument("--tech-score", type=float, required=True, help="Our expected technical score (0-100)")
    parser.add_argument("--price", type=float, required=True, help="Our proposed financial price")
    parser.add_argument("--rival-tech", type=float, default=80.0, help="Benchmark rival technical score (0-100)")
    parser.add_argument("--rival-price", type=float, required=True, help="Benchmark rival / lowest expected price")
    parser.add_argument("--tech-weight", type=float, default=0.80, help="Technical weight (e.g. 0.80 for 80:20, 0.70 for 70:30)")
    parser.add_argument("--min-tech", type=float, default=70.0, help="Minimum technical qualifying score (default: 70)")
    parser.add_argument(
        "--fit-scores",
        type=str,
        default="",
        help="Optional comma-separated 1-5 scores (7 criteria from Template C, e.g. '4,4,3,5,4,3,5')",
    )
    parser.add_argument("--turnover", type=float, default=None, help="Our 3-year average annual turnover")
    parser.add_argument("--required-turnover", type=float, default=None, help="RFP mandatory annual turnover requirement")
    parser.add_argument("--mandatory-gaps", type=int, default=0, help="Count of unfulfilled mandatory requirements solo")
    parser.add_argument("--partner-closes-gaps", action="store_true", help="Set if JV/NGO partner closes mandatory/turnover gaps")
    parser.add_argument("--json", action="store_true", help="Output machine-readable JSON")

    args = parser.parse_args()

    lowest = min(args.price, args.rival_price)
    our_res = compute_qcbs(args.tech_score, args.price, lowest, args.tech_weight, args.min_tech)
    rival_res = compute_qcbs(args.rival_tech, args.rival_price, lowest, args.tech_weight, args.min_tech)
    breakeven_price = max_winning_price(args.tech_score, args.rival_tech, args.rival_price, args.tech_weight)

    result: dict[str, Any] = {
        "our_qcbs": our_res,
        "rival_qcbs": rival_res,
        "margin_vs_rival": round(our_res["combined_score"] - rival_res["combined_score"], 3),
        "max_winning_price_vs_rival": breakeven_price,
    }

    if args.fit_scores.strip():
        scores = [int(x.strip()) for x in args.fit_scores.split(",") if x.strip()]
        result["go_nogo"] = evaluate_go_nogo(
            scores,
            annual_turnover=args.turnover,
            required_turnover=args.required_turnover,
            mandatory_gaps=args.mandatory_gaps,
            partner_can_close_gaps=args.partner_closes_gaps,
        )

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("=== QCBS Simulation Result ===")
        print(
            f"Weights          : Technical {int(round(args.tech_weight*100))}% / Financial {int(round((1-args.tech_weight)*100))}% (Min Tech Gate: {args.min_tech})"
        )
        print(
            f"Our Proposal     : Tech={our_res['technical_score']} | Fin={our_res['financial_score']} | Combined={our_res['combined_score']} (Pass Gate: {our_res['passed_technical_gate']})"
        )
        print(
            f"Rival Benchmark  : Tech={rival_res['technical_score']} | Fin={rival_res['financial_score']} | Combined={rival_res['combined_score']}"
        )
        diff = result["margin_vs_rival"]
        status = "WINNING" if diff > 0 and our_res["passed_technical_gate"] else ("TIE" if diff == 0 else "TRAILING")
        print(f"Net Margin       : {diff:+.3f} pts ({status})")
        if breakeven_price == float("inf"):
            print("Max Winning Price: Unbounded (technical lead alone exceeds rival's max total)")
        elif breakeven_price is not None:
            print(f"Max Winning Price: {breakeven_price:,.2f} (to tie/beat rival at rival_price={args.rival_price:,.2f})")
        if "go_nogo" in result:
            g = result["go_nogo"]
            print("\n=== Bid / Partner-Bid / No-Bid Verdict ===")
            print(f"Verdict          : {g['verdict']} (Fit Score: {g['fit_score']}/{g['max_fit_score']})")
            for r in g["rationale"]:
                print(f"- {r}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
