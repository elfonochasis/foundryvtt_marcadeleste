"""Segunda pasada sobre los módulos: usa tools/data/modulos_bloques.json (fichas con el encabezado situado por coordenadas con pdftotext -bbox-layout)
y escribe tools/data/suplemento_modulos2.json con los nombres corregidos, los PNJ sin encabezado y los PX estimados cuando el módulo no los da."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
# (página, comienzo de la ficha) -> nombre, para fichas cuyo encabezado no está justo encima
CORREGIR_PX = {"Necrófago": 25}  # el módulo imprime «2.542»
POR_PAGINA = {
 ("El altar impío", 7): ["Gil-Mar"], ("El altar impío", 8): ["Krilik, el goblin", "Gor Nal’dun", "Groom"], ("El altar impío", 9): ["M’ug", "Syrion", "Morg el Cruel"],
 ("El altar impío", 10): ["Strum Brazofuerte", "Ter’al Gon «Colmillo Rápido»"],
 ("No profanarás el sueño de los muertos", 6): [""], ("No profanarás el sueño de los muertos", 7): ["Greta, la mujer barbuda", "Sulaymân, el Magnífico"],
}
RENAME = {"Amalgama Élfica (constructo nigromántico singular)": "Amalgama élfica", "(Mor’Al-Mar, gran señor de las artes nigrománticas)": "Siervo de la Parca (Mor’Al-Mar)", "Berserker alucinado (la Bestia)": "Berserker alucinado (la Bestia)",
          "Dante (ladrón)": "Dante", "Froilán": "Froilán, el bardo", "Gaedhros": "Gaedhros, el elfo", "Fanáticos religiosos": "Fanático religioso", "Soldados regulares": "Soldado regular", "Mercenarios (1d6+2)": "Mercenario",
          "Murciélagos rabiosos (50-100)": "Murciélagos rabiosos", "Rata de cloacas (5-10)": "Rata de cloacas", "Necrófagos (2d6)": "Necrófago (No profanarás)", "Vyacheslav (Liche)": "Vyacheslav, el Innombrable (liche)",
          "Zombis": "Zombi (No profanarás)", "Perros molosos": "Perro moloso", "Matón del Culto Carmesí": "Matón del Culto Carmesí", "Secuaces del Culto Carmesí": "Secuaz del Culto Carmesí", "Ranas enormes": "Rana enorme", "Abejas gigantes": "Abeja gigante",
          "Cuerpo Astado": "Cuerpo astado", "Cuerpos fúngicos": "Cuerpo fúngico", "Fata guerrera": "Fata guerrera", "Apestados": "Apestado", "Enanos mineros": "Enano minero", "Nómadas del desierto": "Nómadas del desierto (El altar impío)", "Guardias de la Ciudadela": "Guardia de la Ciudadela"}
# fichas que el extractor no vio (no empiezan por «CA:»)
MANUAL = [("No profanarás el sueño de los muertos", "Mefisto, director del Circo de los Magníficos", "CA: 2 [17] (túnica del archimago); DG: 12 + 36; PG: 80; Mov: 9 metros; Ataque: 1 bastón (+3 ataque) / 1 espada (+2 ataque); BA: +7. Daño: 1d8/1d10+2; Salvación: M12; Moral: N/A; Alineamiento: Caótico. Inmortal: tras ser derrotado revive en el Inframundo en 1d6 semanas."),
 ("No profanarás el sueño de los muertos", "Medusa, la trapecista", "CA: 8 [11] (túnica); DG 5 + 15; PG: 35; Mov: 9 metros; Ataque: +3; Ataques: 2 (mordedura de serpiente + especial); BA: +5; Daño: 1d6 + especial; Salvación: C5; Moral: 9; Alineamiento: Caótico."),
 ("No profanarás el sueño de los muertos", "Euríale, la encantadora de serpientes", "CA: 7 [12] (túnica); DG 4 + 12; PG: 28; Mov: 9 metros; Ataque: +3; Ataques: 3 (mordeduras de serpiente) + especial; BA: +4; Daño: 1d6 + Veneno + Especial; Salvación: G4; Moral: 9; Alineamiento: Caótico."),
 ("No profanarás el sueño de los muertos", "Esteno, la fuerte", "CA: 5 [14] (cuero tachonado); DG: 4 + 12; PG: 30; Mov: 9 metros; Ataques: 1 (garrote o clava); BA: +4; Daño: 2d8+4; Salvación: G4; Moral: 10; Alineamiento: Caótico."),
 ("No profanarás el sueño de los muertos", "Sofie, la médium y vidente", "CA: 2 [17]; DG 7 + 28; PG: 60; Mov: 9 metros; Ataque +4; Ataques: 1 toque o especial; BA: +6; Daño: 1d10 + doble pérdida de energía o especial; Salvación: G7; Moral: 11; Alineamiento: Caótico."),
 ("No profanarás el sueño de los muertos", "Gabriel, el domador de osos", "CA: 2 [17] (8); DG: 6 + 3; Mov: 12 metros; Ataque: +4; Ataques: 3 (2 zarpazos, 1 mordedura) o 1 gran hacha; BA: +5; Daño: 2d4/2d4/2d8 o 1d12+4; Salvación: G6; Moral: 10; Alineamiento: Caótico."),
 ("No profanarás el sueño de los muertos", "Belladona, la contorsionista", "CA: 3 [16] (9); DG: 5; Mov: 12 metros; Ataque: 3 (2 zarpazos y 1 mordedura); BA: +4; Daño: 1d6/1d6/2d6; Salvación: G5; Moral: 9; Alineamiento: Caótico."),
 ("No profanarás el sueño de los muertos", "Gecko, el hombre-lagarto", "CA: 5 [14]; DG: 4; PG: 22; Mov: 6 metros; Ataques: 2 (1 zarpazo, 1 mordedura); BA: +3; Daño: 1d6/2d4; Salvación: G4; Moral: 8; Alineamiento: Caótico."),
 ("No profanarás el sueño de los muertos", "Alice, la mujer araña", "CA: 4 [15]; DG: 4; PG: 26; Mov: 6 metros, 12 en la tela de araña; Ataque: 1 (mordedura); BA: +3; Daño: 3d6 + veneno; Salvación: C4; Moral 8; Alineamiento: Caótico."),
 ("No profanarás el sueño de los muertos", "Ralphus, el enano", "CA: 5 [14] (cuero endurecido); DG: 4 + 8; PG: 24; Mov: 9 metros; Ataque: 1; BA: +3; Daño: 1d12; Salvación: G10; Moral: 8; Alineamiento: Caótico.")]
# PX por dados de golpe (tabla clásica de la Marca) cuando el módulo no los da
XP = {1: 10, 2: 20, 3: 35, 4: 75, 5: 175, 6: 275, 7: 450, 8: 650, 9: 900, 10: 1100, 11: 1350, 12: 1600}
def px_est(hd, bonus): 
    base = XP.get(hd, 1600 + 150 * (hd - 12)); nxt = XP.get(hd + 1, base + 150)
    return base + (nxt - base) // 4 if bonus else base
def px_of(s):
    m = re.search(r"PX\W{0,3}\s*(\d[\d.]*|veinte)", s)
    if not m: return None
    return 20 if m.group(1) == "veinte" else int(m.group(1).replace(".", "").rstrip("."))
def main():
    blq = json.load(open(os.path.join(HERE, "data", "modulos_bloques.json"), encoding="utf-8")); res = []; cont = {}
    for b in blq:
        key = (b["mod"], b["page"]); names = POR_PAGINA.get(key)
        if names is not None:
            i = cont.get(key, 0); cont[key] = i + 1; name = names[i] if i < len(names) else ""
        else: name = b["head"]
        if not name: continue
        res.append((b["mod"], RENAME.get(name, name), b["stat"]))
    res += MANUAL; out = []
    for mod, name, s in res:
        s = re.sub(r"(\w)- (\w)", r"\1\2", s).replace("Ali- neamiento", "Alineamiento")
        ca = re.match(r"CA:? ?(-?\d+)", s); dg = re.search(r"DG:?;? ?(?:(\d+)d6 ?\+ ?(\d+)|(\d+)(?: ?\+ ?(\d+))?)", s)
        if not ca or not dg: continue
        hd = int(dg.group(1) or dg.group(3)); bon = int(dg.group(4) or 0) if not dg.group(1) else 0
        pg = re.search(r"PG:? ?(\d+)|\((\d+) PG\)", s); ba = re.search(r"BA:? ?\+?(-?\d+)", s)
        if pg_ := re.search(r"PG:? ?(\d+)", s): bon = 0 if bon > 3 else bon
        px = CORREGIR_PX.get(name) or px_of(s); est = px is None
        if est: px = px_est(hd, 0 < bon <= 3)
        out.append({"mod": mod, "name": name, "stat": s, "desc": "", "ca": int(ca.group(1)), "dg": f"{hd}" + (f"+{bon}" if 0 < bon <= 3 else ""), "hd": hd, "pg": int(next(x for x in pg.groups() if x)) if pg else None,
                    "ba": int(ba.group(1)) if ba else None, "px": px, "estimado": est})
    json.dump(out, open(os.path.join(HERE, "data", "suplemento_modulos2.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(len(out), "fichas;", sum(o["estimado"] for o in out), "con PX estimados")
if __name__ == "__main__": main()
