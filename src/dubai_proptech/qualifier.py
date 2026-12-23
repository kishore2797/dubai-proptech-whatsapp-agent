"""Bilingual (EN/AR) WhatsApp message parser for Dubai real estate leads."""

from __future__ import annotations

import re
from dataclasses import dataclass

COMMUNITIES: dict[str, tuple[str, ...]] = {
    "Dubai Marina": ("dubai marina", "marina", "دبي مارينا", "مارينا"),
    "Downtown Dubai": ("downtown", "burj khalifa", "وسط المدينة", "داون تاون"),
    "Business Bay": ("business bay", "الخليج التجاري"),
    "Palm Jumeirah": ("palm jumeirah", "the palm", "نخلة جميرا"),
    "JVC": ("jvc", "jumeirah village circle", "قرية جميرا"),
    "Dubai Hills": ("dubai hills", "دبي هيلز"),
}

ARABIC_CHAR_RE = re.compile(r"[\u0600-\u06FF]")
BUDGET_RE = re.compile(
    r"(?:aed|درهم)?\s*(\d+(?:[.,]\d+)?)\s*(m|million|k|مليون|ألف)?\s*(?:aed|درهم)?",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class LeadProfile:
    language: str
    community: str | None
    budget_aed: int | None
    property_type: str
    payment_method: str
    timeline: str
    bedrooms: int | None


def detect_language(text: str) -> str:
    return "ar" if ARABIC_CHAR_RE.search(text) else "en"


def parse_budget_aed(text: str) -> int | None:
    """Extract the largest realistic AED property budget from EN/AR text."""
    candidates: list[int] = []
    for match in BUDGET_RE.finditer(text):
        raw_num = match.group(1).replace(",", "")
        unit = (match.group(2) or "").lower()
        try:
            value = float(raw_num)
        except ValueError:
            continue

        if unit in ("m", "million", "مليون"):
            value *= 1_000_000
        elif unit in ("k", "ألف"):
            value *= 1_000
        elif value < 100_000:
            # Ignore bedroom counts or percentages without scale/currency context.
            continue

        if 200_000 <= value <= 250_000_000:
            candidates.append(int(round(value)))

    return max(candidates) if candidates else None


def extract_lead_profile(message: str) -> LeadProfile:
    lowered = message.lower()
    language = detect_language(message)

    community: str | None = None
    for canonical, aliases in COMMUNITIES.items():
        if any(alias in lowered for alias in aliases):
            community = canonical
            break

    property_type = "off-plan" if any(
        k in lowered for k in ("off-plan", "off plan", "pre-launch", "على الخارطة")
    ) else "ready"

    if any(k in lowered for k in ("cash", "كاش", "نقدا")):
        payment_method = "cash"
    elif any(k in lowered for k in ("mortgage", "finance", "loan", "تمويل", "رهن")):
        payment_method = "mortgage"
    else:
        payment_method = "unknown"

    if any(k in lowered for k in ("this month", "immediate", "asap", "now", "فوري", "هذا الشهر")):
        timeline = "immediate"
    elif any(k in lowered for k in ("quarter", "3 months", "q1", "q2", "q3", "q4", "أشهر")):
        timeline = "1-3_months"
    else:
        timeline = "exploring"

    br_match = re.search(r"\b([1-6])\s*(?:br|bed|bedroom|غرف|غرفة)\b", lowered)
    bedrooms = int(br_match.group(1)) if br_match else None

    return LeadProfile(
        language=language,
        community=community,
        budget_aed=parse_budget_aed(message),
        property_type=property_type,
        payment_method=payment_method,
        timeline=timeline,
        bedrooms=bedrooms,
    )
