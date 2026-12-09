#!/usr/bin/env python3
"""Generate the post's figures as standalone SVG in the site's design tokens.

Cards are drawn on the site's light surface so they read as intentional
"figure cards" in both light and dark mode (an <img>-embedded SVG cannot see
the page's CSS variables or webfonts, so everything is explicit here).

Run: python3 scripts/make_figures.py
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "static" / "img"
OUT.mkdir(parents=True, exist_ok=True)

BG = "#f7f7f5"
INK = "#1b1d20"
BODY = "#474c52"
META = "#686e75"
RULE = "#e2e1dd"
ACCENT = "#27655f"
GOLD = "#7d621f"

SERIF = "Fraunces, 'Iowan Old Style', Georgia, 'Times New Roman', serif"
SANS = "'Spline Sans', -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', ui-monospace, Consolas, monospace"


def head(w, h, label, title=None):
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">',
        f'<title>{esc(title or label)}</title>',
        f'<rect width="{w}" height="{h}" fill="{BG}"/>',
        f'<rect x="0" y="0" width="6" height="{h}" fill="{ACCENT}"/>',
        f'<text x="56" y="46" font-family="{MONO}" font-size="12" letter-spacing="1.6" fill="{ACCENT}">{label}</text>',
    ]
    return parts


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def fig_two_jobs():
    w, h = 1040, 260
    p = head(w, h, "FIG. 1 — TWO JOBS, ONE FILE",
             "Two scheduled jobs connected by one file: 09:00 triage, 09:05 writes last-briefing.md, 10:00 standup reads it")
    y = 150
    p.append(f'<line x1="56" y1="{y}" x2="{w-56}" y2="{y}" stroke="{RULE}" stroke-width="2"/>')
    nodes = [
        ("09:00", "triage", ["sender + subject only", "archive = remove INBOX"], 150),
        ("09:05", "one file", ["last-briefing.md", "date checked before use"], 520),
        ("10:00", "standup", ["mail + signals + roll call", "posted to #daily-standup"], 890),
    ]
    for stamp, name, lines, x in nodes:
        p.append(f'<circle cx="{x}" cy="{y}" r="7" fill="{ACCENT}"/>')
        p.append(f'<text x="{x}" y="{y-44}" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{META}">{stamp}</text>')
        p.append(f'<text x="{x}" y="{y-16}" text-anchor="middle" font-family="{SERIF}" font-size="21" font-weight="600" fill="{INK}">{name}</text>')
        for i, ln in enumerate(lines):
            p.append(f'<text x="{x}" y="{y+34+i*19}" text-anchor="middle" font-family="{SANS}" font-size="13.5" fill="{BODY}">{esc(ln)}</text>')
    p.append("</svg>")
    return "\n".join(p)


def fig_keep_archive():
    w, h = 1040, 400
    p = head(w, h, "FIG. 2 — WHAT STAYS, WHAT MOVES",
             "What stays in the inbox under IMPORTANT, and what is archived to a label")
    cx = w // 2
    p.append(f'<line x1="{cx}" y1="88" x2="{cx}" y2="{h-56}" stroke="{RULE}" stroke-width="1"/>')

    def col(x, anchor, header, colour, items):
        p.append(f'<text x="{x}" y="116" text-anchor="{anchor}" font-family="{MONO}" font-size="12" letter-spacing="1.4" fill="{colour}">{header}</text>')
        for i, (t, note) in enumerate(items):
            yy = 158 + i * 46
            p.append(f'<text x="{x}" y="{yy}" text-anchor="{anchor}" font-family="{SANS}" font-size="15" fill="{INK}">{esc(t)}</text>')
            p.append(f'<text x="{x}" y="{yy+18}" text-anchor="{anchor}" font-family="{SANS}" font-size="12.5" fill="{META}">{esc(note)}</text>')

    keep = [
        ("login / 2FA codes", "worthless anywhere but the inbox"),
        ("money that needs action", "unpaid bills, overage alerts"),
        ("real human mail", "work, recruiters, onboarding"),
        ("deadlines", "assessments, appointments"),
    ]
    arch = [
        ("newsletters, marketing", "→ Newsletter"),
        ("statements, receipts", "→ personal-fin/statements"),
        ("job alerts", "→ Job-Alerts"),
        ("vendor notifications", "→ Tech/<vendor>"),
    ]
    col(cx - 40, "end", "STAYS IN INBOX · IMPORTANT", ACCENT, keep)
    col(cx + 40, "start", "ARCHIVED TO A LABEL", META, arch)
    p.append(f'<text x="{cx}" y="{h-22}" text-anchor="middle" font-family="{MONO}" font-size="11.5" fill="{GOLD}">ambiguous → review bucket, never a guess</text>')
    p.append("</svg>")
    return "\n".join(p)


def fig_before_after():
    w, h = 1040, 250
    p = head(w, h, "FIG. 3 — INBOX, BEFORE AND AFTER",
             "Inbox size before and after the backlog pass: 1,201 messages down to 83")
    x0, x1 = 56, w - 220
    rows = [("before — 1,201 messages", 1.0, RULE, INK),
            ("after — 83 messages, all kept on purpose", 83 / 1201, ACCENT, ACCENT)]
    for i, (label, frac, fill, txt) in enumerate(rows):
        y = 100 + i * 62
        p.append(f'<text x="{x0}" y="{y-8}" font-family="{SANS}" font-size="13.5" fill="{BODY}">{esc(label)}</text>')
        p.append(f'<rect x="{x0}" y="{y}" width="{x1-x0}" height="18" fill="none" stroke="{RULE}"/>')
        p.append(f'<rect x="{x0}" y="{y}" width="{max(4,(x1-x0)*frac):.1f}" height="18" fill="{fill}"/>')
    p.append(f'<text x="{w-56}" y="{h-26}" text-anchor="end" font-family="{MONO}" font-size="11.5" fill="{META}">0 deleted · read state untouched</text>')
    p.append("</svg>")
    return "\n".join(p)


for name, fn in [("fig-1-two-jobs.svg", fig_two_jobs),
                 ("fig-2-keep-archive.svg", fig_keep_archive),
                 ("fig-3-before-after.svg", fig_before_after)]:
    path = OUT / name
    path.write_text(fn(), encoding="utf-8")
    print("wrote", path, path.stat().st_size, "bytes")
