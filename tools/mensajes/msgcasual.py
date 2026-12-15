import json, glob, os
import sys
# Uso: python3 msgcasual.py <carpeta con negocios/*.json exportados del panel>
S = sys.argv[1] if len(sys.argv) > 1 else '.'
HECHOS = {'heladeria-densueno'}
CAT = {
 'H': 'taberna-el-rinconcito asador-la-carreta chiringuito-el-cuartel esquina-de-miguel la-biznaga lo-de-vito puerto-niza taperia-bulevar txoko nuevo-shoarma-la-cala',
 'C': 'heladeria-densueno cafe-y-chocolate confiteria-leo melvins-cafe-bar',
 'B': 'rincon-21-barber-shop barberia-cancela barberia-inaki-ramos barberia-jaime-jimenez the-cut-shop-622',
 'P': 'belleza-anoreta calma-beauty-nails desi-munoz elisabet-torrico mar-garrido-estudio microbeauty-rincon mlc-estetica-avanzada nerea-y-allende nora-arifi-estilistas quevedos-hair-studio rocio-perez-beauty',
 'K': 'juethalma-estilismo-canino mimadogs',
 'F': 'clinica-lopez-cruzado fisiovictoria plaza-narbona',
 'V': 'la-cala-veterinaria',
 'Y': 'manju-yoga pilates-rincon olimpo-ngr-gym',
 'T': 'matias-racing talleres-automotive palace-motor-sport',
 'X': 'redrum-tattoo',
 'G': 'custi-molina hoyofuera leche-y-miel',
}
cat_of = {s: c for c, v in CAT.items() for s in v.split()}
CORTO = {'nerea-y-allende': 'Nerea y Allende', 'belleza-anoreta': 'Belleza Añoreta', 'mar-garrido-estudio': 'tu estudio', 'desi-munoz': 'tu peluquería',
 'elisabet-torrico': 'tu peluquería', 'rocio-perez-beauty': 'tu salón', 'la-biznaga': 'La Biznaga', 'esquina-de-miguel': 'Esquina de Miguel',
 'clinica-lopez-cruzado': 'López & Cruzado', 'plaza-narbona': 'Plaza & Narbona', 'puerto-niza': 'Puerto Niza', 'nora-arifi-estilistas': 'Nora Arifi',
 'juethalma-estilismo-canino': 'Juethalma', 'microbeauty-rincon': 'Microbeauty', 'olimpo-ngr-gym': 'Olimpo NGR Gym', 'asador-la-carreta': 'La Carreta',
 'chiringuito-el-cuartel': 'El Cuartel', 'barberia-cancela': 'la Barbería Cancela', 'quevedos-hair-studio': 'Quevedos Hair Studio'}
MOTO = {'matias-racing'}
# (quiere, pregunta[vos], pregunta[tu], ocupado sin sujeto, se va, asistente[vos], asistente[tu], prueba, corto_seg)
def tpl(c, s):
    veh = 'la moto' if s in MOTO else 'el coche'
    return {
     'H': ('quiere venir', 'si hay mesa, a qué hora abrís o cómo llegar', 'si hay mesa, a qué hora abres o cómo llegar', 'sirviendo', 'se va al sitio que le responde antes',
           'dice si estáis abiertos, el horario y cómo llegar, y les ayuda a reservar mesa en un momento', None, 'pedir una mesa', 'les ayuda a reservar'),
     'C': ('quiere pasarse', 'si estáis abiertos, qué tenéis o si pueden hacer un encargo', None, 'despachando', 'se va al sitio que le responde antes',
           'dice si estáis abiertos, el horario y cómo llegar, y les ayuda a hacer su pedido o su encargo en un momento', None, 'preguntar si estáis abiertos', 'les ayuda con los encargos'),
     'B': ('quiere cortarse', 'precios o si hay hueco', 'precios o si tienes hueco', 'cortando', 'coge hora en la primera barbería que le contesta',
           'dice precios, horario y dónde estáis, y les ayuda a coger cita en un momento', 'dice precios, horario y dónde estás, y les ayuda a coger cita en un momento', 'pedir cita', 'les ayuda a coger cita'),
     'P': ('quiere pedir cita', 'precios o si hay hueco esta semana', 'precios o si tienes hueco esta semana', 'con una clienta', 'pide cita en el primer salón que le contesta',
           'dice los servicios, el horario y dónde estáis, y les ayuda a pedir cita en un momento', 'dice los servicios, el horario y dónde estás, y les ayuda a pedir cita en un momento', 'pedir cita', 'les ayuda a pedir cita'),
     'K': ('quiere arreglar a su perro', 'precios o si hay hueco', None, 'con un perro en la mesa', 'lo lleva a la primera peluquería que le contesta',
           'dice los servicios, el horario y dónde estáis, y les ayuda a pedir cita en un momento', None, 'pedir cita', 'les ayuda a pedir cita'),
     'F': ('necesita una sesión', 'si hay hueco, cuánto cuesta o el horario', None, 'con un paciente', 'pide cita en la primera clínica que le contesta',
           'dice los tratamientos, el horario y dónde estáis, y les ayuda a pedir cita en un momento', None, 'pedir cita', 'les ayuda a pedir cita'),
     'V': ('necesita llevar a su mascota', 'el horario o si pueden pedir cita', None, 'en consulta', 'llama a la siguiente clínica',
           'dice el horario, los servicios y dónde estáis, y les ayuda a pedir cita en un momento', None, 'pedir cita', 'les ayuda a pedir cita'),
     'Y': ('quiere empezar', 'horarios, precios o cómo apuntarse', 'horarios, precios o cómo apuntarse', 'dando clase', 'se apunta en el primer sitio que le contesta',
           'dice los horarios, dónde estáis y cómo apuntarse, y les ayuda a reservar su plaza en un momento', 'dice los horarios, dónde estás y cómo apuntarse, y les ayuda a reservar su plaza en un momento', 'preguntar por las clases', 'les ayuda a apuntarse'),
     'T': (f'tiene un problema con {veh}', f'si podéis mirarle {veh}, cuándo puede llevar{"la" if s in MOTO else "lo"} o el horario', None, 'con las manos en un motor', ('la' if s in MOTO else 'lo') + ' lleva al primer taller que le contesta',
           'dice el horario y dónde estáis, y les ayuda a pedir cita o presupuesto contando lo que le pasa al vehículo', None, 'pedir cita', 'les ayuda a pedir cita o presupuesto'),
     'X': ('quiere tatuarse', 'precios, si hay hueco o cómo pedir cita', None, 'tatuando', 'se va al estudio que le contesta antes',
           'dice el horario, cómo trabajáis y dónde estáis, y les ayuda a pedir cita en un momento', None, 'pedir cita', 'les ayuda a pedir cita'),
     'G': ('está interesada en lo que hacéis', 'el horario, dónde estáis o lo que ofrecéis', None, 'atendiendo', 'se va a quien le responde antes',
           'dice el horario, dónde estáis y lo que ofrecéis, y les ayuda a contactar con vosotros en un momento', None, 'preguntar el horario', 'les ayuda a contactar'),
    }[c]

def build(s, d, tu):
    c = cat_of[s]; q, pv, pt, oc, va, av, at, prueba, seg = tpl(c, s)
    nombre = CORTO.get(s, d['nombre'])
    url = d.get('demo', '')
    ok_url = url.startswith('https://') and ' ' not in url
    if tu:
        preg = pt or pv
        m = f"""Buenas! Soy David, de aquí de Rincón 👋

Te escribo porque he preparado una cosilla para {nombre} que creo que te puede venir genial.

Es un asistente que contesta solo a la gente que te escribe para preguntar {preg}. Cuando estás {oc} no da tiempo a mirar el móvil, y si no le contestan, la gente {va}.

Con esto nadie se queda sin respuesta, la gente se va contenta y tú te quitas un montón de llamadas y mensajes.

""" + (f"Lo tienes aquí ya preparado con el nombre de {nombre}, prueba a {prueba} como si fueras un cliente 👇\n{url}" if ok_url else "Te paso un vídeo cortito para que veas cómo funciona.") + """

Si te mola me paso un día y te lo enseño en 5 minutos, sin compromiso ninguno."""
        f = "Buenas! Soy David, el de Rincón que te escribió lo del asistente 🙂 No sé si te dio tiempo a verlo" + (f", te lo dejo aquí: {url}\nPrueba a {prueba} como si fueras un cliente y ya me dices qué te parece." if ok_url else ". Si quieres te mando el vídeo y ya me dices qué te parece.")
    else:
        m = f"""Buenas! Soy David, de aquí de Rincón 👋

Os escribo porque he preparado una cosilla para {nombre} que creo que os puede venir genial.

Es un asistente que contesta solo a la gente que os escribe para preguntar {pv}. Cuando estáis {oc} no da tiempo a mirar el móvil, y si no le contestan, la gente {va}.

Con esto nadie se queda sin respuesta, la gente se va contenta y vosotros os quitáis un montón de llamadas y mensajes.

""" + (f"Lo tenéis aquí ya preparado con vuestro nombre, probad a {prueba} como si fuerais un cliente 👇\n{url}" if ok_url else "Os paso un vídeo cortito para que veáis cómo funciona.") + """

Si os mola me paso un día y os lo enseño en 5 minutos, sin compromiso ninguno."""
        f = "Buenas! Soy David, el de Rincón que os escribió lo del asistente 🙂 No sé si os dio tiempo a verlo" + (f", os lo dejo aquí: {url}\nProbad a {prueba} como si fuerais un cliente y ya me decís qué os parece." if ok_url else ". Si queréis os mando el vídeo y ya me decís qué os parece.")
    return m, f

out = {}
for p in sorted(glob.glob(S + '/negocios/*.json')):
    s = os.path.basename(p)[:-5]; d = json.load(open(p)); m0 = d.get('mensaje', '')
    if not m0 or d.get('enviado') or d.get('estado') == 'alta' or s in HECHOS: continue
    tu = not (' os ' in m0 or 'vuestr' in m0 or m0.startswith('Hola, buenas. Soy David, hago webs') and ' Os ' in m0)
    m, f = build(s, d, tu)
    out[s] = {'mensaje': m, 'seguimiento': f, 'version': None, 'tu': tu}
json.dump(out, open(S + '/msgall.json', 'w'), ensure_ascii=False, indent=1)
print(len(out))
for k in ['asador-la-carreta', 'desi-munoz', 'pilates-rincon', 'matias-racing']:
    print('=====', k, out[k]['tu']); print(out[k]['mensaje']); print('--'); print(out[k]['seguimiento'])
