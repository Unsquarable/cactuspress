# Stalls & Federation

In Cactus Press, works are exhibited on **Market Stalls** curated by individual editors or collectives. Each stall is a self-contained folder (`stall.json` + optional `works/`) that can live **locally inside this repo** or be **hosted remotely** on GitHub, Nextcloud, or any static HTTPS host.

## The Stall Registry (`stalls.json`)

Root [`stalls.json`](../../stalls.json) lists every active stall exhibited at the fair:

```json
{
  "schemaVersion": "1.0",
  "stalls": [
    {
      "id": "2026-0001",
      "name": "Your Stall Name",
      "curator": "Curator Name",
      "contact": "curator@example.org",
      "sourceUrl": "content/stalls/2026-0001/stall.json",
      "mirrorPolicy": "copy-on-build",
      "active": true
    }
  ]
}
```

- **Local stall:** `sourceUrl` points to `content/stalls/<id>/stall.json`.
- **Remote federated stall:** `sourceUrl` points to an `https://...` URL returning `stall.json`. During `python3 scripts/sync_stalls.py`, Cactus mirrors the stall's published works into `content/works/` and generates `content/collections/<id>/collection.jsonld`.

## Per-Stall `mailto:` Routing

When `scripts/build_site.py` renders the portal:
- **Work-specific links** (`[BLEED]`, `[ACCIDENT]`, `[SPREAD]`, `[CULTIVAR]`) automatically address the **owning stall's `contact` email** from `stall.json`.
- **Press-wide links** (`[WORK]`, `[STALL]`, `[CREATURE]`, `[CHARACTER]`, `[NOTE]`) address the **main press email** from `cactus.config.json`.

## Master Editor vs. Stall Curator Controls

In **Cactus Mailroom**:
- **Stall Curators** can assign their works to stalls where their editor email or name matches the stall's `contact` / `curator`.
- **Master Editors** (enabled via **Settings → Master Editor Mode**) unlock press-wide triage (`Press-Wide & Easter Eggs`), inbox forwarding to any stall, and full cross-stall assignment controls.

## Creating a Federated Stall Repository

In **Cactus Mailroom → Scripts & Tools → Federated Stall Repo**, click **Init Stall Repo** to scaffold a standalone git folder with `stall.json`, `works/`, and `README.md`, or export an existing stall manifest for registration in `stalls.json`.
