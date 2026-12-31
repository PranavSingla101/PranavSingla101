"""Draw the project cards (assets/card-<project>-{dark,light}.svg).

Run it by hand after changing a card; unlike the banner, nothing here is live data.
"""
import pathlib

from banner import THEMES

WIDTH, HEIGHT = 270, 140
PANEL = {"dark": {"card": "#12171e", "line": "#30363d"},
         "light": {"card": "#fbfaf8", "line": "#d1d9e0"}}

# Name, description lines, and a line icon on a 24 x 24 grid.
CARDS = {
    "localsmith": (
        "Localsmith", ["A private coding agent", "that runs on your Mac."],
        # A laptop with a prompt.
        '<rect x="4" y="4" width="16" height="11" rx="1.5"/><path d="M2 19h20M8 7.5l2 2-2 2M12 11.5h3"/>'),
    "refundtrail": (
        "RefundTrail", ["A refund agent, hardened", "with real evals."],
        # A parcel with a return arrow.
        '<path d="M3 8.5l2-4.5h14l2 4.5v10a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 18.5zM3 8.5h18"/>'
        '<path d="M10.5 11.5L8 14l2.5 2.5M8 14h8"/>'),
    "groundwork": (
        "Groundwork", ["A research agent for", "hard decisions."],
        # One path that splits into two options.
        '<path d="M12 21v-7M12 14C12 9 6 10 6 4M12 14c0-5 6-4 6-10M3.5 6.5L6 4l2.5 2.5M15.5 6.5L18 4l2.5 2.5"/>'),
}


def draw(name, theme):
    title, lines, icon = CARDS[name]
    c = THEMES[theme] | PANEL[theme]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-label="{title}. {" ".join(lines)}">
<style>
text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:13px;fill:{c["muted"]}}}
.h{{font-size:17px;font-weight:700;fill:{c["ink"]}}}
</style>
<rect x=".5" y=".5" width="{WIDTH - 1}" height="{HEIGHT - 1}" rx="12" fill="{c["card"]}" stroke="{c["line"]}"/>
<g transform="translate(17 18) scale(1.25)" fill="none" stroke="{c["ramp"][2]}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{icon}</g>
<text class="h" x="20" y="82">{title}</text>
<text x="20" y="104">{lines[0]}</text>
<text x="20" y="122">{lines[1]}</text>
</svg>
'''


if __name__ == "__main__":
    assets = pathlib.Path(__file__).resolve().parent.parent / "assets"
    for name in CARDS:
        for theme in THEMES:
            (assets / f"card-{name}-{theme}.svg").write_text(draw(name, theme))
