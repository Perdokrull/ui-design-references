# Notice and third-party attribution

**This skill is not written from scratch.** It is an assembly: a lookup script and a
workflow that bring together content created by other people. The original parts of
this repository are small — the helper script `scripts/openui.py`, the installer
`install.py`, the workflow text in `SKILL.md`, and this documentation. Everything
substantial comes from the projects below, and each keeps the rights and terms of its
authors.

If you are a rights holder and want your material changed or removed, open an issue
in this repository and it will be handled.

## Bundled content

### 1. Open UI — `data/`

- **Source:** <https://github.com/21ar/open-ui> (gallery: <https://openui.lol/>)
- **Author:** the Open UI project (21ar/open-ui) and its contributors
- **What is included:** a text-only snapshot of the upstream repository: `guides/`
  (app, reference, tag, shot, motion and app-site `DESIGN.md` guides and
  `guides/index.json`), `browse/` (tag and app pages), `library/index/` (inventory
  and reference-code indexes), and the upstream `README.md`, `AI.md`, `APPS.md`,
  `index.html`. No videos are included; the corpus is 2,978 interaction references
  from 753 apps.
- **License:** the upstream repository has **no license file**. Its content is
  therefore included as-is, without any license being granted by this repository,
  and all rights remain with the original authors. It is included for personal,
  non-commercial reference use with full attribution. This repository does not claim
  any rights over it.

### 2. Design direction guide — `references/frontend-design.md`

- **Source:** the `frontend-design` skill published by Anthropic in
  <https://github.com/anthropics/skills> (also distributed as a Claude Code skill).
- **What is included:** the body of that skill's `SKILL.md`, lightly adapted into a
  reference file. The original skill was removed from the local setup after being
  absorbed here.
- **License:** the upstream repository does not declare a license. Rights remain with
  Anthropic. Included as a reference with attribution.

### 3. Modern web guidance — `references/modern-web-guidance/`

- **Source:** <https://github.com/GoogleChrome/modern-web-guidance-src> (npm package
  `modern-web-guidance`, docs at <https://developer.chrome.com/docs/modern-web-guidance>).
- **Author:** Google LLC and the Chrome team.
- **What is included:** `GUIDE.md` (the skill instructions), `guides/` (214 topic
  guides), and the upstream `LICENSE` file.
- **License:** Apache License 2.0 — see
  `references/modern-web-guidance/LICENSE`.

## Original parts of this repository

The following were written for this repository and are released under the MIT
License (see `LICENSE`):

- `scripts/openui.py` — command-line lookup, media download and corpus update tool
  for the Open UI snapshot.
- `install.py` — installer that links or copies the skill into the skills directory
  of popular AI coding agents.
- `SKILL.md` — the workflow that ties the three sources above together.
- `README.md`, `README.ru.md`, `NOTICE.md`, `LICENSE`.

## Summary table

| Part | Source | License |
| --- | --- | --- |
| `data/` | 21ar/open-ui | No license declared upstream; included as-is, all rights with the authors |
| `references/frontend-design.md` | Anthropic `frontend-design` skill (anthropics/skills) | No license declared upstream; included as-is, rights with Anthropic |
| `references/modern-web-guidance/` | GoogleChrome/modern-web-guidance-src | Apache-2.0 (bundled in that folder) |
| `scripts/openui.py`, `install.py`, `SKILL.md`, docs | this repository | MIT |
