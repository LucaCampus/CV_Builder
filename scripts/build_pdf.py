"""Compile an isolated source package and record input/output fingerprints."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inputs(source, template_dir):
    return {
        "resume.tex": source,
        "templates/resume.sty": template_dir / "resume.sty",
        "templates/candidate.tex": template_dir / "candidate.tex",
    }


def build(source, template_dir, output, receipt):
    sources = inputs(source, template_dir)
    fingerprints = {name: sha256(path) for name, path in sources.items()}
    output.parent.mkdir(parents=True, exist_ok=True)
    receipt.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="cv-build-", dir=output.parent) as temp:
        staging = Path(temp)
        (staging / "templates").mkdir()
        for name, path in sources.items():
            shutil.copyfile(path, staging / name)
        for _ in range(2):
            result = subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", "-halt-on-error",
                 "-file-line-error", "resume.tex"], cwd=staging,
                capture_output=True, text=True, errors="replace",
            )
            if result.returncode:
                raise RuntimeError(result.stdout + result.stderr)
        log = (staging / "resume.log").read_text(errors="replace")
        if "Overfull \\hbox" in log or "Overfull \\vbox" in log:
            raise RuntimeError("LaTeX overflow detected; reconsider page allocation")
        if any(sha256(path) != fingerprints[name] for name, path in sources.items()):
            raise RuntimeError("Source changed during build")
        shutil.copyfile(staging / "resume.pdf", output)
    receipt.write_text(json.dumps({
        "inputs": fingerprints, "pdf": sha256(output),
        "compiler": "pdflatex (two successful passes)", "overflow": False,
    }, indent=2) + "\n", encoding="utf-8")
    print(f"Built {output}; receipt {receipt}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--templates", type=Path, default=Path("templates"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    args = parser.parse_args()
    if not shutil.which("pdflatex"):
        parser.exit(2, "pdflatex unavailable on PATH\n")
    try:
        build(args.source, args.templates, args.output, args.receipt)
    except (OSError, RuntimeError) as error:
        parser.exit(1, f"Build failed: {error}\n")


if __name__ == "__main__":
    main()
