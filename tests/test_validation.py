"""Regression checks for document validation and Overleaf packaging."""
import json
import shutil
import subprocess
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_pdf import inputs, sha256
from check_pdf import check_pdf, check_receipt, check_text



class ValidationTests(unittest.TestCase):
    def test_text_order_and_title_date_association(self):
        expected = "Experience IT Consultant | Oct 2026 - Present Education BSc | Mar 2026"
        self.assertEqual(check_text("Experience\nIT Consultant | Oct 2026 – Present\nEducation BSc | Mar 2026", expected), [])
        for bad in (
            "Education BSc | Mar 2026 Experience IT Consultant | Oct 2026 - Present",
            "Experience IT Consultant | Mar 2026 Education BSc | Oct 2026 - Present",
            "Experience IT Consultant Education BSc | Mar 2026",
            expected + " \ufffd",
            expected + " TODO",
        ):
            with self.subTest(bad=bad):
                self.assertTrue(check_text(bad, expected))

    def test_receipt_rejects_modified_source_or_pdf(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            template_dir = root / "templates"
            template_dir.mkdir()
            source = root / "resume.tex"
            pdf = root / "resume.pdf"
            receipt = root / "receipt.json"
            for path in inputs(source, template_dir).values():
                path.write_text("test input", encoding="utf-8")
            pdf.write_bytes(b"test pdf bytes")
            receipt.write_text(json.dumps({
                "inputs": {name: sha256(path) for name, path in inputs(source, template_dir).items()},
                "pdf": sha256(pdf), "compiler": "pdflatex (two successful passes)", "overflow": False,
            }), encoding="utf-8")
            self.assertEqual(check_receipt(pdf, receipt, source, template_dir), [])
            source.write_text("changed", encoding="utf-8")
            self.assertTrue(check_receipt(pdf, receipt, source, template_dir))
            source.write_text("test input", encoding="utf-8")
            pdf.write_bytes(b"changed")
            self.assertTrue(check_receipt(pdf, receipt, source, template_dir))

    def test_pdf_rejects_wrong_page_count_geometry_and_links(self):
        try:
            import pymupdf
        except ImportError:
            self.skipTest("PyMuPDF unavailable")
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            pdf = root / "sample.pdf"
            with pymupdf.open() as doc:
                page = doc.new_page(width=400, height=500)
                page.insert_text((50, 50), "Sample")
                doc.save(pdf)
            errors = check_pdf(pdf, "Sample", ["https://example.invalid"], root / "render.png")
            self.assertTrue(any("A4" in error for error in errors))
            self.assertTrue(any("link annotations" in error for error in errors))
            with pymupdf.open() as doc:
                doc.new_page()
                doc.new_page()
                extra = root / "extra.pdf"
                doc.save(extra)
            self.assertEqual(check_pdf(extra, "", [], root / "unused.png"), ["expected exactly one page"])



class StarterTests(unittest.TestCase):
    def test_skill_frontmatter(self):
        skill = ROOT / ".agents/skills/cv-builder/SKILL.md"
        self.assertTrue(skill.read_bytes().startswith(b"---"))

    def test_overleaf_package_roundtrip(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "scripts").mkdir()
            script = root / "scripts/package_overleaf.py"
            shutil.copyfile(ROOT / "scripts/package_overleaf.py", script)
            shutil.copytree(ROOT / "examples/fictional/templates", root / "templates")
            source = root / "applications/example/technical-assistant/resume.tex"
            source.parent.mkdir(parents=True)
            shutil.copyfile(ROOT / "examples/fictional/resume.tex", source)
            command = [sys.executable, str(script), str(source)]
            subprocess.run(command, check=True, capture_output=True)
            subprocess.run(command + ["--check"], check=True, capture_output=True)
            for name, path in inputs(source, root / "templates").items():
                self.assertEqual(path.read_bytes(), (source.parent / "overleaf" / name).read_bytes())
            source.write_text("changed", encoding="utf-8")
            self.assertNotEqual(subprocess.run(command + ["--check"], capture_output=True).returncode, 0)


if __name__ == "__main__":
    unittest.main()
