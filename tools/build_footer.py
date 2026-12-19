#!/usr/bin/env python3
"""assets/footer.svg + footer-light.svg: identity, availability, thank-you quote, portfolio + contact icons."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import typed, Ctx, esc, f, MONO, SANS, DARK, LIGHT, EMAIL, PORTFOLIO, ROOT, icon  # noqa: E402
W, H = 1280, 190

def build(P, out):
    ctx = Ctx(); e, t, dim, roy = P["electric"], P["tint"], P["dim"], P["royal"]
    d = f"M40 {H-24} H{W-40}"
    fade = lambda b, inner: f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur=".6s" begin="{b}s" fill="freeze"/>{inner}</g>'
    row = ""
    for k, n in enumerate(["github", "linkedin", "gmail", "whatsapp", "location"]):
        cx = 1004 + 46 * k
        row += fade(1.8 + .15 * k,
            f'<circle cx="{cx}" cy="125" r="19" fill="{P["icon_bg"]}" fill-opacity="{P["icon_bg_op"]}" stroke="{e}" stroke-opacity=".55" stroke-width="1.3"/>' + icon(n, cx - 12, 113, 24))
    pw = 264
    body = [
        f'<text x="40" y="56" font-family="{SANS}" font-size="30" font-weight="800" fill="{P["text"]}" textLength="170" lengthAdjust="spacing">S K Ismail</text>',
        f'<rect x="40" y="68" width="0" height="3" rx="1.5" fill="url(#fg)"><animate attributeName="width" from="0" to="170" dur="1s" begin=".4s" fill="freeze"/></rect>',
        typed(ctx, 40, 98, "Python Backend Developer | Full Stack Web Developer", 13, e, 0.8, 0.03, weight=700),
        fade(1.6, icon("location", 40, 112, 18) + f'<text x="64" y="126" font-family="{SANS}" font-size="13" fill="{P["muted"]}">Bengaluru, Karnataka, India</text>'),
        # middle
        fade(2.0, f'<rect x="520" y="40" width="226" height="34" rx="17" fill="{P["pill_fill"]}" fill-opacity="{P["pill_fill_op"]}" stroke="{P["pill_stroke"]}"/>'
            f'<circle cx="542" cy="57" r="5" fill="{P["good"]}"><animate attributeName="opacity" values="1;.25;1" dur="1.6s" repeatCount="indefinite"/></circle>'
            f'<text x="558" y="62" font-family="{MONO}" font-size="12.5" font-weight="700" fill="{P["pill_text"]}" textLength="172" lengthAdjust="spacing">open to developer roles</text>'),
        typed(ctx, 520, 106, "Thank you for stopping by.", 13, P["text"], 2.4, 0.04, weight=700),
        typed(ctx, 520, 128, "Let's build something great together.", 12.5, t, 3.6, 0.035, P["cursor"]),
        # right: portfolio pill + icons
        fade(1.5, f'<rect x="1004" y="40" width="{pw-12}" height="40" rx="20" fill="url(#fg)"/>' + icon("portfolio", 1022, 51, 26, 17.5)
            + f'<text x="1056" y="65" font-family="{SANS}" font-size="12.5" font-weight="700" fill="#FFFFFF" textLength="184" lengthAdjust="spacingAndGlyphs">{PORTFOLIO}</text>'),
        row,
        f'<path d="{d}" stroke="{dim}" stroke-opacity=".5" stroke-width="1.4" stroke-linecap="round"/>',
        f'<path d="{d}" stroke="{e}" stroke-width="1.6" stroke-dasharray="4 16" stroke-linecap="round"><animate attributeName="stroke-dashoffset" from="40" to="0" dur="2s" repeatCount="indefinite"/></path>',
        f'<circle r="3.6" fill="{t}" filter="url(#glow)"><animateMotion path="{d}" dur="6s" repeatCount="indefinite"/></circle>',
        f'<text x="{W/2}" y="{H-6}" text-anchor="middle" font-family="{SANS}" font-size="11" fill="{P["muted"]}">© S K Ismail · Engineering reliable software.</text>',
    ]
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">
<title id="t">S K Ismail - Python Backend Developer. Open to developer roles. {PORTFOLIO}</title>
<defs>
<clipPath id="rc"><rect width="{W}" height="{H}" rx="22"/></clipPath>
<linearGradient id="bgf" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{P["bg"][0]}"/><stop offset=".55" stop-color="{P["bg"][1]}"/><stop offset="1" stop-color="{P["bg"][2]}"/></linearGradient>
<linearGradient id="fg" x1="0" x2="1"><stop offset="0" stop-color="{roy}"/><stop offset="1" stop-color="{e}"/></linearGradient>
<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="{P["grid"]}" stroke-opacity="{P["grid_op"]}"/></pattern>
<filter id="glow" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
{"".join(ctx.defs)}
</defs>
<g clip-path="url(#rc)"><rect width="{W}" height="{H}" fill="url(#bgf)"/><rect width="{W}" height="{H}" fill="url(#grid)"/>
{"".join(body)}</g>
<rect x=".75" y=".75" width="{W-1.5}" height="{H-1.5}" rx="21.5" fill="none" stroke="{P["border"]}" stroke-opacity="{P["border_op"]}" stroke-width="1.5"/>
</svg>
'''
    Path(out).write_text(svg, encoding="utf-8"); print(out, f"{len(svg)/1024:.0f} KB")

if __name__ == "__main__":
    build(DARK, ROOT/"assets"/"footer.svg"); build(LIGHT, ROOT/"assets"/"footer-light.svg")
