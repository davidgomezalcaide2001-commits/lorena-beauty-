# Método «como si entraras al bar» (18 dic, pedido de David). Convierte los mensajes del panel:
# 1) saludo corto preguntando por quien lleva el negocio, sin enlace;
# 2) si contesta, presentación y pedir permiso para pasar lo preparado;
# 3) solo si dice que sí, enlace (+ vídeo si existe <slug>/video.mp4) y la prueba.
# Uso: exportar la colección negocios a ./negocios, versions.txt con "slug version"; escribe ./upd/<slug>.json
import json,glob,os,re,sys
REPO=sys.argv[1] if len(sys.argv)>1 else '/home/user/lorena-beauty-'
DUE=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'duenos.json')))
def saludo(slug,nombre):
    d=DUE.get(slug,{}); n=d.get('nombre',''); g=d.get('gancho','')
    g=(' '+g) if g else ''
    if n: return f"Hola, ¿{n}? 😊 Soy David, de aquí del Rincón.{g} ¿Te puedo comentar una cosilla del negocio?", f"Buenas, {n}! 😊 ¿Pudiste leerme? Es solo un momentito."
    return f"Buenas! 😊 Soy David, de aquí del Rincón.{g} ¿Hablo con quien lleva {nombre}?", f"Buenas! 😊 Perdona, ¿me podrías decir quién lleva {nombre}? Es solo un momentito."
def textos(nombre,url,acc,cl,video,slug=''):
    m,sg=saludo(slug,nombre)
    paso3=f"Mira, aquí lo tienes 👉 {url}\n\n"+(f"Y en vídeo, que se ve en un minuto 👉 {video}\n\n" if video else "")+f"Prueba a {acc} como si fueras {cl} y ya me dices qué te parece 🙂"
    sc=(f"Encantado! 😊 Te cuento rápido: estoy ayudando a negocios de la zona con los WhatsApp que entran cuando estáis a tope y no podéis contestar, para que no se escape ningún cliente.\n\n"
        f"He preparado una cosa con el nombre de {nombre} para que la veas. ¿Te la paso y le echas un ojo cuando tengas un rato? Sin ningún compromiso 🙂\n\n"
        f"— Si te dice que sí, mándale:\n{paso3}\n\n"
        f"— Si no es quien lo lleva:\nVale, gracias! 😊 ¿Le puedes decir que le ha escrito David, del Rincón, por un tema de los WhatsApp del negocio? Cuando pueda, que me diga.")
    no="Vale, sin problema 😊 Gracias por contestar. Si algún día te ves con muchos mensajes, aquí me tienes."
    return m,sc,no,sg
if __name__=='__main__':
    os.makedirs('upd',exist_ok=True); bad=[]; n=0
    ver=dict(l.split() for l in open('versions.txt') if l.strip())
    old={}
    for s in ver:
        x=json.load(open(f'negocios/{s}.json')); m=x['mensaje']+'\n'+x.get('siContesta','')
        nom=re.search(r'WhatsApp de (.+?)\?',m); url=re.search(r'(https://[a-z0-9-]+\.vercel\.app)',m)
        acc=re.search(r'Pr(?:ueba|obad) a (.+?) como si (?:fuerais|fueras) (.+?) y me d',m)
        if not(nom and url and acc): bad.append(s); continue
        slug=url.group(1).split('//')[1].split('.')[0]
        vid=f"{url.group(1)}/video.mp4" if os.path.exists(f'{REPO}/{slug}/video.mp4') else None
        a,c,no,sg=textos(nom.group(1),url.group(1),acc.group(1),acc.group(2),vid,s)
        json.dump({'mensaje':a,'siContesta':c,'siNo':no,'seguimiento':sg},open(f'upd/{s}.json','w'),ensure_ascii=False); n+=1
    print(n,'ok; sin datos:',bad)
