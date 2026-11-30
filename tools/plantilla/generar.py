#!/usr/bin/env python3
"""Genera la web de un negocio a partir de una ficha JSON.
   python3 -I tools/plantilla/generar.py tools/fichas/<slug>.json
Crea <slug>/index.html, <slug>/vercel.json y (si es de cita) <slug>/reservas.js.
Efectos principales (wow): "amp" (dos nombres que se unen), "firma" (nombre gigante revelado
con el scroll), "dia" (el sol recorre el día de la apertura al cierre).
"""
import json, sys, os, shutil, html
from urllib.parse import quote

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = json.load(open(sys.argv[1], encoding='utf-8'))
E = lambda s: html.escape(str(s), quote=True)
slug = F['slug']; out = os.path.join(R, slug); os.makedirs(out, exist_ok=True)
P = F['paleta']; T = F['fuentes']
DIAS = ['Domingo', 'Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado']
SCH = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
hor = F.get('horario')  # {"1": [[600,1140]], ...} minutos; None = pendiente
hm = lambda m: f"{m // 60}:{m % 60:02d}" if m < 1440 else f"{(m - 1440) // 60}:{m % 60:02d}"
tel = F['telefono']; tel_i = '+34' + tel.replace(' ', '')
wa = F.get('whatsapp')
maps = 'https://www.google.com/maps/search/?api=1&query=' + quote(F['nombre'] + ' ' + F['direccion'])
maps_embed = 'https://www.google.com/maps?q=' + quote(F['nombre'] + ', ' + F['direccion']) + '&output=embed'
cita = F['tipo_web'] == 'cita'

# ---------- horario ----------
if hor:
    filas = ''.join(f'<li data-d="{d}"><span>{DIAS[d]}</span><span>' + (' · '.join(f'{hm(a)}–{hm(b)}' for a, b in hor.get(str(d), [])) or 'Cerrado') + '</span></li>' for d in [1, 2, 3, 4, 5, 6, 0])
    hor_js = json.dumps({int(k): v for k, v in hor.items()})
    spec = []
    for d in range(7):
        for a, b in hor.get(str(d), []):
            spec.append({"@type": "OpeningHoursSpecification", "dayOfWeek": SCH[d], "opens": hm(a % 1440).rjust(5, '0'), "closes": hm(min(b, 1439)).rjust(5, '0')})
else:
    filas = '<li><span>Horario</span><span>[PENDIENTE de confirmar]</span></li>'
    hor_js = 'null'; spec = []

schema = {"@context": "https://schema.org", "@type": F['schema_tipo'], "name": F['nombre'], "telephone": tel_i,
          "address": {"@type": "PostalAddress", "streetAddress": F['calle'], "postalCode": F['cp'], "addressLocality": F['localidad'], "addressRegion": "Málaga", "addressCountry": "ES"}}
if spec: schema["openingHoursSpecification"] = spec
if F.get('redes'): schema["sameAs"] = [r['url'] for r in F['redes']]

# ---------- botones de acción ----------
if cita:
    cta_main = f'<a class="btn btn--accent" href="{"https://wa.me/" + wa if wa else "tel:" + tel_i}" data-reservar>Reservar cita <i aria-hidden="true">→</i></a>'
else:
    cta_main = f'<a class="btn btn--accent" href="{"https://wa.me/" + wa if wa else "tel:" + tel_i}" target="_blank" rel="noopener">{"Reservar por WhatsApp" if wa else "Llamar para reservar"} <i aria-hidden="true">→</i></a>'
cta_tel = f'<a class="btn btn--line" href="tel:{tel_i}">{E(tel)}</a>'

# ---------- secciones de contenido ----------
servicios = ''.join(f'<li data-reveal><span class="sv-n">{i + 1:02d}</span><div><b>{E(s["nombre"])}</b><p>{E(s["texto"])}</p></div>' + (f'<button class="sv-b" type="button" data-reservar data-servicio="{E(s["id"])}">Reservar</button>' if cita else '') + '</li>' for i, s in enumerate(F['servicios']))
galeria = ''.join(f'<figure class="ph g{i + 1}" data-reveal><span>[Foto: {E(g)}]</span></figure>' for i, g in enumerate(F['fotos'][:5]))
redes = ''.join(f'<a href="{E(r["url"])}" target="_blank" rel="noopener">{E(r["nombre"])}</a>' for r in F.get('redes', []))
nota = F.get('nota')
rate_html = f'<div class="rate"><b>{E(nota["valor"])}</b><span>★★★★★<br>{E(nota["texto"])}</span></div>' if nota else ''
marquee = ''.join(f'<span>{E(m)}</span>' for m in F['franja']) * 2

# ---------- efecto principal ----------
W = F['wow']
if W == 'amp':
    a, b = F['wow_datos']
    hero_title = f'<h1 class="amp" aria-label="{E(F["nombre"])}"><span class="amp__a" data-a>{E(a)}</span><span class="amp__y" data-y>&amp;</span><span class="amp__b" data-b>{E(b)}</span></h1>'
elif W == 'firma':
    hero_title = f'<h1 class="firma" aria-label="{E(F["nombre"])}"><small>{E(F["wow_datos"][0])}</small><span data-firma>{E(F["wow_datos"][1])}</span></h1>'
else:
    hero_title = f'<h1 class="dia-h" aria-label="{E(F["nombre"])}"><small>{E(F["wow_datos"][0])}</small>{E(F["wow_datos"][1])}</h1>'

dia_html = ''
if W == 'dia':
    momentos = ''.join(f'<li data-m="{i}"><span class="dm-h">{E(m["hora"])}</span><b>{E(m["titulo"])}</b><p>{E(m["texto"])}</p></li>' for i, m in enumerate(F['momentos']))
    dia_html = f'''<section class="dia" id="dia" aria-labelledby="t-dia" data-dia>
  <div class="dia__pin">
    <div class="dia__sky" data-sky aria-hidden="true"><i class="dia__sun" data-sun></i></div>
    <div class="wrap dia__in"><p class="kicker">{E(F["dia_kicker"])}</p><h2 id="t-dia">{F["dia_titulo"]}</h2><ol class="dia__list">{momentos}</ol></div>
  </div>
</section>'''

res_cfg = ''
if cita:
    servs = [{"id": s['id'], "nombre": s['nombre'], "info": s.get('info', ''), "min": s.get('min', 60)} for s in F['servicios']]
    cfg = {"negocio": F['nombre'], "canal": "whatsapp" if wa else "telefono", "whatsapp": wa or "", "telefono": tel_i, "telefonoTxt": tel,
           "intervalo": 30, "diasVista": 8, "servicios": servs}
    if hor: cfg["horario"] = {int(k): v for k, v in hor.items()}
    else: cfg["cerrados"] = F.get('cerrados', [0]); cfg["franjas"] = ["Mañana", "Tarde"]
    res_cfg = f'''<script>/* RESERVAS: canal {cfg["canal"]}. Para calendario real: canal "cal" + cal:"usuario/evento" de Cal.eu */
window.MAREJADA_RESERVAS = {json.dumps(cfg, ensure_ascii=False)};</script>
<script src="reservas.js" defer></script>
<style>:root{{--mr-bg:{P["bg"]};--mr-fg:{P["ink"]};--mr-muted:{P["muted"]};--mr-line:{P["line"]};--mr-card:{P["card"]};--mr-accent:{P["accent"]};--mr-on-accent:{P["on_accent"]};--mr-r:14px;--mr-title:400 26px/1.05 "{T["display"]}",serif}}</style>'''
    shutil.copy(os.path.join(R, 'shared', 'reservas.js'), os.path.join(out, 'reservas.js'))

mbar_first = (f'<a href="https://wa.me/{wa}" data-reservar>Reservar</a>' if cita and wa else f'<a href="tel:{tel_i}" data-reservar>Reservar</a>') if cita else (f'<a href="https://wa.me/{wa}" target="_blank" rel="noopener">WhatsApp</a>' if wa else f'<a href="tel:{tel_i}">Llamar</a>')

page = f'''<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(F["nombre"])} · {E(F["seo_tipo"])} en {E(F["localidad"])}</title>
<meta name="description" content="{E(F["descripcion"])}">
<meta name="robots" content="noindex"><!-- PROPUESTA: quitar noindex cuando el cliente acepte -->
<meta name="theme-color" content="{P["bg"]}">
<meta property="og:title" content="{E(F["nombre"])} · {E(F["localidad"])}">
<meta property="og:description" content="{E(F["lema"])}">
<meta property="og:type" content="website"><meta property="og:locale" content="es_ES">
<link rel="icon" href="data:image/svg+xml,{quote(f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='14' fill='{P['ink']}'/><text x='32' y='44' text-anchor='middle' font-family='Georgia,serif' font-style='italic' font-size='34' fill='{P['accent']}'>{F['inicial']}</text></svg>")}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?{T["url"]}&display=swap" rel="stylesheet">
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
<script>document.documentElement.classList.add('js')</script>
<style>
:root{{--bg:{P["bg"]};--bg2:{P["bg2"]};--ink:{P["ink"]};--muted:{P["muted"]};--line:{P["line"]};--card:{P["card"]};--accent:{P["accent"]};--on-accent:{P["on_accent"]};--deep:{P["deep"]};--on-deep:{P["on_deep"]};
  --disp:"{T["display"]}",Georgia,serif;--sans:"{T["texto"]}",system-ui,sans-serif;--out:cubic-bezier(.16,1,.3,1);--g:clamp(16px,4vw,56px)}}
*,*::before,*::after{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:400 clamp(16px,1.06vw,18px)/1.6 var(--sans);-webkit-font-smoothing:antialiased;overflow-x:hidden}}
a{{color:inherit}}p{{margin:0}}::selection{{background:var(--accent);color:var(--on-accent)}}
:focus-visible{{outline:2px solid var(--accent);outline-offset:3px;border-radius:6px}}
.wrap{{width:min(1300px,100%);margin-inline:auto;padding-inline:var(--g)}}
h1,h2,h3{{font-family:var(--disp);font-weight:400;margin:0;letter-spacing:-.025em;line-height:.95}}
h2{{font-size:clamp(2.6rem,6.4vw,6.2rem)}}h2 em{{font-style:italic;color:var(--accent)}}
.kicker{{font:600 12px/1 var(--sans);letter-spacing:.18em;text-transform:uppercase;color:var(--accent)}}
body::after{{content:"";position:fixed;inset:0;pointer-events:none;z-index:90;opacity:.05;mix-blend-mode:multiply;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='3'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")}}
.proposal{{position:fixed;left:12px;bottom:12px;z-index:80;font:600 10px/1 var(--sans);letter-spacing:.14em;text-transform:uppercase;padding:8px 12px;border-radius:99px;background:color-mix(in srgb,var(--bg) 85%,transparent);border:1px solid var(--line);color:var(--muted)}}
.nav{{position:fixed;top:0;left:0;right:0;z-index:60;display:flex;justify-content:space-between;align-items:center;padding:14px var(--g);transition:transform .5s var(--out),background .3s}}
.nav.solid{{background:color-mix(in srgb,var(--bg) 90%,transparent);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}}
.nav.is-hidden{{transform:translateY(-100%)}}
.nav__logo{{font:400 22px/1 var(--disp);text-decoration:none;letter-spacing:-.02em}}
.nav__links{{display:flex;gap:26px;font-size:14px}}.nav__links a{{text-decoration:none;color:var(--muted)}}.nav__links a:hover{{color:var(--ink)}}
.btn{{display:inline-flex;align-items:center;justify-content:center;gap:12px;min-height:54px;padding:0 26px;border-radius:99px;font:600 15px/1 var(--sans);text-decoration:none;border:0;cursor:pointer;transition:transform .2s var(--out),filter .3s}}
.btn:active{{transform:scale(.98)}}.btn i{{font-style:normal;transition:transform .4s var(--out)}}.btn:hover i{{transform:translateX(4px)}}
.btn--accent{{background:var(--accent);color:var(--on-accent)}}.btn--accent:hover{{filter:brightness(1.08)}}
.btn--line{{border:1px solid var(--ink);color:var(--ink)}}.btn--line:hover{{background:var(--ink);color:var(--bg)}}
.nav .btn{{min-height:42px;padding:0 18px;font-size:14px}}
@media (max-width:820px){{.nav__links{{display:none}}}}
/* hero */
.hero{{min-height:100dvh;display:flex;flex-direction:column;justify-content:flex-end;padding:120px 0 clamp(32px,6vh,64px);position:relative;overflow:hidden}}
.hero__ph{{height:clamp(220px,38vh,460px);margin:0 0 clamp(36px,5vw,64px);border-radius:8px}}
@media (max-width:820px){{.hero__ph{{height:clamp(200px,32vh,320px)}}}}
.hero__row{{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-end;gap:24px;margin-top:clamp(24px,4vw,44px);padding-top:24px;border-top:1px solid var(--line)}}
.hero__row p{{max-width:42ch;color:var(--muted)}}
.hero__ctas{{display:flex;flex-wrap:wrap;gap:10px}}
.hero__meta{{display:flex;flex-direction:column;gap:10px;align-items:flex-start}}
.rate{{display:flex;align-items:center;gap:12px;font-size:13px;color:var(--muted)}}.rate b{{font:400 42px/1 var(--disp);color:var(--ink)}}
.status{{display:inline-flex;align-items:center;gap:8px;font-size:13px;padding:7px 12px;border-radius:99px;background:var(--bg2);border:1px solid var(--line)}}
.status::before{{content:"";width:8px;height:8px;border-radius:50%;background:var(--muted)}}.status.open::before{{background:#3f9a5a;box-shadow:0 0 0 4px rgba(63,154,90,.18)}}
.amp{{font-size:clamp(3.4rem,11vw,11.5rem);line-height:.86;display:flex;flex-wrap:wrap;align-items:baseline;gap:0 .18em}}
.amp__y{{font-style:italic;color:var(--accent);display:inline-block;font-size:1.15em;line-height:.6}}
.amp__b{{font-style:italic}}
.firma{{font-size:clamp(5rem,22vw,22rem);line-height:.8;letter-spacing:-.05em}}
.firma small{{display:block;font:600 13px/1.4 var(--sans);letter-spacing:.18em;text-transform:uppercase;color:var(--accent);margin-bottom:18px}}
.firma span{{display:inline-block;font-style:italic;background:linear-gradient(90deg,var(--ink) 0%,var(--ink) var(--fx,100%),transparent calc(var(--fx,100%) + 8%));-webkit-background-clip:text;background-clip:text;color:transparent;padding-right:.08em}}
.dia-h{{font-size:clamp(3.6rem,12vw,12rem);line-height:.84}}
.dia-h small{{display:block;font:600 13px/1.4 var(--sans);letter-spacing:.18em;text-transform:uppercase;color:var(--accent);margin-bottom:18px}}
/* franja */
.marq{{background:var(--deep);color:var(--on-deep);overflow:hidden;padding:16px 0}}
.marq__t{{display:flex;width:max-content;animation:m 38s linear infinite}}
.marq span{{font:italic 400 clamp(20px,2.4vw,30px)/1 var(--disp);white-space:nowrap;padding-right:38px;display:flex;align-items:center;gap:38px}}
.marq span::after{{content:"";width:7px;height:7px;border-radius:50%;background:var(--accent)}}
@keyframes m{{to{{transform:translateX(-50%)}}}}
/* casa */
.casa{{padding:clamp(100px,14vw,190px) 0}}
.casa__g{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(32px,6vw,100px);align-items:end}}
.casa__t{{display:grid;gap:16px;color:var(--muted);max-width:50ch}}
.casa__t p:first-child{{font:400 clamp(1.4rem,2.2vw,2rem)/1.25 var(--disp);color:var(--ink)}}
.facts{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin-top:clamp(48px,6vw,80px);border-top:1px solid var(--line)}}
.facts div{{padding-top:18px}}.facts b{{display:block;font:400 clamp(2.4rem,4vw,3.8rem)/1 var(--disp)}}.facts span{{font-size:14px;color:var(--muted)}}
@media (max-width:820px){{.casa__g{{grid-template-columns:1fr}}.facts{{grid-template-columns:1fr}}}}
/* servicios */
.serv{{padding:clamp(100px,13vw,180px) 0;background:var(--bg2)}}
.serv ul{{list-style:none;margin:clamp(40px,5vw,64px) 0 0;padding:0;border-top:1px solid var(--line)}}
.serv li{{display:grid;grid-template-columns:70px minmax(0,1fr) auto;gap:20px;align-items:center;padding:clamp(20px,2.6vw,32px) 0;border-bottom:1px solid var(--line)}}
.sv-n{{font:400 20px/1 var(--disp);color:var(--accent)}}
.serv b{{display:block;font:400 clamp(1.6rem,2.8vw,2.6rem)/1.05 var(--disp)}}.serv li p{{color:var(--muted);margin-top:6px;max-width:52ch}}
.sv-b{{border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:99px;padding:11px 18px;font:600 14px/1 var(--sans);cursor:pointer}}.sv-b:hover{{border-color:var(--accent)}}
@media (max-width:700px){{.serv li{{grid-template-columns:44px minmax(0,1fr)}}.sv-b{{grid-column:2;justify-self:start}}}}
/* día (wow hostelería) */
.dia{{background:var(--deep);color:var(--on-deep);position:relative}}
.dia__pin{{min-height:100dvh;position:relative;overflow:hidden;display:flex;align-items:center}}
.dia__sky{{position:absolute;inset:0;background:linear-gradient(180deg,var(--sky1,#f6c78f),var(--sky2,#e98a5b) 60%,var(--deep));opacity:.9}}
.dia__sun{{position:absolute;left:var(--sx,10%);top:var(--sy,70%);width:clamp(90px,12vw,170px);aspect-ratio:1;border-radius:50%;background:radial-gradient(circle,#fff3d6,#ffd28a 45%,rgba(255,200,120,0) 70%);transform:translate(-50%,-50%)}}
.dia__in{{position:relative;width:100%;padding-block:100px}}
.dia__in h2 em{{color:var(--on-deep)}}
.dia__list{{list-style:none;margin:40px 0 0;padding:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px}}
.dia__list li{{padding:20px;border-radius:16px;background:rgba(0,0,0,.22);backdrop-filter:blur(6px);opacity:.45;transition:opacity .5s,transform .5s var(--out)}}
.dia__list li.on{{opacity:1;transform:translateY(-6px)}}
.dm-h{{font:600 13px/1 var(--sans);letter-spacing:.12em}}.dia__list b{{display:block;font:400 clamp(1.5rem,2.2vw,2.1rem)/1.1 var(--disp);margin:10px 0 6px}}.dia__list p{{font-size:15px;opacity:.85}}
@media (max-width:900px){{.dia__list{{grid-template-columns:1fr 1fr}}}}
/* galería */
.gal{{padding:clamp(100px,13vw,180px) 0}}
.gal__g{{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:12px;margin-top:clamp(40px,5vw,64px)}}
.ph{{margin:0;position:relative;overflow:hidden;border-radius:6px;display:flex;align-items:flex-end;padding:14px;font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:var(--on-deep);background:radial-gradient(60% 50% at 50% 40%,color-mix(in srgb,var(--accent) 45%,transparent),transparent 70%),linear-gradient(160deg,color-mix(in srgb,var(--deep) 70%,var(--accent)),var(--deep))}}
.ph span{{position:relative;background:rgba(0,0,0,.35);padding:6px 10px;border-radius:99px}}
.g1{{grid-column:span 7;aspect-ratio:16/11}}.g2{{grid-column:span 5;aspect-ratio:4/5}}.g3,.g4,.g5{{grid-column:span 4;aspect-ratio:1}}
@media (max-width:820px){{.g1,.g2,.g3,.g4,.g5{{grid-column:1/-1;aspect-ratio:4/3}}}}
/* visita */
.visit{{padding:clamp(100px,13vw,180px) 0;background:var(--bg2)}}
.visit__g{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr);gap:clamp(32px,6vw,96px);margin-top:clamp(40px,5vw,64px)}}
.info>div{{padding:22px 0;border-top:1px solid var(--line)}}
.info h3{{font:600 12px/1 var(--sans);letter-spacing:.16em;text-transform:uppercase;color:var(--muted);margin-bottom:12px}}
.info .big{{font:400 clamp(1.5rem,2.4vw,2.2rem)/1.15 var(--disp);text-decoration:none}}.info a.big:hover{{color:var(--accent)}}
.hours{{list-style:none;margin:0;padding:0;font-size:15px}}.hours li{{display:flex;justify-content:space-between;gap:12px;padding:8px 0;border-bottom:1px dotted var(--line);color:var(--muted);font-variant-numeric:tabular-nums}}
.hours li.today{{color:var(--ink);font-weight:600}}.hours li.today span:first-child::after{{content:" · hoy";color:var(--accent)}}
.redes{{display:flex;flex-wrap:wrap;gap:8px;margin-top:4px}}.redes a{{text-decoration:none;border:1px solid var(--line);border-radius:99px;padding:8px 14px;font-size:14px}}
.map{{min-height:420px;border:1px solid var(--line);border-radius:6px;overflow:hidden;background:var(--card)}}.map iframe{{width:100%;height:100%;min-height:420px;border:0;filter:sepia(.2) saturate(.85)}}
@media (max-width:900px){{.visit__g{{grid-template-columns:1fr}}}}
/* final */
.end{{background:var(--deep);color:var(--on-deep);padding:clamp(110px,15vw,210px) 0 calc(40px + env(safe-area-inset-bottom))}}
.end__big{{font:400 clamp(3.6rem,12vw,12rem)/.86 var(--disp);letter-spacing:-.04em}}.end__big em{{color:var(--accent)}}
.end .btn--line{{border-color:color-mix(in srgb,var(--on-deep) 40%,transparent);color:var(--on-deep)}}.end .btn--line:hover{{background:var(--on-deep);color:var(--deep)}}
.end__row{{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-end;gap:24px;margin-top:44px}}.end__row p{{max-width:36ch;opacity:.75}}
.end__f{{display:flex;flex-wrap:wrap;gap:10px 28px;margin-top:clamp(80px,10vw,140px);padding-top:22px;border-top:1px solid color-mix(in srgb,var(--on-deep) 15%,transparent);font-size:13px;opacity:.6}}.end__f a{{text-decoration:none}}
.mbar{{position:fixed;left:12px;right:12px;bottom:calc(12px + env(safe-area-inset-bottom));z-index:70;display:none;grid-template-columns:1.3fr 1fr 1fr;gap:6px;padding:6px;border-radius:18px;background:color-mix(in srgb,var(--deep) 92%,transparent);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px)}}
.mbar a{{display:grid;place-items:center;min-height:50px;border-radius:13px;text-decoration:none;font:600 14px/1 var(--sans);color:var(--on-deep)}}.mbar a:first-child{{background:var(--accent);color:var(--on-accent)}}
@media (max-width:820px){{.mbar{{display:grid}}.end{{padding-bottom:120px}}.proposal{{display:none}}}}
.w-mask{{display:inline-block;overflow:hidden;vertical-align:top;padding:.14em 0 .06em;margin:-.14em 0 -.06em}}.w{{display:inline-block}}
.js [data-reveal]{{opacity:0;transform:translateY(30px)}}
@media (prefers-reduced-motion:reduce){{.js [data-reveal]{{opacity:1;transform:none}}.marq__t{{animation:none}}.dia__list li{{opacity:1}}}}
</style>
</head>
<body>
<span class="proposal">Propuesta de Marejada Estudio</span>
<nav class="nav" data-nav aria-label="Principal">
  <a class="nav__logo" href="#top">{E(F["nombre_corto"])}</a>
  <div class="nav__links"><a href="#casa">{E(F["casa_kicker"])}</a><a href="#{"servicios" if cita else "dia"}">{"Servicios" if cita else E(F.get("dia_kicker", "El día"))}</a><a href="#visita">Horario</a></div>
  {cta_main.replace('btn btn--accent', 'btn btn--accent').replace(' <i aria-hidden="true">→</i>', '').replace('Reservar cita', 'Reservar').replace('Reservar por WhatsApp', 'Reservar').replace('Llamar para reservar', 'Llamar')}
</nav>
<main id="main">
<header class="hero" id="top">
  <div class="wrap">
    <figure class="ph hero__ph" data-hero-ph><span>[Foto: {E(F["fotos"][0])}]</span></figure>
    <div data-hero-t>{hero_title}</div>
    <div class="hero__row" data-hero-in>
      <p>{E(F["lema"])}</p>
      <div class="hero__meta">{rate_html}<span class="status" data-status>Horario</span></div>
      <div class="hero__ctas">{cta_main}{cta_tel}</div>
    </div>
  </div>
</header>
<div class="marq" aria-hidden="true"><div class="marq__t">{marquee}</div></div>
<section class="casa" id="casa" aria-labelledby="t-casa">
  <div class="wrap">
    <div class="casa__g">
      <div><p class="kicker">{E(F["casa_kicker"])}</p><h2 id="t-casa" data-split style="margin-top:18px">{F["casa_titulo"]}</h2></div>
      <div class="casa__t" data-reveal>{''.join(f"<p>{E(p)}</p>" for p in F["casa_textos"])}</div>
    </div>
    <div class="facts">{''.join(f'<div data-reveal><b>{E(x["valor"])}</b><span>{E(x["texto"])}</span></div>' for x in F["datos"])}</div>
  </div>
</section>
{dia_html}
<section class="serv" id="servicios" aria-labelledby="t-serv">
  <div class="wrap"><p class="kicker">{E(F["serv_kicker"])}</p><h2 id="t-serv" data-split style="margin-top:18px">{F["serv_titulo"]}</h2>
  <!-- Precios: [PENDIENTE] de confirmar con el negocio -->
  <ul>{servicios}</ul></div>
</section>
<section class="gal" aria-labelledby="t-gal">
  <div class="wrap"><p class="kicker">Galería</p><h2 id="t-gal" data-split style="margin-top:18px">{F["gal_titulo"]}</h2><div class="gal__g">{galeria}</div></div>
</section>
<section class="visit" id="visita" aria-labelledby="t-vis">
  <div class="wrap"><p class="kicker">Horario y cómo llegar</p><h2 id="t-vis" data-split style="margin-top:18px">{F["visita_titulo"]}</h2>
    <div class="visit__g">
      <div class="info" data-reveal>
        <div><h3>Dirección</h3><a class="big" href="{maps}" target="_blank" rel="noopener">{E(F["calle"])}<br>{E(F["cp"])} {E(F["localidad"])}</a></div>
        <div><h3>Teléfono{" y WhatsApp" if wa else ""}</h3><a class="big" href="tel:{tel_i}">{E(tel)}</a></div>
        <div><h3>Horario</h3><!-- HORARIO: datos de directorios, confirmar --><ul class="hours" id="hours">{filas}</ul><span class="status" data-status style="margin-top:14px">Horario</span></div>
        {f'<div><h3>Redes</h3><div class="redes">{redes}</div></div>' if redes else ''}
      </div>
      <div class="map" data-reveal><iframe title="Mapa de {E(F["nombre"])}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="{maps_embed}"></iframe></div>
    </div>
  </div>
</section>
</main>
<footer class="end">
  <div class="wrap">
    <p class="end__big">{F["final"]}</p>
    <div class="end__row"><p>{E(F["final_texto"])}</p><div class="hero__ctas">{cta_main}{cta_tel}</div></div>
    <div class="end__f"><span>{E(F["nombre"])} · {E(F["direccion"])}</span><span><a href="#">Aviso legal</a> · <a href="#">Privacidad</a> · <a href="#">Cookies</a></span><span>Web por Marejada Estudio</span></div>
  </div>
</footer>
<nav class="mbar" aria-label="Acciones rápidas">{mbar_first}<a href="tel:{tel_i}">Llamar</a><a href="{maps}" target="_blank" rel="noopener">Llegar</a></nav>
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/ScrollTrigger.min.js"></script>
<script src="https://unpkg.com/lenis@1.1.13/dist/lenis.min.js"></script>
<script>
(() => {{
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches, fine = matchMedia('(hover: hover) and (pointer: fine)').matches;
  const $ = (s, c = document) => c.querySelector(s), $$ = (s, c = document) => [...c.querySelectorAll(s)];
  const HOR = {hor_js};
  const now = new Date(new Date().toLocaleString('en-US', {{ timeZone: 'Europe/Madrid' }})), d = now.getDay(), m = now.getHours() * 60 + now.getMinutes();
  $$('#hours li[data-d]').forEach(li => li.classList.toggle('today', +li.dataset.d === d));
  if (HOR) {{
    const prev = HOR[(d + 6) % 7] || [], late = prev.some(([a, b]) => b > 1440 && m < b - 1440);
    const rs = HOR[d] || [], open = late || rs.some(([a, b]) => m >= a && m < b);
    const hhmm = x => Math.floor((x % 1440) / 60) + ':' + String(x % 60).padStart(2, '0');
    let txt = open ? 'Abierto ahora' : 'Cerrado ahora';
    if (open) {{ const r = rs.find(([a, b]) => m >= a && m < b); if (r) txt += ' · cierra a las ' + hhmm(r[1]); }}
    else {{ const nx = rs.find(([a]) => a > m); if (nx) txt += ' · abre a las ' + hhmm(nx[0]); }}
    $$('[data-status]').forEach(s => {{ s.textContent = txt; s.classList.toggle('open', open); }});
  }} else $$('[data-status]').forEach(s => s.textContent = 'Horario: pídelo por teléfono');
  const nav = $('[data-nav]'); let last = 0;
  addEventListener('scroll', () => {{ const y = scrollY; nav.classList.toggle('solid', y > 40); nav.classList.toggle('is-hidden', y > last && y > 500); last = y; }}, {{ passive: true }});
  if (!window.gsap || reduce) {{ document.documentElement.classList.remove('js'); return; }}
  gsap.registerPlugin(ScrollTrigger);
  if (fine && window.Lenis) {{ const l = new Lenis({{ lerp: .08 }}); l.on('scroll', ScrollTrigger.update); gsap.ticker.add(t => l.raf(t * 1000)); gsap.ticker.lagSmoothing(0);
    $$('a[href^="#"]').forEach(a => a.addEventListener('click', e => {{ const el = $(a.getAttribute('href')); if (el) {{ e.preventDefault(); l.scrollTo(el, {{ offset: -60 }}); }} }})); }}
  const split = el => {{ el.setAttribute('aria-label', el.textContent.trim().replace(/\\s+/g, ' '));
    const walk = (n, o) => n.childNodes.forEach(c => {{ if (c.nodeType === 3) c.textContent.split(/(\\s+)/).forEach(p => {{ if (!p) return; if (!p.trim()) return o.append(' ');
      const k = document.createElement('span'); k.className = 'w-mask'; k.setAttribute('aria-hidden', 'true'); const w = document.createElement('span'); w.className = 'w'; w.textContent = p; k.append(w); o.append(k); }});
      else if (c.nodeType === 1) {{ const cl = c.cloneNode(false); walk(c, cl); o.append(cl); }} }});
    const f = document.createDocumentFragment(); walk(el, f); el.textContent = ''; el.append(f); }};
  /* entrada + efecto principal */
  const W = '{W}';
  const tl = gsap.timeline({{ defaults: {{ ease: 'expo.out' }} }});
  if (W === 'amp') {{
    tl.from('[data-a]', {{ xPercent: -30, autoAlpha: 0, duration: 1.3 }}).from('[data-b]', {{ xPercent: 30, autoAlpha: 0, duration: 1.3 }}, '<')
      .from('[data-y]', {{ scale: 0, rotate: -120, duration: 1.4, ease: 'back.out(1.6)' }}, '<.35');
    gsap.to('[data-y]', {{ rotate: 360, ease: 'none', scrollTrigger: {{ trigger: '.hero', start: 'top top', end: 'bottom top', scrub: 1 }} }});
  }} else if (W === 'firma') {{
    const f = $('[data-firma]'), st = {{ v: 0 }}; f.style.setProperty('--fx', '0%');
    tl.to(st, {{ v: 100, duration: 2, ease: 'power3.inOut', onUpdate: () => f.style.setProperty('--fx', st.v + '%') }}).from('.firma small', {{ y: 16, autoAlpha: 0, duration: .8 }}, '<.3');
  }} else {{
    tl.from('.dia-h', {{ yPercent: 20, autoAlpha: 0, duration: 1.3 }});
    const sun = $('[data-sun]'), sky = $('[data-sky]'), items = $$('.dia__list li');
    ScrollTrigger.matchMedia({{ '(min-width: 901px)': () => {{
      gsap.timeline({{ scrollTrigger: {{ trigger: '[data-dia]', start: 'top top', end: '+=160%', pin: '.dia__pin', scrub: 1,
        onUpdate: s => {{ const p = s.progress, k = Math.min(items.length - 1, Math.floor(p * items.length));
          sun.parentNode.style.setProperty('--sx', (10 + p * 80) + '%'); sun.parentNode.style.setProperty('--sy', (70 - Math.sin(p * Math.PI) * 50) + '%');
          sky.style.setProperty('--sky1', p < .75 ? '#9fd0f0' : '#1c2340'); sky.style.setProperty('--sky2', p < .2 || p > .6 ? '#e98a5b' : '#6fb2df');
          items.forEach((li, j) => li.classList.toggle('on', j === k)); }} }} }});
    }}, '(max-width: 900px)': () => {{ items.forEach(li => li.classList.add('on')); }} }});
  }}
  tl.from('[data-hero-ph]', {{ clipPath: 'inset(0 0 100% 0)', duration: 1.4, ease: 'power4.inOut' }}, 0);
  gsap.to('[data-hero-ph]', {{ yPercent: 6, ease: 'none', scrollTrigger: {{ trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true }} }});
  tl.from('[data-hero-in]', {{ y: 24, autoAlpha: 0, duration: .9, ease: 'power3.out' }}, '-=.7');
  $$('[data-split]').forEach(el => {{ split(el); gsap.from(el.querySelectorAll('.w'), {{ yPercent: 115, duration: 1, stagger: .06, ease: 'expo.out', scrollTrigger: {{ trigger: el, start: 'top 82%', once: true }} }}); }});
  ScrollTrigger.batch('[data-reveal]', {{ start: 'top 88%', once: true, onEnter: b => gsap.to(b, {{ opacity: 1, y: 0, duration: .9, stagger: .08, ease: 'power3.out' }}) }});
  addEventListener('load', () => ScrollTrigger.refresh()); document.fonts && document.fonts.ready.then(() => ScrollTrigger.refresh());
}})();
</script>
{res_cfg}
</body>
</html>
'''
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(page)
shutil.copy(os.path.join(R, 'barberia-cancela', 'vercel.json'), os.path.join(out, 'vercel.json'))
print('ok', slug)
