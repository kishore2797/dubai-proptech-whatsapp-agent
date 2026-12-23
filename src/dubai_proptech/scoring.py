"""Deterministic investor lead scoring for Dubai real estate teams."""

from __future__ import annotations

from dataclasses import dataclass

from .qualifier import LeadProfile


@dataclass(frozen=True)
class LeadScore:
    score: int
    tier: str
    next_action: str
    reasons: tuple[str, ...]


def score_lead(profile: LeadProfile) -> LeadScore:
    points = 10
    reasons: list[str] = []

    if profile.budget_aed is not None:
        points += 25
        reasons.append("budget_specified")
        if profile.budget_aed >= 2_000_000:
            points += 20
            reasons.append("golden_visa_ticket")
    else:
        reasons.append("missing_budget")

    if profile.payment_method == "cash":
        points += 25
        reasons.append("cash_buyer")
    elif profile.payment_method == "mortgage":
        points += 15
        reasons.append("mortgage_buyer")

    if profile.timeline == "immediate":
        points += 15
        reasons.append("immediate_timeline")
    elif profile.timeline == "1-3_months":
        points += 8
        reasons.append("near_term_timeline")

    if profile.community is not None:
        points += 5
        reasons.append("community_matched")

    bounded = min(points, 100)
    if bounded >= 75:
        tier = "HOT"
        next_action = "assign_senior_closer_and_send_viewing_link"
    elif bounded >= 45:
        tier = "WARM"
        next_action = "send_roi_sheet_and_schedule_discovery_call"
    else:
        tier = "COLD"
        next_action = "qualify_budget_and_payment_method"

    return LeadScore(
        score=bounded,
        tier=tier,
        next_action=next_action,
        reasons=tuple(reasons),
    )
