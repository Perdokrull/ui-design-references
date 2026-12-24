#!/usr/bin/env python3
"""Open UI reference lookup for the ui-design-references skill.

Data lives in ../data: a text-only snapshot of
https://github.com/21ar/open-ui (guides, browse pages, library/index).
No videos or screenshots are stored locally; `media` fetches poster images
on demand into ../.cache/media/<code>/.

`update` pulls the latest corpus: via `git pull` when ../data is a git
checkout, or by a fresh sparse clone from upstream when it is a plain folder
(as shipped in the repository).

Python 3 stdlib only. Run `openui.py --help` for commands.
"""
from __future__ import annotations

import argparse
import csv
import difflib
import json
import re
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
DATA = SKILL_DIR / "data"
CACHE = SKILL_DIR / ".cache" / "media"
UPSTREAM = "https://github.com/21ar/open-ui.git"
SPARSE_DIRS = ["browse", "guides", "library/index"]
RAW_BASE = "https://raw.githubusercontent.com/21ar/open-ui/main/"
BLOB_BASE = "https://github.com/21ar/open-ui/blob/main/"
USER_AGENT = "ui-design-references/1.0 (+local reference lookup)"

STOPWORDS = {
    "a", "an", "the", "for", "with", "and", "or", "to", "in", "of", "on",
    "at", "by", "from", "how", "what", "when", "why", "that", "this", "it",
    "is", "are", "be", "as", "use", "using", "into", "my", "me", "like",
}


def setup_stdout() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def die(msg: str, code: int = 2) -> None:
    print(f"error: {msg}", file=sys.stderr)
    raise SystemExit(code)


def data_root() -> Path:
    if not (DATA / "guides" / "index.json").exists():
        die(
            f"Open UI corpus not found at {DATA}. "
            "Run the skill's install/update step (see SKILL.md, 'Updating the corpus')."
        )
    return DATA


def load_index() -> dict:
    return json.loads((data_root() / "guides" / "index.json").read_text(encoding="utf-8"))


def load_inventory() -> list[dict]:
    path = data_root() / "library" / "index" / "inventory.csv"
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", (text or "").lower())


def term_variants(term: str) -> list[str]:
    out = [term]
    if len(term) > 3 and term.endswith("s"):
        out.append(term[:-1])
    if len(term) > 5 and term.endswith("ing"):
        out.append(term[:-3])
    return out


def score_row(row: dict, terms: list[str], phrase: str) -> float:
    fields = [
        (row.get("title", ""), 8.0),
        (row.get("app", ""), 5.0),
        (row.get("interaction", ""), 3.0),
        (row.get("impacts", ""), 2.0),
        (row.get("category", ""), 2.0),
        (row.get("psychology", ""), 1.5),
        (row.get("description", ""), 1.0),
    ]
    low = [(text.lower(), weight) for text, weight in fields]
    total = 0.0
    for term in terms:
        matched = False
        for text, weight in low:
            for variant in term_variants(term):
                if variant in text:
                    matched = True
                    total += weight * min(text.count(variant), 3)
                    break
        if not matched:
            return 0.0
    if phrase and len(terms) > 1 and phrase in row.get("title", "").lower():
        total += 12.0
    return total


def cmd_search(args: argparse.Namespace) -> None:
    index = load_index()
    rows = load_inventory()
    query = " ".join(args.query)
    terms = [t for t in tokens(query) if t not in STOPWORDS]
    if not terms:
        die("empty query: pass 2-5 descriptive words, e.g. \"card stack swipe\"")
    phrase = " ".join(terms)

    sections = {"shots", "motion", "appsites"}
    hits = []
    for row in rows:
        if row.get("section") not in sections:
            continue
        if args.section and row["section"] != args.section:
            continue
        if args.app and args.app.lower() not in row.get("app", "").lower():
            continue
        score = score_row(row, terms, phrase)
        if score > 0:
            hits.append((score, row))
    hits.sort(key=lambda pair: (-pair[0], pair[1].get("section", ""), pair[1].get("title", "")))

    if args.json:
        payload = [
            {
                "score": round(score, 2),
                "reference_code": row["reference_code"],
                "section": row["section"],
                "app": row.get("app", ""),
                "title": row.get("title", ""),
                "tags": row.get("interaction", ""),
                "category": row.get("category", ""),
                "guide": str(DATA / index["entries"].get(row["reference_code"], "")),
            }
            for score, row in hits[: args.limit]
        ]
        print(json.dumps(payload, ensure_ascii=False, indent=1))
        return

    print(f"query: {query!r}  terms: {terms}")
    if not hits:
        print("No matching references. Try a concrete UI noun (dialog, card, slider, tabs,")
        print("bottom sheet, onboarding, carousel) or search tags: openui.py tags")
    else:
        for i, (score, row) in enumerate(hits[: args.limit], 1):
            code = row["reference_code"]
            guide = DATA / index["entries"].get(code, f"guides/references/{code}/DESIGN.md")
            print()
            print(f"{i}. {code}  [{row['section']}]  {row.get('app','')} · {row.get('title','')}")
            tags = row.get("interaction", "")
            if tags:
                print(f"   tags: {tags}")
            print(f"   guide: {guide}")

    # Matching app guides
    ql = query.lower()
    app_matches = [
        (name, path) for name, path in index["apps"].items()
        if any(t in name.lower() for t in terms) or ql == name.lower()
    ]
    if app_matches:
        print()
        print("Matching app guides:")
        for name, rel in app_matches[:5]:
            print(f"  {name}: {DATA / rel}")

    # Matching tags
    tags = load_tags()
    tag_matches = [
        (name, slug, count) for name, slug, count in tags
        if any(t in name.lower() for t in terms)
    ]
    if tag_matches:
        print()
        print("Matching tags (openui.py tag \"<name>\"):")
        for name, slug, count in tag_matches[:8]:
            print(f"  {name} ({count}) -> {DATA / 'browse' / slug}")

    print()
    print("Next: read the guide(s); openui.py media <reference_code> for poster frames.")


def cmd_app(args: argparse.Namespace) -> None:
    index = load_index()
    apps = index["apps"]
    wanted = args.name.strip()
    wl = wanted.lower()
    names = list(apps)

    def rank(name: str) -> tuple[int, str]:
        nl = name.lower()
        if nl == wl:
            return (0, nl)
        if nl.startswith(wl):
            return (1, nl)
        if wl in nl:
            return (2, nl)
        wt = set(tokens(wl))
        nt = set(tokens(nl))
        overlap = len(wt & nt) / max(1, len(wt))
        if overlap >= 0.99:
            return (3, nl)
        return (9, nl)

    ranked = sorted(((rank(n), n) for n in names), key=lambda pair: pair[0])
    matches = [n for r, n in ranked if r[0] < 9]
    if not matches:
        close = difflib.get_close_matches(wanted, names, n=5, cutoff=0.5)
        if close:
            print(f"No direct match for {wanted!r}. Did you mean: " + ", ".join(close))
        else:
            print(f"No app guide matches {wanted!r}. Try openui.py search \"{wanted}\"")
        return
    if len(matches) > 1 and not args.all:
        print(f"Matches for {wanted!r}: " + ", ".join(matches[:12]))
        print("Showing the closest one; pass --all to list every match.")
    shown = matches if args.all else matches[:1]
    inv = {r["reference_code"]: r for r in load_inventory()}
    for name in shown[: (len(shown) if args.all else 1)]:
        rel = apps[name]
        path = DATA / rel
        print()
        print(f"App: {name}")
        print(f"guide: {path}")
        text = path.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"OpenUI reference:\**\s*(\d+)", text)
        if m:
            print(f"primary reference: {m.group(1)}")
        m = re.search(r"\((?:\.\./)+browse/(app-[^)]+\.md)\)", text)
        if m and (DATA / "browse" / m.group(1)).exists():
            print(f"browse page: {DATA / 'browse' / m.group(1)}")
        codes = []
        for code in re.findall(r"references/(\d+)/DESIGN\.md", text):
            if code not in codes:
                codes.append(code)
        if codes:
            print(f"references ({len(codes)}):")
            for code in codes[: args.limit]:
                row = inv.get(code, {})
                title = row.get("title") or ""
                print(f"  {code}  {title}  -> {DATA / 'guides' / 'references' / code / 'DESIGN.md'}")
            if len(codes) > args.limit:
                print(f"  ... {len(codes) - args.limit} more (use --limit)")


def load_tags() -> list[tuple[str, str, int]]:
    path = data_root() / "browse" / "tags.md"
    text = path.read_text(encoding="utf-8", errors="replace")
    tags = []
    for name, slug, count in re.findall(r"\[([^\]]+)\]\((tag-[^)]+\.md)\) · (\d+)", text):
        name = name.replace("&amp;", "&")
        tags.append((name, slug, int(count)))
    return tags


def cmd_tags(args: argparse.Namespace) -> None:
    tags = load_tags()
    if not tags:
        die("browse/tags.md did not parse")
    tags.sort(key=lambda t: (-t[2], t[0].lower()))
    for name, slug, count in tags:
        print(f"{count:5d}  {name}  ({slug})")
    print(f"\n{len(tags)} tags. Use: openui.py tag \"<name>\"")


def cmd_tag(args: argparse.Namespace) -> None:
    tags = load_tags()
    wanted = args.name.strip().lower()
    exact = [t for t in tags if t[0].lower() == wanted]
    partial = [t for t in tags if wanted in t[0].lower()]
    matches = exact or partial
    if not matches:
        close = difflib.get_close_matches(wanted, [t[0].lower() for t in tags], n=5, cutoff=0.5)
        print(f"No tag matches {args.name!r}.", ("Did you mean: " + ", ".join(close)) if close else "")
        print("Run: openui.py tags")
        return
    if len(matches) > 1:
        print("Matching tags: " + ", ".join(f"{n} ({c})" for n, _, c in matches[:15]))
    name, slug, count = matches[0]
    page = DATA / "browse" / slug
    print(f"\nTag: {name}  ({count} entries)")
    print(f"browse page: {page}")
    stem = slug[len("tag-"):-len(".md")]
    tag_guide = DATA / "guides" / "tags" / f"{stem}-filters" / "DESIGN.md"
    if tag_guide.exists():
        print(f"tag guide: {tag_guide}")
    inv = {r["reference_code"]: r for r in load_inventory()}
    entries = re.findall(
        r"^- ([^·\n]+) · \[(.+)\]\([^)]*#entry-(\d+)\)",
        page.read_text(encoding="utf-8", errors="replace"),
        flags=re.M,
    )
    print(f"entries shown: {min(len(entries), args.limit)} of {len(entries)}")
    for kind, title, code in entries[: args.limit]:
        row = inv.get(code, {})
        app = row.get("app", "")
        print(f"  {code}  [{kind.strip()}]  {app} · {title}  -> {DATA / 'guides' / 'references' / code / 'DESIGN.md'}")


def resolve_entry(code: str) -> tuple[str | None, str | None]:
    index = load_index()
    code = code.strip()
    if code in index["entries"]:
        return code, index["entries"][code]
    if code in index["legacy_entries"]:
        rel = index["legacy_entries"][code]
        m = re.search(r"references/(\d+)/", rel)
        return (m.group(1) if m else None), rel
    for key, rel in index["legacy_entries"].items():
        if code in key:
            m = re.search(r"references/(\d+)/", rel)
            return (m.group(1) if m else None), rel
    direct = f"guides/references/{code}/DESIGN.md"
    if (DATA / direct).exists():
        return code, direct
    return None, None


def cmd_ref(args: argparse.Namespace) -> None:
    code, rel = resolve_entry(args.code)
    if not rel:
        print(f"No reference found for {args.code!r}. Try openui.py search \"<query>\".")
        return
    inv = {r["reference_code"]: r for r in load_inventory()}
    row = inv.get(code or "", {})
    print(f"reference: {code}")
    if row:
        print(f"section: {row.get('section')}  app: {row.get('app')}  title: {row.get('title')}")
        if row.get("interaction"):
            print(f"tags: {row['interaction']}")
        if row.get("description"):
            print(f"summary: {row['description'][:400]}")
    print(f"guide: {DATA / rel}")
    print(f"next: read the guide, then openui.py media {code}")


def quote_path(rel: str) -> str:
    return urllib.parse.quote(urllib.parse.unquote(rel), safe="/")


def cmd_media(args: argparse.Namespace) -> None:
    code, rel = resolve_entry(args.code)
    if not rel:
        print(f"No reference found for {args.code!r}.")
        return
    guide = DATA / rel
    text = guide.read_text(encoding="utf-8", errors="replace")
    refs = []
    for m in re.findall(r"library/by-app/[^\s\)\"'<>]+?\.(?:mp4|png|jpg|jpeg|webp|gif)", text):
        if m not in refs:
            refs.append(m)
    images = [r for r in refs if not r.lower().endswith(".mp4")]
    videos = [r for r in refs if r.lower().endswith(".mp4")]
    notes = []
    for h in re.findall(r"images/([0-9a-f]{8,})/DESIGN\.md", text):
        p = DATA / "guides" / "images" / h / "DESIGN.md"
        if p.exists() and str(p) not in notes:
            notes.append(str(p))

    print(f"reference: {code}")
    print(f"guide: {guide}")
    if not refs:
        print("no media links found in this guide")
    if args.list:
        for r in images:
            print(f"image: {RAW_BASE}{quote_path(r)}")
        for r in videos:
            print(f"video: {BLOB_BASE}{quote_path(r)}")
    else:
        dest_dir = CACHE / (code or "misc")
        for r in images[: args.max]:
            name = Path(r).name
            dest = dest_dir / name
            url = RAW_BASE + quote_path(r)
            if not dest.exists():
                dest_dir.mkdir(parents=True, exist_ok=True)
                try:
                    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
                    with urllib.request.urlopen(req, timeout=30) as resp:
                        dest.write_bytes(resp.read())
                except Exception as exc:  # noqa: BLE001
                    print(f"warning: could not download {url}: {exc}")
                    continue
            print(f"image: {dest}")
        if len(images) > args.max:
            print(f"({len(images) - args.max} more images omitted; pass --max N or --list)")
    for v in videos[:1]:
        print(f"video (for the user, not playable by the agent): {BLOB_BASE}{quote_path(v)}")
    for n in notes:
        print(f"image notes: {n}")


def sparse_fetch(dest: Path) -> None:
    """Fetch a fresh text-only sparse checkout of upstream into dest."""
    if shutil.which("git") is None:
        die("git is required to update the corpus (install git, or reinstall the skill)")
    tmp = dest.parent / (dest.name + ".new")
    old = dest.parent / (dest.name + ".old")
    for path in (tmp, old):
        if path.exists():
            shutil.rmtree(path)
    steps = [
        ["git", "clone", "--filter=blob:none", "--no-checkout", "--depth", "1", UPSTREAM, str(tmp)],
        ["git", "-C", str(tmp), "sparse-checkout", "set", *SPARSE_DIRS],
        ["git", "-C", str(tmp), "checkout"],
    ]
    for cmd in steps:
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            shutil.rmtree(tmp, ignore_errors=True)
            die("update failed: " + (res.stderr.strip() or res.stdout.strip() or "git error"))
    if dest.exists():
        dest.rename(old)
    try:
        tmp.rename(dest)
    except OSError as exc:
        if old.exists() and not dest.exists():
            old.rename(dest)
        die(f"could not replace {dest}: {exc}")
    shutil.rmtree(old, ignore_errors=True)


def cmd_update(args: argparse.Namespace) -> None:
    if (DATA / ".git").exists():
        res = subprocess.run(
            ["git", "-C", str(DATA), "pull", "--ff-only"],
            capture_output=True, text=True,
        )
        print(res.stdout.strip())
        if res.stderr.strip():
            print(res.stderr.strip(), file=sys.stderr)
        if res.returncode != 0:
            raise SystemExit(res.returncode)
    else:
        print(f"bundled corpus found in {DATA}; fetching the latest text corpus from {UPSTREAM} ...")
        sparse_fetch(DATA)
        print("replaced data/ with a fresh sparse checkout (git history is now in data/.git)")
    log = subprocess.run(
        ["git", "-C", str(DATA), "log", "-1", "--format=%h %ad %s", "--date=short"],
        capture_output=True, text=True,
    )
    print("now at:", log.stdout.strip())


def cmd_info(args: argparse.Namespace) -> None:
    index = load_index()
    tags = load_tags()
    commit = ""
    if (DATA / ".git").exists():
        log = subprocess.run(
            ["git", "-C", str(DATA), "log", "-1", "--format=%h %ad %s", "--date=short"],
            capture_output=True, text=True,
        )
        commit = log.stdout.strip()
    print(f"skill dir: {SKILL_DIR}")
    print(f"data dir: {DATA}")
    print(f"upstream commit: {commit or 'bundled snapshot (run update to fetch the git checkout)'}")
    print(f"apps: {len(index['apps'])}")
    print(f"references: {len(index['entries'])}")
    print(f"image notes: {len(index['images'])}")
    print(f"tags: {len(tags)}")
    print(f"media cache: {CACHE} ({'exists' if CACHE.exists() else 'empty'})")


def main() -> None:
    setup_stdout()
    parser = argparse.ArgumentParser(
        prog="openui.py",
        description="Look up Open UI design references (apps, interactions, motion, tags).",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("search", help="search references by words (title, app, tags, description)")
    p.add_argument("query", nargs="+")
    p.add_argument("--limit", type=int, default=8)
    p.add_argument("--section", choices=["shots", "motion", "appsites"])
    p.add_argument("--app")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_search)

    p = sub.add_parser("app", help="find an app guide by name")
    p.add_argument("name")
    p.add_argument("--all", action="store_true", help="show every matching app")
    p.add_argument("--limit", type=int, default=25)
    p.set_defaults(func=cmd_app)

    p = sub.add_parser("tags", help="list all interaction tags with counts")
    p.set_defaults(func=cmd_tags)

    p = sub.add_parser("tag", help="open a tag: page, guide and matching references")
    p.add_argument("name")
    p.add_argument("--limit", type=int, default=30)
    p.set_defaults(func=cmd_tag)

    p = sub.add_parser("ref", help="resolve a reference code or legacy id to its guide")
    p.add_argument("code")
    p.set_defaults(func=cmd_ref)

    p = sub.add_parser("media", help="download poster frames for a reference and print video URL")
    p.add_argument("code")
    p.add_argument("--list", action="store_true", help="only list URLs, do not download")
    p.add_argument("--max", type=int, default=6, help="max images to download (default 6)")
    p.set_defaults(func=cmd_media)

    p = sub.add_parser("update", help="pull the latest text corpus from GitHub")
    p.set_defaults(func=cmd_update)

    p = sub.add_parser("info", help="show corpus stats")
    p.set_defaults(func=cmd_info)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
