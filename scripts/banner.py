"""Draw the profile banner (assets/banner-{dark,light}.svg) from GitHub contribution data.

Needs only the standard library and a GITHUB_TOKEN.
"""
import datetime
import json
import math
import os
import pathlib
import urllib.request

USER = "PranavSingla101"
NAME = "Pranav Singla"
TAGLINE = "AI Agents · Local AI · AI Evals · Harness Engineering · GTM Workflows"

THEMES = {
    "dark": {"ink": "#f0f6fc", "muted": "#9198a1", "floor": "#1b2027",
             "ramp": ["#5c2e0e", "#a34a10", "#ee7a23", "#ffc27a"]},
    "light": {"ink": "#1f2328", "muted": "#59636e", "floor": "#e6e9ec",
              "ramp": ["#ffd9b0", "#ffac5e", "#e8701a", "#9a3c05"]},
}
QUERY = """query($user: String!) { user(login: $user) { contributionsCollection {
  contributionCalendar { totalContributions weeks { contributionDays {
    date weekday contributionCount } } } } } }"""

WIDTH = 840
WEEK = (14.5, 3.0)   # Screen step from one week to the next.
DAY = (-9.2, 6.3)    # Screen step from one weekday to the next.
FILL = 0.84          # Share of each plot a tower covers; the rest is street.
TALLEST = 118        # Height of the busiest day, in pixels.
SKY = 108            # Nothing in the city rises above this line, so it clears the heading.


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


def level(count):
    return 0 if count < 3 else 1 if count < 8 else 2 if count < 20 else 3


def shade(color, factor):
    return "#" + "".join(f"{int(int(color[i:i + 2], 16) * factor):02x}" for i in (1, 3, 5))


def path(*points):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points) + "z"


def best_streak(days):
    best = run = 0
    for day in days:
        run = run + 1 if day["contributionCount"] else 0
        best = max(best, run)
    return best


def draw(calendar, theme):
    weeks = calendar["weeks"]
    days = [day for week in weeks for day in week["contributionDays"]]
    peak = max(days, key=lambda day: day["contributionCount"])
    most = max(peak["contributionCount"], 1)

    def height(day):
        return 6 + (TALLEST - 6) * math.sqrt(day["contributionCount"] / most)

    def ground(week, weekday):
        return (-7 * DAY[0] + week * WEEK[0] + weekday * DAY[0],
                week * WEEK[1] + weekday * DAY[1])

    # Lower the whole city until its highest roof, plus the peak label, sits under SKY.
    roofs = [ground(i, day["weekday"])[1] - height(day)
             for i, week in enumerate(weeks) for day in week["contributionDays"]
             if day["contributionCount"]]
    top = SKY + 26 - min(roofs, default=0)

    floor, towers, months, tops = [], [], [], []
    last_month, last_label, peak_roof = None, -9, None
    for i, week in enumerate(weeks):
        first = datetime.date.fromisoformat(week["contributionDays"][0]["date"])
        # Skip the partial first month and any label that would collide or run off the edge.
        if first.month != last_month and 0 < i < len(weeks) - 1 and i - last_label >= 3:
            x, y = ground(i, 7)
            months.append(f'<text class="s" x="{x - 4:.1f}" y="{top + y + 17:.1f}">{first:%b}</text>')
            last_label = i
        last_month = first.month
        for day in week["contributionDays"]:
            x, y = ground(i, day["weekday"])
            y += top
            back, right = (x, y), (x + WEEK[0] * FILL, y + WEEK[1] * FILL)
            left = (x + DAY[0] * FILL, y + DAY[1] * FILL)
            front = (right[0] + DAY[0] * FILL, right[1] + DAY[1] * FILL)
            floor.append(path(back, right, front, left))
            if not day["contributionCount"]:
                continue
            h = height(day)
            up = [(px, py - h) for px, py in (back, right, front, left)]
            n = level(day["contributionCount"])
            towers.append(
                f'<g class="w" style="animation-delay:{i * 26 + day["weekday"] * 12}ms">'
                f'<path class="l{n}" d="{path(up[3], up[2], front, left)}"/>'
                f'<path class="r{n}" d="{path(up[1], up[2], front, right)}"/>'
                f'<path class="t{n}" d="{path(*up)}"/></g>')
            tops.append((x, y - h))
            if day is peak:
                peak_roof = ((up[0][0] + up[2][0]) / 2, (up[0][1] + up[2][1]) / 2)

    label = ""
    if peak_roof:
        date = datetime.date.fromisoformat(peak["date"])
        px, py = peak_roof
        # Keep the label inside the canvas and above every roof it spans.
        lx = min(max(px, 62), WIDTH - 62)
        ly = min(y for x, y in tops if abs(x - lx) < 74) - 14
        label = (f'<g class="p"><path d="M{px:.1f} {py:.1f}V{ly + 5:.1f}" stroke="{theme["muted"]}"/>'
                 f'<text class="s" x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle">'
                 f'<tspan class="c">{peak["contributionCount"]}</tspan> on {date:%b} {date.day}</text></g>')

    bottom = top + len(weeks) * WEEK[1] + 7 * DAY[1] + 14
    faces = "".join(
        f".t{i}{{fill:{color}}}.l{i}{{fill:{shade(color, .78)}}}.r{i}{{fill:{shade(color, .58)}}}"
        for i, color in enumerate(theme["ramp"]))
    total = f'{calendar["totalContributions"]:,}'
    active = sum(1 for day in days if day["contributionCount"])
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {bottom + 8:.0f}" role="img" aria-label="{NAME}. {TAGLINE}. {total} contributions in the last year.">
<style>
text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}
.n{{font-size:40px;font-weight:700;letter-spacing:-1.5px;fill:{theme["ink"]}}}
.t{{font-size:18px;fill:{theme["muted"]}}}
.s{{font-size:13px;fill:{theme["muted"]}}}
.c{{font-weight:700;fill:{theme["ink"]}}}
{faces}
.w{{transform-box:fill-box;transform-origin:50% 100%;animation:rise .7s cubic-bezier(.2,.9,.3,1.15) backwards}}
.p{{animation:show .5s 2.1s ease-out backwards}}
@keyframes rise{{from{{transform:scaleY(0)}}}}
@keyframes show{{from{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.w,.p{{animation:none}}}}
</style>
<text class="n" x="0" y="44">{NAME}</text>
<text class="t" x="0" y="78">{TAGLINE}</text>
<path fill="{theme["floor"]}" d="{"".join(floor)}"/>
{"".join(months)}
{chr(10).join(towers)}
{label}
<text class="s" x="0" y="{bottom - 22:.0f}"><tspan class="c">{total}</tspan> contributions in the last year</text>
<text class="s" x="0" y="{bottom:.0f}"><tspan class="c">{active}</tspan> active days, <tspan class="c">{best_streak(days)}</tspan>-day best streak</text>
</svg>
'''


if __name__ == "__main__":
    calendar = fetch()
    assets = pathlib.Path(__file__).resolve().parent.parent / "assets"
    assets.mkdir(exist_ok=True)
    for name, theme in THEMES.items():
        (assets / f"banner-{name}.svg").write_text(draw(calendar, theme))
