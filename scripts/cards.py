"""Draw the project cards (assets/card-<project>-{dark,light}.svg).

Run it by hand after changing a card; unlike the banner, nothing here is live data.
"""
import pathlib

from banner import THEMES, path, shade

WIDTH, HEIGHT, SPLIT = 270, 282, 170
# The skyline's two ground directions, as unit steps.
U, V = (0.979, 0.203), (-0.825, 0.565)
PANEL = {"dark": {"card": "#12171e", "inset": "#0d1117", "line": "#30363d", "on": "#0d1117",
             "edge": "#59626d", "body": "#59626d", "key": "#2b323b"},
         "light": {"card": "#fbfaf8", "inset": "#ffffff", "line": "#d1d9e0", "on": "#ffffff",
              "edge": "#b4bdc7", "body": "#c3cad2", "key": "#8a949f"}}

# Option scores from Groundwork's example mission.
OPTIONS = [("Hold", 59), ("Build", 71), ("Pilot", 80)]


def text(x, y, body, cls="m", anchor="start"):
    return f'<text class="{cls}" x="{x:g}" y="{y:g}" text-anchor="{anchor}">{body}</text>'


def tick(x, y, color, scale=1.0):
    return (f'<path d="M{x:g} {y:g}l{3 * scale:g} {3.4 * scale:g} {5.6 * scale:g}-{6.8 * scale:g}" fill="none" '
            f'stroke="{color}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>')


def at(origin, u, v, up=0):
    return origin[0] + u * U[0] + v * V[0], origin[1] + u * U[1] + v * V[1] - up


def block(origin, u, v, du, dv, height, color, base=0, cls=""):
    """A box standing on the ground plane, lit like the towers in the skyline."""
    ground = [at(origin, *c, base) for c in ((u, v), (u + du, v), (u + du, v + dv), (u, v + dv))]
    roof = [(x, y - height) for x, y in ground]
    return (f'<g{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}>'
            f'<path d="{path(roof[3], roof[2], ground[2], ground[3])}" fill="{shade(color, .78)}"/>'
            f'<path d="{path(roof[1], roof[2], ground[2], ground[1])}" fill="{shade(color, .58)}"/>'
            f'<path d="{path(*roof)}" fill="{color}"/></g>')


def tile(origin, u, v, size, color):
    return f'<path d="{path(*(at(origin, *c) for c in ((u, v), (u + size, v), (u + size, v + size), (u, v + size))))}" fill="{color}"/>'


def localsmith(c):
    """A Mac running the app: a diff on screen that waits for Allow."""
    o, w, h, d = (68, 93), 172, 82, 50
    keys = "".join(
        f'<rect x="{12 + k * 12.5:g}" y="{6 + r * 8.5:g}" width="10.5" height="7" rx="1.5" fill="{c["key"]}"/>'
        for r in range(3) for k in range(12))
    x, y = at(o, 0, 0, h)
    return (
        block(o, 0, 0, w, d, 5, c["body"], -5)
        + f'<g transform="matrix({U[0]} {U[1]} {V[0]} {V[1]} {o[0]} {o[1]})">{keys}'
        f'<rect x="62" y="33" width="48" height="13" rx="2" fill="{c["key"]}"/></g>'
        f'<g transform="matrix({U[0]} {U[1]} 0 1 {x:.1f} {y:.1f})">'
        f'<rect width="{w}" height="{h}" rx="6" fill="{c["body"]}"/>'
        f'<rect x="4" y="4" width="{w - 8}" height="{h - 8}" rx="3" fill="{c["inset"]}"/>'
        + "".join(f'<circle cx="{13 + i * 8}" cy="13" r="2.5" fill="{c["ramp"][2 - i]}"/>' for i in range(3))
        + text(40, 16.5, "orders.py")
        + text(12, 33, "- sum(price)")
        + f'<rect x="4" y="38" width="{w - 8}" height="16" fill="{c["ramp"][2]}" fill-opacity=".2"/>'
        + text(12, 50, "+ sum(price * quantity)", "i")
        + text(94, 70, "Deny", "m", "middle")
        + f'<rect class="a" x="114" y="58" width="48" height="17" rx="5" fill="{c["ramp"][2]}"/>'
        + text(138, 70.5, "Allow", "on", "middle") + "</g>")


def refundtrail(c):
    """A returned parcel and its refund ticket, with the fee worked out and approved."""
    o, w, d, h = (60, 108), 64, 46, 46
    color, dark = c["ramp"][2], c["on"]
    tape = path(at(o, 25, 0, h), at(o, 39, 0, h), at(o, 39, d, h), at(o, 25, d, h))
    x, y = at(o, 0, d, h)
    parcel = (
        block(o, 0, 0, w, d, h, color)
        + f'<path d="{tape}" fill="{c["ramp"][1]}"/>'
        f'<g transform="matrix({U[0]} {U[1]} 0 1 {x:.1f} {y:.1f})">'
        f'<path d="M25 0h14v11h-14z" fill="{shade(c["ramp"][1], .78)}"/>'
        f'<path d="M27 17l-8 7 8 7M20 24h18a6 6 0 0 1 0 12h-7" fill="none" stroke="{dark}" '
        f'stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></g>')
    rw, rh = 116, 116
    teeth = "".join(f"l-{rw / 16:g} {5 if i % 2 == 0 else -5}" for i in range(16))
    ticket = (
        f'<g transform="matrix({U[0]} {U[1]} 0 1 136 13)">'
        f'<path d="M4 0H{rw - 4}a4 4 0 0 1 4 4V{rh}{teeth}V4a4 4 0 0 1 4-4z" fill="{c["inset"]}" stroke="{c["edge"]}" stroke-width="1.5"/>'
        + text(12, 21, "Refund", "i b") + text(12, 42, "Headphones") + text(rw - 12, 42, "$80", "m", "end")
        + text(12, 58, "10% fee") + text(rw - 12, 58, "-$8", "m", "end")
        + f'<path d="M12 68H{rw - 12}" stroke="{c["edge"]}" stroke-dasharray="3 3"/>'
        + f'<text class="i b" x="12" y="91" style="font-size:19px">$72</text>'
        f'<circle class="a" cx="{rw - 24}" cy="86" r="12" fill="{color}"/>'
        + tick(rw - 29.5, 86, dark, 1.3) + "</g>")
    return ticket + parcel


def groundwork(c):
    """Its example mission: three options scored on evidence, one recommended."""
    o, parts = (72, 88), []
    parts += [tile(o, u * 13, v * 13, 11, c["floor"]) for v in range(4) for u in range(13)]
    for i, (name, score) in enumerate(OPTIONS):
        u, won = 6 + i * 56, name == "Pilot"
        slabs, size = 5, score * 0.62 / 5
        color = c["ramp"][2 if won else 1]
        for k in range(slabs):
            parts.append(block(o, u, 8, 34, 34, size - 1.8, color, k * size, "g" if won else ""))
        x, y = at(o, u + 17, 52)
        parts.append(text(x - 4, y + 15, name, "i b" if won else "m", "middle"))
        if won:
            x, y = at(o, u + 17, 25, score * 0.62)
            parts.append(tick(x - 6, y - 1, c["on"], 1.5))
    return text(20, 30, "Build or buy?", "i b") + "".join(parts)


CARDS = {
    "localsmith": ("Localsmith", ["A private coding agent for", "Mac, on your own models."], "Rust · Swift · Python", localsmith),
    "refundtrail": ("RefundTrail", ["A refund agent, hardened", "with 7 DeepEval metrics."], "Python · DeepEval", refundtrail),
    "groundwork": ("Groundwork", ["Turns hard decisions into", "cited research briefs."], "Python · LangGraph", groundwork),
}


def draw(name, theme):
    title, lines, stack, graphic = CARDS[name]
    c = THEMES[theme] | PANEL[theme]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-label="{title}. {" ".join(lines)}">
<style>
text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:11px;fill:{c["muted"]}}}
.i{{fill:{c["ink"]}}}
.b,.on,.h{{font-weight:700}}
.on{{fill:{c["on"]}}}
.h{{font-size:17px;fill:{c["ink"]}}}
.d{{font-size:13px}}
.o{{font-size:12px;fill:{c["ramp"][2]}}}
.a{{animation:pulse 2.4s ease-in-out infinite}}
.g{{transform-box:fill-box;transform-origin:50% 100%;animation:rise .8s .3s cubic-bezier(.2,.9,.3,1.15) backwards}}
@keyframes rise{{from{{transform:scaleY(0)}}}}
@keyframes pulse{{50%{{opacity:.55}}}}
@media (prefers-reduced-motion:reduce){{.a,.g{{animation:none}}}}
</style>
<rect x=".5" y=".5" width="{WIDTH - 1}" height="{HEIGHT - 1}" rx="12" fill="{c["card"]}" stroke="{c["line"]}"/>
<path d="M0 {SPLIT}H{WIDTH}" stroke="{c["line"]}"/>
{graphic(c)}
{text(20, 200, title, "h")}
{text(20, 223, lines[0], "d")}
{text(20, 241, lines[1], "d")}
{text(20, 266, stack, "o")}
</svg>
'''


if __name__ == "__main__":
    assets = pathlib.Path(__file__).resolve().parent.parent / "assets"
    for name in CARDS:
        for theme in THEMES:
            (assets / f"card-{name}-{theme}.svg").write_text(draw(name, theme))
