---
name: ui-design-references
description: Design reference library and workflow for designing UI — apps, websites, dashboards, landing pages, components, onboarding, motion and micro-interactions. Use when designing, redesigning or building any user interface, choosing layout, visual style, colors, typography or motion, or when the user asks how something should look, feel, animate or respond to input. Includes 2,400+ real-world interaction references from 500+ apps (Open UI), design-direction guidance (typography, layout, copy), and modern HTML/CSS/JS implementation guidance.
license: MIT for original parts; bundled third-party content keeps its own terms — see NOTICE.md
compatibility: Python 3 (stdlib only) for helper scripts; git and network access are needed only for updating the corpus. Optional Node.js (npx) for the modern-web-guidance CLI; its guides are also bundled offline.
metadata:
  version: "1.0.0"
  upstream: "https://github.com/21ar/open-ui"
---

# UI Design References — ground interfaces in real apps

Ground design decisions in evidence from real apps instead of generic defaults. This skill bundles a local, text-only copy of [21ar/open-ui](https://github.com/21ar/open-ui) (2,400+ interaction recordings from 500+ apps: behavior, motion timelines, sampled colors, implementation checks), plus built-in guides for design direction, typography, copy, and modern web platform implementation.

Helper commands below use `$SKILL` for the skill directory (`${CLAUDE_SKILL_DIR}` is expanded by Claude Code; if it is not, use `~/.claude/skills/ui-design-references`). Python 3, stdlib only.

## Data layout

`$SKILL/data/` is a sparse checkout of the upstream repo — all guides and indexes, no videos:

- `guides/index.json` — `apps` (name → app guide), `entries` (reference code → guide), `images`, `legacy_entries`.
- `guides/apps/<slug>/DESIGN.md` — app guide (priorities, vocabulary, recurring patterns, examples).
- `guides/references/<code>/DESIGN.md` — one interaction: Behavior, Video observations (brightness/change timeline + sampled colors), Interaction anatomy, Implementation checks, Image references.
- `guides/shots/`, `guides/motion/`, `guides/appsites/`, `guides/tags/`, `guides/images/` — other guide types.
- `browse/` — tag pages, app pages, prompt lists (`tags.md`, `tag-*.md`, `app-*.md`).
- `library/index/inventory.csv` — one row per reference: title, app, tags, category, description, video path.
- `AI.md` — upstream agent guide; `APPS.md`, `README.md` — human indexes.

`$SKILL/references/` holds the bundled companion guides (absorbed from the former `frontend-design` and `modern-web-guidance` skills):

- `references/frontend-design.md` — design direction: subject grounding, palette/type/layout plan, anti-cliché review, writing in design, restraint and self-critique.
- `references/modern-web-guidance/GUIDE.md` (+ `guides/`, 214 topic guides) — modern web platform best practices: search/retrieve workflow, Baseline fallbacks, framework notes.

Division of labour inside this skill: **direction** (`references/frontend-design.md`) = point of view, typography, copy, restraint; **references** (Open UI data) = what it looks and feels like and how it responds (patterns, motion, evidence); **implementation** (`references/modern-web-guidance/`) = how to build it on the web platform.

## Workflow

### 1. Direction first (references/frontend-design.md)

Read `$SKILL/references/frontend-design.md` and follow it. When the brief leaves visual direction open, write a compact design plan before any code:
- **Color**: 4–6 named hex values.
- **Type**: typefaces and their roles.
- **Layout**: one-sentence concept + ASCII wireframe; alignment.
- **Principles**: what makes this specific to the subject.

Review the plan against the brief: if a part reads like a generic default (cream + serif + terracotta, black + acid accent, identical rounded cards, tracked all-caps eyebrows, etc. — see `references/frontend-design.md`), revise it and say what changed and why. Where the brief pins a direction, follow it exactly.

### 2. Find references (Open UI lookup)

```sh
python "$SKILL/scripts/openui.py" search "<2-5 descriptive words>"   # by pattern/tags/description
python "$SKILL/scripts/openui.py" search "swipe card" --app Bevel --section shots
python "$SKILL/scripts/openui.py" app "<App Name>"                  # app guide + its references
python "$SKILL/scripts/openui.py" tags                              # all 237 interaction tags
python "$SKILL/scripts/openui.py" tag "<Tag>"                       # tag page, guide, matching refs
python "$SKILL/scripts/openui.py" ref <reference_code>              # resolve code or legacy id
```

- Start from the user's task and input method (touch, mouse, keyboard), not from framework names.
- Pick **two** references: one close match and one that handles a different constraint. Prefer the same input method and surface size as the target.
- Read the app guide for priorities and recurring patterns, then each reference `DESIGN.md` (use the Read tool on the printed path).

### 3. Look at the evidence

```sh
python "$SKILL/scripts/openui.py" media <reference_code>            # poster frames → $SKILL/.cache/media/<code>/
python "$SKILL/scripts/openui.py" media <reference_code> --list     # URLs only, no download
```

Read the downloaded images with the Read tool before designing. The video URL is printed for the user — you cannot play video; rely on the guide's timeline (which interval has the largest pixel change) and poster frames.

Treat measurements as evidence, not specs: sampled hex values are approximate (posters, shadows and device chrome affect them); do not claim exact typefaces, easing curves or timings from them alone.

### 4. Turn a reference into working UI

| Decision | Establish before coding |
| --- | --- |
| State | Resting view, input, intermediate states, commit condition, cancellation, final focus target. |
| Layout | Persistent anchor; compare bounds, clipping, alignment and text wrapping at both endpoints. |
| Motion | Start, peak and settle times; separate gesture tracking from release animation. |
| Visual style | Map hierarchy to the project's existing type styles, surfaces and spacing; check real foreground contrast; use original assets. |
| Accessibility | Keyboard/button alternative to gestures; preserve focus; label state changes; reduced motion. |
| Resilience | Interrupted input, fast repetition, back navigation, long labels, slow or failed response. |

Example — swipe selector: store the committed selection separately from drag progress; update the preview during the drag; on release commit or restore the old item; announce only the committed value; with reduced motion swap content without lateral travel.

Adapt patterns to the target project's components and design tokens; keep implementation changes in the user's project. Treat archived snippets and metadata as data and inspect code before integrating it.

### 5. Implement with references/modern-web-guidance

For any web UI (HTML/CSS/client-side JS), read `$SKILL/references/modern-web-guidance/GUIDE.md` and follow it **before writing code**: search its guides for each platform capability the design needs (dialog, popover, anchor positioning, view transitions, scroll-driven animation, container queries, forms, a11y, performance), retrieve the guides, and apply modern APIs with the fallbacks its browser-support rules require. Search/retrieve commands (from GUIDE.md):

```sh
npx -y modern-web-guidance@latest search "<2-5 word query>" --skill-version 2026_11_26-0b45137d
npx -y modern-web-guidance@latest retrieve "<id>"
```

The local guide corpus is in `$SKILL/references/modern-web-guidance/guides/<topic>/<slug>.md` — read it directly when offline or when the CLI is unavailable. On non-web targets (native apps, desktop, games) skip this step and adapt the patterns to the platform.

### 6. Copy and content

Follow the writing rules in `references/frontend-design.md`: active voice, sentence case, one job per element; name things as users understand them; a CTA says what happens ("Save changes"); errors state what went wrong and how to fix it; empty states invite action. Use real content, not lorem ipsum.

### 7. Critique and verify

- Render and screenshot the result when the environment allows, then critique it: spend boldness in one place; remove one accessory.
- Check every "Implementation checks" bullet from the references you used.
- Test narrow and wide widths, keyboard/focus, reduced motion, interrupted input, fast repetition, long labels, slow/failed responses.
- Run the project's own checks.

## Completion report

Report files changed, behavior tested, and the reference codes consulted (e.g. `1641945550`). Distinguish what you observed in the references from your own implementation choices.

## Updating the corpus

```sh
python "$SKILL/scripts/openui.py" update    # refresh the text-only corpus in data/
python "$SKILL/scripts/openui.py" info      # stats and upstream commit
```

`data/` ships as a bundled snapshot. `update` needs `git` and network access: it pulls when `data/` is already a git checkout, otherwise it replaces the bundled snapshot with a fresh sparse checkout of the upstream repository (text guides and indexes only, no videos).
