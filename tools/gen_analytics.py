#!/usr/bin/env python3
"""Builds assets/analytics*.svg (Contribution Analytics live dashboard).
Live mode: set GITHUB_TOKEN and the script refreshes data/contributions.json from the GitHub GraphQL API.
Without a token it renders the bundled data (data/contributions.json)."""
import json, os, sys, datetime as dt, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import Ctx, esc, f, SANS, MONO, DARK, LIGHT, ROOT, USERNAME  # noqa: E402
DATA = ROOT / "data" / "contributions.json"
W, H = 1000, 990

PROFILE = ROOT / "data" / "profile.json"

def fetch():
    tok = os.environ.get("GITHUB_TOKEN")
    if not tok: return
    q = """query($u:String!){user(login:$u){followers{totalCount} repositories(ownerAffiliations:OWNER,isFork:false,first:100,orderBy:{field:STARGAZERS,direction:DESC}){totalCount nodes{stargazerCount forkCount primaryLanguage{name}}}
    contributionsCollection{totalCommitContributions totalPullRequestContributions totalIssueContributions totalPullRequestReviewContributions contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q, "variables": {"u": USERNAME}}).encode(),
                                 {"Authorization": f"bearer {tok}", "Content-Type": "application/json", "User-Agent": "profile-activity"})
    u = json.load(urllib.request.urlopen(req))["data"]["user"]; cc = u["contributionsCollection"]
    days = {d["date"]: d["contributionCount"] for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]}
    DATA.write_text(json.dumps({"user": USERNAME, "generated": dt.date.today().isoformat(), "source": "GitHub GraphQL API", "days": days}))
    langs = {}
    for r in u["repositories"]["nodes"]:
        if r["primaryLanguage"]: langs[r["primaryLanguage"]["name"]] = langs.get(r["primaryLanguage"]["name"], 0) + 1
    PROFILE.write_text(json.dumps({"repos": u["repositories"]["totalCount"], "stars": sum(r["stargazerCount"] for r in u["repositories"]["nodes"]),
        "forks": sum(r["forkCount"] for r in u["repositories"]["nodes"]), "followers": u["followers"]["totalCount"],
        "commits": cc["totalCommitContributions"], "prs": cc["totalPullRequestContributions"], "issues": cc["totalIssueContributions"],
        "reviews": cc["totalPullRequestReviewContributions"], "languages": langs}))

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

def build(P, out, days, prof=None):
    ctx = Ctx(); e, roy, t = P["electric"], P["royal"], P["tint"]
    tot, cur, lon, best, bestday, active = stats(days)
    ds = sorted(days); first = dt.date.fromisoformat(ds[0]); last = dt.date.fromisoformat(ds[-1])
    L = [P["dim"] if P["name"] == "light" else "#13296b", "#1E4FA8", roy, e, t] if P["name"] == "dark" else ["#E3ECFA", "#B6D4FB", "#6FB0F5", "#2F6BFF", "#1E47D8"]
    fade = lambda b, inner, dur=.5: f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur="{dur}s" begin="{b}s" fill="freeze"/>{inner}</g>'
    body = []
    body.append(f'<text x="36" y="48" font-family="{SANS}" font-size="22" font-weight="800" fill="{P["text"]}">Contribution Analytics</text>')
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
    cx0, cy0, ch = 36, 236, 90
    body.append(f'<text x="36" y="232" font-family="{SANS}" font-size="13" font-weight="700" fill="{P["text"]}">Contributions per month</text>')
    bx = 36
    for i, k in enumerate(keys):
        h = max(2, months[k] / mx * ch); x = 36 + i * 44.6; y = cy0 + 20 + ch - h
        lab = dt.date.fromisoformat(k + "-01").strftime("%b")
        body.append(f'<rect x="{f(x)}" y="{f(y)}" width="30" height="{f(h)}" rx="5" fill="url(#ag)" opacity="0">'
                    f'<animate attributeName="opacity" from="0" to=".95" dur=".3s" begin="{1+.08*i:.2f}s" fill="freeze"/>'
                    f'<animate attributeName="height" from="0" to="{f(h)}" dur=".7s" begin="{1+.08*i:.2f}s" fill="freeze"/>'
                    f'<animate attributeName="y" from="{f(cy0+20+ch)}" to="{f(y)}" dur=".7s" begin="{1+.08*i:.2f}s" fill="freeze"/></rect>')
        body.append(fade(1.6 + .08 * i, f'<text x="{f(x+15)}" y="{f(y-5)}" text-anchor="middle" font-family="{SANS}" font-size="11" font-weight="700" fill="{P["text"]}">{months[k]}</text>'
                        f'<text x="{f(x+15)}" y="{cy0+20+ch+16}" text-anchor="middle" font-family="{SANS}" font-size="11" fill="{P["muted"]}">{lab}</text>'))

    # insight chips
    wdn = ["Sun","Mon","Tue","Wed","Thu","Fri","Sat"]; wd_tot = [0]*7; wd_act = [0]*7
    for d, n in days.items():
        w = (dt.date.fromisoformat(d).weekday() + 1) % 7; wd_tot[w] += n; wd_act[w] += 1 if n else 0
    topw = max(range(7), key=lambda i: wd_tot[i]); bm = max(months, key=months.get)
    chips = [f"Busiest month  {dt.date.fromisoformat(bm+'-01'):%b %Y} ({months[bm]})", f"Top weekday  {wdn[topw]} ({wd_tot[topw]})", f"Active days  {active} of {len(days)}  ({active*100//len(days)}%)", f"Avg per active day  {tot/active:.1f}"]
    cxp = 36
    for i, c in enumerate(chips):
        cw = len(c) * 6.6 + 24
        body.append(fade(.9 + .1 * i, f'<rect x="{f(cxp)}" y="194" width="{f(cw)}" height="26" rx="13" fill="{P["pill_fill"]}" fill-opacity="{P["pill_fill_op"]}" stroke="{P["pill_stroke"]}" stroke-opacity=".6"/>'
            f'<text x="{f(cxp+12)}" y="211" font-family="{SANS}" font-size="12" font-weight="600" fill="{P["pill_text"]}" xml:space="preserve">{esc(c)}</text>'))
        cxp += cw + 10
    # weekday chart (right of monthly bars)
    body.append(f'<text x="660" y="232" font-family="{SANS}" font-size="13" font-weight="700" fill="{P["text"]}">By weekday</text>')
    wm = max(wd_tot)
    for i in range(7):
        y = 248 + i * 19; w = max(2, wd_tot[i] / wm * 210)
        body.append(f'<text x="660" y="{y+11}" font-family="{SANS}" font-size="11" fill="{P["muted"]}">{wdn[i]}</text>'
                    f'<rect x="696" y="{y}" width="0" height="13" rx="6.5" fill="url(#ah)"><animate attributeName="width" from="0" to="{f(w)}" dur=".8s" begin="{1.2+.1*i:.1f}s" fill="freeze"/></rect>'
                    + fade(1.8 + .1 * i, f'<text x="{f(696+w+8)}" y="{y+11}" font-family="{SANS}" font-size="11" font-weight="700" fill="{P["text"]}">{wd_tot[i]}</text>'))
    # cumulative growth
    by = 436; bh = 96; bw = 584; run = 0; pts = []
    for i, d in enumerate(ds):
        run += days[d]; pts.append((36 + i / (len(ds) - 1) * bw, by + 20 + bh - run / tot * bh))
    line = "M" + " L".join(f"{f(x)} {f(y)}" for x, y in pts)
    body.append(f'<text x="36" y="{by}" font-family="{SANS}" font-size="13" font-weight="700" fill="{P["text"]}">Cumulative growth</text>')
    body.append(f'<path d="{line} L{36+bw} {by+20+bh} L36 {by+20+bh}Z" fill="url(#ag2)" opacity="0"><animate attributeName="opacity" from="0" to="1" dur="1s" begin="2s" fill="freeze"/></path>')
    body.append(f'<path d="{line}" fill="none" stroke="{e}" stroke-width="2.4" stroke-linejoin="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"><animate attributeName="stroke-dashoffset" from="1" to="0" dur="2.2s" begin="1.4s" fill="freeze"/></path>')
    body.append(f'<path d="M36 {by+20+bh} H{36+bw}" stroke="{P["dim"]}" stroke-opacity=".5"/>')
    body.append(fade(3.4, f'<circle cx="{f(pts[-1][0])}" cy="{f(pts[-1][1])}" r="4.5" fill="{t}" stroke="{e}" stroke-width="2"/><text x="{f(pts[-1][0]-8)}" y="{f(pts[-1][1]-10)}" text-anchor="end" font-family="{SANS}" font-size="12" font-weight="800" fill="{P["text"]}">{tot}</text>'
        f'<text x="36" y="{by+20+bh+16}" font-family="{SANS}" font-size="11" fill="{P["muted"]}">{first:%b %Y}</text><text x="{36+bw}" y="{by+20+bh+16}" text-anchor="end" font-family="{SANS}" font-size="11" fill="{P["muted"]}">{last:%b %Y}</text>'))
    # activity mix
    names = ["No activity", "1-2", "3-5", "6-9", "10+"]; cnt = [0]*5
    for n in days.values(): cnt[level(n, best)] += 1
    body.append(f'<text x="660" y="{by}" font-family="{SANS}" font-size="13" font-weight="700" fill="{P["text"]}">Activity mix (days)</text>')
    x = 660
    for i in range(5):
        w = cnt[i] / len(days) * 304
        body.append(f'<rect x="{f(x)}" y="{by+14}" width="0" height="14" fill="{L[i]}"><animate attributeName="width" from="0" to="{f(w)}" dur=".8s" begin="{1.6+.15*i:.2f}s" fill="freeze"/></rect>'); x += w
    for i in range(5):
        y = by + 52 + i * 19
        body.append(fade(2 + .1 * i, f'<rect x="660" y="{y-10}" width="12" height="12" rx="3" fill="{L[i]}"/>'
            f'<text x="680" y="{y}" font-family="{SANS}" font-size="12" fill="{P["muted"]}">{names[i]}</text>'
            f'<text x="964" y="{y}" text-anchor="end" font-family="{SANS}" font-size="12" font-weight="700" fill="{P["text"]}">{cnt[i]} <tspan fill="{P["muted"]}" font-weight="400">· {cnt[i]*100/len(days):.0f}%</tspan></text>'))
    # heatmap
    hy = 628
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
    # GitHub stats (filled by the live workflow)
    prof = prof or {}
    sy = 790
    body.append(f'<text x="36" y="{sy}" font-family="{SANS}" font-size="13" font-weight="700" fill="{P["text"]}">GitHub overview <tspan font-weight="400" fill="{P["muted"]}">· last 12 months</tspan></text>')
    tiles = [("REPOS", "repos"), ("STARS", "stars"), ("COMMITS", "commits"), ("PULL REQUESTS", "prs"), ("ISSUES", "issues"), ("FOLLOWERS", "followers")]
    for i, (lab, k) in enumerate(tiles):
        x = 36 + i * 157.5; v = prof.get(k); v = "-" if v is None else f"{v:,}"
        body.append(fade(1 + .1 * i, f'<rect x="{f(x)}" y="{sy+14}" width="145" height="62" rx="12" fill="{P["card"]}" fill-opacity="{P["card_op"]}" stroke="{e}" stroke-opacity=".4"/>'
            f'<text x="{f(x+16)}" y="{sy+36}" font-family="{MONO}" font-size="10" font-weight="700" letter-spacing="1" fill="{P["muted"]}">{lab}</text>'
            f'<text x="{f(x+16)}" y="{sy+65}" font-family="{SANS}" font-size="24" font-weight="800" fill="{P["text"]}">{v}</text>'))
    langs = sorted((prof.get("languages") or {}).items(), key=lambda kv: -kv[1])[:6]
    body.append(f'<text x="36" y="{sy+108}" font-family="{SANS}" font-size="13" font-weight="700" fill="{P["text"]}">Top languages <tspan font-weight="400" fill="{P["muted"]}">· by repository</tspan></text>')
    if langs:
        tl = sum(v for _, v in langs); x = 36
        for i, (n, v) in enumerate(langs):
            w = v / tl * 928
            body.append(f'<rect x="{f(x)}" y="{sy+120}" width="0" height="12" fill="{L[1+i%4]}"><animate attributeName="width" from="0" to="{f(w-2)}" dur=".8s" begin="{1.4+.12*i:.2f}s" fill="freeze"/></rect>')
            body.append(fade(2 + .1 * i, f'<text x="{f(x if i < len(langs)-1 else 964)}" y="{sy+152}" text-anchor="{'start' if i < len(langs)-1 else 'end'}" font-family="{SANS}" font-size="11.5" fill="{P["muted"]}"><tspan font-weight="700" fill="{P["text"]}">{esc(n)}</tspan> {v*100/tl:.0f}%</text>')); x += w
    else:
        body.append(f'<text x="36" y="{sy+132}" font-family="{SANS}" font-size="12" fill="{P["muted"]}">Appears after the first live refresh.</text>')
    lx = 740
    body.append(f'<text x="{lx}" y="{H-14}" text-anchor="end" font-family="{SANS}" font-size="11" fill="{P["muted"]}">Less</text>')
    for i in range(5):
        body.append(f'<rect x="{lx+8+i*18}" y="{H-25}" width="13" height="13" rx="3.5" fill="{L[i]}"/>')
    body.append(f'<text x="{lx+8+5*18+4}" y="{H-14}" font-family="{SANS}" font-size="11" fill="{P["muted"]}">More</text>')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">
<title id="t">Contribution activity of @{USERNAME}: {tot} contributions, {cur} day current streak, {lon} day longest streak, best day {best}</title>
<defs><clipPath id="rc"><rect width="{W}" height="{H}" rx="22"/></clipPath>
<linearGradient id="bgf" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{P["bg"][0]}"/><stop offset=".55" stop-color="{P["bg"][1]}"/><stop offset="1" stop-color="{P["bg"][2]}"/></linearGradient>
<linearGradient id="ag" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{roy}"/><stop offset="1" stop-color="{e}"/></linearGradient>
<linearGradient id="ah" x1="0" x2="1"><stop offset="0" stop-color="{roy}"/><stop offset="1" stop-color="{e}"/></linearGradient>
<linearGradient id="ag2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{e}" stop-opacity=".38"/><stop offset="1" stop-color="{e}" stop-opacity="0"/></linearGradient>
<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="{P["grid"]}" stroke-opacity="{P["grid_op"]}"/></pattern></defs>
<g clip-path="url(#rc)"><rect width="{W}" height="{H}" fill="url(#bgf)"/><rect width="{W}" height="{H}" fill="url(#grid)"/>{"".join(body)}</g>
<rect x=".75" y=".75" width="{W-1.5}" height="{H-1.5}" rx="21.5" fill="none" stroke="{P["border"]}" stroke-opacity="{P["border_op"]}" stroke-width="1.5"/></svg>
'''
    Path(out).write_text(svg, encoding="utf-8"); print(out, f"{len(svg)/1024:.0f} KB", tot, cur, lon, best, bestday)

if __name__ == "__main__":
    try: fetch()
    except Exception as ex: print("live fetch failed, using bundled data:", ex)
    days = json.loads(DATA.read_text())["days"]
    prof = json.loads(PROFILE.read_text()) if PROFILE.exists() else None
    build(DARK, ROOT/"assets"/"analytics.svg", days, prof); build(LIGHT, ROOT/"assets"/"analytics-light.svg", days, prof)
