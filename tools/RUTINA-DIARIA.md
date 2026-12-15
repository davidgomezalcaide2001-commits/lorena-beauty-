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
Reglas del mensaje al negocio (pedido de David, 15 dic, reemplaza a los anteriores: «un mensaje más bonito, que se vea que necesitan algo sin lo que no pueden seguir en su negocio; no "mira, os vendo una web", porque te dicen no gracias»). **La palabra «web» no aparece en el primer mensaje**: se habla de su negocio y de sus clientes, y lo que se ofrece es «alguien que atiende las 24 horas».
- **1. Saludo cercano**: «Hola, buenas. Soy David, de Marejada, aquí en Rincón.»
- **2. Algo real y suyo** (una frase): su nota, sus reseñas o lo que las reseñas repiten («Con un 5 en Booksy está claro que el corte lo bordas»). Solo datos reales.
- **3. La escena que les duele** (hecho, no amenaza): «Pero piensa/pensad en esto:» + una situación concreta de su sector en la que un cliente quiere algo cuando ellos no pueden contestar (de noche, sirviendo, cortando) y acaba en otro sitio. Termina con «Y no os enteráis.» / «ese cliente no avisa de que se ha ido: simplemente no llega».
- **4. Ya está hecho**: «Para que eso no os pase, os he dejado montado esto con el nombre de <Nombre>: <enlace>».
- **5. Qué hace, en su idioma**: «Es como tener a alguien en el mostrador/la barra las 24 horas.» + qué contesta y cómo les deja la cita/mesa/encargo. Después, tres guiones con imagen de su oficio:
  - más clientes: «No se os escapa ningún cliente (ninguna mesa) por no contestar a tiempo.»
  - clientes contentos: «El cliente llega contento: ya sabe que tiene sitio / reserva en un minuto, sin esperar.»
  - su tiempo: «Y vosotros no dejáis la bandeja / no soltáis la máquina para coger el teléfono.»
- **6. Google**: «Además os llevo la ficha de Google al día, que es lo primero que mira quien busca <sector> por la zona.»
- **7. Cierre suave**: «Abridlo en el móvil, son diez segundos. ¿Qué os parece?» Sin precio en el primer mensaje.
- **Forma**: sin emojis, guiones simples, tú o vosotros según el negocio. Nada de «hago webs», «estoy empezando» ni halagos vacíos (el elogio siempre apoyado en un dato real).
- **Sin inventar nada**: ni cifras de clientes o llamadas perdidas, ni porcentajes, ni posiciones en Google, ni precios que no estén confirmados.

Ejemplo (Rincón 21, 15 dic):
> Hola, buenas. Soy David, de Marejada, aquí en Rincón.
>
> Con un 5 en Booksy está claro que el corte lo bordas. Pero piensa en esto: son las once de la noche, alguien quiere cortarse mañana y te escribe. Tú estás descansando, como toca. Cuando lo ves por la mañana, ya ha cogido hora en otra barbería. Y ese cliente no avisa de que se ha ido: simplemente no llega.
>
> Para que eso no te pase, te he dejado montado esto con el nombre de Rincón 21: <enlace>
>
> Es como tener a alguien en el mostrador las 24 horas. Contesta al momento precios y horario, deja elegir corte, barba o los dos, y le coge la cita en tu Booksy. Tú solo te encuentras las citas hechas.
>
> - No se te escapa ningún cliente por no contestar a tiempo.
> - El cliente se queda contento: pregunta y reserva en un minuto, sin esperar.
> - Y tú no sueltas la máquina para coger el móvil entre corte y corte.
>
> Además me encargo de que tu ficha de Google esté siempre al día, que es lo primero que mira quien busca barbería por la zona.
>
> Ábrelo en el móvil, son diez segundos. ¿Qué te parece?

**Seguimiento (si no contesta en 2 días)**: «Hola de nuevo, soy David. Os dejo otra vez lo de <Nombre> por si no os dio tiempo a verlo: <enlace>. Probad a <pedir cita / pedir mesa / preguntar si estáis abiertos> como si fuerais un cliente y veréis lo que os llega. Si os gusta, esta semana lo dejo funcionando con vuestras fotos.» Nunca más de un seguimiento.

**Enlaces de WhatsApp**: usa `https://api.whatsapp.com/send?phone=34XXXXXXXXX&text=<mensaje codificado>` (no `wa.me`). Recuérdale a David que el botón «Abrir WhatsApp de <negocio>» del panel abre siempre el chat del negocio pulsado (en el ordenador, en una sola pestaña de WhatsApp Web que cambia de chat).

**Chuleta para la visita** (una línea por negocio en la entrega): qué enseñarle primero (su nombre y su nota en la portada, y pulsar el botón de reservar delante de él) y la objeción más probable con su respuesta. Objeciones habituales: «ya tengo Instagram» → Instagram no sale cuando alguien busca en Google, la web sí, y se enlazan; «no tengo tiempo» → yo lo hago todo, tú solo contestas los WhatsApp que entran; «es caro» → 50 €/mes es menos que lo que deja un cliente nuevo al mes, y sin permanencia. Cierre en la visita: «¿La publico esta semana con tus fotos?»
Prohibido: inventar cifras («pierdes el 70 % de clientes»), amenazar con que el negocio va a cerrar, o prometer posiciones en Google. La urgencia sale de hechos reales (sus reseñas, cómo busca la gente, la competencia de su zona que ya tiene web). Si no tiene ni móvil ni redes, una sola línea: «Llama al <teléfono> y pídele un WhatsApp para mandarle el vídeo».

Si algo falla (Vercel, GitHub, búsqueda), entrega igualmente lo que esté hecho y di exactamente qué falta.
