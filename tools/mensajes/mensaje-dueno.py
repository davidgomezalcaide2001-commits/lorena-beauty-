# Mensaje de venta directa (21 dic, pedido de David):
# «vamos a vender: he visto que a tu negocio le falta esto y te puedo ayudar con esto para que no
#  pierdas el tiempo en responder mensajes y coger citas con tus clientes, y con tu web también puedes
#  exponer todos tus productos y servicios con sus precios, así le darás más profesionalidad al negocio».
# Nada de halagos («me gusta cómo quedan tus uñas»), ni cifras inventadas, ni precios, ni «de nuevo».
# Uso: python3 mensaje-dueno.py <carpeta con negocios/*.json exportados> [repo]
#      escribe <carpeta>/upd/<slug>.json con mensaje, seguimiento, siContesta y siNo.
import json, os, re, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
DUE = json.load(open(os.path.join(AQUI, 'duenos.json')))

# Negocios que ya tienen web propia: no se les dice que «les falta web».
CON_WEB = {'nonna-helado-artesanal', 'alma-playa', 'panaderia-salvador', 'sirocco-burger-shop',
           'el-rincon-del-automovil', 'avante-claro-la-cala'}

# (palabras del tipo, qué hace el asistente, qué se enseña en la web, qué pierde el dueño)
SECTORES = [
    (('hamburgues', 'shoarma', 'kebab'), 'les toma los pedidos', 'toda tu carta', 'respondiendo mensajes y cogiendo pedidos'),
    (('confiter', 'panader', 'helader', 'obrador'), 'les apunta los encargos', 'todos tus productos', 'respondiendo mensajes y apuntando encargos'),
    (('cafeter',), 'les resuelve las dudas y les apunta las reservas', 'toda tu carta', 'respondiendo mensajes'),
    (('restaur', 'bar', 'taberna', 'tapas', 'taper', 'chiringuito', 'asador', 'marisquer', 'braser',
      'venta', 'espeto', 'picoteo', 'italiano', 'japon', 'mexican'), 'les coge las reservas', 'toda tu carta', 'respondiendo mensajes y cogiendo reservas'),
    (('taller', 'motor', 'moto', 'fontaner', 'bicicleta'), 'les pide los datos para el presupuesto o la cita', 'todos tus servicios', 'respondiendo mensajes y dando citas'),
    (('academia', 'idiomas'), 'les resuelve las dudas y les apunta a la prueba de nivel', 'todos tus cursos', 'respondiendo mensajes'),
    (('gimnas', 'yoga', 'pilates'), 'les resuelve las dudas y les apunta a una clase', 'todas tus clases', 'respondiendo mensajes'),
]
CITA = ('les coge la cita', 'todos tus servicios', 'respondiendo mensajes y cogiendo citas')

def sector(tipo, nombre):
    if not tipo:  # sin tipo en el panel: no suponer que coge citas
        return ('les resuelve las dudas al momento', 'todo lo que ofreces', 'respondiendo mensajes')
    t = tipo.lower()
    if any(c in t for c in ('barber', 'peluq', 'uñas', 'estétic', 'belleza', 'tatua')):
        return CITA
    for claves, acc, lista, tiempo in SECTORES:
        if any(c in t for c in claves):
            return acc, lista, tiempo
    return CITA

def textos(slug, nombre, tipo, url, video=None, prueba=None):
    n = DUE.get(slug, {}).get('nombre', '')
    acc, lista, tiempo = sector(tipo, nombre)
    if slug in CON_WEB:
        falta = (f"He visto la web de {nombre}, pero le falta un asistente que contesta solo a tus clientes y {acc}, "
                 f"para que no pierdas el tiempo {tiempo}.\n\n"
                 f"Y que tenga {lista} con sus precios bien a la vista, que le da mucha más profesionalidad al negocio.")
        prep = f"Te he preparado cómo quedaría {nombre} con todo eso 👉 {url}"
    else:
        falta = (f"He visto que {nombre} no tiene web propia y te puedo ayudar con eso: una web con un asistente que "
                 f"contesta solo a tus clientes y {acc}, para que no pierdas el tiempo {tiempo}.\n\n"
                 f"Y en la web pones {lista} con sus precios, que le da mucha más profesionalidad al negocio.")
        prep = f"Te he preparado una de ejemplo con el nombre de {nombre} 👉 {url}"
    vid = f"\nEn vídeo, en un minuto 👉 {video}" if video else ""
    prueba = prueba or 'escribir en el chat como si fueras un cliente'
    venta = f"{falta}\n\n{prep}{vid}\n\n¿Le echas un ojo y me dices? 🙂"
    despues = (f"— Si le gusta: «Perfecto! 😊 Lo hago yo todo: tú solo me pasas fotos y precios, y yo me encargo de dejarla lista, "
               f"de que salga en Google y de que el asistente conteste bien a tus clientes. Prueba a {prueba} y verás cómo contesta. "
               f"¿Te viene bien que me pase un día por {nombre} y lo vemos juntos?»\n"
               f"— Si pregunta cuánto cuesta: que es una cuota al mes y que se lo cuentas cuando os veáis.")
    if n:
        # 22 dic, pedido de David: con nombre, primero «Hola, ¿qué tal, X?» y confirmar que es quien lo lleva;
        # cuando dice que sí, «tengo algo que os va a gustar e interesar mucho» + la venta con el enlace.
        mensaje = f"Hola, ¿qué tal, {n}? 😊 Soy David, de aquí del Rincón. ¿Eres tú quien lleva {nombre}?"
        seguimiento = f"Buenas, {n}! 😊 ¿Pudiste leerme? Es solo un momentito."
        si = (f"Genial! 😊 Mira, tengo algo que os va a gustar e interesar mucho para {nombre}.\n\n{venta}\n\n{despues}\n"
              f"— Si no es quien lo lleva: «Vale, gracias! 😊 ¿Le puedes decir a {n} que le ha escrito David, del Rincón, "
              f"por un tema del negocio? Cuando pueda, que me diga.»")
    else:
        mensaje = f"Buenas! 😊 Soy David, de aquí del Rincón.\n\n{venta}"
        seguimiento = (f"Buenas! 😊 ¿Pudiste ver la web de {nombre}? "
                       f"Si quieres me paso un día y te la enseño en el móvil, son 5 minutos.")
        si = (f"{despues}\n"
              f"— Si no es quien lo lleva: «Vale, gracias! 😊 ¿Le puedes decir que le ha escrito David, del Rincón, "
              f"por la web del negocio? Cuando pueda, que me diga.»")
    no = "Vale, sin problema 😊 Gracias por contestar. Si algún día te hace falta, aquí me tienes."
    return mensaje, seguimiento, si, no

if __name__ == '__main__':
    base = sys.argv[1]; repo = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.dirname(AQUI))
    os.makedirs(os.path.join(base, 'upd'), exist_ok=True); hechos, saltados = [], []
    for f in sorted(os.listdir(os.path.join(base, 'negocios'))):
        s = f[:-5]; x = json.load(open(os.path.join(base, 'negocios', f)))
        url = (x.get('demo') or '').split(' ')[0]
        if not url.startswith('https://') or 'vercel.app' not in url or x.get('estado') in ('alta', 'cliente', 'visitado') \
           or 'pendiente de publicar' in x.get('demo', ''):
            saltados.append(s); continue
        dslug = url.split('//')[1].split('.')[0]
        video = f"{url}/video.mp4" if any(os.path.exists(os.path.join(repo, d, 'video.mp4')) for d in (s, dslug)) else None
        m = re.search(r'Prueba a (.+?) como si fueras', x.get('siContesta', ''))
        prueba = (m.group(1) + ' como si fueras un cliente') if m else None
        a, sg, si, no = textos(s, x['nombre'], x.get('tipo', ''), url, video, prueba)
        json.dump({'mensaje': a, 'seguimiento': sg, 'siContesta': si, 'siNo': no, '_v': x.get('_version')},
                  open(os.path.join(base, 'upd', s + '.json'), 'w'), ensure_ascii=False)
        hechos.append(s)
    print(len(hechos), 'mensajes; saltados:', saltados)
