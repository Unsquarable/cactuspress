#!/usr/bin/env python3
"""Tiny zero-dependency GET + OAI micro-feedback collector for Cactus Press.

Designed to run behind Nginx/Caddy on a simple webserver alongside the static portal:
  GET /api/bleed?oai=oai:cactuspress.eu:work/hello-thorns&level=impaled&reader=human&msg=...

Appends validated events to an append-only JSONL log (`data/bleed-events.jsonl`) so
editors (or the standalone Mailroom agent) can sync them into static `work.jsonld`.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "cactus.config.json"
WORKS_DIR = ROOT / "content" / "works"
DEFAULT_LOG = ROOT / "data" / "bleed-events.jsonl"

HUMAN_BOT_RE = re.compile(
    r"(googlebot|bingbot|yandex|baiduspider|duckduckbot|slurp|ahrefs|semrush|curl|wget)",
    re.IGNORECASE,
)


def load_valid_oais() -> set[str]:
    oais: set[str] = set()
    for p in WORKS_DIR.iterdir():
        jp = p / "work.jsonld"
        if p.is_dir() and jp.exists():
            data = json.loads(jp.read_text(encoding="utf-8"))
            if data.get("@id"):
                oais.add(data["@id"])
    return oais


def load_bleed_levels() -> dict[str, str]:
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    return {b["code"]: b["label"] for b in cfg["bleedScale"]}


def make_handler(log_path: Path, valid_oais: set[str], levels: dict[str, str]):
    rate_cache: dict[tuple[str, str], float] = {}

    class BleedHandler(BaseHTTPRequestHandler):
        def _send_json(self, status: int, payload: dict) -> None:
            body = json.dumps(payload, indent=2).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _send_html(self, status: int, title: str, msg: str) -> None:
            body = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"/>
<title>{html.escape(title)} — Cactus Press</title>
<style>body{{background:#F5F0E1;color:#161614;font-family:Georgia,serif;max-width:560px;margin:4rem auto;padding:1.5rem;border:3px solid #161614;box-shadow:6px 6px 0 #161614;}}
a{{color:#C81D25;font-family:monospace;}}</style></head>
<body><h1>{html.escape(title)}</h1><p>{html.escape(msg)}</p>
<p><a href="javascript:history.back()">&larr; Back to Cactus</a></p></body></html>""".encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            if parsed.path != "/api/bleed":
                self._send_json(404, {"error": "Not found. Use GET /api/bleed?oai=...&level=..."})
                return

            qs = parse_qs(parsed.query)
            oai = (qs.get("oai") or [""])[0].strip()
            level = (qs.get("level") or [""])[0].strip().lower()
            reader = (qs.get("reader") or ["human"])[0].strip().lower()
            msg = (qs.get("msg") or [""])[0].strip()[:400]

            if reader not in ("human", "ai"):
                reader = "human"

            ua = self.headers.get("User-Agent", "")
            wants_json = reader == "ai" or "application/json" in self.headers.get("Accept", "")

            if oai not in valid_oais:
                err = f"Unknown OAI identifier: {oai}"
                return self._send_json(400, {"error": err}) if wants_json else self._send_html(400, "Unknown OAI", err)

            if level not in levels:
                err = f"Invalid bleed level '{level}'. Choose one of: {', '.join(levels)}"
                return self._send_json(400, {"error": err}) if wants_json else self._send_html(400, "Invalid Level", err)

            # Protect human buttons from accidental search-engine crawler clicks
            if reader == "human" and HUMAN_BOT_RE.search(ua):
                return self._send_json(202, {"ignored": True, "reason": "crawler-filtered (use reader=ai for AI pings)"})

            # Simple 30-second per-IP/OAI throttle
            ip = self.client_address[0]
            now = time.time()
            key = (ip, oai)
            if now - rate_cache.get(key, 0.0) < 30.0:
                err = "Easy there! Bandage applied—wait 30s before rating this work again."
                return self._send_json(429, {"error": err}) if wants_json else self._send_html(429, "Slow Down", err)
            rate_cache[key] = now

            event = {
                "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "oai": oai,
                "level": level,
                "reader": reader,
                "msg": msg,
            }
            log_path.parent.mkdir(parents=True, exist_ok=True)
            with log_path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(event) + "\n")

            if wants_json:
                self._send_json(200, {"ok": True, "recorded": event})
            else:
                self._send_html(
                    200,
                    f"Recorded: {levels[level]}",
                    f"Thanks for bleeding for {oai}. Your '{levels[level]}' vote will be folded into the static JSON-LD on the next editorial sync.",
                )

        def log_message(self, format: str, *args) -> None:  # noqa: A002
            return

    return BleedHandler


def main() -> int:
    parser = argparse.ArgumentParser(description="Cactus GET + OAI Bleed Feedback Collector")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8787)
    parser.add_argument("--log", type=Path, default=DEFAULT_LOG)
    args = parser.parse_args()

    valid_oais = load_valid_oais()
    levels = load_bleed_levels()
    server = ThreadingHTTPServer((args.host, args.port), make_handler(args.log, valid_oais, levels))
    print(f"Cactus Bleed API listening on http://{args.host}:{args.port}/api/bleed (log: {args.log})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
