import json, os, sys, shutil
S = os.path.dirname(os.path.abspath(__file__))
R = '/home/user/lorena-beauty-'
base = open(S + '/base.css').read()
common = open(S + '/common.js').read()

def build(slug):
    p = json.load(open(f'{S}/{slug}.json'))
    ag = p.get('agency')
    css = open(f'{S}/shared.css').read() + '\n' + open(f'{S}/cine.css').read() + '\n' + (open(f'{S}/agency.css').read() + '\n' if ag else '') + open(f'{S}/{slug}.css').read()
    body = open(f'{S}/{slug}.body.html').read()
    js = open(f'{S}/{slug}.js').read() if os.path.exists(f'{S}/{slug}.js') else ''
    if 'data-wa=' in body: js += '\n' + open(f'{S}/reserva.js').read()
    js += '\n' + open(f'{S}/cine.js').read()
    if ag: js += '\n' + open(f'{S}/agency.js').read()
    libs = '<script src="js/gsap.min.js"></script>\n<script src="js/ScrollTrigger.min.js"></script>\n<script src="js/lenis.min.js"></script>\n' if ag else ''
    import re as _re
    body = _re.sub(r'\s*<nav class="mbar".*?</nav>', '', body, flags=_re.S)
    if p.get('pre'): body = '<div class="grain" aria-hidden="true"></div>\n' + body
    hor = json.dumps(p.get('hor')) if p.get('hor') else 'null'
    res = ''
    if p.get('reservas'):
        res = '<script>\nwindow.MAREJADA_RESERVAS = ' + json.dumps(p['reservas'], ensure_ascii=False) + ';\n</script>\n<script src="reservas.js" defer></script>\n'
    html = f'''<!doctype html>
<html lang="es">
<head>
<!-- rediseno -->
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="robots" content="noindex,nofollow">
<title>{p['title']}</title>
<meta name="description" content="{p['desc']}">
<script type="application/ld+json">{json.dumps(p['ld'], ensure_ascii=False)}</script>
<meta name="theme-color" content="{p['theme']}">
<link rel="icon" href="data:image/svg+xml,{p['icon']}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="{p['fonts']}" rel="stylesheet">
<style>
{base}
{css}
</style>
</head>
<body>
{body}
{libs}<script>
{common.replace('__HOR__', hor)}
</script>
<script>
{js}
</script>
{res}</body>
</html>
'''
    os.makedirs(f'{R}/{slug}', exist_ok=True)
    open(f'{R}/{slug}/index.html', 'w').write(html)
    shutil.copy(f'{R}/rincon-21-barber-shop/vercel.json', f'{R}/{slug}/vercel.json')
    if ag:
        os.makedirs(f'{R}/{slug}/js', exist_ok=True)
        NM = f'{R}/tools/video/node_modules'
        for a, b in [('gsap.min.js', 'gsap/dist/gsap.min.js'), ('ScrollTrigger.min.js', 'gsap/dist/ScrollTrigger.min.js'), ('lenis.min.js', 'lenis/dist/lenis.min.js')]:
            shutil.copy(f'{NM}/{b}', f'{R}/{slug}/js/{a}')
    if p.get('reservas'):
        shutil.copy(f'{R}/shared/reservas.js', f'{R}/{slug}/reservas.js')
    print(slug, len(html))

for s in sys.argv[1:]:
    build(s)
