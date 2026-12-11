"""Tests for Editor CLI (`cactus_cli.py`), Book Builder (`build_books.py`), LaTeX converter & AI Review."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import build_books
import latex_to_cactus


SAMPLE_MANUSCRIPT_MD = """---
oai: oai:cactuspress.eu:work/2026-rich
title: "Rich Academic Manuscript"
---

# Opening Section {#sec-1}

Here is a paragraph with *italics*, **bold**, `inline code`, inline math $E = mc^2$, a footnote[^fn1],
and a Pandoc citation [@antonini2026; see also @brooker2025].

## Data Table & Code {#sec-2}

| Species | Thorns | Verdict |
| --- | --- | --- |
| Wild Cactus | 4 | Handle with gloves |
| Wild Vine | 3 | Follow the cuttings |

```python
print("hello cactus")
```

$$
\\sum_{i=1}^{n} x_i = 42
$$

> A sharp blockquote from Reviewer #2.

[^fn1]: This is an explanatory footnote.

---
references:
  - id: antonini2026
    author:
      - family: Antonini
        given: Alessio
    issued:
      year: 2026
    title: Hypertext as Social Artefact
    container-title: Cactus Press
    DOI: 10.1234/cactus.2026
  - id: brooker2025
    author:
      - family: Brooker
        given: Sam
    issued:
      year: 2025
    title: Prickly Arguments
    publisher: Desert Press
---
"""


class TestConvertersAndCLI(unittest.TestCase):
    def test_manuscript_xhtml_parser_csl_citations_tables_math_footnotes(self) -> None:
        xhtml, toc, has_refs, has_fns = build_books.parse_manuscript_xhtml(SAMPLE_MANUSCRIPT_MD)
        self.assertTrue(has_refs)
        self.assertTrue(has_fns)
        self.assertGreaterEqual(len(toc), 2)
        self.assertIn('id="sec-1"', xhtml)
        self.assertIn('id="sec-2"', xhtml)
        self.assertIn('href="#ref-antonini2026"', xhtml)
        self.assertIn("Antonini, 2026", xhtml)
        self.assertIn('id="ref-antonini2026"', xhtml)
        self.assertIn("https://doi.org/10.1234/cactus.2026", xhtml)
        self.assertIn('class="data-table"', xhtml)
        self.assertIn('class="code-block"', xhtml)
        self.assertIn('class="math-block"', xhtml)
        self.assertIn('id="fn-fn1"', xhtml)
        # Ensure output is well-formed XHTML fragment
        ET.fromstring(f"<article>{xhtml}</article>")

    def test_latex_to_markdown_conversion(self) -> None:
        tex = r"""
        \title{Thorny LaTeX Essay}
        \author{Ada Lovelace}
        \begin{document}
        \begin{abstract}
        A crisp abstract about engines.
        \end{abstract}
        \section{First Section}
        Some \textbf{bold} and \emph{italic} text with a footnote\footnote{Note one.}.
        \subsection{Details}
        \begin{itemize}
          \item First item
          \item Second item
        \end{itemize}
        \end{document}
        """
        with tempfile.TemporaryDirectory() as td:
            meta, md = latex_to_cactus.latex_to_markdown(tex, Path(td))
            self.assertEqual(meta["title"], "Thorny LaTeX Essay")
            self.assertEqual(meta["author"], "Ada Lovelace")
            self.assertIn("crisp abstract", meta["description"])
            self.assertIn("## First Section", md)
            self.assertIn("### Details", md)
            self.assertIn("**bold**", md)
            self.assertIn("*italic*", md)
            self.assertIn("Note one.", md)

    def test_editor_cli_end_to_end_workflow(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            (tmp / "cactus.config.json").write_text(
                (ROOT / "cactus.config.json").read_text(encoding="utf-8"), encoding="utf-8"
            )
            (tmp / "content" / "works").mkdir(parents=True)
            (tmp / "content" / "collections").mkdir(parents=True)
            env = os.environ.copy()
            env["CACTUS_CONTENT_ROOT"] = str(tmp)

            def run_cli(*args: str) -> subprocess.CompletedProcess:
                res = subprocess.run(
                    [sys.executable, str(ROOT / "scripts" / "cactus_cli.py"), *args],
                    env=env,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(res.returncode, 0, f"CLI failed for {args}:\n{res.stderr}\n{res.stdout}")
                return res

            # 1. Scaffold a Wild Cactus with ORCID
            run_cli(
                "new-work",
                "--slug", "2026-cli-cactus",
                "--title", "CLI Wild Cactus",
                "--author", "Sally Test (0000-0001-8849-0494)",
                "--species", "cactus",
            )
            # 2. Scaffold a Wild Vine
            run_cli(
                "new-work",
                "--slug", "2026-cli-vine",
                "--title", "CLI Wild Vine",
                "--author", "Sam Test",
                "--species", "vine",
            )
            vine_doc = json.loads((tmp / "content" / "works" / "2026-cli-vine" / "work.jsonld").read_text(encoding="utf-8"))
            self.assertEqual(vine_doc["cactus:speciesType"], "vine")
            self.assertEqual(len(vine_doc["cactus:vineTrail"]), 3)

            # 3. Curate both into a stall
            run_cli("curate", "--collection", "cli-stall", "--work", "2026-cli-cactus", "--note", "Sharp cactus note.")
            run_cli("curate", "--collection", "cli-stall", "--work", "2026-cli-vine", "--note", "Tangled vine note.")

            # 4. Add spread, observation, and domesticate
            run_cli(
                "add-spread",
                "--work", "2026-cli-cactus",
                "--platform", "Zenodo",
                "--url", "https://zenodo.org/record/12345",
                "--audience", "1200",
            )
            run_cli(
                "add-observation",
                "--work", "2026-cli-cactus",
                "--venue", "Journal of Mild Ideas",
                "--year", "2026",
                "--incident", "stepped_on",
                "--quote", "Too spiky for our readers.",
            )
            run_cli(
                "domesticate",
                "--work", "2026-cli-vine",
                "--acquirer", "Polite Press",
                "--year", "2026",
                "--ending", "Hung with a satin ribbon.",
                "--url", "https://example.org/polite-vine",
            )

            # 5. Validate everything created by the CLI
            val = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "validate.py")],
                env=env,
                capture_output=True,
                text=True,
            )
            self.assertEqual(val.returncode, 0, f"Validation failed on CLI output:\n{val.stderr}")

            # 6. Run AI Readability QA
            qa = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "ai_review.py"), "--all"],
                env=env,
                capture_output=True,
                text=True,
            )
            self.assertIn(qa.returncode, (0, 1))  # 0=pass, 1=advisory warnings
            self.assertTrue((tmp / "dist" / "ai-review" / "2026-cli-cactus-qa.md").exists())


if __name__ == "__main__":
    unittest.main()
