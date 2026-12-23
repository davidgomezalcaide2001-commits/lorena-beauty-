# Rutina diaria de Marejada Estudio — una web nueva cada mañana

Objetivo: cada día, antes de que David empiece, tener **3 negocios** con todo hecho: estudio, web publicada, vídeo vertical y mensaje listo. David solo pulsa el botón, adjunta el vídeo y envía. David no tiene tiempo de visitar: el vídeo va por WhatsApp/Instagram al negocio.

Repositorio: `davidgomezalcaide2001-commits/lorena-beauty-`, rama `claude/premium-web-skills-i1rxtb`.
Panel de negocios: https://claude.ai/artifact/UDWmxdG8cHpifgGHmNKeqx (colección `negocios`, herramienta ArtifactData).
Vercel: equipo `team_gcROcnVNrRVARNr0Qqd7jtaf`.

## 1. Elegir el negocio (investigación)
1. Lee la colección `negocios` del panel para **no repetir** ninguno ya trabajado.
2. Elige **3 negocios distintos** (mejor de 2–3 sectores diferentes). **Prioridad máxima: que tengan un móvil público (6XX o 7XX)**, porque se les escribe por WhatsApp. Si solo tienen fijo, que al menos tengan Instagram o Facebook. Sin móvil ni redes, descártalo.
3. Busca en la web (WebSearch, modo extended) negocios de **Rincón de la Victoria, La Cala del Moral, Torre de Benagalbón, Benagalbón, Totalán o Málaga Este** que:
   - tengan **buena valoración (≥4,5) y bastantes reseñas (≥40)**: ya tienen clientes, les falta escaparate;
   - **no tengan web propia** (solo Facebook, Instagram, Booksy, Tripadvisor o directorios). Compruébalo con una búsqueda del nombre.
4. Prioridad de sector (rotar para no repetir el mismo dos días): peluquería/barbería/estética/uñas → taberna/bar/restaurante/chiringuito → fisioterapia/pilates/yoga → talleres, fontaneros y oficios.
5. Recoge solo **datos reales** con su fuente: nombre exacto, dirección, teléfono, horario, valoración y nº de reseñas, redes, sistema de reservas (Booksy, Fresha, TheFork…). Lo que no se encuentre queda como `[PENDIENTE]` en la web. **Nunca inventes reseñas, cifras, premios ni platos.**

## 2. Estudio profesional (informe corto, uno por negocio)
Escribe `informes/AAAA-MM-DD-<slug>.md` con:
- **Ficha**: datos y fuentes.
- **Por qué es buen cliente**: valoración, reseñas, qué le falta online.
- **Idea de marca**: una sola idea sacada de su nombre o de lo que repiten sus reseñas (como "la cancela", "el degradado" o "la pizarra").
- **Dirección de arte**: paleta, tipografías (no repetir la pareja del día anterior) y el único momento wow.
- **Qué venderle**: plan de 50 €/mes (web + ficha de Google), o el de 99 € si encaja con reservas o carta semanal.
- **Mensaje para enviar con el vídeo** (WhatsApp/Instagram): que lo vea como algo que su negocio necesita: más clientes, clientes más contentos y menos tiempo perdido; reglas en el paso 6.

## 3. Construir las webs: cada una distinta (repite los pasos 3–6 para cada negocio)
**Prohibido usar la plantilla `tools/plantilla/generar.py` tal cual.** Cada web se diseña desde cero para ese negocio; el generador solo sirve como base técnica (estado abierto/cerrado, JSON-LD, barra móvil, reservas).

### Chat «Recepción 24 h» (obligatorio en todas las webs, pedido de David 11 dic)
Cada web lleva el chat automático `shared/chat.js`: contesta al momento horario, precios, dirección y citas con los datos confirmados del negocio, y lo que no sabe se lo pasa al dueño por WhatsApp (o teléfono / Booksy) con la pregunta ya escrita. Nunca inventa.
Al terminar la web: añade el negocio a `tools/chat/datos.json` (corto, tipo, color y, si los hay, servicios con precio confirmado y horario) y ejecuta `python3 tools/chat/poner-chat.py <slug>`. Comprueba en el móvil que el botón no tapa nada y que «Horario», «Precios» y «Pedir cita» responden bien. En el mensaje al negocio, menciona el chat en una frase sencilla («y lleva un chat que contesta a tus clientes solo, a cualquier hora»).


**Demos que no están en este repo (proyectos demo-* de Vercel):** no se toca su HTML. Se vuelve a publicar el mismo index.html (referenciado por su sha) junto con `tools/chat/edge/middleware.js`. Ese middleware añade `https://marejada-chat.vercel.app/chat-auto.js`, que saca nombre, WhatsApp, teléfono, Booksy, Instagram, Maps y horario del propio HTML y carga el chat. El proyecto `marejada-chat` sirve la carpeta `shared/`.

### 3.1 Estudio de referencias (antes de escribir código)
0. **Obligatorio:** abre `tools/referencias-nicho.md`, busca el bloque de su nicho y elige **al menos 3 pinceladas** (que no sean el momento wow de las últimas 6 webs del mismo nicho). Anótalas en el informe, en un apartado «Pinceladas», y en la línea del registro de diseños. Si el nicho no está, haz el paso 1 y añade su bloque a la biblioteca.
1. Busca con WebSearch **2–3 webs profesionales de referencia del mismo sector** (las mejores de España o de fuera: barberías de Madrid/Londres, clínicas de fisio premium, salones de uñas de autor, restaurantes con estrella o tabernas con mucho estilo, galerías de Awwwards/Siteinspire del sector).
2. De cada referencia anota en el informe **qué patrón vas a tomar como inspiración**: estructura (hero partido, hero a pantalla completa, lista editorial, carta tipo menú impreso, agenda de citas visible...), ritmo tipográfico, tipo de foto, microinteracción. **Se toma la idea, nunca el código, los textos, las fotos ni la marca** de la referencia: copiar una web ajena es ilegal y además el cliente se daría cuenta.
3. Mira el **registro de diseños** (`tools/registro-disenos.md`): la nueva web no puede repetir la estructura del hero, la pareja tipográfica, la paleta ni el momento wow de las **últimas 6 webs**. Al terminar, añade una línea al registro.

### 3.2 Skills según el negocio (elige, no cargues todas)
Siempre: `demo-web-negocio-local`, `direccion-creativa-awwwards`, `copywriting`, `schema`, `seo-local-negocio`, `impeccable-craft`.
Además, según el caso:
- **Peluquería, barbería, uñas, estética** → `editorial-service-booking` + `high-end-visual-design` (acabado de lujo táctil). Barbería con carácter → añade `gsap-animaciones` para un momento de navaja/degradado.
- **Fisio, pilates, clínica, salud** → `editorial-service-booking` + `web-interface-guidelines` + `emil-design-eng` (claridad, confianza, cero ruido; animación mínima y elegante). Nada de efectos llamativos: transmite rigor.
- **Bar, taberna, restaurante, chiringuito** → `web-hosteleria-premium` + `web-cinematica-marejada` + `gsap-animaciones` (carta en tarjetas, galería horizontal, ambiente).
- **Negocio con mucha personalidad o muy visual** → `threejs-efectos-wow` solo si aporta algo de su identidad (por ejemplo el mar para un chiringuito), nunca por decorar.
- **Talleres y oficios** → `landing-page-mastery` + `cro` (llamada y presupuesto por encima de todo).
- Revisión final siempre con `design-taste-frontend` y `web-design-engineer` (modo crítica): si al ver la captura se parece a otra web de la colección, cámbiala.

### 3.3 La idea de marca manda
La idea del informe (sacada de su nombre, su calle o lo que repiten sus reseñas) decide el diseño entero: la portada, la tipografía y el momento wow salen de ahí. Ejemplos: «la cancela» → hero que se abre como una cancela; «la pizarra» → carta escrita a tiza; «uñas de gel» → brillo y reflejo en el hover. Si el dueño viera la web sin el nombre, debería reconocer que es la suya.
- Carpeta nueva: `<slug>/index.html` (un solo archivo, como `barberia-cancela/` o `the-cut-shop-622/`). Copia `barberia-cancela/vercel.json` (cabecera noindex).
- Obligatorio: etiqueta "Propuesta de Marejada Estudio", `noindex`, estado abierto/cerrado con hora de Madrid, barra fija en móvil, JSON-LD del tipo correcto, huecos marcados para fotos, precios y reseñas.
- **Reservas** (negocios de cita): copia `shared/reservas.js` a la carpeta y configura `window.MAREJADA_RESERVAS` con su canal: `booksy` si usa Booksy, `whatsapp` si tiene móvil, `telefono` si solo tiene fijo. Pon `data-reservar` en los botones de reserva. Mira cómo está hecho en `the-cut-shop-622/` y `barberia-cancela/`.
- Prueba con Playwright a 390 px y 1440 px. Los CDN de GSAP y Lenis están bloqueados en el sandbox: sírvelos desde `tools/video/node_modules` (instala `gsap@3.12.5 lenis@1.1.13` ahí si hace falta). Sin errores de consola y sin scroll horizontal; revisa las capturas.
- Añade una tarjeta en `index.html` (la portada de la colección).

## 4. Publicar
1. Commit y push a `claude/premium-web-skills-i1rxtb` (con las líneas de autoría habituales).
2. Vercel: `create_deployment` con `gitSource` (org `davidgomezalcaide2001-commits`, repo `lorena-beauty-`, ref la rama, sha del commit), `name` = slug, `target: "production"` y `projectSettings.rootDirectory` = slug, `framework: null`. Si Vercel responde 429 por GitHub, espera unos minutos y reintenta.
3. `update_project` con `ssoProtection: {deploymentType: "preview"}` para que el enlace principal sea público (las versiones de prueba siguen protegidas).
4. Comprueba con `get_deployment` que está READY y anota la URL `https://<slug>.vercel.app`.

**Si la sesión no tiene las herramientas de Vercel** (`mcp__Vercel__*`): haz igualmente el commit y el push, graba el vídeo desde el archivo local y entrega todo a David. Dile en una línea que falta publicar `<slug>` en Vercel y que basta con pedirlo en cualquier sesión que tenga el conector.

## 5. Vídeo de presentación
```bash
node tools/video/grabar-video.js <slug>/index.html <scratchpad>/videos/<slug> "<Nombre del negocio>" ambos
```
Genera `<slug>-movil.mp4` (vertical, para WhatsApp) y `<slug>-escritorio.mp4`. Revisa 3–4 fotogramas con ffmpeg antes de enviarlos.

## 6. Panel y entrega a David
1. Añade el negocio a `negocios` en el panel: `estado: "demo"`, `demo` con la URL, `siguiente: "Enviar vídeo por WhatsApp/Instagram"`, `fecha` = hoy, y en notas el resumen del estudio.
2. Envía a David con SendUserFile **los 3 vídeos verticales en una sola llamada** (`<slug>-movil.mp4`, `status: "proactive"`), en el mismo orden que la lista. El informe y el vídeo de escritorio se quedan en el repositorio.
3. **Mensaje final: exactamente este formato, un bloque numerado por negocio, sin nada más** (David no quiere leer, quiere hacer clic). Los enlaces wa.me llevan el móvil con prefijo 34 y el mensaje codificado; si el número no tiene WhatsApp, usa `sms:+34XXXXXXXXX?&body=<mensaje codificado>`:

```
**Toma, David.**

**<Nombre del negocio>** · <tipo> · <nota>★ · sin web
📎 Vídeo arriba
👉 [Abrir WhatsApp con el mensaje](https://api.whatsapp.com/send?phone=34XXXXXXXXX&text=<mensaje codificado con la URL de la web>)
🔁 [Si no contesta en 2 días](https://api.whatsapp.com/send?phone=34XXXXXXXXX&text=<seguimiento codificado>)
🤝 En persona: <1 frase: qué enseñarle primero en su móvil> · <la objeción más probable y la respuesta en 1 frase>

Si no hay móvil: 👉 [Abrir su Instagram/Facebook](<url>) y pega esto:
> <mensaje>
```
**Mensaje al negocio: venta directa (21 dic, pedido de David; reemplaza a todos los anteriores).** «Vamos a vender: he visto que a tu negocio le falta esto y te puedo ayudar con esto para que no pierdas el tiempo en responder mensajes y coger citas con tus clientes, y con tu web también puedes exponer todos tus productos y servicios con sus precios, así le darás más profesionalidad al negocio.» Y: «no quiero que digas nada de me gusta cómo quedan tus uñas ni nada de eso».
Generador: `python3 tools/mensajes/mensaje-dueno.py <carpeta con negocios/*.json exportados del panel>` → `<carpeta>/upd/<slug>.json` (mensaje, seguimiento, siContesta, siNo). La acción del asistente sale del tipo: cita (peluquería, estética, fisio…), reservas (bares y restaurantes), pedidos (burgers), encargos (obradores), presupuesto (talleres).
**SIEMPRE EN DOS PASOS (22 dic, pedido de David: el saludo corto da más respuestas que el texto largo).** El primer mensaje (`mensaje`) es SOLO el saludo, sin enlace: «Hola, ¿qué tal, <Nombre>? 😊 Soy David, de Rincón de la Victoria. ¿Eres tú quien lleva <Negocio>?» (sin nombre: «Hola, buenas 😊 Soy David…»). El texto de venta con la web y el vídeo va en `siContesta`, empezando por «Genial! 😊 Mira, tengo algo que os va a gustar e interesar mucho para <Negocio>.». Respuestas a mano: cortas, sencillas, que suenen a David, no a IA. En la entrega, el botón de WhatsApp lleva el saludo y otro botón «Cuando diga que sí» lleva `siContesta`.
0. **Si sabemos el nombre de quien lo lleva (22 dic, pedido de David)**: primero solo «Hola, ¿qué tal, <Nombre>? 😊 Soy David, de aquí del Rincón. ¿Eres tú quien lleva <Negocio>?». Cuando dice que sí, `siContesta` empieza por «Genial! 😊 Mira, tengo algo que os va a gustar e interesar mucho para <Negocio>.» y sigue con el texto de venta del paso 1 (enlace y vídeo). Busca el nombre siempre: Booksy (`contactName`, con `nuxtc.py`), prensa local, aviso legal de su web o el nombre del negocio. Sin fuente, no hay nombre.
1. **Primer mensaje sin nombre** (`mensaje`, con enlace y vídeo):
   > Hola, ¿<nombre del dueño>? 😊 (o «Buenas! 😊» si no lo sabemos) Soy David, de aquí del Rincón.
   >
   > He visto que <Negocio> no tiene web propia y te puedo ayudar con eso: una web con un asistente que contesta solo a tus clientes y les coge la cita, para que no pierdas el tiempo respondiendo mensajes y cogiendo citas.
   >
   > Y en la web pones todos tus servicios con sus precios, que le da mucha más profesionalidad al negocio.
   >
   > Te he preparado una de ejemplo con el nombre de <Negocio> 👉 <enlace>
   > En vídeo, en un minuto 👉 <enlace>/video.mp4
   >
   > ¿Le echas un ojo y me dices? 🙂
   - Si ya tiene web propia: «He visto la web de <Negocio>, pero le falta un asistente que contesta solo a tus clientes y … Y que tenga … con sus precios bien a la vista…» + «Te he preparado cómo quedaría <Negocio> con todo eso 👉».
2. **Si contesta** (`siContesta`): «Genial! 😊 Lo hago yo todo: tú solo me pasas fotos y precios…», que pruebe el chat y proponer pasar un día a enseñárselo. Si pregunta el precio: cuota al mes y se lo cuenta David en persona.
3. **Si dice que no** (`siNo`): «Vale, sin problema 😊 Gracias por contestar. Si algún día te hace falta, aquí me tienes.» Y no insistir.
4. **Si no contesta en 2–3 días** (`seguimiento`, una vez): «Buenas! 😊 ¿Pudiste ver la web de <Negocio>? Si quieres me paso un día y te la enseño en el móvil, son 5 minutos.»
**Prohibido**: halagos y ganchos («me gusta cómo quedan tus uñas», «tenéis un 5 con 500 reseñas»), cifras inventadas, precios en el primer mensaje, «de nuevo», «otra vez». El nombre del dueño (`tools/mensajes/duenos.json`) solo si tiene fuente; si no, «Buenas!».

Reglas de envío: 8–10 mensajes al día como mucho (muchos a desconocidos desde un número nuevo pueden hacer que WhatsApp lo bloquee), a horas tranquilas (bares 16–18 h, peluquerías y talleres a primera hora, nunca en hora punta). Lo que más vende sigue siendo ir en persona con el móvil.

**Enlaces de WhatsApp**: usa `https://api.whatsapp.com/send?phone=34XXXXXXXXX&text=<mensaje codificado>` (no `wa.me`). Recuérdale a David que el botón «Abrir WhatsApp de <negocio>» del panel abre siempre el chat del negocio pulsado (en el ordenador, en una sola pestaña de WhatsApp Web que cambia de chat).

**Chuleta para la visita** (una línea por negocio en la entrega): qué enseñarle primero (su nombre y su nota en la portada, y pulsar el botón de reservar delante de él) y la objeción más probable con su respuesta. Objeciones habituales: «ya tengo Instagram» → Instagram no sale cuando alguien busca en Google, la web sí, y se enlazan; «no tengo tiempo» → yo lo hago todo, tú solo contestas los WhatsApp que entran; «es caro» → 50 €/mes es menos que lo que deja un cliente nuevo al mes, y sin permanencia. Cierre en la visita: «¿La publico esta semana con tus fotos?»
Prohibido: inventar cifras («pierdes el 70 % de clientes»), amenazar con que el negocio va a cerrar, o prometer posiciones en Google. La urgencia sale de hechos reales (sus reseñas, cómo busca la gente, la competencia de su zona que ya tiene web). Si no tiene ni móvil ni redes, una sola línea: «Llama al <teléfono> y pídele un WhatsApp para mandarle el vídeo».

Si algo falla (Vercel, GitHub, búsqueda), entrega igualmente lo que esté hecho y di exactamente qué falta.

**Skills por sector (18 dic, pedido de David: «webs todavía más profesionales, skills muy personalizadas para cada negocio»).** Antes de diseñar, carga la skill del sector si existe (`web-espeteria-chiringuito`, `web-taberna-tapas`, `web-academia-idiomas`, `web-obrador-dulce`). Si el negocio es de un sector nuevo, crea primero su skill en `.claude/skills/web-<sector>/SKILL.md` a partir de una búsqueda de qué hacen las mejores webs de ese sector, y añádela a esta lista. Cada web lleva además la capa cinematográfica: preloader con el nombre, titulares que entran palabra a palabra, grano y botones magnéticos, y una pieza propia del sector (calendario de temporada, carta por pestañas con pizarra del día, test de nivel…).

**Estilo marca de producto (19 dic, pedido de David: «que se vean como Kalúa Helados»).** En negocios que venden un producto que se ve (heladería, pastelería, panadería, cafetería, hamburguesería…), carga también `web-marca-producto`: producto como protagonista sobre círculo de color, carrusel de productos con flechas negras, cifras reales grandes en la portada, barra negra fina arriba, cinta ondulada con palabras de marca y buscador de locales si tiene varios. Pide al dueño 6–10 fotos de producto con fondo liso para recortarlas.


**Fotos reales del negocio (19 dic, petición de David).** Antes de diseñar, buscar si el negocio tiene web propia o fotos públicas suyas. Si las tiene, usarlas en su propuesta (pedir permitir el host si hace falta), recortar producto con rembg, hero a sangre con foto real y escena de scroll con sus fotos. Crédito «Fotos: <negocio>» en el pie. Nunca stock. Las imágenes IA solo cuando no haya ninguna foto, y con el sello «Imagen de ejemplo».

**Prospectos de toda la provincia (22 dic, pedido de David: «da igual de dónde sean, busca potenciales»).** No hace falta que estén cerca: el contacto es por Instagram. Fuente: listados de Booksy (`booksy.com/es-es/s/<barberia|peluqueria|salon-de-unas|cejas-y-pestanas>/<código>_<ciudad>?businessesPage=N`) y la ficha de cada negocio (`contactName`, web, Instagram, equipo). Filtro: nota ≥ 4,8, 60+ reseñas, sin web en la ficha, con Instagram y con el contacto de Booksy trabajando en el equipo (así el nombre es seguro). Lista en `tools/prospectos/`, mensajes con `tools/prospectos/mensajes-prospectos.py` y al panel en estado «detectado». Saludo «Hola, ¿qué tal, <Nombre>? 😊 Soy David, de Rincón de la Victoria. ¿Eres tú quien lleva <Negocio>?»; la web de ejemplo se hace solo cuando dicen que sí.

**En pausa (23 dic, pedido de David: «pausa esto para el viernes»).** Tanda del 23 dic a medias: `studio-39-torremolinos`, `dinais-malaga-nails` y `estudio-daniel-romero` están montadas con sus fotos y datos reales de Booksy y con el chat, pero falta revisarlas en móvil y escritorio, publicarlas en Vercel, hacer las capturas y pasarlas al panel. Studio 39 tiene WhatsApp (658 58 09 53, sale en su Booksy para las mechas). Desde el 23 dic se envían 5 capturas de móvil en vez de vídeo (`capturas.js`), y el mensaje para cuando contestan empieza por «Perfecto!».
