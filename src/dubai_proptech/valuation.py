"""Dubai property ROI, DLD fee, off-plan payment plan, and Golden Visa calculator."""

from __future__ import annotations

from dataclasses import dataclass

GOLDEN_VISA_THRESHOLD_AED = 2_000_000
DLD_TRANSFER_FEE_RATE = 0.04

COMMUNITY_BASE_YIELD: dict[str, float] = {
    "JVC": 0.078,
    "Business Bay": 0.071,
    "Dubai Marina": 0.068,
    "Dubai Hills": 0.063,
    "Downtown Dubai": 0.059,
    "Palm Jumeirah": 0.056,
}


@dataclass(frozen=True)
class OffPlanSchedule:
    booking_10_pct_aed: int
    dld_4_pct_aed: int
    construction_50_pct_aed: int
    handover_40_pct_aed: int


@dataclass(frozen=True)
class PropertyValuation:
    price_aed: int
    dld_fee_aed: int
    gross_yield_pct: float
    net_yield_pct: float
    estimated_annual_net_rent_aed: int
    golden_visa_eligible: bool
    off_plan_schedule: OffPlanSchedule | None


def evaluate_property(
    price_aed: int,
    community: str | None = None,
    is_off_plan: bool = True,
) -> PropertyValuation:
    if price_aed <= 0:
        raise ValueError("price_aed must be positive")

    gross_rate = COMMUNITY_BASE_YIELD.get(community or "", 0.065)
    # Typical Dubai service charge & management drag (~1.15% of property value)
    net_rate = max(gross_rate - 0.0115, 0.03)
    dld_fee = int(round(price_aed * DLD_TRANSFER_FEE_RATE))
    annual_net_rent = int(round(price_aed * net_rate))

    schedule = (
        OffPlanSchedule(
            booking_10_pct_aed=int(round(price_aed * 0.10)),
            dld_4_pct_aed=dld_fee,
            construction_50_pct_aed=int(round(price_aed * 0.50)),
            handover_40_pct_aed=int(round(price_aed * 0.40)),
        )
        if is_off_plan
        else None
    )

    return PropertyValuation(
        price_aed=price_aed,
        dld_fee_aed=dld_fee,
        gross_yield_pct=round(gross_rate * 100, 2),
        net_yield_pct=round(net_rate * 100, 2),
        estimated_annual_net_rent_aed=annual_net_rent,
        golden_visa_eligible=price_aed >= GOLDEN_VISA_THRESHOLD_AED,
        off_plan_schedule=schedule,
    )
