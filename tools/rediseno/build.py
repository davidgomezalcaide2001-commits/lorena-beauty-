#!/usr/bin/env python3
"""Monta un rediseño a partir de tools/rediseno/<slug>.html y los datos de la web original.

La primera vez guarda la web original en tools/rediseno/orig/<slug>.html y de ahí saca
JSON-LD + metas, el horario (#hours), el horario en minutos (HOR), el bloque de reservas
y el bloque del chat, para que el rediseño no pierda ningún dato real.
Uso: python3 tools/rediseno/build.py <slug> [<slug>...]
"""
import re, sys, pathlib

R = pathlib.Path(__file__).resolve().parents[2]
H = R / 'tools/rediseno'
css, js = (H / 'common.css').read_text(), (H / 'common.js').read_text()

for slug in sys.argv[1:]:
    orig = H / 'orig' / f'{slug}.html'
    if not orig.exists():
        orig.write_text((R / slug / 'index.html').read_text())
    src = orig.read_text()
    a = src.index('<meta charset'); b = src.index('</script>', src.index('ld+json')) + 9
    head = '\n'.join(l for l in src[a:b].split('\n') if 'fonts.g' not in l and 'theme-color' not in l)
    t0 = src.index('<script>/* RESERVAS') if '/* RESERVAS' in src else src.index('<!-- chat:inicio -->')
    tail = src[t0:src.index('<!-- chat:fin -->') + len('<!-- chat:fin -->')]
    hours = re.search(r'<ul class="hours" id="hours">.*?</ul>', src).group(0)
    hm = re.search(r'const HOR = (.*?);\n', src)
    hor = hm.group(1) if hm else 'null'
    t = (H / f'{slug}.html').read_text()
    out = (t.replace('{{HEAD}}', head).replace('{{CSS}}', css).replace('{{HOURS}}', hours)
            .replace('{{JS}}', js.replace('/*HOR*/null', hor)).replace('{{TAIL}}', tail))
    assert '{{' not in out, slug
    (R / slug / 'index.html').write_text(out)
    print('ok', slug, len(out))
