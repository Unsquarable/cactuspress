# Editorial Workflow & Cactus Mailroom

**Cactus Mailroom** (`cactus-mailroom`) is the companion local-first desktop app and zero-OAuth email daemon for Cactus Press editors. It requires **no OAuth app registration**, **no cloud database**, and (when packaged as an Electron app) **no Python installation**.

## Editor Studio Workspace

The Studio UI is organized into three sidebar groups around a single **Active Work** context bar:

### 1. Press & Inbox
- **Works Overview:** Switch between a high-density **Overview Table** and a **Pipeline Board** showing stage, publication status, stall assignment, and progress.
- **Stall & Work Inbox:** Incoming reader emails (`[BLEED]`, `[ACCIDENT]`, `[SPREAD]`, `[CULTIVAR]`, `[WORK]`, and unclassified emails) with attachments saved locally. Master Editors can forward `[WORK]` or unclassified emails to any Stall Curator with `Reply-To` preserved.
- **Press-Wide & Easter Eggs** *(Master Editor only)*: Triage `[CREATURE]`, `[CHARACTER]`, and `[NOTE]` submissions.

### 2. Current Work
- **Work Checklist:** Live badge shows remaining tasks (or `✓` when all done). Clicking any incomplete item jumps straight to the editor and highlights the exact missing fields in crimson/yellow.
- **Work Editor & AI:** Edit title, authors, description, tags, **AI Tone Notes**, **Encounter in the Wild** (with live SVG sketch preview), **Parametric Vignette Composer** (with live 1080×1080 SVG preview), custom cover upload, and manuscript Markdown.
  - Every field includes a clickable **`? Example`** button pulling a real benchmark example (automatically falling back to `demo/` if the catalog is fresh).
  - Download a self-contained **`AI Prompt Bundle (.zip)`** (containing `PROMPT.md`, example metadata, and work context) to paste into any external AI assistant without configuring API keys.
  - **Versioning & Conflict Guard:** Every save stamps `cactus:lastModified` (UTC) + `cactus:revision`, snapshots the previous version into `.versions/`, and warns before overwriting concurrent edits. Optional Auto-Save is available in Settings.
- **Bleeding Reports & Encounters in the Wild:** Inspect and moderate reader-submitted Bleed Scale reports and field encounters.
- **Validate & Publish:**
  - Live sidebar badge: `✓` when the current revision is already published and up to date, `!` when unpublished edits exist since the last build, or `•` for drafts.
  - Scoped **Market Stall Assignment** selector (regular editors see stalls they own; Master Editors see all stalls).
  - Run `validate.py`, `ai_review.py`, and `build.py` directly from the UI.

### 3. Tools & Settings
- **Scripts & Tools:** New Work scaffold, LaTeX-to-Cactus converter, cover/vignette/EPUB generators, and Federated Stall Repo initializer.
- **Client Setup & Settings:** Configure Editor identity, Master Editor mode, Auto-Save, IMAP/SMTP credentials (App Password), GitHub repo details, and **Theme: Auto (OS) | Light | Dark**.

## Email Commands (Human-in-the-Loop)

Editors and readers can interact with the Mailroom via plain email subjects:

| Subject Prefix | Purpose | Routing |
|---|---|---|
| `[WORK]` | New wild specimen submission | Main press inbox (Master triage → forward to Stall) |
| `[STALL]` / `[COLLECTION]` | New stall proposal or curation update | Main press inbox |
| `[BLEED] <OAI>` | Reader Bleed Scale feedback (`tickled`/`scratched`/`bled`/`impaled`) | Owning stall's `contact` email |
| `[ACCIDENT] <OAI>` | New *Encounter in the Wild* report | Owning stall's `contact` email |
| `[SPREAD] <OAI>` | Republication / spread counter link | Owning stall's `contact` email |
| `[CULTIVAR] <OAI>` | Domestication / conventional publisher notice | Owning stall's `contact` email |
| `[CREATURE]` / `[CHARACTER]` / `[NOTE]` | Press-wide worldbuilding & notes | Main press inbox |

Trusted allowlisted editors can reply **`APPROVE #<id>`** or **`SKIP #<id>`** to merge or discard Draft PRs directly from email.
