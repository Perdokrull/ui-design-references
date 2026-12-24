# ui-design-references

An agent skill that grounds UI design in evidence from real apps. It works with
Claude Code, OpenAI Codex, Cursor, Gemini CLI, GitHub Copilot, OpenCode, Cline,
Windsurf / Devin and any other agent that reads the `SKILL.md` skill format.

[Русская версия](README.ru.md)

> **This skill is not written from scratch.** It is an assembly of three open
> projects plus a small lookup script and workflow written for this repository:
>
> - **Open UI** ([21ar/open-ui](https://github.com/21ar/open-ui)) — 2,978 interaction
>   references from 753 apps, bundled in `data/`.
> - **frontend-design** (Anthropic, [anthropics/skills](https://github.com/anthropics/skills)) —
>   design-direction guide in `references/frontend-design.md`.
> - **modern-web-guidance** ([GoogleChrome/modern-web-guidance-src](https://github.com/GoogleChrome/modern-web-guidance-src),
>   Apache-2.0) — 214 web platform guides in `references/modern-web-guidance/`.
>
> Open UI and frontend-design declare no license upstream; they are included as-is,
> with attribution, and all rights remain with their authors. See [NOTICE.md](NOTICE.md)
> for details and removal requests.

## What it does

When a task touches any user interface, the agent loads this skill on its own and
follows a short workflow:

1. **Direction** — pick a point of view: palette, typography, layout, copy, and a
   check against generic clichés (`references/frontend-design.md`).
2. **References** — search the local Open UI corpus for real apps that solve the
   same interaction (swipe selectors, bottom sheets, command palettes, onboarding,
   checkouts, …) and read their behavior, motion timelines, sampled colors and
   implementation checks.
3. **Evidence** — optionally download poster frames of a reference and look at them.
4. **Working UI** — turn a reference into decisions about state, layout, motion,
   visual style, accessibility and resilience.
5. **Implementation** — apply modern HTML/CSS/JS guidance from the bundled 214-topic
   corpus (dialogs, popovers, anchor positioning, view transitions, container queries,
   scroll-driven animation, forms, accessibility, performance, …).
6. **Critique and verify** — render, screenshot, test narrow/wide widths, keyboard,
   reduced motion, interrupted input, and report which references were consulted.

Everything works offline: the corpus is bundled in the repository. Network access is
only needed to download reference poster frames (`media`) and to refresh the corpus
(`update`).

## Requirements

- **Python 3** (standard library only) for the helper script and installer.
- **git** and network access — only for `openui.py update`.
- **Node.js / npx** — optional, only for the `modern-web-guidance` search CLI; the
  same guides are bundled locally.

## Install

### Quick start

```sh
git clone https://github.com/Perdokrull/ui-design-references.git
cd ui-design-references
python install.py
```

With no arguments the installer looks for known agent config folders in your home
directory and links the skill into each one it finds. If none is found, it installs
to the universal `~/.agents/skills/`. On Windows a symlink falls back to a directory
junction automatically; if linking is not permitted, the folder is copied.

### Supported agents

| Agent | `--agent` name | User-level folder | Project-level folder |
| --- | --- | --- | --- |
| Claude Code | `claude` | `~/.claude/skills/` | `.claude/skills/` |
| OpenAI Codex | `codex` | `~/.agents/skills/` | `.agents/skills/` |
| Cursor | `cursor` | `~/.cursor/skills/` | `.cursor/skills/` |
| Gemini CLI | `gemini` | `~/.gemini/skills/` | `.gemini/skills/` |
| GitHub Copilot | `copilot` | `~/.copilot/skills/` | `.github/skills/` |
| OpenCode | `opencode` | `~/.config/opencode/skills/` | `.opencode/skills/` |
| Cline | `cline` | `~/.cline/skills/` | `.cline/skills/` |
| Windsurf / Devin | `windsurf` | `~/.config/devin/skills/` | `.devin/skills/` |
| Any agent reading `.agents/skills` | `agents` | `~/.agents/skills/` | `.agents/skills/` |

Codex, Cursor, Copilot, OpenCode, Windsurf and others also read `~/.agents/skills/`,
so `--agent agents` (or `--agent all`) is a good fallback for agents not listed here.
The installer always creates a folder named `ui-design-references` (the name comes
from `SKILL.md`).

### Options

```sh
python install.py --list                                   # show agents and folders
python install.py --agent claude                           # one agent
python install.py --agent claude,cursor,codex              # several
python install.py --agent all                              # every known agent
python install.py --agent claude --scope project --project .   # into this project only
python install.py --method copy                            # copy instead of linking
python install.py --force                                  # replace an existing install
python install.py --uninstall --agent claude               # remove (links only; copies need --force)
```

| Flag | Meaning |
| --- | --- |
| `--agent`, `-a` | Comma-separated agent names or `all`. Default: auto-detect. |
| `--scope user\|project` | Install for your user (default) or into one project. |
| `--project DIR` | Project root for `--scope project` (default: current directory). |
| `--method auto\|symlink\|copy` | `auto` (default) links the folder and falls back to a copy. |
| `--force` | Replace an existing folder, or delete a copied install on `--uninstall`. |
| `--uninstall` | Remove the skill from the chosen agents. |
| `--list` | Print the table above and exit. |

### How linking works

By default the installer creates a link, so the installed skill **is** this cloned
repository: `git pull` updates every agent at once, and `data/` is not duplicated.
Keep the clone where it is (or re-run `install.py --force` after moving it). With
`--method copy` the skill is self-contained and can be moved anywhere, but updates
then require re-running the installer.

### Manual install

Any agent that supports skills will pick up the folder if it sits in the right
place. Either clone straight into it:

```sh
git clone https://github.com/Perdokrull/ui-design-references.git ~/.claude/skills/ui-design-references
```

or copy the folder (without `.git`):

```sh
cp -r ui-design-references ~/.claude/skills/ui-design-references
```

Replace `~/.claude/skills` with the path from the table for your agent.

## Usage

Nothing to configure: the skill's description tells the agent to load it whenever a
task involves designing, redesigning or building a UI. You can also ask for it
explicitly ("use ui-design-references").

The helper commands below use `$SKILL` for the skill folder. In Claude Code
`${CLAUDE_SKILL_DIR}` is expanded for you; elsewhere use your install path, e.g.
`~/.claude/skills/ui-design-references`.

```sh
python "$SKILL/scripts/openui.py" search "<2-5 descriptive words>"
python "$SKILL/scripts/openui.py" search "swipe card" --app Bevel --section shots
python "$SKILL/scripts/openui.py" app "Bevel"
python "$SKILL/scripts/openui.py" tags
python "$SKILL/scripts/openui.py" tag "Bottom sheet"
python "$SKILL/scripts/openui.py" ref 1641945550
python "$SKILL/scripts/openui.py" media 1641945550
python "$SKILL/scripts/openui.py" info
python "$SKILL/scripts/openui.py" update
```

| Command | What it does |
| --- | --- |
| `search QUERY [--limit N] [--section shots\|motion\|appsites] [--app NAME] [--json]` | Rank references by tags, title, app and description. |
| `app NAME [--all] [--limit N]` | Print the app guide path and its references. |
| `tags` / `tag NAME [--limit N]` | List all 237 interaction tags / show one tag page and its references. |
| `ref CODE` | Resolve a reference code or legacy numeric id to its guide. |
| `media CODE [--list] [--max N]` | Download poster frames into `.cache/media/<code>/` or just print URLs. |
| `info` | Corpus statistics, cache state and upstream commit. |
| `update` | Refresh `data/` from upstream (needs `git` and network). |

The Open UI data is plain markdown: app guides in `data/guides/apps/<slug>/DESIGN.md`,
reference guides in `data/guides/references/<code>/DESIGN.md`, an inventory in
`data/library/index/inventory.csv`, and the upstream agent guide in `data/AI.md`.
For the web platform corpus, read `references/modern-web-guidance/GUIDE.md` or run
the optional CLI:

```sh
npx -y modern-web-guidance@latest search "<2-5 word query>" --skill-version 2026_11_26-0b45137d
npx -y modern-web-guidance@latest retrieve "<id>"
```

## Repository layout

```text
ui-design-references/
├── SKILL.md                       skill entry point: frontmatter + workflow
├── install.py                     installer for popular AI agents
├── scripts/
│   └── openui.py                  lookup, media and update CLI (Python stdlib)
├── references/
│   ├── frontend-design.md         design direction, typography, copy (from Anthropic)
│   └── modern-web-guidance/       GUIDE.md + 214 topic guides + LICENSE (Apache-2.0)
├── data/                          text-only snapshot of 21ar/open-ui (no videos)
│   ├── guides/                    app, reference, tag, shot, motion, app-site guides
│   ├── browse/                    tag and app pages
│   ├── library/index/             inventory.csv, reference-codes.csv
│   └── AI.md, APPS.md, README.md  upstream docs
├── README.md / README.ru.md
├── NOTICE.md                      third-party attribution and terms
└── LICENSE                        MIT for the original parts
```

## Updating the corpus

`data/` is a bundled snapshot (about 78 MB, 11,000 files). To refresh it:

```sh
python "$SKILL/scripts/openui.py" update
```

If `data/` is already a git checkout, the script runs `git pull --ff-only`. If it is
the bundled snapshot, it replaces `data/` with a fresh sparse checkout of
[21ar/open-ui](https://github.com/21ar/open-ui) containing only `browse/`, `guides/`
and `library/index/` (text only, no videos). `info` then shows the upstream commit.

## Attribution and license

| Part | Source | Terms |
| --- | --- | --- |
| `data/` | [21ar/open-ui](https://github.com/21ar/open-ui) | No license declared upstream; included as-is, rights with the authors |
| `references/frontend-design.md` | Anthropic `frontend-design` skill | No license declared upstream; included as-is, rights with Anthropic |
| `references/modern-web-guidance/` | [GoogleChrome/modern-web-guidance-src](https://github.com/GoogleChrome/modern-web-guidance-src) | Apache-2.0 (license bundled) |
| `scripts/openui.py`, `install.py`, `SKILL.md`, docs | this repository | MIT |

See [NOTICE.md](NOTICE.md) for the full statement. If you own material included
here and want it changed or removed, open an issue.

## Credits

- [Open UI](https://openui.lol/) by 21ar — the interaction reference library.
- [Anthropic](https://github.com/anthropics/skills) — the `frontend-design` skill.
- [Chrome team](https://developer.chrome.com/docs/modern-web-guidance) — modern web
  guidance.
