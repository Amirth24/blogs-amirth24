#!/usr/bin/env python3
"""Verify the built Hugo output: JSON-LD validity, figures, OG tags, RSS, assets.

Parses the HTML with a real parser rather than regex, because Hugo's minifier
drops attribute quotes (type=application/ld+json) and rewrites quoting.
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path("public")
POST = ROOT / "posts" / "inbox-agent-that-doesnt-delete" / "index.html"
fails, warns = [], []


def check(cond, msg):
    print(("  ok    " if cond else "  FAIL  ") + msg)
    if not cond:
        fails.append(msg)


class Head(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.meta = {}
        self.jsonld = []
        self.raw_html = None
        self._script = None
        self._buf = []
        self._in_head = False
        self.imgs = []
        self.figcaptions = []
        self._figdepth = 0
        self._capbuf = None

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        if tag == "head":
            self._in_head = True
        elif tag == "meta" and self._in_head:
            key = a.get("property") or a.get("name")
            if key:
                self.meta[key] = a.get("content", "")
        elif tag == "script" and a.get("type") == "application/ld+json":
            self._script = "jsonld"
            self._buf = []
        elif tag in ("link",) and self._in_head:
            if a.get("rel") == "canonical":
                self.meta["canonical"] = a.get("href", "")
        elif tag == "title" and self._in_head:
            self._script = "title"
            self._buf = []
        elif tag == "figure":
            self._figdepth += 1
        elif tag == "img":
            self.imgs.append(a)
        elif tag == "figcaption":
            self._capbuf = []

    def handle_data(self, data):
        if self._script:
            self._buf.append(data)
        if self._capbuf is not None:
            self._capbuf.append(data)

    def handle_endtag(self, tag):
        if tag == "head":
            self._in_head = False
        if tag == "script" and self._script == "jsonld":
            self.jsonld.append("".join(self._buf))
            self._script = None
        if tag == "title" and self._script == "title":
            self.meta["title"] = "".join(self._buf).strip()
            self._script = None
        if tag == "figure" and self._figdepth:
            self._figdepth -= 1
        if tag == "figcaption" and self._capbuf is not None:
            self.figcaptions.append(" ".join("".join(self._capbuf).split()))
            self._capbuf = None


print("== built post ==")
check(POST.exists(), f"{POST} exists")
html = POST.read_text(encoding="utf-8")
print(f"        {len(html)} bytes")
p = Head()
p.feed(html)

print("\n== JSON-LD ==")
check(len(p.jsonld) == 1, f"exactly 1 ld+json block (found {len(p.jsonld)})")
ld = None
if p.jsonld:
    raw = p.jsonld[0].strip()
    check(not raw.startswith('"'), "block is NOT a quoted JS string literal (double-escaping bug)")
    try:
        ld = json.loads(raw)
        check(isinstance(ld, dict), f"parses to a JSON object (got {type(ld).__name__})")
    except Exception as e:
        check(False, f"ld+json parses: {e}")
        print("        first 200 chars:", raw[:200])
if isinstance(ld, dict):
    print("        " + json.dumps(ld, indent=2).replace("\n", "\n        "))
    graph = ld.get("@graph", [ld])
    nodes = {n.get("@id"): n for n in graph if isinstance(n, dict)}
    check(ld.get("@context") == "https://schema.org", "@context is schema.org")
    posts = [n for n in graph if n.get("@type") == "BlogPosting"]
    check(len(posts) == 1, f"exactly one BlogPosting node (found {len(posts)})")
    post = posts[0] if posts else {}
    for k in ("@type", "headline", "description", "datePublished", "url", "image",
              "author", "keywords", "inLanguage", "wordCount"):
        check(k in post, f"field '{k}' present")
    author = nodes.get(post.get("author", {}).get("@id"), post.get("author", {}))
    check(author.get("name") == "Amirthanathan R", "author.name correct")
    check(str(post.get("image", "")).startswith("https://"), "image absolute")
    check("</script" not in json.dumps(ld).lower(), "no script-close injection possible")

print("\n== head metadata ==")
for k in ("description", "canonical", "og:type", "og:title", "og:description", "og:url",
          "og:site_name", "og:image", "og:image:width", "og:image:height", "og:image:alt",
          "twitter:card", "twitter:title", "twitter:description", "twitter:image"):
    v = p.meta.get(k, "")
    check(bool(v), f"{k} = {v[:80]!r}")
check(p.meta.get("og:image", "").endswith("/og/inbox-agent-that-doesnt-delete.png"),
      "og:image uses the PER-POST card from front matter")
check(p.meta.get("twitter:image") == p.meta.get("og:image"), "twitter:image == og:image")
check(p.meta.get("og:type") == "article", "og:type is article on a post")

print("\n== figures in the built page ==")
check(len(p.imgs) == 3, f"3 <img> in the post (found {len(p.imgs)})")
check(len(p.figcaptions) == 3, f"3 <figcaption> (found {len(p.figcaptions)})")
for img in p.imgs:
    src = img.get("src", "")
    alt = img.get("alt", "")
    check(src.startswith("/img/fig-") and src.endswith(".svg"), f"site-relative svg src: {src}")
    check(len(alt) > 80, f"alt text is descriptive ({len(alt)} chars)")
    check(img.get("width") and img.get("height"), f"width/height present (no layout shift): {img.get('width')}x{img.get('height')}")
for c in p.figcaptions:
    print(f"        caption: {c}")

print("\n== static assets on disk ==")
for f in ("img/fig-1-two-jobs.svg", "img/fig-2-keep-archive.svg", "img/fig-3-before-after.svg",
          "og/inbox-agent-that-doesnt-delete.png", "og-default.png", "robots.txt"):
    fp = ROOT / f
    check(fp.exists(), f"public/{f} ({fp.stat().st_size if fp.exists() else 0} bytes)")
if (ROOT / "img" / "fig-2-keep-archive.svg").exists():
    svg = (ROOT / "img" / "fig-2-keep-archive.svg").read_text(encoding="utf-8")
    check("<title>" in svg, "SVG carries an accessible <title>")
    check("&lt;vendor&gt;" in svg, "SVG text is XML-escaped ('<vendor>' renders literally)")

print("\n== RSS feed ==")
rss_p = ROOT / "index.xml"
check(rss_p.exists(), "public/index.xml exists")
if rss_p.exists():
    raw = rss_p.read_text(encoding="utf-8")
    items = raw.count("<item>")
    # one feed item per published post: count the built post pages instead of
    # hard-coding a number, which broke the deploy when a stub post was removed
    built = len([d for d in (ROOT / "posts").iterdir() if (d / "index.html").exists()])
    check(built >= 1 and items == built, f"feed items ({items}) match built posts ({built})")
    check("<content:encoded>" in raw, "content:encoded present (dev.to import guard)")
    check("<![CDATA[" in raw, "content is wrapped in a real CDATA section")
    check("&lt;![CDATA[" not in raw, "CDATA opener is not escaped to &lt;![CDATA[")
    check("<category>" in raw, "categories from tags present")
    check("<pubDate>" in raw, "pubDate present")
    check("<guid" in raw, "guid present")
    item = raw.split("<item>")[1] if "<item>" in raw else ""
    check("<figure>" in item, "figures present inside the feed item body")
    check("fig-1-two-jobs.png" in item, "feed carries absolute figure URLs (PNG twins)")
    srcs = re.findall(r'src="(https://[^"]+/img/[^"]+)"', item)
    check(bool(srcs) and all(s.endswith((".png", ".jpg", ".jpeg")) for s in srcs),
          f"feed images are raster, not SVG ({len(srcs)} found)")
    missing = [s for s in srcs if not (ROOT / "img" / s.rsplit("/", 1)[1]).exists()]
    check(not missing, f"every feed image exists in the build ({missing or 'all present'})")
    m = re.search(r"<content:encoded><!\[CDATA\[(.*?)\]\]></content:encoded>", raw, re.S)
    check(m is not None, "content:encoded uses <![CDATA[...]]> exactly")
    if m:
        check("]]>" not in m.group(1), "no early ']]>' inside the CDATA payload")
        print(f"        CDATA payload: {len(m.group(1))} chars of raw HTML")
    try:
        ET.fromstring(raw)
        check(True, "feed is well-formed XML")
    except ET.ParseError as e:
        check(False, f"feed is well-formed XML: {e}")
    check("600-char" not in item, "no stub placeholder in feed")

print("\n== summary ==")
for w in warns:
    print(f"  warn  {w}")
print(f"  {'PASS' if not fails else 'FAIL'} — {len(fails)} failure(s)")
sys.exit(0 if not fails else 1)
