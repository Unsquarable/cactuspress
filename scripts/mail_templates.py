#!/usr/bin/env python3
"""Human-friendly & Mailroom-parseable `mailto:` email template builders.

Zero native web forms: every feedback, submission, spread, rejection, and
domestication action opens the reader's email client prefilled with the
Cactus Mailroom address (`cactuspress.eu@gmail.com`), a structured `[COMMAND]`
subject line, and clean `Key: Value` lines parseable by both humans and
`mailroom-starter/agent.py`.
"""

from __future__ import annotations

from urllib.parse import quote


def build_mailto(to_email: str, subject: str, body: str) -> str:
    """Builds an RFC 6068 mailto: URI with CRLF line breaks for broad client support."""
    crlf_body = body.replace("\r\n", "\n").replace("\n", "\r\n")
    return f"mailto:{to_email}?subject={quote(subject, safe='')}&body={quote(crlf_body, safe='')}"


def mailto_work(contact: str, oai_prefix: str = "oai:cactuspress.eu", species: str = "cactus") -> str:
    sp = (species or "cactus").strip().lower()
    if sp == "vine":
        subject = "[WORK] [VINE] <Your Full-Picture Synthesis Title>"
        body = (
            "--- CACTUS PRESS WILD VINE SUBMISSION (keep Key: Value lines for the Mailroom) ---\n"
            "Species-Type: vine\n"
            "Title: <Your Full-Picture Synthesis Title>\n"
            "Author: <Your name or pseudonym>\n"
            "Tagline: <One sharp sentence describing the hidden core argument>\n"
            "Keywords: <comma-separated tags>\n"
            "Preferred-Stall: <stall-slug | new>\n"
            "Tangle-Guess: <tendril | entangled | rootbound | canopy>\n"
            "License-Agreed: CC-BY-4.0 + Cactus Handle With Caution Rider (yes)\n"
            f"OAI-Prefix: {oai_prefix}\n"
            "\n"
            "Trail-Of-Cuttings (list your connected papers, chapters, talks, or interventions):\n"
            "- (Year, Venue, paper|chapter|talk|intervention) <Title 1> | <URL or DOI> | Pruned: <What had to be cut or softened>\n"
            "- (Year, Venue, paper|chapter|talk|intervention) <Title 2> | <URL or DOI> | Pruned: <What had to be cut or softened>\n"
            "- (Year, Venue, paper|chapter|talk|intervention) <Title 3> | <URL or DOI> | Pruned: <What had to be cut or softened>\n"
            "\n"
            "Full-Picture-Synthesis & Notes-For-Editors:\n"
            "<Attach your bespoke Full-Picture Synthesis .md/.tex/.docx (plus tone notes for human & AI readers), or paste below>\n"
        )
        return build_mailto(contact, subject, body)

    subject = "[WORK] [CACTUS] <Your Working Title>"
    body = (
        "--- CACTUS PRESS WILD CACTUS SUBMISSION (keep Key: Value lines for the Mailroom) ---\n"
        "Species-Type: cactus\n"
        "Title: <Your working title>\n"
        "Author: <Your name or pseudonym>\n"
        "Tagline: <One sharp sentence describing the piece>\n"
        "Keywords: <comma-separated tags>\n"
        "Preferred-Stall: <stall-slug | new>\n"
        "Edginess-Guess: <tickled | scratched | bled | impaled>\n"
        "Encounter-In-The-Wild: <Rejecting venue, year & 1-line quote>\n"
        "License-Agreed: CC-BY-4.0 + Cactus Handle With Caution Rider (yes)\n"
        f"OAI-Prefix: {oai_prefix}\n"
        "\n"
        "Notes-For-Editors:\n"
        "<Attach your .md, .txt, or .docx manuscript (plus tone notes for human & AI readers), or paste it below this line>\n"
    )
    return build_mailto(contact, subject, body)


def mailto_collection(contact: str, oai_prefix: str = "oai:cactuspress.eu") -> str:
    subject = "[COLLECTION] <Proposed Stall Name>"
    body = (
        "--- CACTUS PRESS STALL PROPOSAL ---\n"
        "Stall-Name: <Short catchy stall title>\n"
        "Curator: <Your name or handle>\n"
        "Description: <1-2 sentences explaining what unites these works>\n"
        "Keywords: <comma-separated tags>\n"
        "\n"
        "Works:\n"
        f"- {oai_prefix}:work/<slug-1> | <Your 1-sentence curatorial note>\n"
        f"- {oai_prefix}:work/<slug-2> | <Your 1-sentence curatorial note>\n"
    )
    return build_mailto(contact, subject, body)


def mailto_spread(contact: str, oai: str = "oai:cactuspress.eu:work/<slug>", work_title: str = "") -> str:
    subject = f"[SPREAD] {oai}"
    title_line = f"Title: {work_title}\n" if work_title else ""
    body = (
        "--- CACTUS PRESS SPREAD REPORT ---\n"
        f"OAI: {oai}\n"
        f"{title_line}"
        "URL: https://<where-you-mirrored-or-shared-it>\n"
        "Audience-Hint: ~<optional count> <reads|downloads|views>\n"
        "Note: <Optional note on where this cactus is growing now>\n"
    )
    return build_mailto(contact, subject, body)


def mailto_bleed(contact: str, oai: str, level_code: str, level_label: str, work_title: str = "") -> str:
    subject = f"[BLEED] {oai}"
    title_line = f"Title: {work_title}\n" if work_title else ""
    body = (
        "--- CACTUS PRESS BLEEDING REPORT (READER ADDENDUM) ---\n"
        f"OAI: {oai}\n"
        f"{title_line}"
        f"Level: {level_code} ({level_label})\n"
        "Reader: human\n"
        "Reader-Name: <Your name, handle, or Anonymous>\n"
        "Comment: <Short comment (max 280 chars) to append to the botanical entry>\n"
    )
    return build_mailto(contact, subject, body)


def mailto_accident(contact: str, oai: str = "oai:cactuspress.eu:work/<slug>", work_title: str = "") -> str:
    subject = f"[ACCIDENT] {oai}"
    title_line = f"Title: {work_title}\n" if work_title else ""
    body = (
        "--- CACTUS PRESS OBSERVATION IN THE WILD ---\n"
        f"OAI: {oai}\n"
        f"{title_line}"
        "Venue: <Journal, press, committee, or reviewer>\n"
        "Year: 2026\n"
        "Incident-Type: <stepped_on | sat_on | hugged | dropped_in_lap | tripped_into>\n"
        "Quote: <Best line from the rejection letter or incident>\n"
        "Field-Note: <Short funny context>\n"
    )
    return build_mailto(contact, subject, body)


def mailto_domesticated(contact: str, oai: str = "oai:cactuspress.eu:work/<slug>", work_title: str = "") -> str:
    subject = f"[CULTIVAR] {oai}"
    title_line = f"Title: {work_title}\n" if work_title else ""
    body = (
        "--- CACTUS PRESS CULTIVAR NOTICE (WILD SPECIMEN BRED INTO ORNAMENTAL PLANT) ---\n"
        f"OAI: {oai}\n"
        f"{title_line}"
        "Nursery-Acquirer: <Name of the proper publisher or corporation>\n"
        "Year: 2026\n"
        "Cultivar-URL: https://<link-to-the-nursery-grown-edition>\n"
        "Cultivar-Note: <Playful botanical news note: e.g. successfully grafted, bred thornless, acclimatised as an ornamental plant>\n"
    )
    return build_mailto(contact, subject, body)


def mailto_note(contact: str) -> str:
    subject = "[NOTE] Hello Cactus Press"
    body = (
        "--- CACTUS PRESS NOTE TO THE GARDENERS ---\n"
        "From: <Your name or handle>\n"
        "Topic: <Tip, idea, bug report, or desert postcard>\n"
        "\n"
        "Message:\n"
        "<Write whatever you'd like to drop in the jar>\n"
    )
    return build_mailto(contact, subject, body)


def mailto_creature(contact: str) -> str:
    subject = "[CREATURE] <Your Proposed Horizon Monster or Device>"
    body = (
        "--- CACTUS PRESS HORIZON BESTIARY SUGGESTION (SECRET EASTER EGG!) ---\n"
        "Creature-Name: <Monster, cryptid, bird, or strange device>\n"
        "Habitat: <sea | sky | dunes>\n"
        "Edginess-Tier: <1 (peaceful) | 2 (weird) | 3 (chaotic) | 4 (eldritch)>\n"
        "Suggested-By: <Your name or handle>\n"
        "\n"
        "Visual-Idea:\n"
        "<Describe how it should look and animate when it appears on the horizon>\n"
    )
    return build_mailto(contact, subject, body)


def mailto_character(contact: str) -> str:
    subject = "[CHARACTER] <Your Proposed Market Visitor>"
    body = (
        "--- CACTUS PRESS VISITOR CHARACTER SUGGESTION (DUAL-VIEW SPEC) ---\n"
        "Character-Name: <Short fun name, e.g. Desert Cyclist, Sleepy Owl, Vintage Robot>\n"
        "Back-View-Look: <Hat, hair, jacket, backpack, scarf, antenna, or prop seen from behind at the stall>\n"
        "Top-Down-Map-Look: <Same character seen from directly above on the bird's-eye Market Map>\n"
        "Greeting-Line: <One short greeting when they step up to the stall>\n"
        "Suggested-By: <Your name or handle>\n"
    )
    return build_mailto(contact, subject, body)
