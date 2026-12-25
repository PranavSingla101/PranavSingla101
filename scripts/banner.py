"""Draw the profile banner (assets/banner-{dark,light}.svg) from GitHub contribution data.

Needs only the standard library and a GITHUB_TOKEN.
"""
import datetime
import json
import os
import pathlib
import urllib.request

USER = "PranavSingla101"
NAME = "Pranav Singla"
TAGLINE = "AI Agents · Local AI · AI Evals · Harness Engineering · GTM Workflows"

LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
THEMES = {
    "dark": {"ink": "#f0f6fc", "muted": "#9198a1",
             "ramp": ["#1b2027", "#5c2e0e", "#a34a10", "#ee7a23", "#ffc27a"]},
    "light": {"ink": "#1f2328", "muted": "#59636e",
              "ramp": ["#eef0f2", "#ffd9b0", "#ffac5e", "#e8701a", "#9a3c05"]},
}
QUERY = """query($user: String!) { user(login: $user) { contributionsCollection {
  contributionCalendar { totalContributions weeks { contributionDays {
    date weekday contributionLevel } } } } } }"""

PITCH, CELL, TOP = 15, 12, 142


def fetch():
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"user": USER}}).encode(),
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        body = json.load(response)
    if body.get("errors"):
        raise SystemExit(f"GitHub API error: {body['errors']}")
    return body["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def draw(calendar, theme):
    weeks = calendar["weeks"]
    width = len(weeks) * PITCH - (PITCH - CELL)
    columns, months, last_month, last_label = [], [], None, -9
    for i, week in enumerate(weeks):
        x = i * PITCH
        first = datetime.date.fromisoformat(week["contributionDays"][0]["date"])
        # Skip labels that would collide with the previous one or run off the edge.
        if first.month != last_month and i - last_label >= 3 and i < len(weeks) - 1:
            # The first week is usually a partial month, so leave it unlabelled.
            if i > 0:
                months.append(f'<text class="s" x="{x}" y="{TOP - 10}">{first:%b}</text>')
                last_label = i
        last_month = first.month
        cells = "".join(
            f'<rect class="l{LEVELS.index(day["contributionLevel"])}" x="{x}" '
            f'y="{TOP + day["weekday"] * PITCH}" width="{CELL}" height="{CELL}" rx="2.5"/>'
            for day in week["contributionDays"])
        columns.append(f'<g class="w" style="animation-delay:{i * 22}ms">{cells}</g>')
    bottom = TOP + 7 * PITCH + 20
    ramp = "".join(f".l{i}{{fill:{color}}}" for i, color in enumerate(theme["ramp"]))
    total = f'{calendar["totalContributions"]:,}'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {bottom + 28}" role="img" aria-label="{NAME}. {TAGLINE}. {total} contributions in the last year.">
<style>
text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}
.n{{font-size:38px;font-weight:700;letter-spacing:-1.5px;fill:{theme["ink"]}}}
.t{{font-size:18px;fill:{theme["muted"]}}}
.s{{font-size:13px;fill:{theme["muted"]}}}
.c{{font-weight:700;fill:{theme["ink"]}}}
{ramp}
.w{{animation:in .5s ease-out backwards}}
@keyframes in{{from{{opacity:0;transform:translateY(-8px)}}}}
@media (prefers-reduced-motion:reduce){{.w{{animation:none}}}}
</style>
<text class="n" x="0" y="44">{NAME}</text>
<text class="t" x="0" y="78">{TAGLINE}</text>
{"".join(months)}
{chr(10).join(columns)}
<text class="s" x="0" y="{bottom}"><tspan class="c">{total}</tspan> contributions in the last year</text>
</svg>
'''


if __name__ == "__main__":
    calendar = fetch()
    assets = pathlib.Path(__file__).resolve().parent.parent / "assets"
    assets.mkdir(exist_ok=True)
    for name, theme in THEMES.items():
        (assets / f"banner-{name}.svg").write_text(draw(calendar, theme))
