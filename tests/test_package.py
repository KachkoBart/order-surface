"""Check study packaging, local links and notebooks."""

import re
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit

import nbformat
from nbclient import NotebookClient

from verify import verify

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"!?(?<!\\)\[[^\]\n]+\]\(([^()\s]+)\)")
HEADING = re.compile(r"^#{1,6}\s+(.+)$", re.MULTILINE)


class PackageTests(unittest.TestCase):
    def test_artifact_manifests(self):
        self.assertEqual(len(list(verify())), 5)

    def test_local_links(self):
        markdown = [*ROOT.glob("*.md"), *ROOT.glob("docs/*.md"), *ROOT.glob("studies/*/*.md")]
        self.assertTrue(markdown)
        for document in markdown:
            for match in LINK.finditer(document.read_text(encoding="utf-8")):
                href = match[1]
                with self.subTest(document=document.relative_to(ROOT), link=href):
                    url = urlsplit(href)
                    if url.scheme:
                        self.assertEqual(url.scheme, "https")
                        self.assertTrue(url.hostname)
                        continue
                    target = (document.parent / unquote(url.path)).resolve() if url.path else document
                    self.assertTrue(target.is_relative_to(ROOT))
                    self.assertTrue(target.exists())
                    if url.fragment and target.suffix == ".md":
                        headings = HEADING.findall(target.read_text(encoding="utf-8"))
                        anchors = {
                            re.sub(r"[^\w -]", "", heading.lower()).replace(" ", "-") for heading in headings
                        }
                        self.assertIn(unquote(url.fragment), anchors)

    def test_notebooks(self):
        notebooks = sorted(ROOT.glob("studies/*/*.ipynb"))
        self.assertEqual(len(notebooks), 5)
        for path in notebooks:
            with self.subTest(notebook=path.relative_to(ROOT)):
                notebook = nbformat.read(path, as_version=4)
                nbformat.validate(notebook)
                for cell in notebook.cells:
                    self.assertFalse(cell.metadata)
                    if cell.cell_type == "code":
                        self.assertIsNone(cell.execution_count)
                        self.assertFalse(cell.outputs)
                client = NotebookClient(notebook, timeout=120, kernel_name="python3", record_timing=False)
                client.execute(cwd=str(path.parent))
