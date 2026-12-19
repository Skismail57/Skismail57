#!/usr/bin/env python3
"""assets/live-terminal*.svg: typed terminal with details from the owner's portfolio (no phone number shown)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import typed, Ctx, esc, f, MONO, SANS, DARK, LIGHT, ROOT, PORTFOLIO, EMAIL  # noqa: E402
W = 1000
SECTIONS = [
 ("whoami", ["S K Ismail - Python Backend Developer | Full Stack Web Developer"]),
 ("cat location.txt", ["Bengaluru, Karnataka, India  |  open to developer roles"]),
 ("skills --list", ["backend   Python  Django  FastAPI  Flask  Node.js  REST APIs  JWT",
                    "frontend  HTML  CSS  JavaScript  TypeScript  React  Next.js  Tailwind",
                    "data/ai   PostgreSQL  MySQL  MongoDB  Pandas  NumPy  scikit-learn",
                    "devops    Git  GitHub Actions  Docker  Kubernetes  AWS"]),
 ("cat education.log", ["B.E. AI & ML ........ City Engineering College, Bengaluru (2026)",
                        "Diploma, Comp Sci .. Sri Venkateshwara Polytechnic (2021)"]),
 ("git log --internships", ["2025  AI-DevOps Engineer Intern  - Rooman Technologies (IBM collab)",
                            "2023  Machine Learning Intern     - Ethical Byte"]),
 ("open contact", [f"portfolio  https://{PORTFOLIO}",
                   "github     github.com/Skismail57",
                   "linkedin   linkedin.com/in/s-k-ismail-b5ba942b7",
                   f"email      {EMAIL}"]),
]
FS, LH = 13, 21

def build(P, out):
    ctx = Ctx(); e, t = P["electric"], P["tint"]
    body = []; y = 82; begin = .6; PER = .018
    body.append(f'<rect x="0" y="0" width="{W}" height="46" fill="{P["royal"]}" fill-opacity=".16"/>')
    for i, c in enumerate(["#FF5F57", "#FEBC2E", "#28C840"]):
        body.append(f'<circle cx="{28+i*22}" cy="23" r="6.5" fill="{c}"/>')
    body.append(f'<text x="{W/2}" y="28" text-anchor="middle" font-family="{MONO}" font-size="12.5" fill="{P["muted"]}">skismail@portfolio: ~</text>')
    body.append(f'<text x="{W-28}" y="28" text-anchor="end" font-family="{MONO}" font-size="11" font-weight="700" fill="{P["good"]}">LIVE</text>')
    for si, (cmd, outs) in enumerate(SECTIONS):
        pr = "skismail@portfolio:~$ "
        txt = pr + cmd
        last = si == len(SECTIONS) - 1 and not outs
        body.append(typed(ctx, 32, y, txt, FS, P["text"], begin, PER, weight=700, spans=[(pr, e), (cmd, P["text"])]))
        begin += len(txt) * PER + .25; y += LH
        for ln in outs:
            ln = ln.replace(" ", "\u00a0")
            body.append(typed(ctx, 32, y, ln, FS, t if P["name"] == "dark" else P["royal"], begin, PER * .55))
            begin += len(ln) * PER * .55 + .1; y += LH
        y += 9; begin += .2
    # final idle prompt with blinking cursor
    pr = "skismail@portfolio:~$ "
    body.append(typed(ctx, 32, y, pr, FS, e, begin, PER, P["cursor"], weight=700))
    H = y + 30
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">
<title id="t">Live terminal: S K Ismail - Python Backend Developer, Bengaluru. {PORTFOLIO}</title>
<defs><clipPath id="rc"><rect width="{W}" height="{H}" rx="18"/></clipPath>
<linearGradient id="bgf" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{P["bg"][0]}"/><stop offset=".55" stop-color="{P["bg"][1]}"/><stop offset="1" stop-color="{P["bg"][2]}"/></linearGradient>
<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="{P["grid"]}" stroke-opacity="{P["grid_op"]}"/></pattern>{"".join(ctx.defs)}</defs>
<g clip-path="url(#rc)"><rect width="{W}" height="{H}" fill="url(#bgf)"/><rect width="{W}" height="{H}" fill="url(#grid)"/>{"".join(body)}</g>
<rect x=".75" y=".75" width="{W-1.5}" height="{H-1.5}" rx="17.5" fill="none" stroke="{P["border"]}" stroke-opacity="{P["border_op"]}" stroke-width="1.5"/></svg>
'''
    Path(out).write_text(svg, encoding="utf-8"); print(out, f"{len(svg)/1024:.0f} KB", H)

if __name__ == "__main__":
    build(DARK, ROOT/"assets"/"live-terminal.svg"); build(LIGHT, ROOT/"assets"/"live-terminal-light.svg")
