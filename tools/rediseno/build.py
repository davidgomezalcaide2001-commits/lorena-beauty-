#!/usr/bin/env python3
"""Monta un rediseño a partir de tools/rediseno/<slug>.html y los datos de la web original.

La primera vez guarda la web original en tools/rediseno/orig/<slug>.html y de ahí saca
JSON-LD + metas, el horario (#hours, o lo construye desde el JSON-LD), el horario en
minutos (HOR), el bloque de reservas y el bloque del chat, para no perder ningún dato real.
Uso: python3 tools/rediseno/build.py <slug> [<slug>...]
"""
import json, re, sys, pathlib

R = pathlib.Path(__file__).resolve().parents[2]
H = R / 'tools/rediseno'
css, js = (H / 'common.css').read_text(), (H / 'common.js').read_text()
DAYS = [('Monday', 'Lunes', 1), ('Tuesday', 'Martes', 2), ('Wednesday', 'Miércoles', 3), ('Thursday', 'Jueves', 4),
        ('Friday', 'Viernes', 5), ('Saturday', 'Sábado', 6), ('Sunday', 'Domingo', 0)]


def mins(t):
    h, m = t.split(':')[:2]
    return int(h) * 60 + int(m)


def from_ld(ld):
    spec = ld.get('openingHoursSpecification') or []
    if isinstance(spec, dict):
        spec = [spec]
    per = {}
    for s in spec:
        ds = s.get('dayOfWeek'); ds = ds if isinstance(ds, list) else [ds]
        for d in ds:
            d = str(d).split('/')[-1]
            a, b = mins(s['opens']), mins(s['closes'])
            if b <= a or s['closes'].startswith('23:59'):
                b = b + 1440 if b <= a else b + 1
            per.setdefault(d, []).append([a, b])
    if not per:
        return None, None
    fmt = lambda x: f"{(x % 1440) // 60}:{x % 60:02d}"
    lis, hor = [], {}
    for en, es, n in DAYS:
        rs = sorted(per.get(en, []))
        if rs:
            hor[str(n)] = rs
        txt = ' y '.join(f"{fmt(a)}–{fmt(b)}" for a, b in rs) or 'Cerrado'
        lis.append(f'<li data-d="{n}"><span>{es}</span><span>{txt}</span></li>')
    return '<ul class="hours" id="hours">' + ''.join(lis) + '</ul>', json.dumps(hor)


for slug in sys.argv[1:]:
    orig = H / 'orig' / f'{slug}.html'
    if not orig.exists():
        orig.write_text((R / slug / 'index.html').read_text())
    src = orig.read_text()
    a = src.index('<meta charset'); b = src.index('</script>', src.index('ld+json')) + 9
    head = '\n'.join(l for l in src[a:b].split('\n') if 'fonts.g' not in l and 'theme-color' not in l)
    ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', src, re.S).group(1))
    if isinstance(ld, list):
        ld = ld[0]
    parts = []
    if '/* RESERVAS' in src:
        r0 = src.rindex('<script', 0, src.index('/* RESERVAS')) if '<script>/* RESERVAS' not in src else src.index('<script>/* RESERVAS')
        parts.append(src[r0:src.index('reservas.js', r0)] + 'reservas.js" defer></script>')
    elif 'window.MAREJADA_RESERVAS' in src:
        r0 = src.rindex('<script', 0, src.index('window.MAREJADA_RESERVAS'))
        parts.append(src[r0:src.index('reservas.js', r0)] + 'reservas.js" defer></script>')
    if '<!-- chat:inicio -->' in src:
        parts.append(src[src.index('<!-- chat:inicio -->'):src.index('<!-- chat:fin -->') + len('<!-- chat:fin -->')])
    tail = '\n'.join(parts)
    hm = re.search(r'<ul class="hours" id="hours">.*?</ul>', src)
    lh, lhor = from_ld(ld)
    hours = hm.group(0) if hm else (lh or '<ul class="hours" id="hours"><li><span>Horario</span><span>[PENDIENTE de confirmar]</span></li></ul>')
    hv = re.search(r'const HOR = (.*?);\n', src)
    hor = hv.group(1) if hv else (lhor or 'null')
    t = (H / f'{slug}.html').read_text()
    tm = re.search(r'<!-- tema: (\{.*?\}) -->', t)
    if tm:  # paleta nueva para el panel de reservas y el chat
        th = json.loads(tm.group(1))
        mr = (f':root{{--mr-bg:{th["paper"]};--mr-fg:{th["ink"]};--mr-muted:{th.get("muted", th["ink"] + "aa")};'
              f'--mr-line:{th["ink"]}22;--mr-card:{th.get("card", th["paper"])};--mr-accent:{th["accent"]};'
              f'--mr-on-accent:{th.get("onaccent", "#ffffff")};--mr-r:{th.get("r", "14px")};--mr-title:{th["title"]}}}')
        if 'reservas.js' in tail:
            tail = tail.replace('reservas.js" defer></script>', 'reservas.js" defer></script>\n<style>' + mr + '</style>', 1)
        tail = re.sub(r'"color": \{[^}]*\}', '"color": ' + json.dumps({"accent": th["accent"], "ink": th["ink"], "paper": th["paper"]}), tail)
    out = (t.replace('{{HEAD}}', head).replace('{{CSS}}', css).replace('{{HOURS}}', hours)
            .replace('{{JS}}', js.replace('/*HOR*/null', hor)).replace('{{TAIL}}', tail))
    assert '{{' not in out, slug
    (R / slug / 'index.html').write_text(out)
    print('ok', slug, len(out), 'hor' if hor != 'null' else 'sin-horario', 'reservas' if 'reservas.js' in tail else '', 'chat' if 'chat:inicio' in tail else 'SIN CHAT')
