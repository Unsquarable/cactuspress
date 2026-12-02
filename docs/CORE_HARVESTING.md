# Listing Cactus Press on CORE (`core.ac.uk`) — Zero Extra Accounts!

Cactus Press is 100% harvestable by **CORE** directly from static **GitHub Pages** (`https://cactuspress.eu`) with **zero external servers, zero Cloudflare accounts, and zero quotas**, using **ResourceSync (ANSI/NISO Z39.99)** + **FAIR Signposting** + **HTML Citation Meta Tags**.

---

## Primary Method: Pure-Static ResourceSync on GitHub Pages (Recommended)

CORE officially supports **ResourceSync** as a first-class harvesting protocol alongside OAI-PMH. Unlike OAI-PMH, ResourceSync requires **no `GET` query parameters** — it is pure static XML served directly by GitHub Pages:

- **Source Description (RFC 5785 entry point)**: `https://cactuspress.eu/.well-known/resourcesync`
- **Capability List**: `https://cactuspress.eu/resourcesync/capabilitylist.xml`
- **Resource List**: `https://cactuspress.eu/resourcesync/resourcelist.xml`
  - Lists every work's full-text **PDF** (`<slug>-print.pdf`), **EPUB 3**, **Landing Page**, and **raw Markdown**, complete with `lastmod` UTC timestamps, `length`, and `sha-256` checksums.
  - Every resource links via `<rs:ln rel="describedby">` to both its standalone **Dublin Core XML** (`oai_dc.xml`) and **Schema.org JSON-LD** (`work.jsonld`), plus `<rs:ln rel="license">` (CC BY 4.0) and `<rs:ln rel="canonical">`.
- **Human-readable overview**: `https://cactuspress.eu/resourcesync/`

In addition, every work landing page (`/oai/work/<slug>/index.html` and `read.html`) includes:
- Highwire Press / Google Scholar / CORE Discovery meta tags (`citation_pdf_url`, `citation_title`, `citation_author`, `citation_publication_date`, `citation_abstract`, etc.)
- Dublin Core HTML meta tags (`DC.title`, `DC.creator`, `DC.identifier`, `DC.rights`, etc.)
- FAIR Signposting `<link>` headers (`rel="cite-as"`, `rel="item" type="application/pdf"`, `rel="describedby"`, `rel="license"`, `rel="author"` with ORCID)

### Step-by-Step: Registering on CORE

1. Wait ~2 minutes after pushing to `main` so GitHub Actions builds the PDFs and deploys to `https://cactuspress.eu`.
2. Verify your live ResourceSync files in a browser:
   - `https://cactuspress.eu/.well-known/resourcesync`
   - `https://cactuspress.eu/resourcesync/resourcelist.xml` (confirm `<loc>...-print.pdf</loc>` is listed with `type="application/pdf"` and `hash="sha-256:..."`).
3. Go to **https://core.ac.uk/about/become-a-data-provider** (or **https://core.ac.uk/services/repository-dashboard**) and submit:
   - **Repository Name**: `Cactus Press`
   - **Homepage URL**: `https://cactuspress.eu`
   - **Harvesting Endpoint (ResourceSync)**: `https://cactuspress.eu/.well-known/resourcesync` (or `https://cactuspress.eu/resourcesync/resourcelist.xml`)
   - **Admin Email**: `cactuspress.eu@gmail.com`

---

## Optional: Static OAI-PMH 2.0 XML Snapshots

Cactus Press also generates static OAI-PMH 2.0 XML files under `https://cactuspress.eu/oai/pmh/` (`Identify.xml`, `ListMetadataFormats.xml`, `ListSets.xml`, `ListIdentifiers.xml`, `ListRecords.xml`).

Because GitHub Pages ignores `?verb=` query strings, if you ever want live OAI-PMH 2.0 query dispatch (e.g. for legacy OAI-only aggregators like BASE), you can optionally place any tiny HTTP router (e.g., a 20-line PHP script or serverless function) in front of those static XML files — completely optional and not required for CORE when using ResourceSync above.
