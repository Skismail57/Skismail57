"""Normalize the owner's banner SVGs (strip metadata/c2pa) -> assets/banner*.svg.

The banner keeps its original "Open to full-time roles" CTA pill and no longer
injects a portfolio pill or a contact icon row (those live in the README below).
"""
import re, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
for name in ('banner', 'banner-light'):
    s = (R / 'tools/src/originals' / f'{name}.svg').read_text()
    s = re.sub(r'<metadata>.*?</metadata>', '', s, flags=re.S)
    s = s.replace(' xmlns:c2pa="http://c2pa.org/manifest"', '')
    (R / 'assets' / f'{name}.svg').write_text(s)
    print(name, len(s))
