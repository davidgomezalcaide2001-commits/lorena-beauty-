# Convierte los mensajes del panel (método en 2 pasos) al mensaje único del 17 dic.
# Uso: exportar la colección negocios del panel a ./negocios y ejecutar; escribe ./upd/<slug>.json para ArtifactData update.
import json,glob,os,re,sys
VER=json.load(open('versions.json')) if os.path.exists('versions.json') else {}
def pitch(sc,tu):
    url=re.search(r'(https://\S+)',sc)
    nom=re.search(r'con el nombre de (.+?) para que', sc)
    acc=re.search(r'Pr(?:ueba|obad) a (.+?) como si fuer(?:as|ais) (.+?) y me d', sc)
    if not (url and nom and acc):
        if 'vídeo' not in sc: return None
        if tu: return ("Si es así, mira: tengo un asistente que contesta esos mensajes por ti cuando estás a tope y no puedes coger el móvil. Te ayuda a atraer más clientes, te ahorra mucho tiempo y no se te escapa ninguno, porque el asistente siempre les contesta.\n\nTengo un vídeo cortito de cómo funciona, ¿te lo paso? 🙂", "Genial! Te lo paso ahora 😊 Cualquier duda me dices.", "Buenas! ¿Te llegó mi mensaje? Es una pregunta rápida, no te quito tiempo 😊")
        return ("Si es así, mira: tengo un asistente que contesta esos mensajes por vosotros cuando estáis a tope y no podéis coger el móvil. Os ayuda a atraer más clientes, os ahorra mucho tiempo y no se os escapa ninguno, porque el asistente siempre les contesta.\n\nTengo un vídeo cortito de cómo funciona, ¿os lo paso? 🙂", "Genial! Os lo paso ahora 😊 Cualquier duda me decís.", "Buenas! ¿Os llegó mi mensaje? Es una pregunta rápida, no os quito tiempo 😊")
    u,n,a,cl=url.group(1),nom.group(1),acc.group(1),acc.group(2)
    if tu:
        return (f"Si es así, mira: te he preparado esto con el nombre de {n} 👉 {u}\n\n"
                f"Es un asistente que contesta esos mensajes por ti cuando estás a tope y no puedes coger el móvil. Te ayuda a atraer más clientes, te ahorra mucho tiempo y no se te escapa ninguno, porque el asistente siempre les contesta.\n\n"
                f"Prueba a {a} como si fueras {cl} y me dices qué te parece, sin compromiso 🙂"), \
               "Genial! 😊 Cualquier duda me dices. Y si te gusta, lo dejamos funcionando con tus datos para que empiece a contestar por ti.", \
               "Buenas! ¿Pudiste echarle un ojo? Es un momento, no te quito tiempo 😊"
    return (f"Si es así, mira: os he preparado esto con el nombre de {n} 👉 {u}\n\n"
            f"Es un asistente que contesta esos mensajes por vosotros cuando estáis a tope y no podéis coger el móvil. Os ayuda a atraer más clientes, os ahorra mucho tiempo y no se os escapa ninguno, porque el asistente siempre les contesta.\n\n"
            f"Probad a {a} como si fuerais {cl} y me decís qué os parece, sin compromiso 🙂"), \
           "Genial! 😊 Cualquier duda me decís. Y si os gusta, lo dejamos funcionando con vuestros datos para que empiece a contestar por vosotros.", \
           "Buenas! ¿Pudisteis echarle un ojo? Es un momento, no os quito tiempo 😊"
os.makedirs('upd',exist_ok=True); n=0; bad=[]
for p in sorted(glob.glob('negocios/*.json')):
    s=os.path.basename(p)[:-5]; x=json.load(open(p))
    if x.get('estado')!='demo' or 'siContesta' not in x or s=='heladeria-densueno': continue
    m=x['mensaje']
    if 'Si es así' in m: continue
    tu='¿te escribe' in m
    r=pitch(x['siContesta'],tu)
    if not r: bad.append(s); continue
    pt,sc,sg=r
    q=m.split('?\n\n')[0]+'?\n\n'+m.split('?\n\n',1)[1] if '?\n\n' in m else m
    json.dump({'mensaje':m.rstrip()+'\n\n'+pt,'siContesta':sc,'seguimiento':sg},open(f'upd/{s}.json','w'),ensure_ascii=False); n+=1
print(n,'ok; sin enlace:',bad)
