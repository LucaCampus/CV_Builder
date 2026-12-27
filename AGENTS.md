# CV workspace instructions

Use the repository-local [cv-builder skill](.agents/skills/cv-builder/SKILL.md) for all CV generation, rebuilding, revision, review and profile-update requests. It determines the operating mode from the current request and repository evidence.

- Facts live in `profile/`. Preserve provenance, individual/team attribution, confidentiality, exact dates and metrics. Update facts there before propagating them to outputs.
- The [question registry](profile/question-registry.md) is canonical. Search the complete evidence base before asking; respect resolved questions, declines and documented discovery closure.
- Use English, single-column, ATS-oriented one-page A4 sources with `templates/resume.sty`, unless the user requests a different format. Maintain reusable sources in `resumes/` and targeted sources under `applications/<company>/<role>/`.
- Preserve historical records and prior exports. Keep confidential client details out. Keep cover letters in draft until motivation is confirmed.
- Deliver matching Overleaf sources by default. Compile locally when the user requests a PDF or validation; final PDFs require compilation, technical and visual validation.
- Keep local PDFs/build intermediates ignored. Commit, push, upload or submit only with user authorization.

The skill owns workflow; guidelines supply focused principles. Current application decisions govern selection for that target, while historical decisions provide provenance and comparisons. Neither overrides verified professional facts or the user's explicit scope.

This starter contains an empty professional profile and fictional examples. Before creating a real CV, conduct a profile interview and replace candidate template placeholders with confirmed facts. Never use fictional example facts for a real candidate.
