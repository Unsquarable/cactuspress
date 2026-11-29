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

## Supported Email Commands & Notation

Cactus Press (`cactuspress.eu`) has **no native web forms**: the static portal triggers prefilled `mailto:cactuspress.eu@gmail.com` emails via `scripts/mail_templates.py` using the exact notation parsed by `agent.py`.

See [../docs/MAILROOM_EMAIL_TEMPLATES.md](../docs/MAILROOM_EMAIL_TEMPLATES.md) (wire grammar, field specs, and JSON-LD targets) and [../docs/MAILROOM_WORKFLOW.md](../docs/MAILROOM_WORKFLOW.md) (Human-in-the-Loop protocol):

| Command | Purpose | Repo Target |
| :--- | :--- | :--- |
| `[WORK] <Title>` | Scaffold new work + AI Readability QA + Draft PR | `content/works/<slug>/` |
| `[COLLECTION] <Stall>` | Curate a stall with per-entry descriptions | `content/collections/<slug>/` |
| `[SPREAD] <OAI>` | Map external republication URLs & public audience counters | `cactus:spread` in `work.jsonld` |
| `[BLEED] <OAI>` | Record a Bleed Scale rating (`tickled\|scratched\|bled\|impaled`) | `interactionStatistic` & `cactus:edginess` |
| `[ACCIDENT] <OAI>` | Record an *Observation in the Wild* rejection / injury | `cactus:wildObservations` |
| `[CULTIVAR] <OAI>` | Record a wild work bred/grafted into a nursery-grown ornamental cultivar (`[DOMESTICATED]` alias) | `cactus:domesticated` (Cultivars Book) |
| `[CREATURE] <Name>` | Horizon Bestiary creature/device suggestion (3-click Easter egg) | Weekly Editor Digest |
| `[NOTE] <Topic>` | General note or tip to the gardeners | Weekly Editor Digest |
| `[SYNC]` | Sync webserver Human+AI access log stats into a Draft PR | `interactionStatistic` |
| `APPROVE #<pr>` / `EDIT #<pr>` / `SKIP #<pr>` | Allowlisted human editor sign-off gate | GitHub Draft PR merge/amend/close |

### Developer Notes for Extending `agent.py`
- **Divider lines** (`--- ... ---`) are ignored; `Key: Value` lines populate `ParsedCommand.fields` (lowercase keys).
- **Two-tier trust:** Accept `[WORK]`, `[COLLECTION]`, `[SPREAD]`, `[BLEED]`, `[ACCIDENT]`, `[DOMESTICATED]`, `[NOTE]` from any sender into Draft PRs / digests, but require an **allowlisted editor sender** for `[SYNC]` and `APPROVE`/`EDIT`/`SKIP`.
- Keep `agent.py`'s `CMD_RE` in sync with `scripts/mail_templates.py` (tested round-trip against all 7 templates).
