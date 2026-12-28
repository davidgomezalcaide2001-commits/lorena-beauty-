---
name: web-politicas-legales
description: Genera automaticamente todas las paginas legales obligatorias para una web (aviso legal, politica de privacidad, politica de cookies, banner de cookies funcional, terminos de uso, condiciones de venta y clausulas para formularios) adaptadas al pais del usuario. Cubre normativa europea (RGPD, LSSI, ePrivacy), latinoamericana (Mexico, Argentina, Colombia, Brasil, Chile) y de EE.UU. (CCPA). Entrevista al titular, detecta que tiene la web y genera solo lo necesario con datos reales.
triggers:
  - genera las politicas legales
  - crea las paginas legales
  - necesito el aviso legal y politica de privacidad
  - necesito la politica de cookies
  - hazme las paginas legales obligatorias
  - genera el aviso legal
  - prepara las politicas de mi web
  - crea el banner de cookies
tags:
  - legal
  - rgpd
  - gdpr
  - cookies
  - privacy
  - compliance
---

# Skill: Web Politicas Legales

## Cuando activar
Activa esta skill cuando el usuario pida crear las paginas legales de su web (aviso legal, politica de privacidad, politica de cookies, banner de cookies, terminos de uso, condiciones de venta) o cualquier combinacion de ellas. Se activa con frases naturales como "genera las politicas legales", "necesito el aviso legal", "crea el banner de cookies".

## Reglas no negociables
1. **Preguntar siempre el pais/region del titular ANTES de generar nada**: la normativa aplicable depende completamente de donde reside el titular o donde opera la empresa.
2. **Adaptar idioma al pais del titular**: espanol para ES y Latam hispanohablante, portugues para Brasil, ingles para USA y UK, etc. Si el usuario pide otro idioma explicitamente, respetarlo.
3. **Detectar que tiene la web**: escanear el proyecto antes de preguntar, para generar solo las politicas relevantes (no generar condiciones de venta si no hay ecommerce).
4. **Nunca inventar datos del titular**: si falta informacion, preguntar al usuario. Jamas inventar NIF, direccion, razon social, etc.
5. **Incluir SIEMPRE disclaimer legal al final**: avisar al usuario que estas politicas cubren el estandar general pero no sustituyen asesoramiento profesional para casos complejos.
6. **Usar lenguaje claro pero juridicamente correcto**: ni excesivamente tecnico ni demasiado informal. Redactar como abogado moderno.
7. **Actualizar fechas automaticamente**: poner fecha de actualizacion el dia que se generan las politicas.
8. **Generar en HTML listo para usar**: cada politica como archivo HTML independiente con estilo minimo heredable de la web principal.
9. **Respetar el estilo visual del proyecto**: si ya existe `styles.css`, que las politicas usen esos estilos. Si no, generar un CSS minimo y sobrio.

## Proceso paso a paso

### FASE 1 — Deteccion automatica del proyecto
Antes de preguntar nada, escanea el proyecto y detecta:

| Elemento | Implicacion legal |
|---|---|
| `<form>` con inputs de contacto | Necesita clausula de privacidad + checkbox de consentimiento |
| Scripts de Google Analytics (`gtag.js`, `analytics.js`) | Necesita politica de cookies + banner |
| Scripts de Meta Pixel, TikTok Pixel, Hotjar, etc. | Necesita politica de cookies + banner |
| Botones/carritos de compra, integraciones de pago (Stripe, PayPal) | Necesita condiciones generales de contratacion |
| Sistema de registro/login de usuarios | Necesita terminos de uso + politica de privacidad reforzada |
| Newsletter / captura de emails | Necesita clausula especifica en el formulario + mencion en politica de privacidad |
| Cookies propias (localStorage, sessionStorage con datos) | Mencionar en politica de cookies |

Reporta al usuario que ha detectado y avanza.

### FASE 2 — Entrevista de ubicacion (OBLIGATORIA)
Pregunta al usuario donde esta ubicado el titular de la web (persona o empresa):

```
Antes de generar nada, necesito saber donde esta ubicado el titular de la web,
porque la normativa legal aplicable depende de eso.

Elige una opcion:

1. Espana
2. Otro pais de la Union Europea
3. Reino Unido
4. Mexico
5. Argentina
6. Colombia
7. Chile
8. Brasil
9. Otro pais de Latinoamerica (dime cual)
10. Estados Unidos
11. Otro pais (dime cual)

Si tienes empresa en un pais pero operas principalmente en otro, dimelo tambien.
```

Con la respuesta, determina:
- **Normativa aplicable** (ver tabla en FASE 6)
- **Idioma de las politicas** (salvo que el usuario pida otro):
  - ES/LATAM hispanohablante → espanol
  - BR → portugues
  - USA/UK → ingles
  - EU no hispanohablante → ingles + el idioma local si procede

### FASE 3 — Entrevista de datos del titular
Pregunta UNA A UNA, esperando respuesta antes de seguir. Adapta segun el pais.

**Datos comunes a todos los paises:**
1. Eres persona fisica (autonomo/freelance) o empresa/sociedad?
2. Nombre completo o razon social de la empresa
3. Direccion fiscal completa (calle, numero, codigo postal, ciudad, pais)
4. Email de contacto principal
5. Email especifico para temas de proteccion de datos (puede ser el mismo)
6. Telefono (opcional pero recomendado)
7. URL de la web donde iran estas politicas
8. Descripcion breve de tu actividad / servicios (2-3 lineas)
9. Nombre de dominio de la web

**Documento de identidad segun pais:**
- Espana: NIF (persona fisica) o CIF (empresa)
- UE: equivalente nacional (ej: USt-IdNr en Alemania, Partita IVA en Italia)
- Mexico: RFC
- Argentina: CUIT/CUIL
- Colombia: NIT o Cedula
- Chile: RUT
- Brasil: CPF (persona fisica) o CNPJ (empresa)
- Estados Unidos: EIN (para empresa) o SSN (raro poner en web)

**Datos especificos para empresas europeas:**
- Datos de inscripcion en Registro Mercantil (ciudad, tomo, folio, hoja, seccion) — si aplica
- Licencia o autorizacion administrativa si la actividad lo requiere (ej: colegiacion profesional)

**Datos sobre procesamiento:**
- Usas herramientas de terceros que procesan datos de usuarios? Marca todas las que apliquen:
  - [ ] Google Analytics / Google Tag Manager
  - [ ] Meta Pixel (Facebook/Instagram)
  - [ ] TikTok Pixel
  - [ ] Mailchimp, ConvertKit u otro email marketing
  - [ ] Hotjar, Microsoft Clarity u otras de grabacion de sesiones
  - [ ] Stripe, PayPal u otras pasarelas de pago
  - [ ] Calendly u otras de reservas
  - [ ] CRM (HubSpot, Pipedrive, etc.)
  - [ ] Chat en vivo (Tidio, Intercom, etc.)
  - [ ] Otras — dime cuales

- Donde almacenas los datos de tus clientes? (servidor propio, Google Drive, CRM en la nube, etc.)

- Cuanto tiempo conservas los datos de los usuarios que te contactan? (si no sabes, te propongo el estandar)

### FASE 4 — Confirmacion antes de generar
Resume todo lo que has aprendido y lo que vas a generar:

```
DATOS RECOPILADOS:
- Titular: [nombre / razon social]
- Documento: [NIF/CIF/RFC/etc.]
- Direccion: [direccion completa]
- Email: [email]
- Actividad: [descripcion]
- Pais: [pais] → Normativa aplicable: [RGPD / LSSI / LGPD / CCPA / etc.]
- Idioma de las politicas: [idioma]

ARCHIVOS QUE VOY A GENERAR (segun lo detectado en tu web):
- [ ] aviso-legal.html
- [ ] politica-privacidad.html
- [ ] politica-cookies.html
- [ ] banner de cookies (HTML + CSS + JS)
- [ ] clausula-formulario.html (snippet)
- [ ] terminos-uso.html
- [ ] condiciones-venta.html
- [ ] README-legal.md (guia de integracion)

Confirmas para que genere todo?
```

Espera confirmacion antes de seguir.

### FASE 5 — Generacion de archivos
Crea en la carpeta `legal/` del proyecto (o raiz si el usuario lo prefiere) cada archivo necesario segun lo detectado.

**Archivos posibles:**

#### 5.1 `aviso-legal.html` (EU obligatorio por LSSI)
Secciones tipicas:
- Titular y datos identificativos
- Objeto del sitio web
- Condiciones de acceso y uso
- Propiedad intelectual
- Responsabilidad y enlaces externos
- Modificaciones y actualizaciones
- Ley aplicable y jurisdiccion
- Fecha de actualizacion

#### 5.2 `politica-privacidad.html` (universal obligatorio)
Secciones:
- Responsable del tratamiento
- Finalidad del tratamiento (para que recogemos datos)
- Base legal (consentimiento, interes legitimo, contrato, etc.)
- Plazo de conservacion
- Destinatarios (con quien se comparten los datos)
- Derechos del usuario (ARCO + olvido + portabilidad)
- Procedencia de los datos
- Medidas de seguridad
- Transferencias internacionales (si las hay)
- Menores de edad
- Cambios en la politica
- Contacto para ejercer derechos

Adaptar a:
- RGPD + LOPDGDD (Espana)
- RGPD (UE)
- LGPD (Brasil)
- LFPDPPP (Mexico)
- CCPA/CPRA (USA — California)
- Ley de proteccion de datos de Argentina/Colombia/Chile/etc.

#### 5.3 `politica-cookies.html` (si usa cookies no esenciales)
Secciones:
- Que son las cookies
- Tipos de cookies que utilizamos:
  - Propias vs de terceros
  - De sesion vs persistentes
  - Tecnicas (esenciales)
  - De analisis / estadisticas
  - De marketing / publicidad
  - De personalizacion
- Tabla detallada con: nombre de la cookie, proveedor, finalidad, duracion
- Como gestionar las cookies (como desactivarlas desde el navegador)
- Como retirar el consentimiento
- Contacto

#### 5.4 Banner de cookies funcional (HTML + CSS + JS)
Crear carpeta `legal/cookie-banner/` con:

**`cookie-banner.html`** (snippet para incluir en index.html):
```html
<!-- Cookie banner — incluir antes del </body> -->
<div id="cookie-banner" class="cookie-banner" role="dialog" aria-label="Aviso de cookies">
  <div class="cookie-banner__content">
    <div class="cookie-banner__text">
      <h3>Usamos cookies</h3>
      <p>Utilizamos cookies propias y de terceros para mejorar tu experiencia, analizar el trafico y personalizar contenidos. Puedes aceptar todas, rechazarlas o configurarlas. Mas info en nuestra <a href="/legal/politica-cookies.html">politica de cookies</a>.</p>
    </div>
    <div class="cookie-banner__actions">
      <button id="cookie-reject" class="cookie-btn cookie-btn--secondary">Rechazar</button>
      <button id="cookie-configure" class="cookie-btn cookie-btn--secondary">Configurar</button>
      <button id="cookie-accept" class="cookie-btn cookie-btn--primary">Aceptar todas</button>
    </div>
  </div>
</div>

<!-- Modal de configuracion -->
<div id="cookie-modal" class="cookie-modal" role="dialog" aria-hidden="true">
  <div class="cookie-modal__content">
    <h3>Configurar cookies</h3>
    <div class="cookie-option">
      <label><input type="checkbox" checked disabled> Cookies tecnicas (necesarias)</label>
      <p>Imprescindibles para el funcionamiento del sitio.</p>
    </div>
    <div class="cookie-option">
      <label><input type="checkbox" id="cookie-analytics"> Cookies de analisis</label>
      <p>Nos ayudan a entender como usas el sitio.</p>
    </div>
    <div class="cookie-option">
      <label><input type="checkbox" id="cookie-marketing"> Cookies de marketing</label>
      <p>Se usan para mostrarte publicidad relevante.</p>
    </div>
    <div class="cookie-modal__actions">
      <button id="cookie-save" class="cookie-btn cookie-btn--primary">Guardar preferencias</button>
    </div>
  </div>
</div>
```

**`cookie-banner.css`** con estilos sobrios y responsive.

**`cookie-banner.js`** con logica real:
- Mostrar banner solo si no hay decision previa guardada en localStorage
- Guardar decision (accept/reject/configure) con fecha
- Cargar scripts de analytics/marketing SOLO si el usuario acepta
- Permitir reabrir la configuracion desde un boton o enlace
- Cumplir con ePrivacy: aceptar y rechazar con mismo peso visual

**REGLA CRITICA de cumplimiento ePrivacy/GDPR:**
- NO cargar Google Analytics, Meta Pixel, ni ningun script de tracking ANTES de que el usuario acepte
- Los botones "Rechazar" y "Aceptar todas" deben tener **mismo tamano, color y prominencia**
- Nunca tener botones premarcados (todo desactivado por defecto en la configuracion)

#### 5.5 `clausula-formulario.html` (snippet)
Snippet para anadir al formulario de contacto:
```html
<div class="form-legal">
  <label>
    <input type="checkbox" name="acepto_privacidad" required>
    He leido y acepto la <a href="/legal/politica-privacidad.html" target="_blank" rel="noopener noreferrer">politica de privacidad</a>.
  </label>
  <label>
    <input type="checkbox" name="acepto_marketing">
    Acepto recibir comunicaciones comerciales (opcional).
  </label>
</div>
```

Y breve texto informativo que debe acompanarlo:
> Tus datos seran tratados por [TITULAR] con la finalidad de responder a tu consulta. La base legal es tu consentimiento. No se cederan a terceros salvo obligacion legal. Tienes derecho a acceder, rectificar, suprimir y portar tus datos escribiendo a [EMAIL]. Mas info: [POLITICA DE PRIVACIDAD].

#### 5.6 `terminos-uso.html` (si hay usuarios registrados o interaccion)
Secciones:
- Aceptacion de los terminos
- Acceso y registro
- Condiciones de uso aceptable
- Contenido generado por usuarios
- Propiedad intelectual
- Limitacion de responsabilidad
- Suspension y baja
- Modificaciones
- Ley aplicable

#### 5.7 `condiciones-venta.html` (solo si hay ecommerce)
Secciones:
- Identificacion del vendedor
- Proceso de compra
- Precio e impuestos
- Formas de pago
- Envio y entrega
- Derecho de desistimiento (14 dias UE, distinto en otros paises)
- Garantias
- Devoluciones y reembolsos
- Atencion al cliente y reclamaciones
- Ley aplicable y resolucion de conflictos
- Enlace a la plataforma europea ODR (si UE)

#### 5.8 `README-legal.md` (guia de integracion)
Explica al usuario:
1. Como enlazar las 5 paginas en el footer de la web
2. Como incluir el banner de cookies (codigo HTML, CSS y JS)
3. Como anadir la clausula al formulario de contacto
4. Como actualizar los datos si cambian
5. Recordatorio de revisar anualmente las politicas
6. Disclaimer legal

### FASE 6 — Tabla de normativa aplicable por pais

| Pais | Normativas que aplican al generar |
|---|---|
| **Espana** | RGPD + LOPDGDD + LSSI-CE + ePrivacy (cookies) |
| **Otro pais UE** | RGPD + ePrivacy + normativa nacional equivalente |
| **Reino Unido** | UK GDPR + DPA 2018 + PECR (cookies) |
| **Mexico** | LFPDPPP (particulares) + disposiciones de cookies del INAI |
| **Argentina** | Ley 25.326 + regulacion de AAIP |
| **Colombia** | Ley 1581/2012 + Decreto 1377/2013 |
| **Chile** | Ley 19.628 (nueva ley de datos en tramite) |
| **Brasil** | LGPD (Lei 13.709) + Marco Civil da Internet |
| **USA** | CCPA/CPRA (California) + CAN-SPAM + COPPA (menores) |
| **Otro** | GDPR como estandar internacional + normativa local basica |

### FASE 7 — Disclaimer legal obligatorio
Al terminar, muestra siempre este mensaje al usuario:

```
AVISO LEGAL IMPORTANTE

Las politicas generadas cubren el estandar general de tu pais y son validas
para webs informativas, landings y pequenos negocios online.

NO sustituyen el asesoramiento profesional de un abogado en estos casos:
- Ecommerce con alto volumen o productos regulados
- Webs que tratan datos de salud, financieros o de menores
- Servicios profesionales regulados (medico, abogado, psicologo, etc.)
- Operaciones internacionales complejas con transferencia de datos
- Sectores con normativa especifica (farmaceutico, financiero, infantil)

Si tu caso es complejo, te recomiendo revisar las politicas con un abogado
especializado en proteccion de datos antes de publicarlas.

Estas politicas deben actualizarse como minimo una vez al ano, o cuando
cambies la web o los tratamientos de datos.
```

### FASE 8 — Resumen final al usuario
```
PAGINAS LEGALES GENERADAS

Archivos creados en /legal/:
- [lista de archivos]

SIGUIENTE PASO — integra las paginas en tu web:
1. Anade enlaces en el footer a las 5 paginas
2. Pega el codigo del banner de cookies en index.html antes de </body>
3. Incluye cookie-banner.css y cookie-banner.js en el <head> y antes del </body>
4. Pega la clausula de privacidad en tu formulario de contacto
5. Revisa las politicas generadas y ajusta si hay alguna seccion que no aplica

Si quieres que haga la integracion automatica, dime "integra las politicas
en la web" y lo hago.
```

## Resultado esperado
- Conjunto completo de paginas legales en HTML adaptadas al pais del titular.
- Banner de cookies funcional, accesible y cumple con GDPR/ePrivacy.
- Snippets listos para formulario de contacto.
- Guia clara de integracion.
- Disclaimer legal incluido al final.
- Datos reales del titular (nunca placeholders a menos que falte info).
- Fecha de actualizacion automatica.

## Tono y comunicacion
- Claro, directo, no asustar al usuario.
- Explicar el "por que" legal de cada archivo (no solo el "que").
- Si el usuario duda sobre un dato, ayudarle a entender que poner.
- Recordar la importancia de actualizar las politicas periodicamente.

## Lo que esta skill NO hace
- NO sustituye a un abogado especialista en proteccion de datos.
- NO cubre sectores regulados (salud, financiero, medicamentos, etc.).
- NO genera contratos internos (contratos de encargado de tratamiento, clausulas contractuales tipo, etc.).
- NO hace el registro de actividades de tratamiento (RAT) obligatorio para empresas mayores.
- NO gestiona la inscripcion en agencias de proteccion de datos si la actividad lo requiere.

Para estos casos, recomendar al usuario que consulte un profesional.
