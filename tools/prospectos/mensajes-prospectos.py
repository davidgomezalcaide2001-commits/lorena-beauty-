# Prospectos sin web de ejemplo todavía (22 dic, pedido de David: «da igual de dónde sean, busca potenciales»).
# Sacados de Booksy (Málaga, Torremolinos, Benalmádena, Vélez y Torre del Mar): nota ≥ 4,8, 60+ reseñas,
# sin web en su ficha, con Instagram y con el nombre de quien lo lleva (contacto de Booksy que también trabaja allí).
# Paso 1: saludo por nombre. Paso 2 (si es quien lo lleva): la venta y ofrecer la web de ejemplo.
# La web de ejemplo solo se hace cuando diga que sí (con sus fotos y precios de Booksy).
# Uso: python3 mensajes-prospectos.py booksy-malaga-2026-12-21.json <carpeta salida>  → <salida>/<id>.json (documentos del panel)
import json, os, sys

def bonito(s):
    return s.title() if s.isupper() else s

def doc(p, fecha):
    neg = bonito(p['negocio']); n = p['saludo']
    mensaje = f"Hola, ¿qué tal, {n}? 😊 Soy David, de Rincón de la Victoria. ¿Eres tú quien lleva {neg}?"
    si = (f"Genial! 😊 Mira, tengo algo que os va a gustar e interesar mucho para {neg}.\n\n"
          f"He visto que tenéis las citas en Booksy pero no una web propia, y te puedo ayudar con eso: una web con el nombre de {neg} "
          f"y un asistente que contesta solo a tus clientes y les coge la cita, para que no pierdas el tiempo respondiendo mensajes.\n\n"
          f"Y en la web pones todos tus servicios con sus precios, que le da mucha más profesionalidad al negocio.\n\n"
          f"Si quieres te preparo una de ejemplo con el nombre de {neg}, sin compromiso, y te la paso para que la veas. ¿Te parece? 🙂\n\n"
          f"— Si dice que sí: «Perfecto! 😊 En un par de días te la paso.» y avisa a Claude para hacer la web de ejemplo con sus fotos y precios de Booksy.\n"
          f"— Si dice que ya tiene web: «Ah, perdona, no la había visto 😊 ¿Me la pasas? Te digo cómo quedaría con el asistente.»\n"
          f"— Si pregunta cuánto cuesta: que es una cuota al mes y que se lo cuentas cuando la vea.\n"
          f"— Si no es quien lo lleva: «Vale, gracias! 😊 ¿Le puedes decir a {n} que le ha escrito David por un tema del negocio? Cuando pueda, que me diga.»")
    return {
        'nombre': neg, 'tipo': p['tipo'], 'direccion': p['direccion'], 'telefono': '', 'demo': '', 'estado': 'detectado',
        'fecha': fecha, 'cuota': 50, 'alta': '',
        'notas': (f"Prospecto de Booksy ({p['ciudad']}): {str(p['nota']).replace('.', ',')}★ con {p['resenas']} reseñas. "
                  f"Lleva el negocio: {n} (contacto de Booksy). Instagram {p['instagram']}. Sin web en su ficha de Booksy "
                  f"(si dice que tiene, ofrecer solo el asistente). Web de ejemplo: hacerla cuando diga que sí. Booksy: {p['booksy']}"),
        'siguiente': f"Escribir por Instagram ({p['instagram']}): seguir y dar me gusta a 2 fotos antes",
        'mensaje': mensaje,
        'seguimiento': f"Buenas, {n}! 😊 ¿Pudiste leerme? Es solo un momentito.",
        'siContesta': si,
        'siNo': "Vale, sin problema 😊 Gracias por contestar. Si algún día te hace falta, aquí me tienes.",
    }

if __name__ == '__main__':
    lista = json.load(open(sys.argv[1])); sal = sys.argv[2]; fecha = sys.argv[3] if len(sys.argv) > 3 else '2026-12-21'
    os.makedirs(sal, exist_ok=True)
    for p in lista:
        json.dump(doc(p, fecha), open(os.path.join(sal, p['id'] + '.json'), 'w'), ensure_ascii=False)
    print(len(lista), 'documentos en', sal)
