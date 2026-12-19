#!/usr/bin/env python3
"""Builds assets/contrib-skyline*.svg (Contribution Activity dashboard).
Live mode: set GITHUB_TOKEN and the script refreshes data/contributions.json from the GitHub GraphQL API.
Without a token it renders the bundled data (data/contributions.json)."""
import json, os, sys, datetime as dt, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import Ctx, esc, f, SANS, MONO, DARK, LIGHT, ROOT, USERNAME  # noqa: E402
DATA = ROOT / "data" / "contributions.json"
W, H = 1000, 560

def fetch():
    tok = os.environ.get("GITHUB_TOKEN")
    if not tok: return
    q = 'query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q, "variables": {"u": USERNAME}}).encode(),
                                 {"Authorization": f"bearer {tok}", "Content-Type": "application/json", "User-Agent": "profile-activity"})
    wk = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = {d["date"]: d["contributionCount"] for w in wk for d in w["contributionDays"]}
    DATA.write_text(json.dumps({"user": USERNAME, "generated": dt.date.today().isoformat(), "source": "GitHub GraphQL API", "days": days}))

def stats(days):
    ds = sorted(days); tot = sum(days.values()); best = max(days.values())
    bestday = max(ds, key=lambda d: (days[d], d))
    run = lon = 0
    for d in ds:
        run = run + 1 if days[d] else 0; lon = max(lon, run)
    cur = 0
    for d in reversed(ds):
        if days[d]: cur += 1
        elif d == ds[-1]: continue
        else: break
    return tot, cur, lon, best, bestday, sum(1 for d in ds if days[d])

def level(n, mx):
    return 0 if n == 0 else 1 if n <= 2 else 2 if n <= 5 else 3 if n <= 9 else 4

def build(P, out, days):
    ctx = Ctx(); e, roy, t = P["electric"], P["royal"], P["tint"]
    tot, cur, lon, best, bestday, active = stats(days)
    ds = sorted(days); first = dt.date.fromisoformat(ds[0]); last = dt.date.fromisoformat(ds[-1])
    L = [P["dim"] if P["name"] == "light" else "#13296b", "#1E4FA8", roy, e, t] if P["name"] == "dark" else ["#E3ECFA", "#B6D4FB", "#6FB0F5", "#2F6BFF", "#1E47D8"]
    fade = lambda b, inner, dur=.5: f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur="{dur}s" begin="{b}s" fill="freeze"/>{inner}</g>'
    body = []
    body.append(f'<text x="36" y="48" font-family="{SANS}" font-size="22" font-weight="800" fill="{P["text"]}">Contribution Activity</text>')
    body.append(f'<text x="36" y="70" font-family="{SANS}" font-size="13" fill="{P["muted"]}">@{USERNAME} · {first:%b %Y} – {last:%b %Y} · updated {last:%d %b %Y}</text>')
    body.append(f'<g><circle cx="948" cy="44" r="4.5" fill="{P["good"]}"><animate attributeName="opacity" values="1;.3;1" dur="1.6s" repeatCount="indefinite"/></circle>'
                f'<text x="938" y="49" text-anchor="end" font-family="{MONO}" font-size="12" font-weight="700" fill="{P["good"]}">LIVE</text></g>')
    # KPI tiles
    kpis = [("TOTAL", f"{tot:,}", "contributions"), ("CURRENT STREAK", str(cur), "days in a row"),
            ("LONGEST STREAK", str(lon), "days in a row"), ("BEST DAY", str(best), f"on {dt.date.fromisoformat(bestday):%d %b %Y}")]
    tw, gap = 222, 16
    for i, (lab, val, sub) in enumerate(kpis):
        x = 36 + i * (tw + gap)
        body.append(fade(.3 + .15 * i,
            f'<rect x="{x}" y="92" width="{tw}" height="86" rx="14" fill="{P["card"]}" fill-opacity="{P["card_op"]}" stroke="{e}" stroke-opacity=".45"/>'
            f'<rect x="{x}" y="92" width="5" height="86" rx="2.5" fill="url(#ag)"/>'
            f'<text x="{x+22}" y="116" font-family="{MONO}" font-size="11" font-weight="700" letter-spacing="1" fill="{P["muted"]}">{lab}</text>'
            f'<text x="{x+22}" y="150" font-family="{SANS}" font-size="34" font-weight="800" fill="{P["text"]}">{val}</text>'
            f'<text x="{x+22}" y="169" font-family="{SANS}" font-size="12" fill="{e}">{esc(sub)}</text>'))
    # monthly bars
    months = {}
    for d, n in days.items():
        k = d[:7]; months[k] = months.get(k, 0) + n
    keys = sorted(months); mx = max(months.values())
    cx0, cy0, ch, bw, bg = 36, 214, 96, 34, 34 + 33.5
    body.append(f'<text x="36" y="208" font-family="{SANS}" font-size="13" font-weight="700" fill="{P["text"]}">Contributions per month</text>')
    bx = 36
    for i, k in enumerate(keys):
        h = max(2, months[k] / mx * ch); x = 36 + i * 72.6; y = cy0 + 20 + ch - h
        lab = dt.date.fromisoformat(k + "-01").strftime("%b")
        body.append(f'<rect x="{f(x)}" y="{f(y)}" width="40" height="{f(h)}" rx="6" fill="url(#ag)" opacity="0">'
                    f'<animate attributeName="opacity" from="0" to=".95" dur=".3s" begin="{1+.08*i:.2f}s" fill="freeze"/>'
                    f'<animate attributeName="height" from="0" to="{f(h)}" dur=".7s" begin="{1+.08*i:.2f}s" fill="freeze"/>'
                    f'<animate attributeName="y" from="{f(cy0+20+ch)}" to="{f(y)}" dur=".7s" begin="{1+.08*i:.2f}s" fill="freeze"/></rect>')
        body.append(fade(1.6 + .08 * i, f'<text x="{f(x+20)}" y="{f(y-5)}" text-anchor="middle" font-family="{SANS}" font-size="11" font-weight="700" fill="{P["text"]}">{months[k]}</text>'
                        f'<text x="{f(x+20)}" y="{cy0+20+ch+16}" text-anchor="middle" font-family="{SANS}" font-size="11" fill="{P["muted"]}">{lab}</text>'))
    # heatmap
    hy = 396
    body.append(f'<text x="36" y="{hy-10}" font-family="{SANS}" font-size="13" font-weight="700" fill="{P["text"]}">Daily activity</text>')
    start = dt.date.fromisoformat(ds[0]); cs = 15.2
    lastm = None
    for d in ds:
        dd = dt.date.fromisoformat(d); idx = (dd - start).days
        wk, wd = divmod(idx + (start.weekday() + 1) % 7, 7)
        x, y = 36 + wk * 17.8, hy + 8 + wd * 17.8
        lv = level(days[d], best)
        body.append(f'<rect x="{f(x)}" y="{f(y)}" width="{cs}" height="{cs}" rx="3.5" fill="{L[lv]}" opacity="0"><title>{d}: {days[d]}</title>'
                    f'<animate attributeName="opacity" from="0" to="1" dur=".3s" begin="{1.2+wk*.03:.2f}s" fill="freeze"/></rect>')
        if dd.day <= 7 and dd.month != lastm and wd == 0 or (lastm is None):
            lastm = dd.month
            body.append(f'<text x="{f(x)}" y="{hy+3}" font-family="{SANS}" font-size="10.5" fill="{P["muted"]}">{dd:%b}</text>')
    lx = 740
    body.append(f'<text x="{lx}" y="{H-14}" text-anchor="end" font-family="{SANS}" font-size="11" fill="{P["muted"]}">Less</text>')
    for i in range(5):
        body.append(f'<rect x="{lx+8+i*18}" y="{H-25}" width="13" height="13" rx="3.5" fill="{L[i]}"/>')
    body.append(f'<text x="{lx+8+5*18+4}" y="{H-14}" font-family="{SANS}" font-size="11" fill="{P["muted"]}">More</text>')
    body.append(f'<text x="36" y="{H-14}" font-family="{SANS}" font-size="12" fill="{P["muted"]}"><tspan font-weight="700" fill="{e}">{active}</tspan> active days · avg <tspan font-weight="700" fill="{e}">{tot/active:.1f}</tspan> per active day</text>')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">
<title id="t">Contribution activity of @{USERNAME}: {tot} contributions, {cur} day current streak, {lon} day longest streak, best day {best}</title>
<defs><clipPath id="rc"><rect width="{W}" height="{H}" rx="22"/></clipPath>
<linearGradient id="bgf" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{P["bg"][0]}"/><stop offset=".55" stop-color="{P["bg"][1]}"/><stop offset="1" stop-color="{P["bg"][2]}"/></linearGradient>
<linearGradient id="ag" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{roy}"/><stop offset="1" stop-color="{e}"/></linearGradient>
<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="{P["grid"]}" stroke-opacity="{P["grid_op"]}"/></pattern></defs>
<g clip-path="url(#rc)"><rect width="{W}" height="{H}" fill="url(#bgf)"/><rect width="{W}" height="{H}" fill="url(#grid)"/>{"".join(body)}</g>
<rect x=".75" y=".75" width="{W-1.5}" height="{H-1.5}" rx="21.5" fill="none" stroke="{P["border"]}" stroke-opacity="{P["border_op"]}" stroke-width="1.5"/></svg>
'''
    Path(out).write_text(svg, encoding="utf-8"); print(out, f"{len(svg)/1024:.0f} KB", tot, cur, lon, best, bestday)

if __name__ == "__main__":
    try: fetch()
    except Exception as ex: print("live fetch failed, using bundled data:", ex)
    days = json.loads(DATA.read_text())["days"]
    build(DARK, ROOT/"assets"/"contrib-skyline.svg", days); build(LIGHT, ROOT/"assets"/"contrib-skyline-light.svg", days)
