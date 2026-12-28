#!/usr/bin/env python3
"""Render the post figures to 2x PNGs for syndication (dev.to drops SVG imports).

The site keeps serving the SVGs; only the RSS feed links the PNGs.
Usage: python3 scripts/render_figure_pngs.py   (needs chromium on PATH)
"""
import re
import subprocess
import tempfile
from pathlib import Path

IMG = Path(__file__).resolve().parent.parent / "static" / "img"

for svg in sorted(IMG.glob("fig-*.svg")):
    m = re.search(r'viewBox="0 0 (\d+) (\d+)"', svg.read_text(encoding="utf-8"))
    w, h = int(m.group(1)), int(m.group(2))
    out = svg.with_suffix(".png")
    with tempfile.TemporaryDirectory() as profile:
        subprocess.run(
            ["chromium", "--headless=new", "--no-sandbox", "--disable-gpu",
             f"--user-data-dir={profile}", "--force-device-scale-factor=2",
             f"--window-size={w},{h}", "--hide-scrollbars",
             f"--screenshot={out}", svg.as_uri()],
            check=True, capture_output=True, timeout=60,
        )
    print(f"{out.name}: {out.stat().st_size} bytes ({w*2}x{h*2} expected)")
