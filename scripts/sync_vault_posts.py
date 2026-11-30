#!/usr/bin/env python3
"""Sync vault Post/ (status: ready|published) into Hugo content/posts/.

Usage: uv run --no-project python3 scripts/sync_vault_posts.py

Source:  $OBSIDIAN_VAULT_PATH/Post/*.md  (same env var the rest of the Hermes
         setup uses for the vault; falls back to the default vault location
         below if unset, so this still works with no config on the original
         machine)
Target:  content/posts/<slug>.md  (this Hugo project)

Only files with frontmatter status: ready or status: published are synced.
draft/template files (leading underscore, or status: draft) are skipped.

To move this to another machine: set OBSIDIAN_VAULT_PATH in the shell/.env
on that machine and nothing else here needs to change.
"""
import os
import re
import sys
from pathlib import Path

DEFAULT_VAULT_PATH = "~/Documents/hermes/vaults/knowledge_base/SecondBrain"
VAULT_PATH = Path(os.environ.get("OBSIDIAN_VAULT_PATH", DEFAULT_VAULT_PATH)).expanduser()
VAULT_POST_DIR = VAULT_PATH / "Post"
HUGO_CONTENT_DIR = Path(__file__).resolve().parent.parent / "content" / "posts"

FRONTMATTER_RE = re.compile(r"^---\n(.*?\n)---\n(.*)$", re.DOTALL)
WIKILINK_RE = re.compile(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]")


def parse_frontmatter(text):
    m = FRONTMATTER_RE.match(text)
    if not m:
        return {}, text
    fm_text, body = m.group(1), m.group(2)
    fm = {}
    for line in fm_text.split("\n"):
        if not line.strip() or ":" not in line:
            continue
        key, _, val = line.partition(":")
        key = key.strip()
        val = val.strip()
        if val.startswith("[") and val.endswith("]"):
            items = [v.strip().strip('"').strip("'") for v in val[1:-1].split(",") if v.strip()]
            fm[key] = items
        else:
            fm[key] = val.strip('"').strip("'")
    return fm, body


def slugify(name):
    s = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return s or "untitled"


def strip_wikilinks(body):
    def repl(m):
        return m.group(2) if m.group(2) else m.group(1)
    return WIKILINK_RE.sub(repl, body)


def to_hugo_frontmatter(fm):
    lines = ["---"]
    lines.append(f'title: "{fm.get("title", "Untitled")}"')
    lines.append(f'date: {fm.get("date", "2026-01-01")}')
    lines.append("draft: false")
    tags = fm.get("tags", [])
    if isinstance(tags, str):
        tags = [t.strip() for t in tags.split(",") if t.strip()]
    lines.append("tags: [" + ", ".join(f'"{t}"' for t in tags) + "]")
    if fm.get("summary"):
        lines.append(f'description: "{fm["summary"]}"')
    lines.append("---")
    return "\n".join(lines)


def main():
    if not VAULT_POST_DIR.exists():
        print(f"No vault Post/ dir at {VAULT_POST_DIR}", file=sys.stderr)
        return 1
    HUGO_CONTENT_DIR.mkdir(parents=True, exist_ok=True)

    synced, skipped = [], []
    for f in sorted(VAULT_POST_DIR.glob("*.md")):
        if f.name.startswith("_"):
            continue
        text = f.read_text(encoding="utf-8")
        fm, body = parse_frontmatter(text)
        status = fm.get("status", "draft")
        if status not in ("ready", "published"):
            skipped.append((f.name, status))
            continue
        slug = fm.get("slug") or slugify(f.stem)
        body = strip_wikilinks(body)
        out = to_hugo_frontmatter(fm) + "\n\n" + body.strip() + "\n"
        target = HUGO_CONTENT_DIR / f"{slug}.md"
        target.write_text(out, encoding="utf-8")
        synced.append((f.name, slug))

    print(f"Synced {len(synced)} post(s):")
    for name, slug in synced:
        print(f"  {name} -> content/posts/{slug}.md")
    print(f"Skipped {len(skipped)} (not ready/published):")
    for name, status in skipped:
        print(f"  {name} (status: {status})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
