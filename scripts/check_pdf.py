"""Validate a CV PDF against reviewed text, links and its build receipt."""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import unicodedata

from build_pdf import inputs, sha256


def normalize(text):
    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r"[\u2010-\u2015]", "-", text)
    text = text.replace("\u2022", " ").replace("\u2019", "'").replace("\u2018", "'")
    return " ".join(text.split())


def check_text(actual, expected):
    errors = []
    if re.search(r"[\ufffd\u25a0\u25a1\uf000-\uf8ff]", actual):
        errors.append("replacement or unexpected private-use glyph")
    if re.search(r"\b(?:TODO|TBD|FIXME|Lorem ipsum|your name)\b", actual, re.I):
        errors.append("placeholder text")
    if normalize(actual) != normalize(expected):
        errors.append("ordered complete text differs from reviewed expectation")
    return errors


def check_receipt(pdf, receipt, source, templates):
    recorded = json.loads(receipt.read_text(encoding="utf-8-sig"))
    current = {name: sha256(path) for name, path in inputs(source, templates).items()}
    errors = []
    if recorded.get("inputs") != current or recorded.get("pdf") != sha256(pdf):
        errors.append("source/template/PDF fingerprint mismatch")
    if recorded.get("compiler") != "pdflatex (two successful passes)" or recorded.get("overflow") is not False:
        errors.append("missing successful overflow-free build receipt")
    return errors


def check_pdf(path, expected, links, render):
    import pymupdf

    errors = []
    with pymupdf.open(path) as document:
        if len(document) != 1:
            return ["expected exactly one page"]
        page = document[0]
        if page.rotation != 0 or any(abs(actual - target) > 1 for actual, target in
                                     zip((page.rect.width, page.rect.height), (595.28, 841.89))):
            errors.append("expected portrait A4 geometry")
        if page.cropbox != page.mediabox:
            errors.append("page crop differs from media box")
        actual_links = {link.get("uri") for link in page.get_links()}
        if actual_links != set(links):
            errors.append(f"unexpected or missing link annotations: {actual_links}")
        for word in page.get_text("words"):
            if not page.rect.contains(pymupdf.Rect(word[:4])):
                errors.append(f"text outside page bounds: {word[4]}")
        for label, sorted_text in (("content order", False), ("visual order", True)):
            actual = page.get_text(sort=sorted_text)
            errors.extend(f"{label}: {error}" for error in check_text(actual, expected))
        render.parent.mkdir(parents=True, exist_ok=True)
        page.get_pixmap(matrix=pymupdf.Matrix(1.7, 1.7), alpha=False).save(render)
    if shutil.which("pdftotext"):
        for mode in ([], ["-layout"]):
            actual = subprocess.run(["pdftotext", "-enc", "UTF-8", *mode, str(path), "-"],
                                    capture_output=True, check=True).stdout.decode("utf-8")
            errors.extend(f"Poppler {mode or 'plain'}: {error}" for error in check_text(actual, expected))
        print("Poppler plain and layout extraction executed")
    else:
        print("Poppler unavailable; PyMuPDF content and visual order used")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--expect", type=Path, required=True,
                        help="JSON with complete ordered visible text and link URLs")
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--templates", type=Path, default=Path("templates"))
    parser.add_argument("--receipt", type=Path, required=True)
    parser.add_argument("--render", type=Path, required=True)
    args = parser.parse_args()
    try:
        expectation = json.loads(args.expect.read_text(encoding="utf-8-sig"))
        errors = check_receipt(args.pdf, args.receipt, args.source, args.templates)
        errors += check_pdf(args.pdf, expectation["text"], expectation["links"], args.render)
    except (ImportError, OSError, AttributeError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        parser.exit(2, f"Validation incomplete: {error}\n")
    if errors:
        parser.exit(1, "FAIL\n" + "\n".join(errors) + "\n")
    print("PASS automated checks: A4, page count, bounds, ordered complete text, links, glyphs, receipt")
    print(f"Inspect rendered page for clipping and hierarchy: {args.render}")


if __name__ == "__main__":
    main()
