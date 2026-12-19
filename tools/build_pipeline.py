#!/usr/bin/env python3
"""Builds assets/pipeline.svg + assets/pipeline-light.svg: an animated CI/CD pipeline (replaces the contribution snake).
Pure SMIL + CSS, no data, no external requests, no workflow needed."""
import math, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import typed, Ctx, esc, f, MONO, SANS, DARK, LIGHT, gear_path  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
W, H = 1000, 290
LOOP = 10.0
STAGES = [("CODE", "git push", "queued", "pushed"), ("TEST", "pytest", "queued", "passed"),
          ("BUILD", "compile", "queued", "built"), ("DOCKER", "image", "queued", "packaged"),
          ("DEPLOY", "release", "queued", "live")]
CX = [110 + i * 195 for i in range(5)]
CY = 120


def icon(kind, P):
    s, t = P["electric"], P["tint"]
    if kind == 0:
        return f'<text y="6" text-anchor="middle" font-family="{MONO}" font-size="19" font-weight="800" fill="{t}" textLength="38" lengthAdjust="spacing">&lt;/&gt;</text>'
    if kind == 1:
        return f'<path d="M-13 1 L-4 10 L14 -10" fill="none" stroke="{t}" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>'
    if kind == 2:
        return (f'<path d="{gear_path(15, 8)}" fill="none" stroke="{t}" stroke-width="2" stroke-linejoin="round">'
                f'<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="6s" repeatCount="indefinite"/></path>'
                f'<circle r="4.5" fill="none" stroke="{t}" stroke-width="2"/>')
    if kind == 3:
        boxes = "".join(f'<rect x="{x}" y="{y}" width="9" height="9" rx="1.5"/>' for x, y in
                        [(-17, -2), (-7, -2), (3, -2), (-12, -12), (-2, -12)])
        return (f'<g fill="none" stroke="{t}" stroke-width="2">{boxes}'
                f'<path d="M-19 10 H17 C17 10 14 16 4 16 H-12 C-18 16 -19 10 -19 10Z"/></g>')
    return (f'<g fill="none" stroke="{t}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="M0 10 V-12 M-9 -3 L0 -12 L9 -3"/><path d="M-13 15 H13" stroke-width="2.4"/></g>')


def build(P, out):
    ctx = Ctx()
    e, t, dim, roy = P["electric"], P["tint"], P["dim"], P["royal"]
    body = []
    # header
    body.append(typed(ctx, 30, 40, "$ git push origin main", 14, t, 0.4, 0.05, P["cursor"]))
    body.append(f'<text x="{W - 30}" y="40" text-anchor="end" font-family="{MONO}" font-size="12" fill="{P["muted"]}">ci/cd pipeline</text>')
    # track
    d = f"M{CX[0]} {CY} H{CX[-1]}"
    body.append(f'<path d="{d}" stroke="{dim}" stroke-opacity=".45" stroke-width="3" stroke-linecap="round"/>')
    body.append(f'<path d="{d}" stroke="{e}" stroke-width="3" stroke-linecap="round" stroke-dasharray="3 15">'
                f'<animate attributeName="stroke-dashoffset" from="36" to="0" dur="1.4s" repeatCount="indefinite"/></path>')
    # filled progress along the track, resets every loop
    body.append(f'<rect x="{CX[0]}" y="{CY - 1.5}" width="0" height="3" rx="1.5" fill="url(#pg)">'
                f'<animate attributeName="width" values="0;0;{CX[-1] - CX[0]};{CX[-1] - CX[0]};0;0" keyTimes="0;.04;.72;.9;.93;1" dur="{LOOP}s" repeatCount="indefinite"/></rect>')
    # packets
    for k in range(3):
        body.append(f'<circle r="4" fill="{t}" filter="url(#glow)"><animateMotion path="{d}" dur="5s" begin="{-k * 1.67:.2f}s" repeatCount="indefinite"/></circle>')
    # stages
    for i, (name, cmd, wait, done) in enumerate(STAGES):
        x = CX[i]
        ta = 0.06 + i * 0.16  # activation point in the loop (0..1)
        kt = f"0;{ta:.3f};{ta + .03:.3f};.9;.93;1"
        lit = f'values="0;0;1;1;0;0" keyTimes="{kt}" dur="{LOOP}s" repeatCount="indefinite"'
        body.append(
            f'<g transform="translate({x} {CY})">'
            f'<circle r="38" fill="{P["card"]}" fill-opacity="{P["card_op"]}" stroke="{dim}" stroke-opacity=".7" stroke-width="2"/>'
            f'<circle r="38" fill="none" stroke="{e}" stroke-width="2.6" filter="url(#glow)" opacity="0"><animate attributeName="opacity" {lit}/></circle>'
            f'<circle r="38" fill="none" stroke="{e}" stroke-width="2" opacity="0">'
            f'<animate attributeName="r" values="38;38;38;60;60;38" keyTimes="0;{ta:.3f};{ta + .001:.3f};{ta + .1:.3f};1;1" dur="{LOOP}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0;.7;0;0" keyTimes="0;{ta:.3f};{ta + .001:.3f};{ta + .1:.3f};1" dur="{LOOP}s" repeatCount="indefinite"/></circle>'
            f'{icon(i, P)}</g>'
            f'<text x="{x}" y="{CY + 62}" text-anchor="middle" font-family="{SANS}" font-size="14" font-weight="800" fill="{P["text"]}" letter-spacing="1.5">{name}</text>'
            f'<text x="{x}" y="{CY + 80}" text-anchor="middle" font-family="{MONO}" font-size="11.5" fill="{P["muted"]}">{cmd}</text>'
            f'<text x="{x}" y="{CY + 98}" text-anchor="middle" font-family="{MONO}" font-size="11.5" fill="{P["dim"]}">{wait}'
            f'<animate attributeName="opacity" values="1;1;0;0;1;1" keyTimes="{kt}" dur="{LOOP}s" repeatCount="indefinite"/></text>'
            f'<text x="{x}" y="{CY + 98}" text-anchor="middle" font-family="{MONO}" font-size="11.5" font-weight="700" fill="{e}" opacity="0">{done}'
            f'<animate attributeName="opacity" {lit}/></text>')
    # footer progress
    fy = H - 28
    body.append(f'<text x="30" y="{fy + 4}" font-family="{MONO}" font-size="11.5" fill="{P["muted"]}">deploying</text>'
                f'<rect x="120" y="{fy - 4}" width="{W - 240}" height="8" rx="4" fill="{roy}" fill-opacity=".18"/>'
                f'<rect x="120" y="{fy - 4}" width="0" height="8" rx="4" fill="url(#pg)">'
                f'<animate attributeName="width" values="0;0;{W - 240};{W - 240};0;0" keyTimes="0;.04;.72;.9;.93;1" dur="{LOOP}s" repeatCount="indefinite"/></rect>'
                f'<text x="{W - 30}" y="{fy + 4}" text-anchor="end" font-family="{MONO}" font-size="11.5" font-weight="700" fill="{e}" opacity="0">'
                f'live<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;.72;.76;.9;.93;1" dur="{LOOP}s" repeatCount="indefinite"/></text>')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">
<title id="t">Animated CI/CD pipeline: code, test, build, docker, deploy</title>
<defs>
<clipPath id="rc"><rect width="{W}" height="{H}" rx="20"/></clipPath>
<linearGradient id="bgp" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{P["bg"][0]}"/><stop offset=".55" stop-color="{P["bg"][1]}"/><stop offset="1" stop-color="{P["bg"][2]}"/></linearGradient>
<linearGradient id="pg" x1="0" x2="1"><stop offset="0" stop-color="{roy}"/><stop offset="1" stop-color="{e}"/></linearGradient>
<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="{P["grid"]}" stroke-opacity="{P["grid_op"]}"/></pattern>
<filter id="glow" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
{"".join(ctx.defs)}
</defs>
<g clip-path="url(#rc)">
<rect width="{W}" height="{H}" fill="url(#bgp)"/><rect width="{W}" height="{H}" fill="url(#grid)"/>
{"".join(body)}
</g>
<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="19.5" fill="none" stroke="{P["border"]}" stroke-opacity="{P["border_op"]}" stroke-width="1.5"/>
</svg>
'''
    Path(out).write_text(svg, encoding="utf-8")
    print(out, f"{len(svg) / 1024:.0f} KB")


if __name__ == "__main__":
    build(DARK, ROOT / "assets" / "pipeline.svg")
    build(LIGHT, ROOT / "assets" / "pipeline-light.svg")
