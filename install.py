#!/usr/bin/env python3
"""Install the ui-design-references skill for AI coding agents.

The skill is the folder that contains this script (SKILL.md, scripts/,
references/, data/). The installer links or copies that folder into the
skills directory of one or more agents.

Examples:
    python install.py                      # auto-detect installed agents (user scope)
    python install.py --agent claude       # one agent
    python install.py --agent claude,cursor,codex
    python install.py --agent all          # every known agent
    python install.py --agent claude --scope project --project .
    python install.py --list               # show agents and paths
    python install.py --uninstall --agent claude

Python 3 stdlib only. Works on Windows, macOS and Linux.
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import stat
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent
SKILL_NAME = "ui-design-references"
IGNORE = shutil.ignore_patterns(".git", ".cache", "__pycache__", ".pytest_cache", "node_modules")

# Agent skill directories, from each tool's documentation (checked 2026-12).
# "user" is relative to the home directory, "project" to the project root.
AGENTS: dict[str, dict[str, str]] = {
    "claude": {
        "label": "Claude Code",
        "user": "~/.claude/skills",
        "project": ".claude/skills",
        "detect": "~/.claude",
    },
    "codex": {
        "label": "OpenAI Codex",
        "user": "~/.agents/skills",
        "project": ".agents/skills",
        "detect": "~/.codex",
    },
    "cursor": {
        "label": "Cursor",
        "user": "~/.cursor/skills",
        "project": ".cursor/skills",
        "detect": "~/.cursor",
    },
    "gemini": {
        "label": "Gemini CLI",
        "user": "~/.gemini/skills",
        "project": ".gemini/skills",
        "detect": "~/.gemini",
    },
    "copilot": {
        "label": "GitHub Copilot",
        "user": "~/.copilot/skills",
        "project": ".github/skills",
        "detect": "~/.copilot",
    },
    "opencode": {
        "label": "OpenCode",
        "user": "~/.config/opencode/skills",
        "project": ".opencode/skills",
        "detect": "~/.config/opencode",
    },
    "cline": {
        "label": "Cline",
        "user": "~/.cline/skills",
        "project": ".cline/skills",
        "detect": "~/.cline",
    },
    "windsurf": {
        "label": "Windsurf / Devin",
        "user": "~/.config/devin/skills",
        "project": ".devin/skills",
        "detect": "~/.codeium",
    },
    "agents": {
        "label": "Universal (.agents/skills)",
        "user": "~/.agents/skills",
        "project": ".agents/skills",
        "detect": "~/.agents",
    },
}


def setup_stdout() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def skill_name() -> str:
    """Read the skill name from SKILL.md frontmatter (falls back to the constant)."""
    try:
        text = (REPO / "SKILL.md").read_text(encoding="utf-8")
        m = re.search(r"^name:\s*([a-z0-9-]+)\s*$", text, re.M)
        if m:
            return m.group(1)
    except OSError:
        pass
    return SKILL_NAME


def expand(path: str) -> Path:
    return Path(os.path.expanduser(path))


def base_dir(agent: str, scope: str, project: str) -> Path:
    info = AGENTS[agent]
    if scope == "project":
        return (Path(project).resolve() / info["project"])
    return expand(info["user"])


def detect_agents() -> list[str]:
    found = [name for name, info in AGENTS.items() if name != "agents" and expand(info["detect"]).exists()]
    return found


def is_link(path: Path) -> bool:
    if path.is_symlink():
        return True
    # Windows directory junctions are reparse points but not symlinks
    try:
        if os.path.isjunction(path):  # Python 3.12+
            return True
    except AttributeError:
        pass
    try:
        attrs = getattr(os.lstat(path), "st_file_attributes", 0)
        return bool(attrs & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400))
    except OSError:
        return False


def link_target(path: Path) -> Path | None:
    try:
        return path.resolve()
    except OSError:
        return None


def make_link(link: Path, target: Path) -> bool:
    """Try symlink first, then a Windows junction. Returns True on success."""
    try:
        os.symlink(target, link, target_is_directory=True)
        return True
    except OSError:
        pass
    if os.name == "nt":
        res = subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(link), str(target)],
            capture_output=True, text=True,
        )
        return res.returncode == 0
    return False


def remove_path(path: Path) -> None:
    if is_link(path):
        try:
            os.unlink(path)
        except OSError:
            os.rmdir(path)  # Windows junction
    elif path.is_dir():
        shutil.rmtree(path)
    elif path.exists():
        path.unlink()


def install_one(agent: str, scope: str, project: str, method: str, force: bool) -> bool:
    name = skill_name()
    base = base_dir(agent, scope, project)
    dest = base / name
    label = AGENTS[agent]["label"]

    if dest.exists() or is_link(dest):
        if is_link(dest) and link_target(dest) == REPO.resolve():
            print(f"  {label}: already linked -> {dest}")
            return True
        if not force:
            print(f"  {label}: {dest} already exists (use --force to replace)")
            return False
        remove_path(dest)

    base.mkdir(parents=True, exist_ok=True)

    if method in ("auto", "symlink"):
        if make_link(dest, REPO):
            print(f"  {label}: linked {dest} -> {REPO}")
            return True
        if method == "symlink":
            print(f"  {label}: could not create a link at {dest}")
            return False
        print(f"  {label}: link not permitted here, copying instead")

    try:
        shutil.copytree(REPO, dest, ignore=IGNORE)
    except OSError as exc:
        print(f"  {label}: copy failed: {exc}")
        return False
    print(f"  {label}: copied to {dest}")
    return True


def uninstall_one(agent: str, scope: str, project: str, force: bool) -> bool:
    name = skill_name()
    dest = base_dir(agent, scope, project) / name
    label = AGENTS[agent]["label"]
    if not (dest.exists() or is_link(dest)):
        print(f"  {label}: not installed at {dest}")
        return True
    if not is_link(dest) and not force:
        print(f"  {label}: {dest} is a copy, not a link (use --force to delete it)")
        return False
    remove_path(dest)
    print(f"  {label}: removed {dest}")
    return True


def print_list() -> None:
    print(f"Skill: {skill_name()}\n")
    print(f"{'agent':<10} {'tool':<26} {'user-level':<28} project-level")
    print("-" * 86)
    for name, info in AGENTS.items():
        print(f"{name:<10} {info['label']:<26} {info['user']:<28} {info['project']}")
    print("\nExample: python install.py --agent claude")
    print("         python install.py --agent claude,cursor --scope project --project .")


def main() -> None:
    setup_stdout()
    parser = argparse.ArgumentParser(
        prog="install.py",
        description="Install the ui-design-references skill for AI coding agents.",
    )
    parser.add_argument("--agent", "-a", default="",
                        help="agent name(s), comma-separated, or 'all' (default: auto-detect)")
    parser.add_argument("--scope", choices=["user", "project"], default="user",
                        help="install for the current user (default) or into a project")
    parser.add_argument("--project", default=".",
                        help="project root for --scope project (default: current directory)")
    parser.add_argument("--method", choices=["auto", "symlink", "copy"], default="auto",
                        help="auto (link, fall back to copy), symlink, or copy (default: auto)")
    parser.add_argument("--force", action="store_true",
                        help="replace an existing skill folder or delete a copied install")
    parser.add_argument("--uninstall", action="store_true", help="remove the skill from the chosen agents")
    parser.add_argument("--list", action="store_true", help="list agents and their skill directories")
    args = parser.parse_args()

    if not (REPO / "SKILL.md").exists():
        sys.exit(f"error: SKILL.md not found next to install.py ({REPO})")

    if args.list:
        print_list()
        return

    if args.agent:
        wanted = [a.strip().lower() for a in args.agent.split(",") if a.strip()]
        if "all" in wanted:
            wanted = list(AGENTS)
        unknown = [a for a in wanted if a not in AGENTS]
        if unknown:
            sys.exit("error: unknown agent(s): " + ", ".join(unknown) + ". Use --list to see names.")
    else:
        wanted = detect_agents()
        if not wanted:
            wanted = ["agents"]
            print("No known agent config folder found; installing to the universal location.")

    print(f"{'Uninstalling' if args.uninstall else 'Installing'} {skill_name()} "
          f"({args.scope} scope{', ' + str(Path(args.project).resolve()) if args.scope == 'project' else ''}):")

    ok = True
    for agent in wanted:
        if args.uninstall:
            ok = uninstall_one(agent, args.scope, args.project, args.force) and ok
        else:
            ok = install_one(agent, args.scope, args.project, args.method, args.force) and ok

    if ok and not args.uninstall:
        print("\nDone. Restart the agent if it does not pick the skill up right away.")
        print("The skill loads on its own when a task touches UI design; you can also ask for it by name.")
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
