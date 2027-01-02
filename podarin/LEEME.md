# Podarín

Presentador animado de @saviasecreta: una maceta de barro con melena de hojas, bigote de hoja, botas de agua y tijeras rojas. Lleva en la cabeza el brote con la gota dorada del logo.

**Su gracia:** empieza cada vídeo con el pelo sin podar y se lo corta él mismo ("¡chas!") al decir su nombre. Es un jardinero listo, un poco mandón y con guasa andaluza. Mínimo tres chistes por vídeo, siempre pegados a un dato verdadero.

**Gestos con palabra:** en `pose`, el primer valor puede ser una fracción de la frase (0 a 1) o la palabra que dispara el gesto, por ejemplo `("chas", dict(...))`.

## Hacer un vídeo

1. Copiar `ep01_el_jefe.py` a `ep02_loquesea.py` y cambiar `GUION` (una frase por escena), `detras`, `delante` y `sonidos`.
2. Voz, una de dos:
   - Automática y natural: `python voz.py ep02_loquesea voz.wav`. Tarda 5-10 min. Siempre es la misma voz, la de `piezas/voz_podarin.wav`, inventada y con licencia para uso comercial (Qwen3-TTS, Apache 2.0). Para repetir solo alguna frase: `--solo 3,7`.
     Graba dos tomas de cada frase y se queda con la más expresiva de las que se entienden.
     El acento va en `voz="..."`, escrito como suena: "er jefe", "asúca", "arbahaca", "cabesa", "cuñao", "do hora", "má", "pa", "tó". En pantalla se escribe normal (`t="..."`), con las mismas palabras.
     La gracia: decir la primera parte con sorna y acabar indignado, con una comparación exagerada ("como un galgo a dieta"). No poner "¡!" en todo, que entonces grita plano.
   - Grabada: leer las frases en orden. Vale un audio del móvil o el vídeo exportado de CapCut.
3. Revisar: `python motor.py ep02_loquesea voz.wav hoja.png`
4. Exportar: `python motor.py ep02_loquesea voz.wav "Tema - Podarin.mp4"`

Los cortes de cada frase, la boca, los gestos y los subtítulos salen solos del audio. Si algún corte falla: `--cortes "0,2.1,5.4,...,fin"`. Volumen de la música: `--musica 0.11` (0 la quita).

Necesita: Python con `numpy`, `opencv-python-headless` y `pillow`, además de `ffmpeg`. Para la voz, `qwen-tts` y `faster-whisper` (unos 5 GB de modelos y 12 GB de memoria).

## Archivos

| Archivo | Para qué |
|---|---|
| `podarin.py` | La marioneta: `podarin(img, postura, pelo, mano_i, mano_d)` |
| `motor.py` | Voz, labios, gestos, cámara, subtítulos, sonidos y exportación |
| `voz.py` | Voz natural de Podarín: graba, comprueba que se entiende y repite lo que salga mal |
| `voz_basica.py` | Voz de reserva: rápida, pero suena robótica |
| `ep01_el_jefe.py` | Episodio 1, sirve de plantilla |
| `piezas/` | Piezas 3D ya renderizadas y decorados (`fondo_dia`, `fondo_tarde`) |
| `taller/` | Modelo 3D en Blender (`pip install bpy`). Solo para cambiar el diseño o crear objetos |

**Manos:** `abierta`, `senala`, `pulgar`, `puno`, `tij_a` (tijeras abiertas), `tij_c` (cerradas).
**Pelos:** `melena`, `redondo`, `cresta`.
**Postura:** ver `NEUTRO` en `podarin.py` (cejas, párpados, mirada, giro, manos, cámara).

## Reglas

- Solo datos verdaderos, con fuente anotada en el episodio.
- Texto en pantalla = texto de la voz.
- Nada importante por debajo de y=1650 ni en los 150 px de la derecha.
- Última frase: "Guarda este vídeo y sígueme para más cosas que no sabías."
