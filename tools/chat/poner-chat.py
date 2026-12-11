"""Pone (o actualiza) el chat «Recepción 24 h» en las webs de los negocios.
Uso: python3 tools/chat/poner-chat.py [slug ...]   (sin argumentos: todas las de datos.json)
Saca de cada web los datos confirmados (JSON-LD, enlaces de WhatsApp/Booksy/teléfono,
horario de reservas.js) y los mezcla con tools/chat/datos.json."""
import json, os, re, shutil, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATOS = json.load(open(os.path.join(RAIZ, 'tools/chat/datos.json')))
INI, FIN = '<!-- chat:inicio -->', '<!-- chat:fin -->'

def js_obj(txt):
    txt = re.sub(r'([{,]\s*)([A-Za-z0-9_]+)\s*:', r'\1"\2":', txt)
    return json.loads(txt)

def extraer(slug):
    h = open(os.path.join(RAIZ, slug, 'index.html')).read()
    c = {}
    m = re.search(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', h, re.S)
    j = json.loads(m.group(1)) if m else {}
    c['nombre'] = j.get('name') or slug
    a = j.get('address') if isinstance(j.get('address'), dict) else {}
    c['direccion'] = ', '.join(x for x in [a.get('streetAddress'), a.get('addressLocality')] if x)
    c['maps'] = 'https://www.google.com/maps/search/?api=1&query=' + re.sub(r'\s+', '%20', (c['nombre'] + ' ' + (a.get('addressLocality') or '')).strip())
    wa = re.findall(r'wa\.me/(\d{11})', h) or re.findall(r'"?whatsapp"?\s*:\s*"(\d{11})"', h)
    if wa: c['wa'] = wa[0]
    t = j.get('telephone') or (re.findall(r'tel:\+?(\d{9,11})', h) or [None])[0]
    if t:
        d = re.sub(r'\D', '', t)[-9:]; c['tel'] = d[:3] + ' ' + d[3:5] + ' ' + d[5:7] + ' ' + d[7:]
    b = re.findall(r'https://booksy\.com/[^"\'\s<]+', h)
    if b: c['booksy'] = b[0]
    ig = re.findall(r'https://www\.instagram\.com/[^"\'\s<]+', h)
    if ig: c['ig'] = ig[0]
    r = re.search(r'MAREJADA_RESERVAS\s*=\s*(\{.*?\});\s*</script>', h, re.S)
    if r:
        hm = re.search(r'"?horario"?\s*:\s*(\{[^{}]*\})', r.group(1))
        if hm:
            try: c['horario'] = js_obj(hm.group(1))
            except Exception: pass
        sv = re.findall(r'"?nombre"?\s*:\s*"([^"]+)"\s*,\s*"?info"?\s*:\s*"([^"]*)"', r.group(1))
        if sv:
            c['servicios'] = [[n, i if ('€' in i and 'confirmar' not in i.lower()) else ''] for n, i in sv]
    return c

def poner(slug):
    c = extraer(slug); c.update(DATOS.get(slug, {}))
    p = os.path.join(RAIZ, slug, 'index.html'); h = open(p).read()
    bloque = INI + '\n<script>window.MAREJADA_CHAT=' + json.dumps(c, ensure_ascii=False) + ';</script>\n<script src="chat.js" defer></script>\n' + FIN
    if INI in h: h = re.sub(re.escape(INI) + '.*?' + re.escape(FIN), lambda m: bloque, h, flags=re.S)
    else: h = h.replace('</body>', bloque + '\n</body>', 1)
    open(p, 'w').write(h)
    shutil.copy(os.path.join(RAIZ, 'shared/chat.js'), os.path.join(RAIZ, slug, 'chat.js'))
    return c

for s in (sys.argv[1:] or list(DATOS)):
    c = poner(s)
    print(s, '·', 'wa' if c.get('wa') else '-', 'booksy' if c.get('booksy') else '-', 'tel' if c.get('tel') else '-', 'horario' if c.get('horario') else '-', len(c.get('servicios', [])), 'serv')
