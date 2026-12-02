# Listing Cactus Press on CORE (`core.ac.uk`) for OAI-PMH Harvesting

Cactus Press automatically builds a complete **OAI-PMH 2.0** (`oai_dc`) repository on every deploy under `/oai/pmh/`:

- `https://cactuspress.eu/oai/pmh/` — Human-readable endpoint index
- `https://cactuspress.eu/oai/pmh/Identify.xml` — Repository identity, admin email, and OAI identifier scheme
- `https://cactuspress.eu/oai/pmh/ListMetadataFormats.xml` — `oai_dc` schema declaration
- `https://cactuspress.eu/oai/pmh/ListSets.xml` — Market Stalls (`stall:<slug>`), `wild`, and `cultivars`
- `https://cactuspress.eu/oai/pmh/ListIdentifiers.xml` — All OAI headers & datestamps
- `https://cactuspress.eu/oai/pmh/ListRecords.xml` — Full Dublin Core records, including direct full-text PDF URLs (`https://cactuspress.eu/oai/work/<slug>/<slug>-print.pdf`) so CORE can harvest and index full text

---

## Important Note About Static GitHub Pages & `?verb=` Query Strings

Standard OAI-PMH 2.0 harvesters (including CORE's validator) call a single base URL with query parameters, such as:

```text
https://cactuspress.eu/oai/pmh?verb=Identify
https://cactuspress.eu/oai/pmh?verb=ListMetadataFormats
https://cactuspress.eu/oai/pmh?verb=ListSets
https://cactuspress.eu/oai/pmh?verb=ListIdentifiers&metadataPrefix=oai_dc
https://cactuspress.eu/oai/pmh?verb=ListRecords&metadataPrefix=oai_dc
```

Because **GitHub Pages** serves static files and ignores query strings, you should put a tiny free **Cloudflare Worker** (100,000 free requests/day) in front of the static XML files — either on a free `*.workers.dev` URL (e.g. `https://cactus-oai.your-handle.workers.dev/oai/pmh`) or routed on `cactuspress.eu/oai/pmh*` if DNS is on Cloudflare.

### Ready-to-Paste Cloudflare Worker (`oai-pmh-router.js`)

```javascript
const STATIC_ORIGIN = "https://cactuspress.eu/oai/pmh";

const VERB_MAP = {
  Identify: "Identify.xml",
  ListMetadataFormats: "ListMetadataFormats.xml",
  ListSets: "ListSets.xml",
  ListIdentifiers: "ListIdentifiers.xml",
  ListRecords: "ListRecords.xml",
};

export default {
  async fetch(request) {
    const url = new URL(request.url);
    const verb = url.searchParams.get("verb");

    if (!verb) {
      return fetch(`${STATIC_ORIGIN}/index.html`);
    }

    // Handle GetRecord by filtering ListRecords.xml on the fly
    if (verb === "GetRecord") {
      const id = url.searchParams.get("identifier") || "";
      const res = await fetch(`${STATIC_ORIGIN}/ListRecords.xml`);
      const xml = await res.text();
      const escapedId = id.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
      const m = xml.match(new RegExp(`<record>[\\s\\S]*?<identifier>${escapedId}<\\/identifier>[\\s\\S]*?<\\/record>`));
      const now = new Date().toISOString().replace(/\.\d+Z$/, "Z");
      const body = m
        ? `<?xml version="1.0" encoding="UTF-8"?>\n<OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/"><responseDate>${now}</responseDate><request verb="GetRecord" identifier="${id}" metadataPrefix="oai_dc">${url.origin}${url.pathname}</request><GetRecord>${m[0]}</GetRecord></OAI-PMH>`
        : `<?xml version="1.0" encoding="UTF-8"?>\n<OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/"><responseDate>${now}</responseDate><request>${url.origin}${url.pathname}</request><error code="idDoesNotExist">Unknown identifier</error></OAI-PMH>`;
      return new Response(body, { headers: { "content-type": "application/xml; charset=utf-8" } });
    }

    const file = VERB_MAP[verb];
    if (!file) {
      const now = new Date().toISOString().replace(/\.\d+Z$/, "Z");
      return new Response(
        `<?xml version="1.0" encoding="UTF-8"?>\n<OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/"><responseDate>${now}</responseDate><request>${url.origin}${url.pathname}</request><error code="badVerb">Unsupported OAI-PMH verb</error></OAI-PMH>`,
        { headers: { "content-type": "application/xml; charset=utf-8" } }
      );
    }

    const upstream = await fetch(`${STATIC_ORIGIN}/${file}`);
    return new Response(upstream.body, {
      status: upstream.status,
      headers: {
        "content-type": "application/xml; charset=utf-8",
        "cache-control": "public, max-age=3600",
      },
    });
  },
};
```

---

## Step-by-Step: Registering Cactus Press on CORE

1. **Verify your live OAI-PMH endpoint** (after deploying the Cloudflare Worker above):
   - Open `<your-oai-base-url>?verb=Identify` and confirm valid XML is returned.
   - Open `<your-oai-base-url>?verb=ListRecords&metadataPrefix=oai_dc` and confirm every work lists its `https://cactuspress.eu/oai/work/<slug>/<slug>-print.pdf` identifier.
2. **Optional — Validate with OAI-PMH Validator**:
   - Run your base URL through `https://oval.base-search.net/` (BASE OAI-PMH validator) to verify zero XML/schema warnings.
3. **Register on CORE**:
   - Go to **https://core.ac.uk/services/repository-dashboard** (or **https://core.ac.uk/about/become-a-data-provider**) and click **Become a Data Provider / Register Repository**.
   - Enter:
     - **Repository Name**: `Cactus Press`
     - **Homepage URL**: `https://cactuspress.eu`
     - **OAI-PMH Base URL**: `<your-oai-base-url>` (e.g. `https://cactuspress.eu/oai/pmh` or your Worker URL)
     - **Admin Email**: `cactuspress.eu@gmail.com`
     - **Metadata Format**: `oai_dc`
4. **Bonus Indexing (Same Endpoint!)**:
   - You can register the exact same OAI-PMH base URL with **BASE** (`base-search.net`) and **OpenAIRE** (`provide.openaire.eu`) for additional academic discovery.
