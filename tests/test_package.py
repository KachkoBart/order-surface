"""Check study packaging, local links and notebooks."""

import hashlib
import os
import re
import unittest
from pathlib import Path
from shutil import copy2
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlsplit

import nbformat
from nbclient import NotebookClient

from verify import verify

ROOT = Path(__file__).resolve().parents[1]
EMPIRICAL = ROOT / "studies" / "spread-vs-visible-depth-v1"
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
        notebooks = sorted(p for p in ROOT.glob("studies/*/*.ipynb") if p.parent != EMPIRICAL)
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

    def test_empirical_manifest_and_notebook(self):
        manifest = EMPIRICAL / "MANIFEST.sha256"
        seen = set()
        for line in manifest.read_text(encoding="utf-8").splitlines():
            expected, name = line.split("  ", 1)
            path = (EMPIRICAL / name).resolve()
            self.assertTrue(path.is_relative_to(EMPIRICAL))
            self.assertNotIn(name, seen)
            seen.add(name)
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), expected, name)
        self.assertIn("study.ipynb", seen)
        path = EMPIRICAL / "study.ipynb"
        notebook = nbformat.read(path, as_version=4)
        nbformat.validate(notebook)
        cells = [cell for cell in notebook.cells if cell.cell_type == "code"]
        self.assertTrue(cells)
        self.assertTrue(all(cell.execution_count is not None for cell in cells))
        self.assertFalse(any(output.output_type == "error" for cell in cells for output in cell.outputs))
        if os.environ.get("ATHENA_BOOK_ZIP"):
            with TemporaryDirectory() as tmp:
                for name in ("study.py", "figures.py", "protocol.json"):
                    copy2(EMPIRICAL / name, tmp)
                NotebookClient(notebook, timeout=240, kernel_name="python3", record_timing=False).execute(cwd=tmp)
