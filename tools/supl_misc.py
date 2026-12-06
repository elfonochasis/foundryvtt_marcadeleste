"""Miscelánea de reglas del Compendio: tablas d20 de objetos, pociones, pergaminos, gemas, armas especiales y Fantasma mejorado."""
import re, json, os
def clean(s): return re.sub(r"\s+", " ", s).strip()
def chunks(seg, n):
    lines = [l.strip() for l in seg.split("\n") if l.strip()]
    out = {}; cur = None; exp = 1
    for l in lines:
        m = re.match(r"^(\d+)\s*[.)]?\s*(.*)$", l)
        if m and int(m.group(1)) == exp and exp <= n:
            cur = exp; out[cur] = m.group(2); exp += 1; continue
        if cur: out[cur] += " " + l
    return [clean(out[i]) for i in sorted(out)]
def between(t, a, b):
    i = t.find(a); j = t.find(b, i + len(a)) if b else len(t)
    return t[i + len(a):j]
def tablas(t):
    S = [("Pociones (Miscelánea)", "Lista de 20 Pociones (d20)", "Pergaminos:", 20, "Poción al azar. Cada entrada incluye su efecto principal."),
         ("Protección detallada: pergaminos (Miscelánea)", "Detallados (1d10)", "=====PAGE 3=====", 10, "Pergamino de protección al azar."),
         ("Objetos varios: vestimentas y protección", "1. Vestimentas y Protección", "2. Instrumentos y", 20, "Objeto mágico vario al azar (categoría de vestimentas)."),
         ("Objetos varios: instrumentos y herramientas", "2. Instrumentos y", "3. Contenedores y", 20, "Objeto mágico vario al azar (categoría de instrumentos)."),
         ("Objetos varios: contenedores y objetos raros", "3. Contenedores y", "=====PAGE 4=====", 20, "Objeto mágico vario al azar (categoría de contenedores y objetos raros)."),
         ("Objetos varios: joyería y reliquias", "4. Joyería y Reliquias (1d20)", "Armas y Armaduras", 20, "Objeto mágico vario al azar (categoría de joyería y reliquias)."),
         ("Armas y armaduras mágicas (Miscelánea)", "d20\nObjeto\nEfecto\nEspecial", "Notas de Reglas", 20, "Armadura o escudo mágico al azar."),
         ("Armas mágicas (Miscelánea)", "d20\nArma\nBonificador y Efecto Especial", "Modificadores Rápidos", 20, "Arma mágica al azar.")]
    out = []
    for name, a, b, n, d in S:
        seg = between(t, a, b)
        rows = chunks(seg, n)
        if len(rows) != n: print("AVISO", name, len(rows)); 
        out.append({"name": name, "formula": f"1d{n}", "desc": d, "rows": [[i + 1, i + 1, r] for i, r in enumerate(rows)]})
    out.append({"name": "Gemas y joyas: valor rápido (Miscelánea)", "formula": "1d100", "desc": "Valor de un objeto valioso al azar.",
        "rows": [[1, 20, "10 po (gemas semipreciosas)"], [21, 45, "50 po (lapislázuli, ágata)"], [46, 75, "100 po (ámbar, amatista)"], [76, 95, "500 po (perla, topacio)"], [96, 100, "1.000 po (diamante, rubí)"]]})
    out.append({"name": "Categoría de objeto mágico (Miscelánea)", "formula": "1d100", "desc": "Tipo de objeto mágico hallado en un tesoro por nivel.",
        "rows": [[1, 20, "Pociones"], [21, 35, "Pergaminos"], [36, 45, "Varitas, bastones y varas"], [46, 55, "Anillos"], [56, 80, "Armas y armaduras"], [81, 100, "Objetos varios"]]})
    return out
ESPECIALES = [
 ("La Justiciera", "Espada larga o mandoble, arma definitiva del paladín; en manos de cualquier otra clase es solo una espada +1. Bonificador +2 al ataque y al daño, +5 si la empuña un paladín. Aura de 3 metros con resistencia mágica del 50 % (o +5 a las salvaciones contra magia). El paladín puede usar Disipar magia a voluntad con nivel de lanzador igual a su nivel."),
 ("Hoja vorpal", "Espada larga o mandoble de hoja inquietante. +3 al ataque y al daño. Decapita con el dado natural: 17-20 contra enemigos de tamaño humano o menor, 19-20 contra mayores que un humano y 20 natural contra gigantescos (dragones, gigantes); la decapitación causa la muerte instantánea."),
 ("Maza de disrupción", "Maza de armas a una mano, +1 al ataque y al daño (daño 1d6+1), +3 contra no muertos. Todo no muerto golpeado debe superar una salvación contra muerte o es destruido en el acto; si la supera, recibe el daño normal. No afecta a criaturas vivas, constructos ni elementales (para ellos es una maza +1). Recomendada para niveles 7+, ideal para clérigos y paladines."),
]
REGLAS = [
 ("Clases semihumanas (opcional)", "Elfo: explorador, clérigo, guerrero, ladrón y mago. Elfo oscuro: clérigo, asesino, ladrón, guerrero y mago. Semielfo: explorador, druida, bardo, clérigo, ladrón, guerrero y mago. Semiorco: clérigo, asesino y ladrón. Halfling: ladrón, explorador y clérigo. Gnomo: clérigo, ladrón, guerrero y mago. Enano: clérigo, guerrero y ladrón. Estas clases no obtienen los ataques extra de su clase natural por altos PX."),
 ("Exceder los límites de nivel (opcional)", "Los semihumanos con puntuaciones primarias muy altas superan el nivel máximo racial. Con varios requisitos primarios se usa el más bajo. Niveles adicionales: 14-15 de puntuación, +1; 16-17, +2; 18, +3. Ejemplo: un semielfo ladrón (máximo 15) con Destreza 17 puede llegar a nivel 17."),
 ("Envejecimiento (opcional)", "Edad base y variable (edad de inicio) / expectativa máxima. Gnomo: 60 + 3d12 / 200 + 3d100. Humano: 15 + 1d4 / 95 + 2d12. Semielfo: 15 + 1d6 / 125 + 3d20. Enano: 40 + 5d6 / 175 + 2d100. Elfo: 100 + 5d6 / 750 + 2d100. Halfling: 20 + 3d4 / 190 + 2d20."),
 ("Tesoro por nivel (opcional)", "Probabilidad de monedas / cantidad en piezas de oro / gemas u objetos de valor / objetos mágicos. Nivel 1: 25 % / 1d6×10 / 5 % (1d4) / 2 % (1). Nivel 2-3: 30 % / 1d12×10 / 10 % (1d4) / 5 % (1). Nivel 4-5: 40 % / 1d6×100 / 15 % (1d6) / 10 % (1d2). Nivel 6-7: 50 % / 1d12×100 / 20 % (1d8) / 15 % (1d3). Nivel 8-9: 60 % / 1d6×1.000 / 25 % (1d10) / 20 % (1d4). Nivel 10+: 70 % / 1d12×1.000 / 30 % (1d12) / 25 % (1d6)."),
 ("Maestría en armas resumida (opcional)", "Armas cuerpo a cuerpo: No entrenado −4 al ataque; Básico +0/+0; Experto +2/+2 (mejora la CA contra oponentes específicos); Maestro +4/+4 (puede desarmar o realizar ataques especiales); Gran maestro +6/+6 (más ataques por asalto o más dado de daño). Proyectiles: Básico +0/+0; Experto +2/+1 (el blanco actúa el último en el siguiente asalto); Maestro +3/+2 (el blanco salva contra parálisis o pierde su próximo ataque); Gran maestro +5/+3 (doble dado de daño). La red y las armas atrapadoras mantienen su propia tabla."),
]
FANTASMA = {"name": "Fantasma mejorado", "ca": "-2", "dg": "14", "mov": "27 metros", "atq": "1 toque / 1 mirada", "dano": "parálisis + especial", "salv": "G7", "moral": "10", "tesoro": "32.000 mo", "al": "Cualquiera", "px": "5.500",
    "text": "Además de las cualidades del fantasma del manual, cada golpe envejece a la víctima 1d4 × 10 años. Los elfos ignoran los primeros 200 años de envejecimiento, los enanos los primeros 50 y los halflings los primeros 20. Cada 10 años de envejecimiento hacen perder 1 punto de Constitución, de forma permanente y acumulativa. Un deseo restaura solo un punto perdido; el envejecimiento se contrarresta solo con una poción de envejecimiento o un deseo. Si la Constitución llega a 0, la víctima muere definitivamente."}
if __name__ == "__main__":
    t = re.sub(r"[ \t]+\n", "\n", open("/tmp/sup/Miscelanea_de_compendio_de_reglas.txt").read()); r = tablas(t)
    json.dump({"tablas": r, "especiales": ESPECIALES, "reglas": REGLAS, "fantasma": FANTASMA}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "suplemento_misc.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for x in r: print(x["name"], len(x["rows"]), x["rows"][0][2][:50], "|", x["rows"][-1][2][:60])
