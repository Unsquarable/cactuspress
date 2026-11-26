# Cactus Mailroom — Standalone Project & Human-in-the-Loop Workflow

The **Cactus Mailroom** is a **standalone companion project** (separate repository/package) that powers day-to-day publishing for Cactus without requiring a heavy CMS or forcing editors to use Git on the command line.

It runs as one or more **local desktop agents** (on an editor's computer or a small always-on box) watching a dedicated editorial email inbox, preparing GitHub Pull Requests against this `cactus` repository, mapping external republication links & audience counters, and keeping humans firmly in the loop through simple email replies and reminders.

---

## 1. Why Standalone?

| Concern | Cactus Repo (`cactus`) | Cactus Mailroom (`cactus-mailroom`) |
| :--- | :--- | :--- |
| **Role** | Pure source of truth: works, collections, schemas, build & book scripts, static output | Operational bridge: email polling, platform counter adapters, reminder scheduler, GitHub PR automation |
| **Secrets** | None (public/collective editorial repo) | Email credentials (IMAP/SMTP or Gmail OAuth), GitHub token, allowlist of editor emails |
| **Runtime** | Static files + build-time scripts | Lightweight local daemon (`launchd` / `systemd` / cron every 15 min) |
| **Interface** | GitHub PRs + `content/` JSON-LD files | Dedicated email inbox + structured subject commands |

Keeping the Mailroom standalone means the core Cactus repository remains clean, durable, and forkable—even if the Mailroom agent is paused, swapped, or run by a different editor.

---

## 2. Responsibility Split: Local Agent vs. Human Editors

Cactus is **human-driven**, so the local agent **never** merges or publishes silently. Every change passes through a human-in-the-loop checkpoint.

### What the Local Agent Does Autonomously
1. **Polls the dedicated inbox** on a schedule and filters messages against an authorized editor allowlist.
2. **Parses email commands** (`[WORK]`, `[COLLECTION]`, `[SPREAD]`, `[SYNC]`, `[APPROVE]`, `[EDIT]`, `[SKIP]`).
3. **Converts & scaffolds content** (e.g., `.docx` → clean Markdown via Pandoc, mints canonical OAI IDs, runs cover compositing and `scripts/validate.py`).
4. **Runs AI Readability QA** (`cactus ai-review`) and attaches a short comprehension summary to the preview email so editors can verify AI readers will understand the piece.
5. **Inspects external republication links (`[SPREAD]`)** and maps any publicly available **audience counters** (views, downloads, stars, boosts, reads) into normalized growth stages for the web portal's animated Spreading Cactus Cluster.
6. **Opens or updates a Draft GitHub Pull Request** on the `cactus` repo with all generated JSON-LD diffs.
7. **Sends friendly, corny reminder emails** when PRs, missing collection blurbs, or pending feedback/counter syncs sit untouched.

### What Human Editors Own (Human-in-the-Loop)
1. **Editorial voice & curation:** Writing or approving titles, manifesto updates, collection intros, and per-entry descriptions.
2. **AI Comprehension sign-off:** Reading the agent's AI comprehension report and deciding whether headings, alt-text, or irony/tone metadata need tweaking.
3. **Audience counter & animation review:** Confirming or overriding mapped platform counters and growth stages (especially for platforms without public counters, or when an editor wants to nudge a corny animation cue).
4. **Final release gate:** Replying `APPROVE` (with the PR/token ID) before the local agent merges the PR and triggers static site + EPUB/PDF deployment.

---

## 3. End-to-End Workflows

```mermaid
sequenceDiagram
    actor Editor as Human Editor
    participant Inbox as Dedicated Mail Inbox
    participant Agent as Local Mailroom Agent
    participant Platforms as External Platforms (Archive, Zenodo, etc.)
    participant GH as Cactus GitHub Repo
    participant Portal as Static Web Portal

    Editor->>Inbox: Email [SPREAD] oai:cactus.press:work/slug + URL
    Agent->>Inbox: Poll inbox (every 15m)
    Agent->>Platforms: Fetch public metadata & audience counter (if present)
    Agent->>GH: Open Draft PR updating cactus:spread in work.jsonld
    Agent->>Inbox: Reply with PR preview, mapped counter & animation stage
    Note over Agent,Editor: If untouched for 48h, Agent sends a corny reminder poke
    Editor->>Inbox: Reply "APPROVE #42" (or "EDIT #42 growthStage=flowering")
    Agent->>GH: Merge PR #42 & run build pipeline
    GH->>Portal: Deploy static JSON-LD + HTML
    Portal-->>Portal: Resolve cactus:spread into animated Cactus Cluster
```

---

## 4. Email Command Protocol

Editors interact with the Mailroom using plain emails with bracketed subject prefixes:

### A. `[WORK] <Title>` — Submit or Update a Work
- **Attachments:** Manuscript (`.md`, `.txt`, or `.docx`) + optional raw AI cover sketch (`.png`/`.jpg`).
- **Body fields (simple `Key: Value` lines):** `Author`, `Tags`, `Collections`, `ToneNotes`, `License` (defaults to Cactus License).
- **Agent action:** Converts manuscript, mints `oai:<domain>:work/<slug>`, runs validation + AI Readability QA, opens Draft PR, emails back preview + QA summary.

### B. `[COLLECTION] <slug>` — Create or Curate a Collection
- **Body fields:** `Theme`, `Intro`, `Tags`, and bulleted entries (`- <work-slug>: <dedicated description for this collection>`).
- **Agent action:** Updates `content/collections/<slug>/collection.jsonld`, validates all work OAI references, opens Draft PR.

### C. `[SPREAD] <work-slug or OAI>` — Add Republication Links & Map Audience Counters
- **Body:** One or more external URLs where the work was republished, plus optional manual notes or audience counts:
  ```text
  https://archive.org/details/hello-thorns
  https://zenodo.org/records/123456
  https://example.substack.com/p/hello-thorns (audience: ~350 reads)
  ```
- **Agent action:**
  1. Detects platform type from the URL.
  2. Runs the matching **Counter Adapter** (only using documented public APIs/metadata—no CAPTCHA or auth bypass):
     - **Internet Archive:** `downloads` via Archive metadata JSON API
     - **Zenodo:** `views` & `downloads` via Zenodo Records REST API
     - **GitHub:** `stargazers_count` + `forks_count` via GitHub API
     - **Mastodon / Fediverse:** `reblogs_count` + `favourites_count` via public status JSON
     - **Generic Web / Print / Bookstore / Substack:** Fetches page title via OpenGraph/HTML metadata; uses editor-provided `audience` if supplied, otherwise marks `counterSource: "manual"` and `growthStage: "seedling"`.
  3. Maps the audience count into a normalized **`growthStage`** and **`animation`** preset (defined in `cactus.config.json`):
     | Audience Range | `growthStage` | Portal Animation Cue |
     | :--- | :--- | :--- |
     | `0 – 49` (or uncounted) | `seedling` | Gentle sprout sway (`sway-soft`) |
     | `50 – 249` | `pad` | Growing prickly pad pulse (`pad-pulse`) |
     | `250 – 999` | `flowering` | Blooming desert flower pop (`bloom-pop`) |
     | `1000+` | `bleeding-cluster` | Multi-pad cluster with slow crimson drip (`bleed-drip`) |
  4. Adds the entry to `sameAs` and `cactus:spread` in `work.jsonld`, opens a Draft PR, and emails the editor a preview of the mapped counters and resulting animation stage.
- **Periodic Counter Refresh:** Once a week, the local agent re-checks existing `cactus:spread` links with `counterSource: "api"`, bundles any growth-stage changes into a single `[SPREAD-SYNC]` Draft PR, and emails editors for one-reply approval.

### D. `[SYNC]` — Sync Bleed Feedback & Human/AI Reader Stats
- Pulls pending `GET` + OAI Bleed Scale feedback and parsed webserver Human/AI reader counts into a weekly digest email + Draft PR.

### E. Human Replies: `APPROVE`, `EDIT`, `SKIP`
- `APPROVE #<pr>` — Agent merges the PR and triggers static build + deploy.
- `EDIT #<pr> ...` — Editor sends inline tweaks (e.g., `growthStage=flowering`, updated collection note, or alt-text fix); agent amends the PR and replies with updated preview.
- `SKIP #<pr>` — Agent closes the Draft PR and archives the email thread.

---

## 5. Reminder Policy (Corny, Helpful, Never Noisy)

To keep the collective moving without nagging:
- **48 hours after a Draft PR:** *"🌵 Gentle poke: PR #42 ('Hello, Thorns') is sitting in the desert sun. Reply `APPROVE #42` or `SKIP #42`."*
- **Weekly Digest (Mondays):** One summary email listing all open Draft PRs, new Bleed Scale votes, Human + AI reader totals, and any external republication pads that leveled up to a new animation stage.
- **Silence rule:** Max 2 reminders per PR; after that it only appears in the Weekly Digest until a human acts.

---

## 6. Security & Local Agent Hygiene

- **Sender Allowlist + Confirmation:** Only emails from configured editor addresses (verified via SPF/DKIM where available, plus optional shared reply phrase or PGP signature) can trigger `APPROVE`.
- **Least-Privilege GitHub Token:** The local agent's token is scoped only to this repository (branches & PRs); branch protection can optionally require a GitHub-side click for major config changes.
- **Idempotency:** Every processed email Message-ID is recorded in the Mailroom's local SQLite/JSON state so restarts never duplicate PRs or reminders.
