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


DIAS = {'Monday': 1, 'Tuesday': 2, 'Wednesday': 3, 'Thursday': 4, 'Friday': 5, 'Saturday': 6, 'Sunday': 0}

def mins(s):
    h, m = s.split(':')[:2]; return int(h) * 60 + int(m)

def horario_ld(j):
    sp = j.get('openingHoursSpecification')
    if not sp: return None
    H = {str(d): [] for d in range(7)}
    for o in (sp if isinstance(sp, list) else [sp]):
        ds = o.get('dayOfWeek'); ds = ds if isinstance(ds, list) else [ds]
        if not o.get('opens') or not o.get('closes'): continue
        a, b = mins(o['opens']), mins(o['closes'])
        if b <= a: b += 1440
        for d in ds:
            d = DIAS.get(str(d).split('/')[-1])
            if d is not None: H[str(d)].append([a, b])
    return H if any(H.values()) else None

def horario_lista(h):
    m = re.search(r'id="hours"[^>]*>(.*?)</ul>', h, re.S)
    if not m: return None
    H, alg = {}, False
    for d, txt in re.findall(r'<li[^>]*data-d="(\d)"[^>]*>(.*?)</li>', m.group(1), re.S):
        txt = re.sub(r'<[^>]+>', ' ', txt); fr = []
        for a1, a2, b1, b2 in re.findall(r'(\d{1,2})[:.](\d{2})\s*(?:–|-|a)\s*(\d{1,2})[:.](\d{2})', txt):
            a, b = int(a1) * 60 + int(a2), int(b1) * 60 + int(b2)
            if b <= a: b += 1440
            fr.append([a, b])
        H[d] = fr; alg = alg or bool(fr)
    return H if alg else None

def precios(h):
    import html as H
    h = re.sub(r'<script.*?</script>|<style.*?</style>', '', h, flags=re.S)
    txt = lambda s: re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()
    out, vistos, sec, cols = [], set(), '', []
    tok = re.compile(r'<div class="thd">(.*?)</div>|<span class="st"[^>]*>(.*?)</span>|<li\b[^>]*>((?:(?!<li\b).)*?)</li>', re.S)
    for m in tok.finditer(h):
        if m.group(1) is not None:
            cols = [txt(x) for x in re.findall(r'<span[^>]*>(.*?)</span>', m.group(1))][1:]; continue
        if m.group(2) is not None:
            sec = txt(m.group(2)); cols = []; continue
        li = m.group(3)
        if '€' not in li: continue
        partes = [x for x in (H.unescape(p).strip() for p in re.split(r'<[^>]+>', li)) if x]
        if not partes: continue
        idx = next((i for i, x in enumerate(partes) if re.search(r'[A-Za-zÁ-ú]', x) and not re.match(r'^\d+\s*(·|$)', x)), None)
        if idx is None: continue
        nombre = partes[idx]
        ps = re.findall(r'\d+(?:,\d{2})?\s*€|–', ' '.join(partes[idx + 1:]))
        if not [p for p in ps if '€' in p] or '€' in nombre or len(nombre) > 60 or len(ps) > 3: continue
        if cols and len(cols) == len(ps):
            precio = ' · '.join(c.lower() + ' ' + p for c, p in zip(cols, ps) if '€' in p)
        else:
            precio = ' / '.join(p for p in ps if '€' in p)
        if sec and len(sec) < 40: nombre = nombre + ' (' + sec.lower() + ')'
        if nombre.lower() in vistos: continue
        vistos.add(nombre.lower()); out.append([nombre, precio])
    return out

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
    if not c.get('horario'):
        hh = horario_ld(j) or horario_lista(h)
        if hh: c['horario'] = hh
    if not c.get('servicios'):
        pr = precios(h)
        if pr: c['servicios'] = pr
    return c

def poner(slug):
    c = extraer(slug); web = c.get('servicios') or []; c.update(DATOS.get(slug, {}))
    # si la ficha no trae precios y la web sí los enseña, mandan los de la web
    if web and any(s[1] for s in web):
        fic = [s for s in c.get('servicios') or [] if s[1]]
        pr1 = lambda p: (lambda m: m.group(1).replace(',00', '') if m else '')(re.search(r'(\d+(?:,\d{2})?)\s*€', p))
        pal = lambda n: {w for w in re.findall(r'[a-záéíóúñ]{4,}', n.split(' (')[0].lower())}
        def repe(s):
            return any(s[0].split(' (')[0].lower() == f[0].lower() or (pr1(s[1]) and pr1(s[1]) == pr1(f[1]) and pal(s[0]) & pal(f[0])) for f in fic)
        c['servicios'] = fic + [s for s in web if not repe(s)]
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
