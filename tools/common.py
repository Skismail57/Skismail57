"""Shared helpers + the exact royal/electric/light-blue palette for the generated SVGs."""
import html, math
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
USERNAME, EMAIL = "Skismail57", "shaikhmismail66@gmail.com"
PORTFOLIO = "sk-ismail-portfolio.onrender.com"
MONO = "'JetBrains Mono','Fira Code','Cascadia Code','SF Mono',Consolas,'DejaVu Sans Mono','Liberation Mono',monospace"
SANS = "'Segoe UI',Inter,Roboto,'Helvetica Neue',Arial,'Liberation Sans',sans-serif"
DARK = dict(name="dark", bg=("#030A1E", "#071A4F", "#0A2A82"), border="#2F6BFF", border_op=.6,
    grid="#2F6BFF", grid_op=.08, text="#EAF2FF", muted="#9DB8F5", dim="#6F8FD8",
    royal="#2F6BFF", electric="#1AB0FF", tint="#A8DCFF", cursor="#00B7FF",
    card="#071A4F", card_op=.7, pill_fill="#2F6BFF", pill_fill_op=.18, pill_stroke="#1AB0FF", pill_text="#EAF2FF",
    kw="#A8DCFF", good="#2BE38B", icon_bg="#FFFFFF", icon_bg_op=.10)
LIGHT = dict(name="light", bg=("#FFFFFF", "#F1F6FF", "#DCE9FF"), border="#1E47D8", border_op=.35,
    grid="#1E47D8", grid_op=.06, text="#0A1F5C", muted="#40598F", dim="#6F86BD",
    royal="#1E47D8", electric="#0A8FE8", tint="#3C9CF0", cursor="#0A8FE8",
    card="#FFFFFF", card_op=.85, pill_fill="#1E47D8", pill_fill_op=.08, pill_stroke="#0A8FE8", pill_text="#0A1F5C",
    kw="#1E47D8", good="#12A05C", icon_bg="#FFFFFF", icon_bg_op=1)
import base64
def icon_b64(n): return base64.b64encode((ROOT/"assets"/"icons"/f"{n}.png").read_bytes()).decode()
def icon(n, x, y, w, h=None):
    return f'<image xlink:href="data:image/png;base64,{icon_b64(n)}" x="{x}" y="{y}" width="{w}" height="{h or w}"/>'

class Ctx:
    def __init__(self):
        self.defs, self.body, self.n = [], [], 0

    def id(self, p):
        self.n += 1
        return f"{p}{self.n}"


def esc(s):
    return html.escape(s, quote=False)


def f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


# ----------------------------------------------------------------------------- typing helpers
def typed(ctx, x, y, text, fs, fill, begin, per_char=0.045, cursor_col=None, weight=400,
          family=MONO, spans=None, cw_ratio=0.6, indent=0):
    """Typewriter reveal. The clip window is >5 font-sizes tall so no OS font can clip glyphs.
    textLength pins the glyph pitch so the stepped reveal matches the text on every platform."""
    n = len(text)
    cw = fs * cw_ratio
    tl = n * cw
    x0 = x + indent * cw
    cid = ctx.id("clp")
    vals = ";".join(f(i * cw) for i in range(n + 1)) + ";" + f(tl + cw)
    dur = n * per_char
    ctx.defs.append(
        f'<clipPath id="{cid}"><rect x="{f(x0 - 4)}" y="{f(y - fs * 3)}" width="0" height="{f(fs * 6.5)}">'
        f'<animate attributeName="width" values="{vals}" dur="{f(dur)}s" begin="{f(begin)}s" '
        f'calcMode="discrete" fill="freeze"/></rect></clipPath>')
    if spans:
        inner = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in spans)
    else:
        inner = esc(text)
    out = (f'<text x="{f(x0)}" y="{f(y)}" font-family="{family}" font-size="{fs}" font-weight="{weight}" '
           f'fill="{fill}" textLength="{f(tl)}" lengthAdjust="spacing" clip-path="url(#{cid})">{inner}</text>')
    if cursor_col:
        xs = ";".join(f(x0 + i * cw) for i in range(n + 1))
        out += (f'<g opacity="0"><set attributeName="opacity" to="1" begin="{f(begin)}s" fill="freeze"/>'
                f'<rect x="{f(x0)}" y="{f(y - fs * 0.95)}" width="{f(max(2, fs * .12))}" height="{f(fs * 1.2)}" '
                f'fill="{cursor_col}"><animate attributeName="x" values="{xs}" dur="{f(dur)}s" '
                f'begin="{f(begin)}s" calcMode="discrete" fill="freeze"/>'
                f'<animate attributeName="opacity" values="1;0" dur="1s" begin="{f(begin)}s" '
                f'calcMode="discrete" repeatCount="indefinite"/></rect></g>')
    return out


def gear_path(r, teeth):
    pts = []
    n = teeth * 4
    for i in range(n):
        a = 2 * math.pi * i / n
        rr = r if i % 4 in (0, 1) else r * 0.76
        pts.append(f"{rr * math.cos(a):.2f} {rr * math.sin(a):.2f}")
    return "M" + " L".join(pts) + "Z"

