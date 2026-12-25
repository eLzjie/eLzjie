"""Exports a small set of letters as paths, so the daily graph (signal.mjs) needs no fonts. Run: python build/glyphs.py"""
import json, os, string
from brand import *

CHARS = string.ascii_letters + string.digits + " ,.+:/_-"
out = {}
for key, kind, wght in (("sans", "sans", 600), ("mono", "mono", 400)):
    glyphs = {}
    for c in CHARS:
        d = text(c, 0, 0, 100, kind=kind, wght=wght).split(' d="')[1][:-3]
        glyphs[c] = [d, round(width(c, 100, kind=kind, wght=wght), 1)]
    out[key] = glyphs
with open(os.path.join(os.path.dirname(__file__), "glyphs.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(out, f, separators=(",", ":"))
print("glyphs.json", os.path.getsize(f.name) // 1024, "KB")
