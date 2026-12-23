"""n8n / CRM webhook payload builder with HMAC-SHA256 signing and bilingual reply."""

from __future__ import annotations

import hashlib
import hmac
import json
from dataclasses import asdict
from typing import Any

from .qualifier import LeadProfile, extract_lead_profile
from .scoring import LeadScore, score_lead
from .valuation import PropertyValuation, evaluate_property


def render_whatsapp_reply(
    profile: LeadProfile,
    valuation: PropertyValuation | None,
    lead_score: LeadScore,
) -> str:
    area = profile.community or ("دبي" if profile.language == "ar" else "Dubai")

    if profile.language == "ar":
        if valuation is None:
            return (
                f"أهلاً بك! يسعدنا مساعدتك في عقارات {area}. "
                "هل يمكنك مشاركة الميزانية التقريبية بالدرهم الإماراتي وطريقة الدفع (كاش أو تمويل)؟"
            )
        visa_note = "مؤهل للإقامة الذهبية (10 سنوات)." if valuation.golden_visa_eligible else "خيار استثماري بعائد إيجاري قوي."
        return (
            f"شكراً لتواصلك بخصوص {area}. "
            f"بميزانية {valuation.price_aed:,} درهم، العائد الصافي المتوقع {valuation.net_yield_pct}% سنوياً "
            f"(~{valuation.estimated_annual_net_rent_aed:,} درهم). {visa_note} "
            f"تصنيف الأولوية: {lead_score.tier}."
        )

    if valuation is None:
        return (
            f"Thanks for reaching out about {area} properties! "
            "Could you share your target budget in AED and whether you prefer cash or mortgage?"
        )

    visa_note = "Eligible for the 10-Year UAE Golden Visa (AED 2M+)." if valuation.golden_visa_eligible else "Strong rental yield profile."
    return (
        f"Great choice looking at {area}. At AED {valuation.price_aed:,}, "
        f"projected net yield is {valuation.net_yield_pct}% (~AED {valuation.estimated_annual_net_rent_aed:,}/yr) "
        f"with DLD fee AED {valuation.dld_fee_aed:,}. {visa_note} "
        f"Our advisor can share floor plans and book a viewing today."
    )


def sign_payload(raw_json: str, secret: str) -> str:
    digest = hmac.new(secret.encode("utf-8"), raw_json.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"sha256={digest}"


def build_n8n_payload(
    sender: str,
    profile: LeadProfile,
    valuation: PropertyValuation | None,
    lead_score: LeadScore,
    webhook_secret: str = "dev-n8n-secret",
) -> dict[str, Any]:
    reply_text = render_whatsapp_reply(profile, valuation, lead_score)
    body = {
        "source": "whatsapp_cloud_api",
        "sender": sender,
        "profile": asdict(profile),
        "valuation": asdict(valuation) if valuation else None,
        "scoring": asdict(lead_score),
        "whatsapp_reply": reply_text,
    }
    canonical = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return {
        "headers": {
            "Content-Type": "application/json",
            "X-Webhook-Signature": sign_payload(canonical, webhook_secret),
        },
        "body": body,
    }


def process_whatsapp_message(
    sender: str,
    message: str,
    webhook_secret: str = "dev-n8n-secret",
) -> dict[str, Any]:
    profile = extract_lead_profile(message)
    valuation = (
        evaluate_property(
            price_aed=profile.budget_aed,
            community=profile.community,
            is_off_plan=(profile.property_type == "off-plan"),
        )
        if profile.budget_aed is not None
        else None
    )
    lead_score = score_lead(profile)
    return build_n8n_payload(sender, profile, valuation, lead_score, webhook_secret=webhook_secret)
