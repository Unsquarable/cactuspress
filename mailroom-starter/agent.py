#!/usr/bin/env python3
"""Standalone Cactus Mailroom Local Desktop Agent (Zero-Dependency Starter).

Parses structured editorial emails (`[WORK]`, `[COLLECTION]`, `[SPREAD]`, `[SYNC]`,
`APPROVE #PR`, `SKIP #PR`), detects external platform links & audience hints,
invokes `cactus_cli.py` in the local Cactus repo, and drafts corny reminder emails.
"""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlparse

CMD_RE = re.compile(
    r"^\s*(?:re:\s*)?\[(WORK|COLLECTION|SPREAD|BLEED|ACCIDENT|CULTIVAR|DOMESTICATED|NOTE|CREATURE|CHARACTER|SYNC)\]\s*(.+?)\s*$",
    re.IGNORECASE,
)
REPLY_RE = re.compile(r"^\s*(APPROVE|SKIP|EDIT)\s+#(\d+)(.*)$", re.IGNORECASE)
URL_LINE_RE = re.compile(r"(https?://\S+)(?:\s*\((?:audience:\s*)?~?(\d+)\s*([a-zA-Z]+)?\))?", re.IGNORECASE)


@dataclass
class ParsedCommand:
    kind: str
    target: str
    fields: dict[str, str] = field(default_factory=dict)
    spread_links: list[dict] = field(default_factory=list)
    pr_number: int | None = None
    note: str = ""


def detect_platform(url: str) -> tuple[str, str]:
    host = (urlparse(url).hostname or "").lower()
    if "archive.org" in host:
        return "Internet Archive", "downloads"
    if "zenodo.org" in host:
        return "Zenodo", "views"
    if "github.com" in host:
        return "GitHub", "stars"
    if "substack.com" in host:
        return "Substack", "reads"
    if "mastodon" in host or "fosstodon" in host:
        return "Mastodon", "boosts"
    return host.replace("www.", "") or "External Web", "reads"


def parse_email(subject: str, body: str) -> ParsedCommand | None:
    """Parses an editorial email subject + body into an actionable Mailroom command."""
    m_reply = REPLY_RE.match(subject.strip()) or REPLY_RE.match(body.strip().splitlines()[0] if body.strip() else "")
    if m_reply:
        return ParsedCommand(
            kind=m_reply.group(1).upper(),
            target=f"PR #{m_reply.group(2)}",
            pr_number=int(m_reply.group(2)),
            note=m_reply.group(3).strip(),
        )

    m_cmd = CMD_RE.match(subject)
    if not m_cmd:
        return None

    kind = m_cmd.group(1).upper()
    target = m_cmd.group(2).strip()
    fields: dict[str, str] = {}
    spread_links: list[dict] = []

    for raw_line in body.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("---"):
            continue
        m_url = URL_LINE_RE.search(line)
        if kind == "SPREAD" and m_url:
            url = m_url.group(1).rstrip(".,)")
            platform, default_metric = detect_platform(url)
            audience = int(m_url.group(2)) if m_url.group(2) else 0
            metric = m_url.group(3) or default_metric
            spread_links.append(
                {
                    "platform": platform,
                    "url": url,
                    "audience": audience,
                    "metric": metric,
                    "source": "manual" if m_url.group(2) else "api",
                }
            )
            continue
        if ":" in line and not line.startswith("-"):
            k, v = line.split(":", 1)
            fields[k.strip().lower()] = v.strip()

    return ParsedCommand(kind=kind, target=target, fields=fields, spread_links=spread_links)


def format_reminder_email(pr_number: int, title: str, hours_waiting: int) -> tuple[str, str]:
    subject = f"[REMINDER] Cactus PR #{pr_number} waiting in the sun ({title})"
    body = (
        f"Gentle poke from the Cactus Mailroom!\n\n"
        f"Draft PR #{pr_number} ('{title}') has been sitting in the desert sun for {hours_waiting} hours.\n"
        f"Reply 'APPROVE #{pr_number}' to publish, or 'SKIP #{pr_number}' to archive it.\n\n"
        f"— Your local Cactus Mailroom Agent"
    )
    return subject, body


def demo_parse() -> int:
    sample_subject = "[SPREAD] oai:cactuspress.eu:work/hello-thorns"
    sample_body = """
    https://archive.org/details/hello-thorns-pilot (audience: ~312 downloads)
    https://zenodo.org/records/000000
    """
    parsed = parse_email(sample_subject, sample_body)
    print("Parsed [SPREAD] command:")
    print(json.dumps(parsed.__dict__, indent=2))
    subj, msg = format_reminder_email(42, "Hello, Thorns", 48)
    print("\nSample Reminder Email:")
    print(f"Subject: {subj}\n{msg}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Cactus Mailroom Local Desktop Agent")
    parser.add_argument("--config", type=Path, default=None, help="Path to mailroom.config.json")
    parser.add_argument("--once", action="store_true", help="Run a single inbox poll cycle")
    parser.add_argument("--demo-parse", action="store_true", help="Run offline command & reminder parser demo")
    args = parser.parse_args()

    if args.demo_parse:
        return demo_parse()

    if not args.config or not args.config.exists():
        print("Provide --config mailroom.config.json (see mailroom.config.example.json) or run --demo-parse.")
        return 1

    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    print(f"Loaded Mailroom config for repo: {cfg['cactusRepoPath']} (ready for IMAP/SMTP poll wiring).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
