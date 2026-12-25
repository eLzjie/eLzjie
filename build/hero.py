"""Draws the profile's hero, numbers and buttons. Run: python build/hero.py (needs fonttools and uharfbuzz)."""
import os
from brand import *

OUT = os.path.join(os.path.dirname(__file__), "..", "assets")
EASE = "cubic-bezier(.22,1,.36,1)"
STEPS = [("ad_click", "click"), ("page_view", "eye"), ("generate_lead", "lead"), ("crm_contact", "crm"), ("email_sent", "mail"), ("Purchase", "cart")]
LOOP, RUN, START = 3.8, 84.0, 2.3  # seconds per lap, % of the lap spent moving, first lap
DESC = "The path from an ad click to a sale: ad_click, page_view, generate_lead, crm_contact, email_sent, Purchase."


def save(name, s):
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print(f"{name:22} {len(s) / 1024:.0f} KB")


def pipeline(x0, step, y, size, label=None):
    """Six nodes on a wire, and the light that runs along it."""
    centers = [x0 + step * i for i in range(6)]
    span, half, body, css = step * 5, size / 2, [], []
    body.append(f'<g class="wire"><rect x="{n(x0)}" y="{n(y - 1)}" width="{n(span)}" height="2" fill="#fff" opacity=".85"/></g>')
    # The travelling light sits under the nodes, so it passes behind each one.
    body.append(f'<g clip-path="url(#lane)"><g class="run"><rect x="{n(x0 - step * .9)}" y="{n(y - 1.5)}" width="{n(step * .9)}" height="3" fill="url(#comet)"/>'
                f'<circle cx="{n(x0)}" cy="{n(y)}" r="22" fill="url(#halo)"/><circle cx="{n(x0)}" cy="{n(y)}" r="6.5" fill="url(#orb)"/></g></g>')
    for i, ((name, ic), cx) in enumerate(zip(STEPS, centers)):
        end = i == 5
        box = f'x="{n(cx - half)}" y="{n(y - half)}" width="{n(size)}" height="{n(size)}" rx="{n(size * .19)}"'
        body.append(f'<g class="n" style="animation-delay:{n(.8 + i * .08)}s"><rect {box} fill="{RAISE}"/><rect {box} fill="url(#sheen)" stroke="{SIGNAL if end else "#fff"}" stroke-opacity="{.5 if end else .3}"/>'
                    + icon(ic, cx, y, size * .46, SIGNAL if end else INK)
                    + (text(name, cx, y + half + label * 1.9, label, INK2, "middle", kind="mono", wght=400) if label else "") + "</g>")
        body.append(f'<g class="hot h{i}"><circle cx="{n(cx)}" cy="{n(y)}" r="{n(size * 1.05)}" fill="url(#halo)" opacity=".75"/><rect {box} fill="{RAISE}"/><rect {box} fill="url(#sheen)" stroke="{SIGNAL}" stroke-width="1.5"/>'
                    + icon(ic, cx, y, size * .46, SIGNAL)
                    + (text(name, cx, y + half + label * 1.9, label, INK, "middle", kind="mono", wght=400) if label else "") + "</g>")
        t = i / 5 * RUN
        frames = ([(0, 1), (9, 1), (16, 0), (97, 0), (100, 1)] if i == 0 else [(max(t - 5, 0), 0), (t, 1), (min(t + 9, 97), 1), (min(t + 16, 100), 0)])
        css.append(f"@keyframes h{i}{{" + "".join(f"{n(p)}%{{opacity:{o}}}" for p, o in frames) + f"}}.h{i}{{animation:h{i} {LOOP}s linear {START}s infinite both}}")
    css.append(f".hot{{opacity:0}}.run{{animation:run {LOOP}s linear {START}s infinite both}}@keyframes run{{0%{{transform:translateX(0);opacity:1}}{RUN}%{{transform:translateX({n(span)}px);opacity:1}}{RUN + 6}%,100%{{transform:translateX({n(span)}px);opacity:0}}}}")
    css.append(f".wire{{transform-origin:{n(x0)}px 0;animation:wire 1.1s cubic-bezier(.87,0,.13,1) .7s both}}@keyframes wire{{from{{transform:scaleX(0)}}}}.n{{animation:up .7s {EASE} both}}@keyframes up{{from{{opacity:0;transform:translateY(14px)}}}}")
    defs = (f'<clipPath id="lane"><rect x="{n(x0)}" y="{n(y - 30)}" width="{n(span + 24)}" height="60"/></clipPath><radialGradient id="halo"><stop offset="0" stop-color="{SIGNAL}" stop-opacity=".62"/><stop offset="1" stop-color="{SIGNAL}" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="orb"><stop offset="0" stop-color="#fff"/><stop offset=".45" stop-color="#e3d3ff"/><stop offset="1" stop-color="{SIGNAL}"/></radialGradient>'
            f'<linearGradient id="comet"><stop offset="0" stop-color="{SIGNAL}" stop-opacity="0"/><stop offset="1" stop-color="{SIGNAL}"/></linearGradient>'
            f'<linearGradient id="sheen" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".09"/><stop offset="1" stop-color="#fff" stop-opacity=".02"/></linearGradient>')
    return defs, "".join(css), "".join(body)


def headline(lines, size, x, y, lead):
    """Words rise out of a mask, line by line. A line is a list of words and pills ('code' or 'buy')."""
    defs, css, body, k = "", "", "", 0
    space = width("a a", size, tracking=-.03) - width("aa", size, tracking=-.03)
    for li, line in enumerate(lines):
        base, cx = y + li * lead, x
        defs += f'<clipPath id="l{li}"><rect x="0" y="{n(base - size * .95)}" width="1400" height="{n(size * 1.24)}"/></clipPath>'
        body += f'<g clip-path="url(#l{li})">'
        for w in line:
            delay = .1 + k * .07
            if w in ("code", "buy"):
                h, top = size * .66, base - size * .69
                cx += size * .02
                if w == "code":
                    f1, f2 = size * .115, size * .088
                    a, b = "stripe()", ".checkout"
                    wa = width(a, f1, kind="mono", wght=500)
                    pw = wa + width(b, f1, kind="mono", wght=500) + size * .42
                    ty = [top + h * .31, top + h * .58, top + h * .84]
                    body += f'<g class="pill" style="animation-delay:{n(delay + .25)}s"><rect x="{n(cx)}" y="{n(top)}" width="{n(pw)}" height="{n(h)}" rx="{n(size * .16)}" fill="{RAISE}" stroke="#fff" stroke-opacity=".22"/>'
                    body += "".join(f'<circle cx="{n(cx + size * (.13 + d * .065))}" cy="{n(ty[0] - f2 * .32)}" r="{n(size * .02)}" fill="#fff" opacity=".28"/>' for d in range(3))
                    body += text("checkout/route.ts", cx + size * .33, ty[0], f2, INK3, kind="mono", wght=400)
                    body += f'<g clip-path="url(#ty1)">{text(a, cx + size * .11, ty[1], f1, SIGNAL, kind="mono", wght=500)}{text(b, cx + size * .11 + wa, ty[1], f1, INK2, kind="mono", wght=500)}</g>'
                    body += f'<g clip-path="url(#ty2)">{text(".sessions.create({", cx + size * .24, ty[2], f1, INK2, kind="mono", wght=500)}</g></g>'
                    for j, (t0, steps) in enumerate([(1.0, 17), (1.75, 18)]):
                        defs += f'<clipPath id="ty{j + 1}"><rect class="ty ty{j + 1}" x="{n(cx)}" y="{n(ty[j + 1] - size * .14)}" width="{n(pw)}" height="{n(size * .2)}"/></clipPath>'
                        css += f".ty{j + 1}{{transform-origin:{n(cx)}px 0;animation:type .7s steps({steps}) {t0}s both}}"
                    css += "@keyframes type{from{transform:scaleX(0)}}"
                else:
                    fs = size * .17
                    pw = size * .36 + size * .36 + width("Purchase", fs, kind="mono", wght=600) + size * .1
                    r, my = size * .18, top + h / 2
                    mid = cx + pw / 2
                    body += f'<g class="pill" style="animation-delay:{n(delay + .25)}s"><g class="buy"><rect x="{n(cx)}" y="{n(top)}" width="{n(pw)}" height="{n(h)}" rx="{n(h / 2)}" fill="{SIGNAL}" fill-opacity=".13" stroke="{SIGNAL}" stroke-opacity=".5"/>'
                    body += f'<circle cx="{n(cx + size * .36)}" cy="{n(my)}" r="{n(r)}" fill="{SIGNAL}"/>{icon("check", cx + size * .36, my, size * .22, NIGHT, 3)}'
                    body += text("Purchase", cx + size * .64, my + fs * .34, fs, SIGNAL, kind="mono", wght=600) + "</g></g>"
                    css += f".buy{{transform-origin:{n(mid)}px {n(my)}px;animation:buy {LOOP}s {EASE} {START}s infinite both}}@keyframes buy{{0%,82%,100%{{transform:scale(1)}}87%{{transform:scale(1.07)}}}}"
                cx += pw + space * .8
            else:
                body += f'<g class="w" style="animation-delay:{n(delay)}s">{text(w, cx, base, size, tracking=-.03)}</g>'
                cx += width(w, size, tracking=-.03) + space
            k += 1
        body += "</g>"
        print(f"   line {li + 1} ends at {cx - space:.0f}")
    css += f".w{{animation:rise 1.1s {EASE} both}}@keyframes rise{{from{{transform:translateY({n(size * 1.25)}px)}}}}.pill{{animation:pill .8s {EASE} both}}@keyframes pill{{from{{opacity:0;transform:translateY({n(size * .3)}px)}}}}"
    return defs, css, body


def hero(name, w, h, m, lines, size, y, lead, sub, sub_size, sub_y, pipe, head):
    ld, lb = light(w, h, w / 2)
    hd, hc, hb_ = headline(lines, size, m, y, lead)
    pd, pc, pb = pipeline(*pipe)
    top = mark(m, head - 21, 28) + text("Eli Celino", m + 48, head, 24, INK, wght=600, tracking=-.01) + text("elicelino.com", w - m, head - 1, 20, SIGNAL, "end", kind="mono", wght=400)
    subs = "".join(text(s, m, sub_y + i * sub_size * 1.5, sub_size, INK2, wght=400) for i, s in enumerate(sub))
    css = BASE_CSS + hc + pc + f".s{{animation:up .9s {EASE} .55s both}}"
    save(name, svg(w, h, "Eli Celino: from blank repo to paying customer", DESC, ld + hd + pd, css, lb + dust(w, h, w / 2, 90) + top + hb_ + f'<g class="s">{subs}</g>' + pb))


def numbers(name, w, h, cols, size, lab, stats):
    ld, lb = light(w, h, w * .5)
    cw, rows, body = (w - 96) / cols, -(-len(stats) // cols), ""
    rh = (h - 40) / rows
    for i, (v, *label) in enumerate(stats):
        cx, cy = 48 + cw * (i % cols) + 14, 20 + rh * (i // cols) + rh / 2
        top = cy - (size * .72 + lab * 1.35 * len(label) + 14) / 2
        body += f'<g class="q" style="animation-delay:{n(.1 + i * .12)}s">' + text(v, cx, top + size * .72, size, INK, tracking=-.03)
        body += "".join(text(s, cx, top + size * .72 + 18 + lab * (1 + j * 1.35), lab, INK2, wght=400) for j, s in enumerate(label)) + "</g>"
        if i % cols:
            body += f'<rect x="{n(cx - 30)}" y="{n(cy - rh * .3)}" width="1" height="{n(rh * .6)}" fill="#fff" opacity=".12"/>'
    # A sweep of light crosses the numbers every few seconds.
    ld += f'<linearGradient id="sw"><stop offset="0" stop-color="{SIGNAL}" stop-opacity="0"/><stop offset=".5" stop-color="{SIGNAL}" stop-opacity=".2"/><stop offset="1" stop-color="{SIGNAL}" stop-opacity="0"/></linearGradient>'
    body = f'<rect class="sw" x="-320" y="0" width="320" height="{h}" fill="url(#sw)"/>' + body
    css = BASE_CSS + f".q{{animation:q .9s {EASE} both}}@keyframes q{{from{{opacity:0;transform:translateY(18px)}}}}.sw{{animation:sw 7s ease-in-out 1s infinite}}@keyframes sw{{0%{{transform:translateX(0)}}55%,100%{{transform:translateX({w + 640}px)}}}}"
    save(name, svg(w, h, "Results", "; ".join(" ".join(s) for s in stats), ld, css, lb + dust(w, h, w * .5, 34, 5) + body))


def button(name, label, primary=False):
    fs, h = 24, 64
    w = round(width(label, fs, wght=600) + 72)
    fill = (f'fill="{SIGNAL}"' if primary else f'fill="{NIGHT}" stroke="#fff" stroke-opacity=".32"')
    css = f".g{{animation:g 4s ease-in-out infinite}}@keyframes g{{0%,100%{{opacity:.0}}50%{{opacity:.22}}}}{STILL}" if primary else ""
    glow = f'<rect class="g" x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{h / 2 - 1}" fill="#fff" opacity="0"/>' if primary else ""
    save(name, f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img"><title>{label}</title><style>{css}</style><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{h / 2 - 1}" {fill}/>{glow}{text(label, w / 2, h / 2 + fs * .34, fs, NIGHT if primary else INK, "middle", wght=600)}</svg>\n')


if __name__ == "__main__":
    hero("hero.svg", 1280, 620, 64, [["From", "code", "blank", "repo"], ["to", "paying", "buy", "customer."]], 110, 214, 106,
         ["I build funnels, AI apps and automations for founders, run the Meta ads that", "fill them, and wire the tracking that proves they sell."], 25, 384, (160, 192, 506, 76, 18), 68)
    hero("hero-mobile.svg", 720, 850, 48, [["From", "blank", "repo"], ["to", "paying", "buy"], ["customer."]], 86, 206, 86,
         ["I build funnels, AI apps and automations", "for founders, run the Meta ads that fill", "them, and wire the tracking that proves", "they sell."], 32, 456, (92, 107.2, 736, 74, None), 72)
    STATS = [("2,500+", "leads captured by funnels", "and apps I built"), ("2.6x", "real leads a day on", "the same ad budget"),
             ("700+", "AI videos rendered by", "one app I built"), ("16x", "more visitors reaching", "the order form")]
    numbers("numbers.svg", 1280, 220, 4, 66, 20, STATS)
    numbers("numbers-mobile.svg", 720, 460, 2, 78, 23, STATS)
    button("btn-site.svg", "See the work", True)
    button("btn-linkedin.svg", "LinkedIn")
    button("btn-email.svg", "Email me")
