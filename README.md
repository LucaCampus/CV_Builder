# CV Builder

An AI-guided, evidence-backed CV workspace for Codex and Claude Code. The repository includes an agent skill, a blank professional profile, LaTeX templates and local validation tools.

## Quick start

1. Fork or use this repository as a template. Keep the workspace containing your personal data private. A fork of a public GitHub repository is normally public; use a separate private repository for real candidate data.
2. Open the workspace in Codex or Claude Code and say: "Use the cv-builder skill to build my professional profile." The agent should interview you, record verified experience and update the shared candidate metadata.
3. Give the assistant a job description and ask it to build a tailored CV. The agent records evidence decisions in `applications/<company>/<role>/`.
4. Ask for the Overleaf source package or a validated PDF. Cover letters require your own motivation.

## Choose your assistant

Both assistants use the same profile, templates and workflow.

| Assistant | Invocation |
|---|---|
| Codex | `$cv-builder` followed by your request |
| Claude Code | `/cv-builder` followed by your request |

Claude Code can be launched with `claude` from the repository root. The root `CLAUDE.md` imports the shared instructions, and the project skill under `.claude/skills/cv-builder/` delegates to the canonical workflow under `.agents/skills/cv-builder/`. See the [Claude Code skills documentation](https://code.claude.com/docs/en/skills) and [project instructions documentation](https://code.claude.com/docs/en/memory).

## Repository layout

- `.agents/skills/cv-builder/` ? discovery, writing, review and delivery workflow.
- `profile/` ? blank fact records and question registry.
- `guidelines/` ? editorial, ATS and technical principles.
- `templates/` ? shared LaTeX style and candidate metadata.
- `resumes/` ? starter reusable sources.
- `applications/` ? real application sources generated locally.
- `examples/fictional/` ? synthetic document, template and text expectations.
- `scripts/`, `tests/` ? compilation, packaging and validation.

## Overleaf

For a generated application, run from the repository root:

```bash
python scripts/package_overleaf.py applications/example/technical-assistant/resume.tex
python scripts/package_overleaf.py applications/example/technical-assistant/resume.tex --check
```

Replace the example path with an existing application. Upload the generated `overleaf/` files preserving the templates subfolder, then select resume.tex and pdfLaTeX in Overleaf.

## Local PDF build and checks

Install Python 3.10+ and a TeX distribution providing pdfLaTeX (TeX Live or MiKTeX). For PDF validation, install dependencies with `python -m pip install -r requirements.txt`. Poppler is optional; the checker also uses PyMuPDF extraction.

Try the included fictional document:

```bash
python scripts/build_pdf.py examples/fictional/resume.tex --templates examples/fictional/templates --output output/pdf/example.pdf --receipt output/pdf/example-receipt.json
python scripts/check_pdf.py output/pdf/example.pdf --source examples/fictional/resume.tex --templates examples/fictional/templates --expect examples/fictional/expected.json --receipt output/pdf/example-receipt.json --render output/pdf/example.png
python -m unittest discover -s tests -v
```

Inspect the rendered image for clipping and hierarchy. Real CVs require an independently reviewed complete ordered text and link expectation file, matching source/build receipt and visual inspection.

## Personal data and publishing

The starter contains no real candidate records, applications or original repository history. Keep completed profiles, application sources, correspondence and exports out of a public repository. Do not publish private information or submit applications without explicit authorization. The blank candidate template must be populated from verified facts before use.
