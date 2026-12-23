import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from dubai_proptech import evaluate_property, extract_lead_profile, process_whatsapp_message, score_lead


class DubaiPropTechTests(unittest.TestCase):
    def test_english_hot_golden_visa_lead(self) -> None:
        msg = "Hi, looking for a 2BR off-plan apartment in Dubai Marina around 2.5M AED cash, buying this month."
        profile = extract_lead_profile(msg)
        self.assertEqual(profile.language, "en")
        self.assertEqual(profile.community, "Dubai Marina")
        self.assertEqual(profile.budget_aed, 2_500_000)
        self.assertEqual(profile.property_type, "off-plan")
        self.assertEqual(profile.payment_method, "cash")
        self.assertEqual(profile.timeline, "immediate")
        self.assertEqual(profile.bedrooms, 2)

        lead_score = score_lead(profile)
        self.assertEqual(lead_score.tier, "HOT")
        self.assertGreaterEqual(lead_score.score, 90)

    def test_arabic_lead_extraction_and_reply(self) -> None:
        msg = "مرحبا، أبحث عن شقة على الخارطة في وسط المدينة بميزانية 2.2 مليون درهم كاش هذا الشهر"
        result = process_whatsapp_message("+971502284286", msg, webhook_secret="test-secret")
        body = result["body"]
        self.assertEqual(body["profile"]["language"], "ar")
        self.assertEqual(body["profile"]["community"], "Downtown Dubai")
        self.assertEqual(body["profile"]["budget_aed"], 2_200_000)
        self.assertTrue(body["valuation"]["golden_visa_eligible"])
        self.assertIn("للإقامة الذهبية", body["whatsapp_reply"])
        self.assertTrue(result["headers"]["X-Webhook-Signature"].startswith("sha256="))

    def test_golden_visa_threshold_and_off_plan_schedule(self) -> None:
        below = evaluate_property(1_950_000, community="JVC", is_off_plan=True)
        self.assertFalse(below.golden_visa_eligible)
        self.assertEqual(below.dld_fee_aed, 78_000)
        self.assertIsNotNone(below.off_plan_schedule)
        assert below.off_plan_schedule is not None
        self.assertEqual(below.off_plan_schedule.booking_10_pct_aed, 195_000)
        self.assertEqual(below.off_plan_schedule.handover_40_pct_aed, 780_000)

        eligible = evaluate_property(2_000_000, community="Business Bay", is_off_plan=False)
        self.assertTrue(eligible.golden_visa_eligible)
        self.assertIsNone(eligible.off_plan_schedule)

    def test_cold_lead_missing_budget(self) -> None:
        result = process_whatsapp_message("+971509999999", "Hello, send me brochure please")
        self.assertIsNone(result["body"]["valuation"])
        self.assertEqual(result["body"]["scoring"]["tier"], "COLD")
        self.assertIn("target budget in AED", result["body"]["whatsapp_reply"])


if __name__ == "__main__":
    unittest.main()
