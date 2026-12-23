# Dubai PropTech WhatsApp AI Agent

Bilingual (**English / Arabic**) WhatsApp investor qualification agent, AED ROI & Golden Visa calculator, and **n8n / CRM** webhook router for Dubai real estate developers and brokerages.

## Architecture

```
WhatsApp Cloud API / Twilio
          │
          ▼
  ┌───────────────────┐
  │ Bilingual Parser  │  EN + AR intent, area, AED budget, timeline
  └─────────┬─────────┘
            ▼
  ┌───────────────────┐
  │ Valuation & Visa  │  Gross/Net Yield, DLD 4% fee, Golden Visa (AED 2M+)
  └─────────┬─────────┘
            ▼
  ┌───────────────────┐
  │ Lead Scorer       │  0-100 score -> HOT / WARM / COLD + next action
  └─────────┬─────────┘
            ▼
  ┌───────────────────┐
  │ n8n / CRM Webhook │  Signed HMAC-SHA256 JSON payload + bilingual reply
  └───────────────────┘
```

## Features

- **Bilingual EN/AR Extraction:** Parses Dubai communities (`Dubai Marina`, `Downtown Dubai`, `Business Bay`, `Palm Jumeirah`, `JVC`, `Dubai Hills`), AED budgets (`2.5M AED`, `750k`, `2.5 مليون درهم`), cash vs. mortgage intent, and purchase timelines.
- **Dubai Domain Math:** Computes 4% DLD transfer fee, Gross/Net rental yield, off-plan payment milestones (Booking / Construction / Handover), and **UAE 10-Year Golden Visa eligibility** (`>= AED 2,000,000`).
- **Deterministic Lead Scoring:** Scores investors `0–100` (`HOT`, `WARM`, `COLD`) so sales closers prioritize cash-ready or pre-approved Golden Visa buyers.
- **n8n / Make / HubSpot Webhook:** Emits a structured JSON payload signed with `X-Webhook-Signature` (`HMAC-SHA256`).
- **Zero External Dependencies:** Pure Python 3 standard library (`http.server`, `hmac`, `unittest`).

## Quick Start

```bash
# Run the test suite
python3 -m unittest discover -s tests -v

# Start the local webhook server (default port 8091)
PYTHONPATH=src python3 -m dubai_proptech.server
```

Example request to `POST /webhook/whatsapp`:

```json
{
  "from": "+971501234567",
  "message": "Hi, looking for a 2BR off-plan apartment in Dubai Marina around 2.4M AED cash, buying this month."
}
```
