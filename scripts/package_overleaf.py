"""Refresh an application CV source folder for Overleaf."""

import argparse
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("resume", type=Path, help="application resume.tex path")
    parser.add_argument("--check", action="store_true", help="verify an existing package without writing")
    args = parser.parse_args()
    source = (ROOT / args.resume).resolve()
    try:
        relative = source.relative_to(ROOT / "applications")
    except ValueError:
        parser.error("resume must be inside applications/")
    if len(relative.parts) != 3 or source.name != "resume.tex" or not source.is_file():
        parser.error("expected applications/<company>/<role>/resume.tex")

    sources = {
        "resume.tex": source,
        "templates/resume.sty": ROOT / "templates/resume.sty",
        "templates/candidate.tex": ROOT / "templates/candidate.tex",
    }
    files = {name: path.read_bytes() for name, path in sources.items()}
    destination = source.with_name("overleaf")
    if args.check:
        mismatches = [name for name, content in files.items()
                      if not (destination / name).is_file() or (destination / name).read_bytes() != content]
        if mismatches:
            parser.exit(1, "Package differs from current sources: " + ", ".join(mismatches) + "\n")
        print(f"PASS matching package {destination.relative_to(ROOT).as_posix()}/")
        return
    (destination / "templates").mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        target = destination / name
        if not target.is_file() or target.read_bytes() != content:
            target.write_bytes(content)
    print(f"Prepared {destination.relative_to(ROOT).as_posix()}/")


if __name__ == "__main__":
    main()
