#!/usr/bin/env python3
"""Builds assets/languages*.svg (Top Usage Languages card) and assets/grade*.svg (profile grade ring).

Language share = total language bytes reported by the GitHub REST API for every non-fork
repository owned by the user (GET /users/{u}/repos then GET /repos/{u}/{r}/languages).
Live mode: set GITHUB_TOKEN to refresh data/languages.json; without it the bundled JSON is used.

The grade is a deterministic rubric over live GitHub numbers (see grade() below) - no invented values.
"""
import json, os, sys, datetime as dt, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import Ctx, esc, f, SANS, MONO, DARK, LIGHT, ROOT, USERNAME  # noqa: E402

LANGDATA = ROOT / "data" / "languages.json"
PROFILE = ROOT / "data" / "profile.json"
CONTRIB = ROOT / "data" / "contributions.json"
W, H = 1000, 430
API = "https://api.github.com"

# GitHub linguist colours for the languages that show up in this account (fallback = brand tints).
COLORS = {"Python": "#3572A5", "JavaScript": "#f1e05a", "TypeScript": "#3178c6", "HTML": "#e34c26",
          "CSS": "#563d7c", "Java": "#b07219", "Jupyter Notebook": "#DA5B0B", "Shell": "#89e051",
          "Dockerfile": "#384d54", "SCSS": "#c6538c", "Less": "#1d365d", "Go": "#00ADD8",
          "EJS": "#a91e50", "C++": "#f34b7d", "C": "#555555", "PHP": "#4F5D95", "Ruby": "#701516",
          "Vue": "#41b883", "Kotlin": "#A97BFF", "Dart": "#00B4AB", "R": "#198CE7", "Rust": "#dea584",
          "Swift": "#F05138", "MATLAB": "#e16737", "Batchfile": "#C1F12E", "Other": "#8A93B8"}
FALLBACK = ["#2F6BFF", "#1AB0FF", "#A8DCFF", "#7A5CFF", "#2BE38B", "#FF5C7A"]


def _get(url, tok=None):
    h = {"User-Agent": "profile-languages", "Accept": "application/vnd.github+json"}
    if tok:
        h["Authorization"] = f"bearer {tok}"
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=h)))


def fetch():
    """Aggregate language bytes over the user's own (non-fork) public repositories."""
    tok = os.environ.get("GITHUB_TOKEN")
    repos, page = [], 1
    while True:
        chunk = _get(f"{API}/users/{USERNAME}/repos?per_page=100&page={page}&type=owner", tok)
        if not chunk:
            break
        repos += chunk
        page += 1
    repos = [r for r in repos if not r["fork"]]
    langs, stars = {}, sum(r["stargazers_count"] for r in repos)
    for r in repos:
        for name, byte_count in _get(r["languages_url"], tok).items():
            node = langs.setdefault(name, {"bytes": 0, "repos": 0})
            node["bytes"] += byte_count
            node["repos"] += 1
    total = sum(v["bytes"] for v in langs.values())
    for name, v in langs.items():
        v["percent"] = round(v["bytes"] * 100 / total, 2) if total else 0.0
    LANGDATA.write_text(json.dumps({"user": USERNAME, "generated": dt.date.today().isoformat(),
                                    "source": "GitHub REST API", "repos_scanned": len(repos),
                                    "total_bytes": total, "languages": langs}, indent=1))
    print(f"fetched {len(repos)} repos, {len(langs)} languages, {total:,} bytes")


def stats():
    """Live profile + contribution numbers used for the grade."""
    p = json.loads(PROFILE.read_text()) if PROFILE.exists() else {}
    c = json.loads(CONTRIB.read_text()) if CONTRIB.exists() else {}
    days = c.get("days") or {}
    ds = sorted(days)
    run = longest = 0
    for d in ds:
        run = run + 1 if days[d] else 0
        longest = max(longest, run)
    p.update({"active": sum(1 for d in ds if days[d]), "window": len(ds), "longest": longest})
    return p


def grade(p):
    """Deterministic 0-100 rubric over live GitHub numbers -> letter grade.

    Each component is capped at 100 by a target that marks a strong entry-level developer
    profile (the goal stated in this README). Weights sum to 100%.

        Volume      (25%) commits + PRs + issues + reviews in the last 12 months, 300 = 100
        Consistency (30%) active contribution days in the last 12 months, 100 = 100
        Impact      (20%) stars + 2 x forks (external validation), 50 = 100
        Breadth     (15%) distinct languages across own repositories, 8 = 100
        Reach       (10%) own repositories + followers, 20 = 100
    """
    def pct(value, target):
        return min(100.0, value * 100 / target)

    volume = pct(p.get("commits", 0) + p.get("prs", 0) + p.get("issues", 0) + p.get("reviews", 0), 300)
    consistency = pct(p.get("active", 0), 100)
    impact = pct(p.get("stars", 0) + 2 * p.get("forks", 0), 50)
    breadth = pct(p.get("lang_count", 0), 8)
    reach = pct(p.get("repos", 0) + p.get("followers", 0), 20)
    score = round(volume * .25 + consistency * .30 + impact * .20 + breadth * .15 + reach * .10)
    letter = ("A+" if score >= 97 else "A" if score >= 93 else "A-" if score >= 90 else
              "B+" if score >= 87 else "B" if score >= 83 else "B-" if score >= 80 else
              "C+" if score >= 77 else "C" if score >= 73 else "C-" if score >= 70 else
              "D" if score >= 60 else "E")
    return score, letter, {"volume": round(volume), "consistency": round(consistency),
                           "impact": round(impact), "breadth": round(breadth), "reach": round(reach)}


def visible(langs, limit=9):
    """Top `limit` languages by bytes plus an aggregated Other bucket."""
    items = sorted(langs.items(), key=lambda kv: -kv[1]["bytes"])
    head = [(n, v["percent"]) for n, v in items[:limit]]
    rest = sum(v["percent"] for _, v in items[limit:])
    return head + ([("Other", round(rest, 2))] if rest > 0 else [])


def card(P, out, data, prof, score, letter, breakdown):
    ctx = Ctx(); e, roy, t = P["electric"], P["royal"], P["tint"]
    langs, total = data.get("languages") or {}, data.get("total_bytes", 0)
    items = visible(langs)
    gen = data.get("generated", "")
    fade = lambda b, inner, dur=.5: f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur="{dur}s" begin="{b}s" fill="freeze"/>{inner}</g>'
    body = []
    body.append(f'<text x="36" y="48" font-family="{SANS}" font-size="22" font-weight="800" fill="{P["text"]}">Top Usage Languages</text>')
    body.append(f'<text x="36" y="70" font-family="{SANS}" font-size="13" fill="{P["muted"]}">@{USERNAME} · byte share across {data.get("repos_scanned", 0)} own public repositories · updated {gen}</text>')
    body.append(f'<g><circle cx="948" cy="44" r="4.5" fill="{P["good"]}"><animate attributeName="opacity" values="1;.3;1" dur="1.6s" repeatCount="indefinite"/></circle>'
                f'<text x="938" y="49" text-anchor="end" font-family="{MONO}" font-size="12" font-weight="700" fill="{P["good"]}">LIVE</text></g>')

    # languages card
    cx0, cy0, cw, ch = 36, 92, 636, 306
    body.append(fade(.3, f'<rect x="{cx0}" y="{cy0}" width="{cw}" height="{ch}" rx="16" fill="{P["card"]}" fill-opacity="{P["card_op"]}" stroke="{e}" stroke-opacity=".45"/>'))
    body.append(fade(.4, f'<text x="{cx0+24}" y="{cy0+32}" font-family="{SANS}" font-size="17" font-weight="700" fill="{e}">Most Used Languages</text>'))
    bx, by, bw, bh = cx0 + 24, cy0 + 48, cw - 48, 14
    bar, x = "", bx
    for i, (name, share) in enumerate(items):
        w = share / 100 * bw
        color = COLORS.get(name, FALLBACK[i % len(FALLBACK)])
        rx = ' rx="7"' if i == 0 or i == len(items) - 1 else ""
        bar += (f'<rect x="{f(x)}" y="{by}" width="{f(w)}" height="{bh}"{rx} fill="{color}">'
                f'<title>{esc(name)} {share:.2f}%</title></rect>')
        x += w
    # reveal the finished bar left-to-right so the segments always stay contiguous
    body.append(f'<clipPath id="barclip"><rect x="{bx}" y="{by}" width="0" height="{bh}">'
                f'<animate attributeName="width" from="0" to="{f(bw)}" dur=".9s" begin=".5s" fill="freeze"/></rect></clipPath>')
    body.append(f'<g clip-path="url(#barclip)">{bar}</g>')
    for i, (name, share) in enumerate(items):
        col, row = divmod(i, 5)
        lx = cx0 + 24 + col * 306
        ly = cy0 + 100 + row * 30
        color = COLORS.get(name, FALLBACK[i % len(FALLBACK)])
        body.append(fade(.9 + .08 * i,
            f'<circle cx="{lx+6}" cy="{ly-4.5}" r="6" fill="{color}"/>'
            f'<text x="{lx+20}" y="{ly}" font-family="{SANS}" font-size="13.5" fill="{P["muted"]}">'
            f'<tspan font-weight="700" fill="{P["text"]}">{esc(name)}</tspan> {share:.2f}%</text>'))

    # grade ring
    gx, gy, gr, sw = 830, 214, 78, 13
    circ = 2 * 3.141592653589793 * gr
    body.append(f'<text x="{gx}" y="118" text-anchor="middle" font-family="{MONO}" font-size="11" font-weight="700" letter-spacing="2" fill="{P["muted"]}">PROFILE GRADE</text>')
    body.append(f'<circle cx="{gx}" cy="{gy}" r="{gr}" fill="none" stroke="{P["dim"]}" stroke-opacity=".35" stroke-width="{sw}"/>')
    body.append(f'<circle cx="{gx}" cy="{gy}" r="{gr}" fill="none" stroke="url(#gg)" stroke-width="{sw}" stroke-linecap="round" '
                f'stroke-dasharray="{f(circ)}" stroke-dashoffset="{f(circ)}" transform="rotate(-90 {gx} {gy})">'
                f'<animate attributeName="stroke-dashoffset" from="{f(circ)}" to="{f(circ*(1-score/100))}" dur="1.4s" begin=".5s" fill="freeze"/></circle>')
    body.append(fade(.9, f'<text x="{gx}" y="{gy+17}" text-anchor="middle" font-family="{SANS}" font-size="46" font-weight="800" fill="{P["text"]}">{letter}</text>'))
    body.append(fade(1.2, f'<text x="{gx}" y="{gy+gr+38}" text-anchor="middle" font-family="{MONO}" font-size="12" font-weight="700" fill="{e}">{score} / 100</text>'))
    body.append(fade(1.4, f'<text x="{gx}" y="{gy+gr+58}" text-anchor="middle" font-family="{SANS}" font-size="11" fill="{P["muted"]}">{prof.get("commits",0)} commits · {prof.get("active",0)} active days</text>'))
    body.append(fade(1.5, f'<text x="{gx}" y="{gy+gr+74}" text-anchor="middle" font-family="{SANS}" font-size="11" fill="{P["muted"]}">{prof.get("stars",0)} stars · {prof.get("repos",0)} repos · {prof.get("lang_count",0)} languages</text>'))
    body.append(fade(1.6, f'<text x="{gx}" y="{gy+gr+92}" text-anchor="middle" font-family="{MONO}" font-size="10" fill="{P["dim"]}">volume {breakdown["volume"]} · consistency {breakdown["consistency"]} · impact {breakdown["impact"]}</text>'))
    body.append(fade(1.7, f'<text x="{gx}" y="{gy+gr+106}" text-anchor="middle" font-family="{MONO}" font-size="10" fill="{P["dim"]}">breadth {breakdown["breadth"]} · reach {breakdown["reach"]}</text>'))

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">
<title id="t">Top usage languages of @{USERNAME}: {", ".join(f"{n} {s:.2f}%" for n, s in items)}. Profile grade {letter} ({score}/100)</title>
<defs><clipPath id="rc"><rect width="{W}" height="{H}" rx="22"/></clipPath>
<linearGradient id="bgf" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{P["bg"][0]}"/><stop offset=".55" stop-color="{P["bg"][1]}"/><stop offset="1" stop-color="{P["bg"][2]}"/></linearGradient>
<linearGradient id="gg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{roy}"/><stop offset="1" stop-color="{e}"/></linearGradient>
<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="{P["grid"]}" stroke-opacity="{P["grid_op"]}"/></pattern></defs>
<g clip-path="url(#rc)"><rect width="{W}" height="{H}" fill="url(#bgf)"/><rect width="{W}" height="{H}" fill="url(#grid)"/>{"".join(body)}</g>
<rect x=".75" y=".75" width="{W-1.5}" height="{H-1.5}" rx="21.5" fill="none" stroke="{P["border"]}" stroke-opacity="{P["border_op"]}" stroke-width="1.5"/></svg>
'''
    Path(out).write_text(svg, encoding="utf-8")
    print(out, f"{len(svg)/1024:.0f} KB", f"grade {letter} {score}", [(n, s) for n, s in items])


if __name__ == "__main__":
    try:
        fetch()
    except Exception as ex:
        print("live fetch failed, using bundled data:", ex)
    data = json.loads(LANGDATA.read_text())
    prof = stats() if LANGDATA.exists() else {}
    prof["lang_count"] = len(data.get("languages") or {})
    score, letter, bd = grade(prof)
    card(DARK, ROOT/"assets"/"languages.svg", data, prof, score, letter, bd)
    card(LIGHT, ROOT/"assets"/"languages-light.svg", data, prof, score, letter, bd)
