#!/usr/bin/env python3
"""assets/tech-stack*.svg - the '$ tech-stack' panel: categorized brand-icon tiles.

Icons are fetched once from the devicon / simple-icons CDNs and embedded as data
URIs so the emitted SVG is fully self-contained (an <img>-loaded SVG cannot reach
the network). Run:  python tools/build_techstack.py
"""
import base64, re, sys, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, MONO, SANS, esc  # noqa: E402

W, PAD, TILE, GAP, ICON = 1000, 28, 64, 16, 40
HEADER = 60
DEV = "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/"
SI = "https://cdn.jsdelivr.net/npm/simple-icons@latest/icons/"

# devicon "original" logos (already brand-coloured)
DEV_ICONS = {
 "python": "python/python-original.svg", "tensorflow": "tensorflow/tensorflow-original.svg",
 "pytorch": "pytorch/pytorch-original.svg", "fastapi": "fastapi/fastapi-original.svg",
 "javascript": "javascript/javascript-original.svg", "nodejs": "nodejs/nodejs-original.svg",
 "react": "react/react-original.svg", "typescript": "typescript/typescript-original.svg",
 "java": "java/java-original.svg", "spring": "spring/spring-original.svg",
 "mysql": "mysql/mysql-original.svg", "postgresql": "postgresql/postgresql-original.svg",
 "docker": "docker/docker-original.svg", "kubernetes": "kubernetes/kubernetes-original.svg",
 "aws": "amazonwebservices/amazonwebservices-original.svg", "jenkins": "jenkins/jenkins-original.svg",
 "terraform": "terraform/terraform-original.svg", "ansible": "ansible/ansible-original.svg",
 "scikitlearn": "scikitlearn/scikitlearn-original.svg", "pandas": "pandas/pandas-original.svg",
 "numpy": "numpy/numpy-original.svg", "jupyter": "jupyter/jupyter-original.svg",
 "mongodb": "mongodb/mongodb-original.svg", "hadoop": "hadoop/hadoop-original.svg",
 "git": "git/git-original.svg", "github": "github/github-original.svg",
 "vscode": "vscode/vscode-original.svg",
}
# apps whose logo is a coloured app-tile: key -> (simpleicons slug, bg, glyph)
APP_TILES = {
 "tableau": ("tableau", "#E97627", "ffffff"), "powerbi": ("powerbi", "#F2C811", "242424"),
 "excel": ("microsoftexcel", "#217346", "ffffff"), "looker": ("looker", "#4285F4", "ffffff"),
}
# monochrome logos rendered per theme: key -> (slug, dark-glyph, light-glyph)
MONO_ICONS = {"linux": ("linux", "e6edf3", "24292f")}

CATS = [
 ("Languages & Frameworks", [("python", "Python"), ("tensorflow", "TensorFlow"), ("pytorch", "PyTorch"),
    ("fastapi", "FastAPI"), ("javascript", "JavaScript"), ("nodejs", "Node.js"), ("react", "React"),
    ("typescript", "TypeScript"), ("java", "Java"), ("spring", "Spring"), ("mysql", "MySQL"),
    ("postgresql", "PostgreSQL")]),
 ("DevOps & Cloud", [("docker", "Docker"), ("kubernetes", "Kubernetes"), ("aws", "AWS"),
    ("jenkins", "Jenkins"), ("terraform", "Terraform"), ("ansible", "Ansible")]),
 ("AI, ML & Data Science", [("tensorflow", "TensorFlow"), ("pytorch", "PyTorch"),
    ("scikitlearn", ["Scikit-", "learn"]), ("pandas", "Pandas"), ("numpy", "NumPy"), ("jupyter", "Jupyter")]),
 ("Data Analyst & BI", [("tableau", "Tableau"), ("powerbi", "Power BI"), ("excel", "Excel"),
    ("looker", ["Looker", "(BI)"]), ("mongodb", "MongoDB"), ("hadoop", "Hadoop")]),
 ("Tools & Platforms", [("git", "Git"), ("github", "GitHub"), ("linux", "Linux"), ("vscode", "VS Code")]),
]

PAL = {
 "dark": dict(panel="#161616", header="#1F1F1F", border="#2C2C2C", sep="#2E2E2E", tile="#242424",
    tileStroke="#343434", title="#FFFFFF", label="#B9B9B9", dollar="#8A8A8A", dollarBg="#2A2A2A"),
 "light": dict(panel="#FFFFFF", header="#F6F8FA", border="#D0D7DE", sep="#E4E8ED", tile="#F2F4F7",
    tileStroke="#D8DEE6", title="#1F2328", label="#57606A", dollar="#8C959F", dollarBg="#EAEEF2"),
}


def _get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "profile-techstack"})
    return urllib.request.urlopen(req).read().decode("utf-8", "ignore")


def _b64(svg):
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode()


_SI_CACHE = {}


def _si_path(slug):
    if slug not in _SI_CACHE:
        _SI_CACHE[slug] = re.search(r'<path[^>]*\bd="([^"]+)"', _get(SI + f"{slug}.svg")).group(1)
    return _SI_CACHE[slug]


def _app_tile(slug, bg, glyph):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">'
            f'<rect width="24" height="24" rx="5.2" fill="{bg}"/>'
            f'<g transform="translate(4 4) scale(0.6667)"><path fill="#{glyph}" d="{_si_path(slug)}"/></g></svg>')


def _mono(slug, color):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">'
            f'<path fill="#{color}" d="{_si_path(slug)}"/></svg>')


def icon_uri(key, theme):
    if key in DEV_ICONS:
        return _b64(re.sub(r">\s+<", "><", _get(DEV + DEV_ICONS[key])).strip())
    if key in APP_TILES:
        return _b64(_app_tile(*APP_TILES[key]))
    slug, dark, light = MONO_ICONS[key]
    return _b64(_mono(slug, dark if theme == "dark" else light))


def build(theme, out):
    P = PAL[theme]
    b = [f'<rect x="0" y="0" width="{W}" height="{HEADER}" fill="{P["header"]}"/>',
         f'<rect x="{PAD}" y="18" width="24" height="24" rx="6" fill="{P["dollarBg"]}"/>',
         f'<text x="{PAD + 12}" y="{HEADER / 2 + 1}" text-anchor="middle" dominant-baseline="central" '
         f'font-family="{MONO}" font-size="15" font-weight="700" fill="{P["dollar"]}">$</text>',
         f'<text x="{PAD + 34}" y="{HEADER / 2 + 1}" dominant-baseline="central" font-family="{MONO}" '
         f'font-size="19" font-weight="700" fill="{P["title"]}">tech-stack</text>',
         f'<line x1="0" y1="{HEADER}" x2="{W}" y2="{HEADER}" stroke="{P["sep"]}"/>']
    y = HEADER + 46
    last_top = y
    for title, items in CATS:
        b.append(f'<text x="{PAD}" y="{y}" font-family="{SANS}" font-size="15.5" font-weight="700" '
                 f'fill="{P["title"]}">{esc(title)}</text>')
        top = y + 16
        last_top = top
        n = len(items)
        x0 = (W - (n * TILE + (n - 1) * GAP)) / 2
        for i, (key, label) in enumerate(items):
            x = x0 + i * (TILE + GAP)
            b.append(f'<rect x="{x}" y="{top}" width="{TILE}" height="{TILE}" rx="10" fill="{P["tile"]}" '
                     f'stroke="{P["tileStroke"]}"/>')
            uri = icon_uri(key, theme)
            b.append(f'<image x="{x + 12}" y="{top + 12}" width="{ICON}" height="{ICON}" '
                     f'xlink:href="{uri}" preserveAspectRatio="xMidYMid meet"/>')
            lines = [label] if isinstance(label, str) else label
            for j, ln in enumerate(lines):
                yy = top + TILE + 19 if len(lines) == 1 else top + TILE + 13 + j * 12
                b.append(f'<text x="{x + TILE / 2}" y="{yy}" text-anchor="middle" font-family="{SANS}" '
                         f'font-size="11" fill="{P["label"]}">{esc(ln)}</text>')
        y = top + TILE + 44
    H = last_top + TILE + 48
    joined = "".join(b)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
           f'width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">'
           f'<title id="t">Tech stack: languages, frameworks, cloud, AI/ML, data and tools used by S K Ismail</title>'
           f'<defs><clipPath id="rc"><rect width="{W}" height="{H}" rx="14"/></clipPath></defs>'
           f'<g clip-path="url(#rc)"><rect width="{W}" height="{H}" fill="{P["panel"]}"/>{joined}</g>'
           f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="13.5" fill="none" '
           f'stroke="{P["border"]}"/></svg>')
    Path(out).write_text(svg, encoding="utf-8")
    print(out, f"{len(svg) / 1024:.0f} KB", f"{W}x{H}")


if __name__ == "__main__":
    build("dark", ROOT / "assets" / "tech-stack.svg")
    build("light", ROOT / "assets" / "tech-stack-light.svg")
