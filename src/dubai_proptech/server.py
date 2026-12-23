"""Zero-dependency HTTP server exposing POST /webhook/whatsapp for n8n integration."""

from __future__ import annotations

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .webhook import process_whatsapp_message


class WhatsAppWebhookHandler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:  # noqa: N802
        if self.path != "/webhook/whatsapp":
            self.send_error(404, "Not Found")
            return

        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length)
        try:
            payload = json.loads(raw.decode("utf-8"))
            sender = str(payload["from"])
            message = str(payload["message"])
        except (ValueError, KeyError) as exc:
            self.send_response(400)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"error": f"Invalid payload: {exc}"}).encode("utf-8"))
            return

        secret = os.environ.get("N8N_WEBHOOK_SECRET", "dev-n8n-secret")
        result = process_whatsapp_message(sender=sender, message=message, webhook_secret=secret)
        encoded = json.dumps(result, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def log_message(self, format: str, *args: object) -> None:
        return


def main() -> None:
    port = int(os.environ.get("PORT", "8091"))
    server = ThreadingHTTPServer(("127.0.0.1", port), WhatsAppWebhookHandler)
    print(f"Dubai PropTech WhatsApp Agent listening on http://127.0.0.1:{port}/webhook/whatsapp")
    server.serve_forever()


if __name__ == "__main__":
    main()
