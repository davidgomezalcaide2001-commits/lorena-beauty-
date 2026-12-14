#!/usr/bin/env python3
# Genera tools/rediseno/bar-de-lorena.html con la carta real del bar (sacada de su web actual).
import html, pathlib
R = pathlib.Path(__file__).resolve().parents[2]
E = html.escape

BEB = ("Bebidas", "Cerveza bien fría y vino de la tierra.", ["Bebida", "Precio"], [
    ("Cervezas", [("Caña Alhambra", "", "1,80 €"), ("Copa Alhambra", "", "2,50 €"), ("Alhambra Especial 33 cl", "", "2,20 €"), ("Alhambra Sin 33 cl", "", "2,20 €"), ("Alhambra Radler 33 cl", "", "2,20 €"), ("Alhambra Verde 33 cl", "", "3,00 €"), ("Cruzcampo lata", "", "1,80 €")]),
    ("Vinos", [("Copa de vino blanco", "", "2,50 €"), ("Copa de vino tinto", "", "2,50 €"), ("Vino Cobos", "", "1,30 €"), ("Vino dulce", "", "1,60 €"), ("Tinto de verano", "", "3,50 €")]),
    ("Refrescos y agua", [("Refresco", "", "2,00 €"), ("Agua tónica", "", "2,20 €"), ("Zumo de piña o melocotón", "", "1,90 €"), ("Batido de chocolate", "", "2,00 €"), ("Agua", "", "1,00 €"), ("Agua con gas", "", "2,50 €")]),
    ("Café y copas", [("Pintado", "", "1,60 €"), ("Licores", "", "3,50 €"), ("Combinado", "", "5,00 €")])])
NINOS = ("Para los niños", "Con patatas fritas.", ["Plato", "Precio"], [("", [("Nuggets con patatas", "", "6,50 €"), ("Filete de pollo empanado con patatas", "", "6,50 €"), ("Croquetas de pollo con patatas", "", "6,50 €")])])

IMG = {"Patatas bravas": "b-bravas", "Croquetas de cocido": "b-croquetas", "Croquetas de jamón": "b-croquetas", "Ensaladilla rusa": "f-ensaladilla",
       "Callos": "sig-callos", "Tarta de queso y pistacho": "f-pistacho", "Tarta de queso y Lotus": "b-lotus", "Tarta de queso": "sig-pistacho",
       "Secreto a la pizza": "b-filete", "Lotus": "b-lotus"}

def two(rows):  # filas con dos precios
    return [(n, s, a, b) for n, s, a, b in rows]

M = [
 ("manana", "Desayunos y meriendas", "Bocadillos, café, gofres y tartas", [
   ("Bocadillos", "Tostados en pan pitufo o viena.", ["Bocadillo", "Pitufo", "Viena"], [("", two([
     ("Aceite", "", "1,70 €", "2,60 €"), ("Aceite y ajo", "", "1,80 €", "2,70 €"), ("Aceite y tomate", "", "2,00 €", "2,80 €"), ("Mantequilla", "", "1,80 €", "2,70 €"),
     ("Mantequilla y mermelada", "", "2,20 €", "2,90 €"), ("Sobrasada", "", "2,10 €", "2,90 €"), ("Zurrapa", "", "2,10 €", "2,90 €"), ("Paté", "", "2,10 €", "2,90 €"),
     ("York", "", "2,20 €", "3,10 €"), ("Mixto", "", "2,50 €", "3,50 €"), ("Serrano", "", "2,60 €", "3,60 €"), ("Catalana", "", "2,80 €", "4,00 €"),
     ("Bacon y queso", "", "2,70 €", "3,70 €"), ("Atún y tomate", "", "3,00 €", "4,00 €"), ("Manchego", "", "2,70 €", "3,80 €"), ("Tortilla francesa", "", "3,00 €", "4,20 €"),
     ("Lomo en manteca", "", "3,50 €", "4,50 €"), ("Mixto completo", "", "3,00 €", "4,50 €"), ("Bacon y queso completo", "", "3,20 €", "4,70 €")]))]),
   ("Croissants, gofres y crepes", "Para el desayuno o la merienda.", ["Plato", "Precio"], [
     ("Croissants", [("Croissant", "", "2,00 €"), ("Croissant mixto", "", "3,50 €"), ("Croissant con mantequilla y mermelada", "", "3,10 €"), ("Croissant de chocolate", "", "2,20 €")]),
     ("Gofres y crepes", [("Nocilla", "", "4,50 €"), ("Kinder", "", "4,50 €"), ("Lotus", "", "4,50 €"), ("Chocolate blanco", "", "4,50 €"), ("Dulce de leche", "", "4,50 €"), ("Fresa", "", "4,50 €"), ("Crep de jamón y queso", "", "5,00 €"), ("Extra de nata", "", "0,30 €"), ("Extra de helado", "Vainilla o chocolate", "1,00 €")])]),
   ("Café y bebidas", "Recién hecho, como te guste.", ["Bebida", "Pequeño", "Doble"], [("", two([
     ("Espresso", "", "1,50 €", "1,60 €"), ("Solo", "", "1,50 €", "1,60 €"), ("Americano", "", "–", "1,60 €"), ("Café con leche", "", "1,50 €", "1,60 €"), ("Capuchino", "", "–", "2,70 €"),
     ("Carajillo", "", "1,90 €", "2,20 €"), ("Bombón", "", "1,90 €", "2,20 €"), ("Chocolate", "", "–", "2,10 €"), ("Cola Cao", "", "–", "1,80 €"), ("Zumo de naranja", "", "–", "3,00 €"),
     ("Vaso de leche", "", "–", "1,60 €"), ("Zumo de piña o melocotón", "", "–", "1,90 €"), ("Batido de chocolate", "", "–", "2,00 €"), ("Con hielo", "", "0,20 €", "0,20 €")]))]),
   ("Infusiones y cafés especiales", "Para tomar con calma.", ["Bebida", "Precio"], [
     ("Infusiones", [("Manzanilla", "", "1,50 €"), ("Tila", "", "1,50 €"), ("Poleo menta", "", "1,50 €"), ("Té verde", "", "1,80 €"), ("Té negro", "", "1,50 €"), ("Té rojo", "", "1,80 €"), ("Rooibos", "", "1,80 €"), ("Extra de leche", "", "0,30 €"), ("Extra de canela", "", "0,20 €")]),
     ("Cafés especiales", [("Café irlandés", "Con whisky y nata", "4,00 €"), ("Café vienés", "Con nata y cacao", "3,70 €"), ("Capuchino con nata montada", "", "3,70 €")])]),
   ("Tartas y dulces caseros", "Caseros, de la vitrina. Encárgalos con 24 h de antelación.", ["Dulce", "Precio"], [("", [
     ("Tarta de queso", "", "5,50 €"), ("Tarta de queso y pistacho", "", "5,50 €"), ("Tarta de queso y Lotus", "", "5,50 €"), ("Tarta de chocolate", "", "5,50 €"), ("Lemon pie", "", "5,50 €"), ("Tarta de zanahoria", "", "5,50 €"), ("Alfajor de maicena", "", "2,50 €"), ("Tartaleta", "", "3,00 €")])]),
 ]),
 ("mediodia", "Almuerzos", "Tapas, cuchara y platos de la casa", [
   ("Tapas y raciones", "Para picar y compartir en la mesa.", ["Plato", "Tapa", "Ración"], [("", two([
     ("Ensaladilla rusa", "Con atún", "3,00 €", "6,00 €"), ("Salchichas encebolladas", "", "3,00 €", "7,00 €"), ("Empanadilla de carne", "", "3,00 €", "–"), ("Magro con tomate", "", "3,00 €", "7,00 €"),
     ("Habas con jamón", "", "3,00 €", "7,00 €"), ("Gambas al pil-pil", "", "5,00 €", "10,00 €"), ("Patatas bravas", "", "3,00 €", "6,00 €"), ("Croquetas de cocido", "", "–", "7,00 €"),
     ("Croquetas de jamón", "", "–", "7,50 €"), ("Patatas fritas", "", "–", "4,90 €"), ("Paella", "Pregunta si hay hoy", "3,00 €", "8,50 €"), ("Lentejas", "", "3,00 €", "8,50 €"), ("Callos", "", "3,00 €", "8,50 €")]))]),
   ("Platos combinados", "Un plato completo para comer.", ["Plato", "Precio"], [("", [("Lomo, patatas y ensalada", "", "8,50 €"), ("Pollo, patatas y ensalada", "", "8,50 €"), ("Pollo empanado, patatas y ensalada", "", "8,50 €"), ("Huevos rotos con jamón serrano", "", "8,50 €")])]),
   ("Ensaladas", "Frescas, para empezar o para compartir.", ["Plato", "Precio"], [("", [("Ensalada mixta", "", "7,00 €"), ("Tomate picado", "", "6,00 €"), ("Tomate picado y atún", "", "7,90 €"), ("Ensalada de la casa", "", "9,50 €"), ("Ensalada con queso de cabra", "", "9,50 €")])]),
   ("Especialidades", "Los platos de la casa.", ["Plato", "Precio"], [("", [("Solomillo en salsa con papas", "", "9,50 €"), ("Pollo al horno con guarnición", "", "9,50 €"), ("Canelones de verdura y carne", "", "9,50 €"), ("Wok de langostinos", "", "9,50 €"), ("Secreto a la pizza", "", "9,50 €"), ("Lomo en manteca", "", "8,50 €"), ("Gambones al ajillo", "", "13,90 €"), ("Carrillada al vino tinto", "", "13,90 €")])]),
   ("Fin de semana", "Solo sábados y domingos a mediodía.", ["Plato", "Precio"], [
     ("Cuchara y de la tierra", [("Migas", "", "8,50 €"), ("Callos", "", "8,50 €"), ("Gazpachuelo", "", "8,00 €"), ("Coles", "", "8,50 €"), ("Caracoles", "", "8,00 €"), ("Ensalada de la casa", "", "9,50 €")]),
     ("Pescados", [("Jibia en salsa rosada", "", "10,50 €"), ("Boquerones fritos", "", "9,00 €")]),
     ("Carnes", [("Albóndigas en salsa de almendras", "", "9,50 €"), ("Solomillo en salsa", "", "10,50 €"), ("Milanesa de ternera a la napolitana", "", "19,50 €"), ("Cachopo", "", "24,00 €"), ("Secreto a la pizza", "", "9,50 €"), ("Canelones de verduras y carne", "", "9,50 €")])]),
   NINOS,
   ("Postres", "Caseros. Pregunta por las tartas caseras que hay hoy.", ["Postre", "Precio"], [("", [("Tarta de queso", "Pregunta por las del día", "5,50 €"), ("Brownie con chocolate y helado", "", "6,90 €"), ("Coulant de chocolate", "", "6,90 €"), ("Panqueque de dulce de leche", "", "6,90 €")])]),
   BEB,
 ]),
 ("noche", "Cenas", "Camperos, pizzas y para compartir", [
   ("Para compartir", "Para el centro de la mesa.", ["Plato", "Precio"], [("", [("Patatas fritas", "", "4,90 €"), ("Patatas con queso y bacon", "", "6,90 €"), ("Patatas kebab", "Con queso y salsa de yogur", "6,90 €"), ("Patatas bravas", "", "6,00 €"), ("Fingers de queso", "", "8,90 €"), ("Croquetas de pollo", "", "7,00 €"), ("Croquetas de jamón", "", "7,50 €")])]),
   ("Camperos", "El pan campero de toda la vida, bien relleno.", ["Plato", "Precio"], [("", [("Pollo", "Alioli, tomate, lechuga y queso", "6,90 €"), ("Lomo", "Queso, alioli, tomate y lechuga", "6,90 €"), ("Kebab", "Salsa de yogur, queso, lechuga y tomate", "6,90 €"), ("Atún", "Mayonesa, tomate, lechuga y queso", "6,90 €"), ("Serranito", "Jamón serrano, lomo, pimiento frito y alioli", "6,90 €"), ("Mixto", "Jamón york, queso, tomate, lechuga y mayonesa", "5,90 €"), ("Lo de Lorena", "Kebab, bacon, queso, huevo, cebolla caramelizada y salsa de yogur", "8,90 €")])]),
   ("Pizzas", "O ármala a tu gusto: 0,50 € por cada ingrediente.", ["Pizza", "Precio"], [("", [("Margarita", "", "8,00 €"), ("Jamón york y champiñón", "", "8,50 €"), ("Barbacoa", "Bacon y salsa barbacoa", "8,50 €"), ("Atún y cebolla", "", "8,50 €"), ("Kebab", "Con salsa de yogur y cebolla", "9,50 €"), ("4 quesos", "", "9,50 €"), ("Argentina", "Jamón, pimiento rojo y aceitunas", "9,50 €"), ("Hawaiana", "Jamón y piña", "9,50 €"), ("Marinera", "Atún, mejillones y gambas", "10,50 €")])]),
   NINOS, BEB,
 ]),
]

def sec(sid, title, sub, cols, groups):
    two_col = len(cols) == 3
    h = f'<details class="sec" {"open" if sid.endswith("-0") else ""}><summary><span class="st">{E(title)}</span><span class="ss">{E(sub)}</span><i aria-hidden="true"></i></summary><div class="sb">'
    if two_col: h += '<div class="thd">' + ''.join(f'<span>{E(c)}</span>' for c in cols) + '</div>'
    for g, rows in groups:
        if g: h += f'<h4>{E(g)}</h4>'
        h += '<ul class="rows' + (' rows--2' if two_col else '') + '">'
        for r in rows:
            n, s = r[0], r[1]
            p = ''.join(f'<b>{E(x)}</b>' for x in r[2:])
            im = IMG.get(n)
            h += f'<li{f" data-img={chr(34)}{im}{chr(34)}" if im else ""}><span class="n">{E(n)}{f"<small>{E(s)}</small>" if s else ""}</span>{p}</li>'
        h += '</ul>'
    return h + '</div></details>'

tabs, panels = '', ''
for i, (mid, name, sub, secs) in enumerate(M):
    tabs += f'<button role="tab" id="t-{mid}" aria-controls="p-{mid}" aria-selected="{"true" if i == 0 else "false"}" data-m="{mid}"><span class="tn">{E(name)}</span><span class="tsub">{E(sub)}</span></button>'
    panels += f'<div role="tabpanel" id="p-{mid}" aria-labelledby="t-{mid}" {"" if i == 0 else "hidden"}>' + ''.join(sec(f'{mid}-{j}', *s) for j, s in enumerate(secs)) + '</div>'

tpl = (R / 'tools/rediseno/bar-de-lorena.tpl.html').read_text()
(R / 'tools/rediseno/bar-de-lorena.html').write_text(tpl.replace('<!--CARTA-TABS-->', tabs).replace('<!--CARTA-PANELS-->', panels))
print('ok', len(tabs) + len(panels))
