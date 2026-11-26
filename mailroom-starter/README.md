# Cactus Mailroom (`cactus-mailroom` Starter)

A **standalone local desktop agent** for Cactus Press that watches a dedicated editorial email inbox, runs human-in-the-loop publishing workflows against the `cactus` GitHub repo, maps external republication links & audience counters (`[SPREAD]`), and sends corny reminder emails.

> Designed to be split into its own standalone repository (`cactus-mailroom`) so email credentials, polling schedules, and reminder state stay completely separate from the public `cactus` publishing repo.

## Quick Setup

1. Copy `mailroom.config.example.json` to `mailroom.config.json` and fill in your IMAP/SMTP details, authorized editor email allowlist, and local path to the `cactus` repo.
2. Test parsing an email command locally (dry-run, no network required):
   ```bash
   python3 agent.py --demo-parse
   ```
3. Run a single poll cycle (or schedule every 15 minutes via `cron` / macOS `launchd`):
   ```bash
   python3 agent.py --config mailroom.config.json --once
   ```

## Supported Email Commands

See [../docs/MAILROOM_WORKFLOW.md](../docs/MAILROOM_WORKFLOW.md) for the complete Human-in-the-Loop protocol:
- `[WORK] <Title>` — Scaffold new work + AI Readability QA + Draft PR
- `[COLLECTION] <slug>` — Curate a stall with per-entry descriptions
- `[SPREAD] <work-slug or OAI>` — Map external republication URLs & public audience counters into `cactus:spread`
- `[SYNC]` — Pull Bleed Scale feedback & Human+AI access log stats into a Draft PR
- `APPROVE #<pr>` / `SKIP #<pr>` — Human editor sign-off gate
