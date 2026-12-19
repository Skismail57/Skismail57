"""Patch the owner's banner SVGs: portfolio pill + contact icon row. Outputs assets/banner*.svg"""
import re, base64, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
def b64(n): return base64.b64encode((R/'assets/icons'/f'{n}.png').read_bytes()).decode()
IC = {n: b64(n) for n in ['github','linkedin','gmail','whatsapp','location','portfolio']}
SANS = "'Segoe UI',Inter,Roboto,'Helvetica Neue',Arial,sans-serif"
for name, dark in (('banner', True), ('banner-light', False)):
    s = (R/'tools/src/originals'/f'{name}.svg').read_text()
    s = re.sub(r'<metadata>.*?</metadata>', '', s, flags=re.S)
    s = s.replace(' xmlns:c2pa="http://c2pa.org/manifest"', '')
    for a, b in [('x="513" y="20" width="254"', 'x="438" y="20" width="329"'),
                 ('x="515" y="22" width="250"', 'x="440" y="22" width="325"'),
                 ('x="515.5" y="22.5" width="249"', 'x="440.5" y="22.5" width="324"'),
                 ('values="440;440;800"', 'values="380;380;800"')]:
        assert a in s, a
        s = s.replace(a, b)
    i = s.index('<circle cx="541" cy="41"')
    j = s.index('</path></g>', i) + len('</path>')
    pill = (f'<image xlink:href="data:image/png;base64,{IC["portfolio"]}" x="462" y="32" width="26" height="17.5"/>'
            f'<text x="500" y="46" font-family="{SANS}" font-size="14" font-weight="700" fill="#FFFFFF" '
            f'textLength="218" lengthAdjust="spacingAndGlyphs">sk-ismail-portfolio.onrender.com</text>'
            '<path d="M735 41h14m-5-5.5 5.5 5.5-5.5 5.5" fill="none" stroke="#FFFFFF" stroke-width="2.2" '
            'stroke-linecap="round" stroke-linejoin="round"><animateTransform attributeName="transform" '
            'type="translate" values="0 0;3 0;0 0" dur="1.4s" repeatCount="indefinite"/></path>')
    s = s[:i] + pill + s[j:]
    # icon row, appended inside the same fading group (before its closing </g>)
    back = 'rgba(255,255,255,.10)' if dark else '#FFFFFF'
    ring = '#1AB0FF' if dark else '#0A8FE8'
    muted = '#9DB8F5' if dark else '#40598F'
    row = ''
    for k, n in enumerate(['github','linkedin','gmail','whatsapp','location']):
        cx = 826 + 50*k
        row += (f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{4.9+.15*k:.2f}s" dur=".5s" fill="freeze"/>'
                f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -2.5;0 0" dur="3.2s" begin="{k*.4:.1f}s" repeatCount="indefinite"/>'
                f'<circle cx="{cx}" cy="41" r="20" fill="{back}" stroke="{ring}" stroke-opacity=".55" stroke-width="1.4"/>'
                f'<image xlink:href="data:image/png;base64,{IC[n]}" x="{cx-12}" y="{29}" width="24" height="24"/></g></g>')
    row += (f'<text x="926" y="80" text-anchor="middle" font-family="{SANS}" font-size="12" font-weight="600" fill="{muted}" opacity="0">'
            'Bengaluru, India<animate attributeName="opacity" from="0" to="1" begin="5.6s" dur=".5s" fill="freeze"/></text>')
    k = s.index('<rect x="1" y="1" width="1278" height="738"')
    assert s[:k].endswith('</g>')
    s = s[:k-4] + row + '</g>' + s[k:]
    (R/'assets'/f'{name}.svg').write_text(s)
    print(name, len(s))
