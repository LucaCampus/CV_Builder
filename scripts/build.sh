#!/usr/bin/env bash
set -euo pipefail

root=$(cd -- "$(dirname -- "$0")/.." && pwd -P)
cd -- "$root"

case "${1:-}" in
  --all)
    sources=(resumes/general.tex resumes/data-science.tex
      resumes/software-engineering.tex resumes/it-infrastructure.tex)
    shopt -s nullglob
    sources+=(applications/*/*/resume.tex)
    ;;
  resumes/*.tex|applications/*.tex)
    sources=("$1")
    ;;
  *)
    printf 'Usage: bash scripts/build.sh --all | <repo-relative TeX source>\n' >&2
    exit 2
    ;;
esac
if (( $# != 1 )); then
  printf 'Provide exactly one source or --all.\n' >&2
  exit 2
fi

for source in "${sources[@]}"; do
  if [[ ! $source =~ ^(resumes/[a-z0-9-]+|applications/[a-z0-9-]+/[a-z0-9-]+/[a-z0-9-]+)\.tex$ || ! -f $source ]]; then
    printf 'Invalid or missing source: %s\n' "$source" >&2
    exit 2
  fi
done

for command in latexmk pdflatex; do
  if ! command -v "$command" >/dev/null; then
    printf 'Missing %s. Install a pdfLaTeX distribution with latexmk and add it to PATH.\n' "$command" >&2
    exit 127
  fi
done

mkdir -p output/pdf
# Build inside an isolated directory under output so native TeX sees relative paths.
build_dir=$(mktemp -d output/.build.XXXXXXXX)
trap 'rm -rf -- "$build_dir"' EXIT

for source in "${sources[@]}"; do
  stem=${source%.tex}
  if [[ $source == resumes/* ]]; then
    name=${stem#resumes/}
    destination=output/pdf
  else
    name=${stem#applications/}
    name=${name//\//-}
    destination=${source%/*}
  fi

  latexmk -norc -pdf -interaction=nonstopmode -halt-on-error -file-line-error \
    -outdir="$build_dir" -jobname="$name" "$source"

  if grep -F 'Overfull \hbox' "$build_dir/$name.log" ||
     grep -F 'Overfull \vbox' "$build_dir/$name.log"; then
    printf 'Resolve overflow in %s before publishing its PDF.\n' "$source" >&2
    exit 1
  fi

  mv -f -- "$build_dir/$name.pdf" "$destination/$name.pdf"
  printf 'Built %s/%s.pdf\n' "$destination" "$name"
done
