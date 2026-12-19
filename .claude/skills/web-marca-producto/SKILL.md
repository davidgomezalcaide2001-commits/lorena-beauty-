---
name: web-marca-producto
description: Usar en webs de heladerías, pastelerías, cafeterías, panaderías o cualquier negocio que vende un producto que se ve (Marejada). Estilo «marca de producto» como Kalúa Helados: producto recortado como protagonista, carrusel de sabores, cinta ondulada y buscador de locales.
---
# Web «marca de producto» (referencia: kaluahelados.com, estudiada el 19 dic 2026)

Patrones, no copiar: ni textos, ni fotos, ni código de otra web. Va encima de web-obrador-dulce / web-hosteleria-premium.

## Por qué se ve tan profesional (por orden de peso)
1. **El producto recortado, sin fondo**, como protagonista: cucurucho a sangre en la portada, bolas de helado sueltas con sus ingredientes alrededor (almendras, frutos rojos, galleta). Fondo blanco o color muy suave. Esto es el 60 % del efecto.
2. **Muy pocas decisiones repetidas en todo**: blanco, negro casi puro (#111), UN color de marca (turquesa en su caso) y colores pastel solo detrás del producto (cada sabor tiene su círculo de color).
3. **Tipografía de marca**: grotesca geométrica muy negra en MAYÚSCULAS para titulares + condensada fina para textos y etiquetas pequeñas con mucho tracking. La palabra clave del titular en cursiva y en el color de marca.
4. **Botones negros rectos** («PIDE AHORA →»), barra fina negra arriba con un dato útil (envío, nº de locales).
5. **Ritmo**: portada clara → carrusel de sabores en blanco → dos bloques a sangre con foto oscura (otros productos) → bloque gris con producto y sello → cinta ondulada → mosaico de fotos de gente real → locales → Instagram → pie negro.

## Piezas a reutilizar
- **Portada producto**: titular + 3 cifras reales grandes (sabores, locales, año) a la izquierda; producto recortado a la derecha sobre un círculo de color, con galletas/ingredientes flotando y una órbita fina.
- **Carrusel de sabores**: bolas recortadas en fila; la activa crece sobre un círculo de su color, con nombre y una línea de descripción; flechas redondas negras. En móvil, scroll-snap.
- **Sello «artesanal»** girado junto al producto, estilo tampón (solo si el dato es real).
- **Cinta ondulada (marquee en curva)**: SVG con textPath que se desplaza, palabras de marca + mini producto entre ellas.
- **Mosaico de momentos**: 4–5 fotos reales de clientes/equipo con una tarjeta blanca encima con titular y CTA.
- **Buscador de locales**: pestañas por ciudad, lista numerada a la derecha, tarjeta con foto/mapa, dirección, teléfono y «Cómo llegar».
- **Lista «más que X»**: lista numerada de otros productos; al pasar por encima cambia la foto de la izquierda.
- **Feed de Instagram** antes del pie (enlace al perfil; no incrustar si pesa).

## Fotos (lo que de verdad marca la diferencia)
- PRIMERO buscar las fotos propias del negocio en su web oficial (y redes que enlace). Si el host no está permitido, pedir que se añada a la red del entorno. Descargarlas, quitar fondo al producto con rembg (`pip install rembg[cpu]`) y usarlas como protagonistas: producto recortado sobre círculo de color, bolas/piezas reales que caen, foto a sangre en el hero y escenas con fotos reales que se funden al hacer scroll. Siempre con el crédito «Fotos: <negocio>» en el pie, solo en la propuesta de ese mismo negocio, y sin copiar sus textos (redactar de nuevo con los datos).
- Comprobar lo que muestra cada foto antes de usarla (los nombres de archivo de su web engañan) y no poner nombre de plato a una foto si no se sabe cuál es.
- Pedir al negocio 6–10 fotos de producto con el móvil, de frente, con luz de ventana y fondo liso. Recortarlas (quitar fondo) y exportar PNG/WebP con transparencia.
- Mientras no haya fotos: producto dibujado en SVG plano con los colores reales del sabor, nunca stock ni imágenes inventadas con IA presentadas como reales.

## Técnica
- GSAP para el carrusel y la cinta; IntersectionObserver para entradas; respetar reduced-motion.
- Imágenes WebP con `loading="lazy"` salvo la de portada; tamaños fijos para evitar saltos.
- Barra fija inferior en móvil (Pedir · Llamar · Llegar).

## No hacer
Copiar su paleta turquesa ni su logo, poner cifras que el negocio no tenga, carruseles automáticos rápidos, widgets de accesibilidad y cookies que tapen el producto.
