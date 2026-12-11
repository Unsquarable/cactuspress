#!/usr/bin/env python3
"""Zero-dependency validator for Cactus static JSON-LD works and collections."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parent))
from cactus_paths import CONTENT_ROOT as ROOT
CONFIG_PATH = ROOT / "cactus.config.json"
WORKS_DIR = ROOT / "content" / "works"
COLLECTIONS_DIR = ROOT / "content" / "collections"
WORLD_DIR = ROOT / "content" / "world"
CHARACTERS_PATH = WORLD_DIR / "characters.json"
CREATURES_PATH = WORLD_DIR / "creatures.json"
LANDSCAPES_PATH = WORLD_DIR / "landscapes.json"

OAI_WORK_RE = re.compile(r"^oai:[a-z0-9.-]+:work/[a-z0-9-]+$")
OAI_COLLECTION_RE = re.compile(r"^oai:[a-z0-9.-]+:collection/[a-z0-9-]+$")
ORCID_RE = re.compile(r"^(?:https?://orcid\.org/)?(\d{4}-\d{4}-\d{4}-\d{3}[\dX])$", re.I)


def is_valid_orcid(value: str) -> bool:
    """Validate ORCID format and ISO 7064 (MOD 11-2) check digit offline."""
    m = ORCID_RE.match(value.strip())
    if not m:
        return False
    digits = m.group(1).replace("-", "").upper()
    total = 0
    for ch in digits[:-1]:
        total = (total + int(ch)) * 2
    rem = total % 11
    res = (12 - rem) % 11
    expected = "X" if res == 10 else str(res)
    return digits[-1] == expected


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def validate() -> list[str]:
    errors: list[str] = []

    if not CONFIG_PATH.exists():
        return [f"Missing config file: {CONFIG_PATH}"]

    config = load_json(CONFIG_PATH)
    oai_prefix = config["publisher"]["oaiPrefix"]
    stage_to_anim = {
        s["stage"]: s["animation"] for s in config.get("spreadGrowthStages", [])
    }
    valid_bleed_codes = {b["code"] for b in config.get("bleedScale", [])}

    work_oais: set[str] = set()
    all_oais: set[str] = set()

    # Validate works
    for work_dir in sorted(p for p in WORKS_DIR.iterdir() if p.is_dir() and not p.name.startswith(".")):
        jsonld_path = work_dir / "work.jsonld"
        manuscript_path = work_dir / "manuscript.md"

        if not jsonld_path.exists():
            errors.append(f"{work_dir.name}: missing work.jsonld")
            continue
        if not manuscript_path.exists():
            errors.append(f"{work_dir.name}: missing manuscript.md")

        work = load_json(jsonld_path)
        oai = work.get("@id", "")

        if not OAI_WORK_RE.match(oai):
            errors.append(f"{jsonld_path}: invalid work OAI '@id': {oai!r}")
        elif not oai.startswith(f"{oai_prefix}:work/"):
            errors.append(
                f"{jsonld_path}: OAI '@id' {oai!r} does not match config prefix {oai_prefix!r}"
            )
        elif oai != f"{oai_prefix}:work/{work_dir.name}":
            errors.append(
                f"{jsonld_path}: OAI slug does not match directory name {work_dir.name!r}"
            )

        if work.get("identifier") != oai:
            errors.append(f"{jsonld_path}: 'identifier' must match '@id'")

        if oai in all_oais:
            errors.append(f"{jsonld_path}: duplicate OAI identifier {oai!r}")
        all_oais.add(oai)
        work_oais.add(oai)

        for field in ("@context", "@type", "name", "description", "author", "datePublished", "license"):
            if not work.get(field):
                errors.append(f"{jsonld_path}: missing required field {field!r}")

        # Validate optional ORCID identifiers on author(s) via ISO 7064 (MOD 11-2) checksum
        raw_authors = work.get("author")
        author_list = raw_authors if isinstance(raw_authors, list) else ([raw_authors] if isinstance(raw_authors, dict) else [])
        for a_idx, a_obj in enumerate(author_list):
            if not isinstance(a_obj, dict):
                continue
            same_as = a_obj.get("sameAs") or a_obj.get("@id") or ""
            same_list = same_as if isinstance(same_as, list) else ([same_as] if isinstance(same_as, str) and same_as.strip() else [])
            for ref in same_list:
                ref_s = str(ref).strip()
                if "orcid.org" in ref_s.lower() or re.match(r"^\d{4}-\d{4}-\d{4}-\d{3}[\dXx]$", ref_s):
                    if not is_valid_orcid(ref_s):
                        errors.append(
                            f"{jsonld_path}: author[{a_idx}] has invalid ORCID checksum or format: {ref_s!r}"
                        )

        ai_ready = work.get("cactus:aiReadiness")
        if not isinstance(ai_ready, dict):
            errors.append(f"{jsonld_path}: missing 'cactus:aiReadiness' object")
        else:
            for field in ("aiWelcome", "rawMarkdownUrl", "toneNotes"):
                if field not in ai_ready:
                    errors.append(f"{jsonld_path}: cactus:aiReadiness missing {field!r}")

        valid_species = set((config.get("speciesRegistry") or {"cactus": {}, "vine": {}}).keys())
        valid_tangle_codes = {t["code"] for t in config.get("tangleScale", [])}
        species_type = str(work.get("cactus:speciesType") or "cactus").strip().lower()
        if species_type not in valid_species:
            errors.append(f"{jsonld_path}: unknown cactus:speciesType {species_type!r} (expected one of {sorted(valid_species)})")

        edginess = work.get("cactus:edginess")
        if edginess:
            dom = edginess.get("dominantLevel")
            if dom not in (valid_bleed_codes | valid_tangle_codes):
                errors.append(f"{jsonld_path}: invalid edginess dominantLevel {dom!r}")

        if species_type == "vine":
            trail = work.get("cactus:vineTrail")
            pub_status = str(work.get("cactus:publicationStatus") or "published").strip().lower()
            valid_tools = {"shears", "red_pen", "topiary_box", "caliper", "rubber_stamp"}
            valid_vessels = {"journal_jar", "handbook_press", "podium_clip", "footnote_box", "lab_notebook"}
            valid_states = {"fresh_snip", "softened_bud", "hidden_root", "bleeding_sap"}
            if not isinstance(trail, list):
                errors.append(f"{jsonld_path}: Vine work must include a 'cactus:vineTrail' list of cuttings")
            else:
                venues: set[str] = set()
                years: set[str] = set()
                for c_idx, cut in enumerate(trail):
                    if not isinstance(cut, dict):
                        errors.append(f"{jsonld_path}: cactus:vineTrail[{c_idx}] must be an object")
                        continue
                    for req_k in ("title", "year", "venue", "whatWasPruned"):
                        if not str(cut.get(req_k) or "").strip():
                            errors.append(f"{jsonld_path}: cactus:vineTrail[{c_idx}] missing required field {req_k!r}")
                    if cut.get("venue"):
                        venues.add(str(cut["venue"]).strip().lower())
                    if cut.get("year"):
                        years.add(str(cut["year"]).strip())
                    ill = cut.get("illustration")
                    if isinstance(ill, dict):
                        if ill.get("tool") and str(ill["tool"]).strip().lower() not in valid_tools:
                            errors.append(f"{jsonld_path}: cactus:vineTrail[{c_idx}].illustration.tool invalid {ill['tool']!r}")
                        if ill.get("vessel") and str(ill["vessel"]).strip().lower() not in valid_vessels:
                            errors.append(f"{jsonld_path}: cactus:vineTrail[{c_idx}].illustration.vessel invalid {ill['vessel']!r}")
                        if ill.get("state") and str(ill["state"]).strip().lower() not in valid_states:
                            errors.append(f"{jsonld_path}: cactus:vineTrail[{c_idx}].illustration.state invalid {ill['state']!r}")
                if pub_status == "published":
                    if len(trail) < 3:
                        errors.append(
                            f"{jsonld_path}: published Vine requires at least 3 cuttings in 'cactus:vineTrail' (found {len(trail)})"
                        )
                    if len(venues) < 2 and len(years) < 2:
                        errors.append(
                            f"{jsonld_path}: published Vine trail must span at least 2 distinct venues or years"
                        )
                    if not work.get("cactus:domesticated") and manuscript_path.exists():
                        ms_body = re.sub(r"^---\n.*?\n---\n", "", manuscript_path.read_text(encoding="utf-8"), flags=re.S)
                        ms_words = len(re.findall(r"\b\w+\b", ms_body))
                        if ms_words < 20:
                            errors.append(
                                f"{jsonld_path}: published Vine must include an original unpublished Introduction in manuscript.md (found only {ms_words} words)"
                            )

        for idx, spread in enumerate(work.get("cactus:spread", [])):
            stage = spread.get("growthStage")
            anim = spread.get("animation")
            if stage not in stage_to_anim:
                errors.append(f"{jsonld_path}: cactus:spread[{idx}] unknown growthStage {stage!r}")
            elif anim != stage_to_anim[stage]:
                errors.append(
                    f"{jsonld_path}: cactus:spread[{idx}] animation {anim!r} does not match "
                    f"growthStage {stage!r} (expected {stage_to_anim[stage]!r})"
                )

        seen_vignettes: set[str] = set()
        for idx, vig in enumerate(work.get("cactus:vignettes", [])):
            vid = vig.get("id", "")
            if not re.match(r"^[a-z0-9-]+$", vid):
                errors.append(f"{jsonld_path}: cactus:vignettes[{idx}] invalid id {vid!r}")
            elif vid in seen_vignettes:
                errors.append(f"{jsonld_path}: duplicate vignette id {vid!r}")
            seen_vignettes.add(vid)
            sentence = vig.get("sceneSentence", "")
            if not sentence or len(sentence) > 160:
                errors.append(
                    f"{jsonld_path}: cactus:vignettes[{idx}] sceneSentence must be 1..160 chars"
                )
            if not vig.get("postText"):
                errors.append(f"{jsonld_path}: cactus:vignettes[{idx}] missing postText")

        valid_incidents = {"stepped_on", "sat_on", "hugged", "dropped_in_lap", "tripped_into"}
        for idx, obs in enumerate(work.get("cactus:wildObservations", [])):
            if obs.get("incidentType") not in valid_incidents:
                errors.append(
                    f"{jsonld_path}: cactus:wildObservations[{idx}] invalid incidentType {obs.get('incidentType')!r}"
                )
            for req in ("venue", "year", "quote"):
                if not obs.get(req):
                    errors.append(f"{jsonld_path}: cactus:wildObservations[{idx}] missing {req!r}")

        dom_info = work.get("cactus:domesticated")
        if dom_info:
            for req in ("acquirer", "year", "badEnding", "newUrl"):
                if not dom_info.get(req):
                    errors.append(f"{jsonld_path}: cactus:domesticated missing {req!r}")

        enc_info = work.get("cactus:editorialEncounter")
        if enc_info:
            for req in ("collectedBy", "tale"):
                if not enc_info.get(req):
                    errors.append(f"{jsonld_path}: cactus:editorialEncounter missing {req!r}")

        hand_info = work.get("cactus:handlingNotes")
        if hand_info:
            for audience in ("forHumans", "forAIs"):
                block = hand_info.get(audience)
                if block is not None and not isinstance(block, dict):
                    errors.append(f"{jsonld_path}: cactus:handlingNotes.{audience} must be an object")

        for idx, rep in enumerate(work.get("cactus:bleedingReports", [])):
            if rep.get("level") not in valid_bleed_codes:
                errors.append(
                    f"{jsonld_path}: cactus:bleedingReports[{idx}] invalid level {rep.get('level')!r}"
                )
            rtype = rep.get("readerType", "human")
            if rtype not in {"human", "ai"}:
                errors.append(
                    f"{jsonld_path}: cactus:bleedingReports[{idx}] invalid readerType {rtype!r}"
                )
            for req in ("reader", "comment"):
                if not rep.get(req):
                    errors.append(f"{jsonld_path}: cactus:bleedingReports[{idx}] missing {req!r}")
            if len(str(rep.get("comment", ""))) > 280:
                errors.append(f"{jsonld_path}: cactus:bleedingReports[{idx}] comment exceeds 280 chars")

    # Validate collections
    for col_dir in sorted(p for p in COLLECTIONS_DIR.iterdir() if p.is_dir() and not p.name.startswith(".")):
        jsonld_path = col_dir / "collection.jsonld"
        if not jsonld_path.exists():
            errors.append(f"{col_dir.name}: missing collection.jsonld")
            continue

        col = load_json(jsonld_path)
        oai = col.get("@id", "")

        if not OAI_COLLECTION_RE.match(oai):
            errors.append(f"{jsonld_path}: invalid collection OAI '@id': {oai!r}")
        elif oai != f"{oai_prefix}:collection/{col_dir.name}":
            errors.append(
                f"{jsonld_path}: OAI slug does not match directory name {col_dir.name!r}"
            )

        if col.get("identifier") != oai:
            errors.append(f"{jsonld_path}: 'identifier' must match '@id'")

        if oai in all_oais:
            errors.append(f"{jsonld_path}: duplicate OAI identifier {oai!r}")
        all_oais.add(oai)

        for field in ("@context", "@type", "name", "about", "description", "keywords"):
            if not col.get(field):
                errors.append(f"{jsonld_path}: missing required field {field!r}")
        if not isinstance(col.get("itemListElement"), list):
            errors.append(f"{jsonld_path}: missing required list field 'itemListElement'")

        for idx, entry in enumerate(col.get("itemListElement", [])):
            ref_oai = entry.get("item", {}).get("@id", "")
            if ref_oai not in work_oais:
                errors.append(
                    f"{jsonld_path}: itemListElement[{idx}] references unknown work OAI {ref_oai!r}"
                )
            if not entry.get("description"):
                errors.append(
                    f"{jsonld_path}: itemListElement[{idx}] missing dedicated per-entry 'description'"
                )

    # Validate visitor characters (dual-view requirement: backViewSvg + topDownSvg)
    if CHARACTERS_PATH.exists():
        char_doc = load_json(CHARACTERS_PATH)
        chars = char_doc.get("characters", [])
        if not isinstance(chars, list) or not chars:
            errors.append(f"{CHARACTERS_PATH}: 'characters' must be a non-empty array")
        seen_cids: set[str] = set()
        for idx, ch in enumerate(chars):
            cid = ch.get("id", "")
            if not re.match(r"^[a-z0-9-]+$", cid):
                errors.append(f"{CHARACTERS_PATH}: characters[{idx}] invalid id {cid!r}")
            elif cid in seen_cids:
                errors.append(f"{CHARACTERS_PATH}: duplicate character id {cid!r}")
            seen_cids.add(cid)
            if not ch.get("name"):
                errors.append(f"{CHARACTERS_PATH}: characters[{idx}] missing 'name'")
            for view_field in ("backViewSvg", "topDownSvg"):
                svg_val = str(ch.get(view_field) or "")
                if "<svg" not in svg_val or "viewBox=" not in svg_val:
                    errors.append(
                        f"{CHARACTERS_PATH}: characters[{idx}] ({cid}) missing valid {view_field!r} (both stall back-view and map top-down SVG are required)"
                    )
                if "<script" in svg_val.lower():
                    errors.append(f"{CHARACTERS_PATH}: characters[{idx}] ({cid}) {view_field!r} must not contain <script>")

    # Validate world mini-creatures & landscape props
    if CREATURES_PATH.exists():
        cdoc = load_json(CREATURES_PATH)
        for idx, cr in enumerate(cdoc.get("creatures", [])):
            cid = cr.get("id", "")
            if not re.match(r"^[a-z0-9-]+$", cid):
                errors.append(f"{CREATURES_PATH}: creatures[{idx}] invalid id {cid!r}")
            if cr.get("habitat") not in {"sea", "sky", "dunes"}:
                errors.append(f"{CREATURES_PATH}: creatures[{idx}] invalid habitat {cr.get('habitat')!r}")
            svg_val = str(cr.get("svg") or "")
            if "<svg" not in svg_val or "viewBox=" not in svg_val or "<script" in svg_val.lower():
                errors.append(f"{CREATURES_PATH}: creatures[{idx}] ({cid}) invalid SVG")

    if LANDSCAPES_PATH.exists():
        ldoc = load_json(LANDSCAPES_PATH)
        for idx, pr in enumerate(ldoc.get("props", [])):
            pid = pr.get("id", "")
            if not re.match(r"^[a-z0-9-]+$", pid):
                errors.append(f"{LANDSCAPES_PATH}: props[{idx}] invalid id {pid!r}")
            svg_val = str(pr.get("svg") or "")
            if "<svg" not in svg_val or "viewBox=" not in svg_val or "<script" in svg_val.lower():
                errors.append(f"{LANDSCAPES_PATH}: props[{idx}] ({pid}) invalid SVG")

    return errors


def main() -> int:
    errors = validate()
    if errors:
        print("Cactus validation FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    work_count = sum(1 for p in WORKS_DIR.iterdir() if p.is_dir() and not p.name.startswith("."))
    col_count = sum(1 for p in COLLECTIONS_DIR.iterdir() if p.is_dir() and not p.name.startswith("."))
    print(f"Cactus validation PASSED ({work_count} work(s), {col_count} collection(s)).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
