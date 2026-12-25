"""Draws the marks, icons and animated headers for Copy Cat and First Cut, in the same brand.
Run: python products.py [<copy-cat folder> <first-cut folder> [<site tools folder>]]. Alone, it only draws the profile's two cards."""
import os, sys
from brand import *
from hero import EASE, headline

CAT = {"back": "M13 41V18a5 5 0 0 1 5-5h21", "face": "M23 22.5v23a6 6 0 0 0 6 6h17a6 6 0 0 0 6-6v-23l-7.6 5.5H30.6z", "eyes": [(32.4, 39), (42.6, 39)]}
CUT = {"left": "M18 14.5v35L29 43.3 33.2 23z", "right": "M39.6 26.6 51.4 33.2 35.8 42z"}


def product_mark(kind, x, y, h, ink=INK):
    k = h / 44
    g = f'<g transform="translate({n(x - 10 * k)} {n(y - 10 * k)}) scale({k:.3f})" fill="none" stroke="{ink}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round">'
    if kind == "cat":
        eyes = "".join(f'<path class="eye" d="M{ex} {ey - 1.6}v3.2" stroke="{SIGNAL}" stroke-width="5"/>' for ex, ey in CAT["eyes"])
        return g + f'<path d="{CAT["back"]}" opacity=".5"/><path d="{CAT["face"]}"/>{eyes}</g>'
    return g + f'<path d="{CUT["left"]}"/><path class="tip" d="{CUT["right"]}" fill="{SIGNAL}" stroke="{SIGNAL}"/></g>'


def bars(x, y, widths, h, gap, fill, op):
    return "".join(f'<rect x="{n(x)}" y="{n(y + i * (h + gap))}" width="{n(w)}" height="{h}" rx="{h / 2}" fill="{fill}" opacity="{op}"/>' for i, w in enumerate(widths))


def cat_art(x, y):
    """Their page on the left, ours on the right: the same five beats, nothing else in common."""
    css, out, w, gap = "", "", 208, 86
    beats, hs = ["hook", "problem", "proof", "offer", "ask"], [92, 62, 74, 80, 44]
    for side in (0, 1):
        px = x + side * (w + gap)
        out += f'<rect x="{px}" y="{y}" width="{w}" height="424" rx="18" fill="{RAISE}" stroke="{SIGNAL if side else "#fff"}" stroke-opacity="{.55 if side else .2}"/>'
        out += text("theirs" if not side else "yours", px + w / 2, y - 16, 15, INK3 if not side else SIGNAL, "middle", kind="mono", wght=400)
        yy = y + 18
        for i, h in enumerate(hs):
            ix, iw, t = px + 18, w - 36, ""
            c, o = (SIGNAL, .9) if side else ("#fff", .22)
            if i == 0:
                t = (bars(ix, yy + 4, [iw * .9, iw * .62], 13, 8, INK if side else "#fff", .95 if side else .3) + bars(ix, yy + 52, [iw * .75], 7, 6, "#fff", .22) + (f'<rect x="{ix}" y="{yy + 70}" width="70" height="20" rx="10" fill="{SIGNAL}"/>' if side else f'<rect x="{ix}" y="{yy + 70}" width="70" height="20" rx="4" fill="#fff" opacity=".28"/>'))
            elif i == 1:
                t = bars(ix, yy + 8, [iw, iw * .92, iw * .55], 7, 9, "#fff", .2 if side else .16)
            elif i == 2:
                t = "".join(f'<rect x="{n(ix + j * (iw / 3))}" y="{yy}" width="{n(iw / 3 - 7)}" height="{h - 12}" rx="{10 if side else 3}" fill="{c}" opacity="{(.18, .3, .18)[j] if side else .12}"/>' for j in range(3)) if not side else f'<rect x="{ix}" y="{yy}" width="{iw}" height="{h - 12}" rx="10" fill="{SIGNAL}" opacity=".16"/><circle cx="{ix + 26}" cy="{yy + 31}" r="14" fill="{SIGNAL}" opacity=".7"/>' + bars(ix + 52, yy + 20, [iw - 70, iw - 100], 7, 9, INK, .5)
            elif i == 3:
                t = f'<rect x="{ix}" y="{yy}" width="{iw}" height="{h - 14}" rx="{12 if side else 3}" fill="none" stroke="{c}" stroke-opacity="{.6 if side else .25}"/>' + bars(ix + 14, yy + 16, [iw * .5, iw * .68, iw * .4], 7, 9, "#fff", .3 if side else .18)
            else:
                t = f'<rect x="{ix}" y="{yy + 4}" width="{iw}" height="30" rx="{15 if side else 4}" fill="{c}" opacity="{1 if side else .28}"/>'
            out += f'<g class="{"b" if side else ""}" style="animation-delay:{n(1.15 + i * .5)}s">{t}</g>' if side else t
            if not side:
                my, x0, x1 = yy + (h - 12) / 2, px + w, px + w + gap
                d = 1.0 + i * .5
                out += f'<path class="wire" pathLength="1" style="animation-delay:{n(d)}s" d="M{x0} {n(my)}H{x1}" stroke="{SIGNAL}" stroke-width="2" fill="none"/>'
                tw = width(beats[i], 14, kind="mono", wght=500)
                out += f'<g class="tag" style="animation-delay:{n(d)}s"><rect x="{n((x0 + x1) / 2 - tw / 2 - 9)}" y="{n(my - 13)}" width="{n(tw + 18)}" height="26" rx="13" fill="{NIGHT}" stroke="{SIGNAL}" stroke-opacity=".7"/>{text(beats[i], (x0 + x1) / 2, my + 5, 14, INK, "middle", kind="mono", wght=500)}</g>'
            yy += h + 6
    css += f".wire{{stroke-dasharray:1;animation:w .5s {EASE} both}}@keyframes w{{from{{stroke-dashoffset:1}}}}.tag{{animation:tg .5s {EASE} both}}@keyframes tg{{from{{opacity:0;transform:translateY(8px)}}}}.b{{animation:bb .6s {EASE} both}}@keyframes bb{{from{{opacity:0;transform:translateX(-26px)}}}}"
    css += ".eye{transform-box:fill-box;transform-origin:center;animation:eye 5s 2s infinite}@keyframes eye{0%,93%,100%{transform:scaleY(1)}96%{transform:scaleY(.1)}}"
    return css, out


def cut_art(x, y):
    """A phone with a post being built, over a timeline whose playhead keeps running."""
    css, w, h = "", 214, 380
    px = x + 236
    out = f'<rect x="{px}" y="{y - 14}" width="{w}" height="{h}" rx="30" fill="{RAISE}" stroke="#fff" stroke-opacity=".26"/><rect class="safe" x="{px + 14}" y="{y + 38}" width="{w - 28}" height="{h - 176}" rx="6" fill="none" stroke="#35e07f" stroke-width="1.5" stroke-dasharray="5 5"/>'
    shots = [[("Stop", INK), ("scrolling.", SIGNAL)], [("One idea.", INK), ("One shot.", INK)], [("Now", INK), ("ask.", SIGNAL)]]
    for i, lines in enumerate(shots):
        out += f'<g class="shot s{i}">' + "".join(text(t, px + 26, y + 112 + j * 42, 38, c, tracking=-.03) for j, (t, c) in enumerate(lines))
        out += (bars(px + 26, y + 182, [130, 96], 8, 8, "#fff", .25) if i < 2 else f'<rect x="{px + 26}" y="{y + 178}" width="112" height="34" rx="17" fill="{SIGNAL}"/>') + "</g>"
        a, b = i * 33.3, (i + 1) * 33.3
        css += f"@keyframes s{i}{{0%{{opacity:{1 if i == 0 else 0}}}" + (f"{n(a)}%{{opacity:0}}{n(a + 2)}%{{opacity:1}}" if i else "") + f"{n(min(b - 1, 99))}%{{opacity:1}}" + (f"{n(b)}%,100%{{opacity:0}}" if i < 2 else "100%{opacity:1}") + f"}}.s{i}{{animation:s{i} 6s linear infinite}}"
    for i, (label, dy) in enumerate((("idea", 26), ("style", 98), ("reference", 170))):
        cw = width(label, 17, kind="mono", wght=500) + 40
        out += f'<g class="in" style="animation-delay:{n(.5 + i * .22)}s"><rect x="{x}" y="{y + dy}" width="{n(cw)}" height="42" rx="21" fill="{NIGHT}" stroke="{SIGNAL}" stroke-opacity=".6"/>{text(label, x + 20, y + dy + 27, 17, INK, kind="mono", wght=500)}<path class="wire" pathLength="1" style="animation-delay:{n(.9 + i * .22)}s" d="M{n(x + cw)} {y + dy + 21}C{n(x + cw + 50)} {y + dy + 21},{px - 60} {y + 150},{px} {y + 150}" stroke="{SIGNAL}" stroke-width="2" fill="none" opacity=".8"/></g>'
    ty, tx, tw = y + h + 8, x, 236 + w
    segs = [(0, .3), (.31, .35), (.67, .33)]
    out += "".join(f'<rect x="{n(tx + a * tw)}" y="{ty}" width="{n(b * tw)}" height="26" rx="6" fill="{SIGNAL}" opacity="{(.75, .45, .6)[i]}"/>' for i, (a, b) in enumerate(segs))
    r = random.Random(4)
    out += "".join(f'<rect x="{n(tx + i * tw / 75)}" y="{n(ty + 46 - v)}" width="3" height="{n(2 * v)}" rx="1.5" fill="#fff" opacity=".3"/>' for i in range(75) for v in [2 + 9 * r.random() ** 1.5])
    out += f'<g class="head"><rect x="{tx - 1}" y="{ty - 12}" width="2.5" height="74" fill="#fff"/><circle cx="{tx}" cy="{ty - 12}" r="6" fill="#fff"/></g>'
    css += f".head{{animation:hd 6s linear infinite}}@keyframes hd{{to{{transform:translateX({tw}px)}}}}.in{{animation:in .6s {EASE} both}}@keyframes in{{from{{opacity:0;transform:translateX(-20px)}}}}.wire{{stroke-dasharray:1;animation:w .7s {EASE} both}}@keyframes w{{from{{stroke-dashoffset:1}}}}.tip{{animation:tip 6s {EASE} infinite}}@keyframes tip{{0%,86%,100%{{transform:translate(0,0)}}91%{{transform:translate(5px,1px)}}}}"
    return css, out


def product(folder, kind, name, lines, sub, art):
    W, H, bx = 1280, 560, 900
    ld, lb = light(W, H, bx)
    hd, hc, hb_ = headline(lines, 74, 64, 236, 74)
    ac, a = art
    base = 236 + 74 * (len(lines) - 1)
    subs = "".join(text(s, 64, base + 62 + i * 36, 24, INK2, wght=400) for i, s in enumerate(sub))
    top = product_mark(kind, 64, 62, 46) + text(name, 126, 96, 30, INK, wght=700, tracking=-.02)
    foot = text("by Eli Celino", 64, H - 52, 18, INK3, kind="mono", wght=400)
    s = svg(W, H, f"{name}: {' '.join(' '.join(l) for l in lines)}", " ".join(sub), ld + hd, BASE_CSS + hc + ac + f".s{{animation:up .9s {EASE} .45s both}}@keyframes up{{from{{opacity:0;transform:translateY(14px)}}}}", lb + dust(W, H, bx, 70) + top + hb_ + f'<g class="s">{subs}</g>' + foot + a)
    with open(os.path.join(folder, "assets", "hero.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    icon = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="1024" height="1024"><defs><radialGradient id="g" cx=".5" cy="0" r=".9"><stop offset="0" stop-color="#4a3a78"/><stop offset=".55" stop-color="#15101f"/><stop offset="1" stop-color="{NIGHT}"/></radialGradient></defs><rect width="1024" height="1024" fill="url(#g)"/>{product_mark(kind, 240, 240, 544)}</svg>\n'
    with open(os.path.join(folder, "assets", "icon.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(icon)
    print(name, len(s) // 1024, "KB")


def art_only(path, w, h, art):
    """The illustration alone, on a clear background, for the site's product pages."""
    css, body = art
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" aria-hidden="true"><style>{" ".join((css + STILL).split())}</style>{body}</svg>\n')


def tile(name, kind, title, lines, sub):
    """A card for the profile README, the same shape as the cards on the site."""
    W, H = 640, 400
    ld, lb = light(W, H, 500)
    hd, hc, hb = headline(lines, 68, 44, 236, 66)
    body = lb + dust(W, H, 500, 34) + product_mark(kind, 44, 44, 44) + text(title, 104, 77, 28, INK, wght=700, tracking=-.02) + hb + text(sub, 44, 356, 21, INK2, wght=400)
    s = svg(W, H, f"{title}: {' '.join(' '.join(l) for l in lines)}", sub, ld + hd, BASE_CSS + hc, body)
    with open(os.path.join(os.path.dirname(__file__), "..", "assets", name), "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print(name, len(s) // 1024, "KB")


if __name__ == "__main__":
    tile("tool-copycat.svg", "cat", "Copy Cat", [["Copy", "what", "works."], ["Not", "the", "words."]], "Finds what wins in your market. Builds yours.")
    tile("tool-firstcut.svg", "cut", "First Cut", [["Idea", "in."], ["First", "cut", "out."]], "An idea and a reference in. A finished post out.")
    if len(sys.argv) < 3:
        sys.exit()
    cat, cut = sys.argv[1:3]
    site = sys.argv[3] if len(sys.argv) > 3 else None
    if site:
        art_only(os.path.join(site, "copycat.svg"), 540, 480, cat_art(19, 44))
        art_only(os.path.join(site, "firstcut.svg"), 490, 480, cut_art(20, 24))
    product(cat, "cat", "Copy Cat", [["Copy", "what", "works."], ["Not", "the", "words."]], ["Find the page, ad or offer that already wins", "in your market. Learn why. Build your own."], cat_art(708, 84))
    product(cut, "cut", "First Cut", [["Idea", "in."], ["First", "cut", "out."]], ["Bring an idea, a style and a reference.", "Get back a finished post in your brand,", "already checked."], cut_art(720, 60))
