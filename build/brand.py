"""Brand kit for the profile images: tokens, type turned into outlines, icons, light.

GitHub shows README images as sandboxed <img> SVGs: no scripts, no web fonts. So every word is shaped with the
real typefaces (Vend Sans, Geist Mono, both OFL) and drawn as paths, and all motion is CSS inside the SVG.
"""
import functools, io, math, os, random, sys

PYLIB = os.environ.get("BRAND_PYLIB")
if PYLIB:
    sys.path.insert(0, PYLIB)
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

FONTS = os.environ.get("BRAND_FONTS", os.path.join(os.path.dirname(__file__), "fonts"))
NIGHT, RAISE, INK, INK2, INK3, SIGNAL = "#07060b", "#110f18", "#f2f0f8", "#aba6bb", "#847e96", "#9d5cff"
FILES = {"sans": "VendSans.ttf", "mono": "GeistMono.ttf"}

# lucide icons (ISC licence), 24 x 24, the same six as the site's pipeline
ICONS = {
    "click": ["M14 4.1 12 6", "m5.1 8-2.9-.8", "m6 12-1.9 2", "M7.2 2.2 8 5.1",
              "M9.037 9.69a.498.498 0 0 1 .653-.653l11 4.5a.5.5 0 0 1-.074.949l-4.349 1.041a1 1 0 0 0-.74.739l-1.04 4.35a.5.5 0 0 1-.95.074z"],
    "eye": ["M2.062 12.348a1 1 0 0 1 0-.696 10.75 10.75 0 0 1 19.876 0 1 1 0 0 1 0 .696 10.75 10.75 0 0 1-19.876 0", "M15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0"],
    "lead": ["m16 11 2 2 4-4", "M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2", "M13 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0"],
    "crm": ["M16 2v2", "M7 22v-2a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v2", "M8 2v2", "M15 11a3 3 0 1 1-6 0 3 3 0 0 1 6 0",
            "M5 4h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z"],
    "mail": ["M14.536 21.686a.5.5 0 0 0 .937-.024l6.5-19a.496.496 0 0 0-.635-.635l-19 6.5a.5.5 0 0 0-.024.937l7.93 3.18a2 2 0 0 1 1.112 1.11z", "m21.854 2.147-10.94 10.939"],
    "cart": ["M9 21a1 1 0 1 1-2 0 1 1 0 0 1 2 0", "M20 21a1 1 0 1 1-2 0 1 1 0 0 1 2 0",
             "M2.05 2.05h2l2.66 12.42a2 2 0 0 0 2 1.58h9.78a2 2 0 0 0 1.95-1.57l1.65-7.43H5.12"],
    "check": ["M20 6 9 17l-5-5"],
}


@functools.lru_cache(None)
def face(kind, wght):
    """One static weight of a variable font, as (hb font, units per em)."""
    f = TTFont(os.path.join(FONTS, FILES[kind]))
    f = instantiateVariableFont(f, {"wght": wght})
    buf = io.BytesIO()
    f.save(buf)
    hbf = hb.Font(hb.Face(buf.getvalue()))
    return hbf, f["head"].unitsPerEm


def shape(text, size, kind="sans", wght=700, tracking=0.0):
    """Shape text. Returns ([(glyph id, x)], width) in px; tracking is in em."""
    font, upem = face(kind, wght)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"kern": True, "liga": False})
    k, x, out = size / upem, 0.0, []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        out.append((info.codepoint, x + pos.x_offset * k))
        x += pos.x_advance * k + tracking * size
    return out, x - tracking * size


def width(text, size, **kw):
    return shape(text, size, **kw)[1]


def n(v):
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


def text(t, x, y, size, fill=INK, anchor="start", cls="", kind="sans", wght=700, tracking=0.0):
    """Text as one <path>. y is the baseline."""
    font, upem = face(kind, wght)
    glyphs, w = shape(t, size, kind, wght, tracking)
    x0 = x - (w if anchor == "end" else w / 2 if anchor == "middle" else 0)
    k, d = size / upem, []
    for gid, gx in glyphs:
        ox = x0 + gx
        pt = lambda px, py: f"{n(ox + px * k)} {n(y - py * k)}"
        fn = hb.DrawFuncs()
        fn.set_move_to_func(lambda px, py, _: d.append("M" + pt(px, py)))
        fn.set_line_to_func(lambda px, py, _: d.append("L" + pt(px, py)))
        fn.set_quadratic_to_func(lambda ax, ay, px, py, _: d.append("Q" + pt(ax, ay) + " " + pt(px, py)))
        fn.set_cubic_to_func(lambda ax, ay, bx, by, px, py, _: d.append("C" + pt(ax, ay) + " " + pt(bx, by) + " " + pt(px, py)))
        fn.set_close_path_func(lambda _: d.append("Z"))
        font.draw_glyph(gid, fn, None)
    c = f' class="{cls}"' if cls else ""
    return f'<path{c} fill="{fill}" d="{"".join(d)}"/>'


def icon(name, cx, cy, size, stroke=INK, sw=1.75, cls=""):
    k = size / 24
    c = f' class="{cls}"' if cls else ""
    paths = "".join(f'<path d="{p}"/>' for p in ICONS[name])
    return f'<g{c} transform="translate({n(cx - size / 2)} {n(cy - size / 2)}) scale({k:.3f})" fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{paths}</g>'


def mark(x, y, h):
    """The EC mark (viewBox 8 12 50 40), top left at x, y."""
    k = h / 40
    return (f'<g transform="translate({n(x - 8 * k)} {n(y - 12 * k)}) scale({k:.3f})"><g fill="none" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="M27 18H13v28h14" stroke="{INK}"/><path d="M52.2 22.8A13 13 0 1 0 52.2 41.2" stroke="{INK}"/><path d="M13 32h11" stroke="{SIGNAL}"/></g>'
            f'<circle cx="43" cy="32" r="4.25" fill="{SIGNAL}"/></g>')


def light(w, h, bx):
    """The beam from the top of the frame, as on the site."""
    return (f'<radialGradient id="glow" gradientUnits="userSpaceOnUse" cx="{n(bx)}" cy="0" r="{n(h * .75)}" gradientTransform="translate({n(bx)} 0) scale(.55 1) translate({n(-bx)} 0)">'
            f'<stop offset="0" stop-color="#d6c8ff" stop-opacity=".42"/><stop offset=".35" stop-color="#b79dff" stop-opacity=".14"/><stop offset="1" stop-color="{SIGNAL}" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="cone" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d6c8ff" stop-opacity=".34"/><stop offset="1" stop-color="#d6c8ff" stop-opacity="0"/></linearGradient>'
            f'<filter id="soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="22"/></filter>',
            f'<rect width="{w}" height="{h}" fill="url(#glow)"/><path class="beam" d="M{n(bx - 34)} -50H{n(bx + 34)}L{n(bx + w * .2)} {h}H{n(bx - w * .2)}Z" fill="url(#cone)" filter="url(#soft)"/>')


def dust(w, h, bx, count, seed=11, live=0.4):
    """Motes in the light; some of them drift and twinkle."""
    r, out = random.Random(seed), []
    for i in range(count):
        near = r.random() < 0.55
        x = bx + (r.random() - .5) * w * .42 if near else r.random() * w
        y = r.random() * h * (.8 if near else 1)
        s, o, c = .7 + r.random() * 1.3, .16 + r.random() * .5, "#cbb6ff" if r.random() < .3 else "#fff"
        a = f' class="m" style="animation-duration:{n(5 + r.random() * 7)}s;animation-delay:-{n(r.random() * 9)}s"' if r.random() < live else ""
        out.append(f'<circle{a} cx="{n(x)}" cy="{n(y)}" r="{n(s)}" fill="{c}" opacity="{o:.2f}"/>')
    return "".join(out)


BASE_CSS = """
.m{animation:m 8s ease-in-out infinite alternate}
@keyframes m{from{transform:translate(0,0)}to{transform:translate(6px,-22px);opacity:.08}}
.beam{animation:b 7s ease-in-out infinite alternate}
@keyframes b{from{opacity:.78}to{opacity:1}}
"""
STILL = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def svg(w, h, title, desc, defs, css, body, radius=22):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="t d"><title id="t">{title}</title><desc id="d">{desc}</desc>'
            f'<defs><clipPath id="frame"><rect width="{w}" height="{h}" rx="{radius}"/></clipPath>{defs}</defs><style>{" ".join((css + STILL).split())}</style>'
            f'<g clip-path="url(#frame)"><rect width="{w}" height="{h}" fill="{NIGHT}"/>{body}</g>'
            f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{radius}" fill="none" stroke="#fff" stroke-opacity=".1"/></svg>\n')
