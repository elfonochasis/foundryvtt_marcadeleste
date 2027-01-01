# -*- coding: utf-8 -*-
"""Añade «Efectos añadidos» (system.extras) a los ataques de monstruos de src/packs.
Cada efecto sale del texto del manual de su juego (bestiario de Aventuras en la Marca del Este y Crónicas de la Marca):
la salvación, el daño extra y la duración son los que da el manual; si el manual no da un dato, el campo se deja vacío.
Es idempotente. Uso: python3 tools/aplicar_efectos.py [--seco]"""
import glob, json, os, re, sys

def E(label, save="", on="negates", damage="", type="", effect=""):
    return {"label": label, "damage": damage, "type": type, "save": save, "onSave": on if save else "", "effect": effect}

VENENO = "Salvación de veneno (categoría «Veneno o muerte»); el manual no detalla más el efecto."
M = "aventuras"; C = "cronicas"
# (juego, monstruo, patrón del nombre del ataque) -> efectos
TABLA = [
 # ---- Aventuras en la Marca del Este (Caja Roja) ----
 (M, "Aboleth", "Tentáculos", [E("Espumario", "veneno", effect="La presa sufre una agónica transformación en moho purulento (espumario).")]),
 (M, "Araña cangrejo", "Picadura", [E("Veneno", "veneno", effect=VENENO)]),
 (M, "Viuda negra", "Picadura", [E("Veneno", "veneno", effect=VENENO)]),
 (M, "Tarántula gigante", "Picadura", [E("Veneno", "veneno", effect=VENENO)]),
 (M, "Cascabel gigante", "Mordisco", [E("Veneno", "veneno", effect=VENENO)]),
 (M, "Cobra escupidora", "Mordisco|Escupitajo", [E("Veneno", "veneno", effect=VENENO)]),
 (M, "Serpiente marina", "Mordisco", [E("Veneno", "veneno", effect=VENENO)]),
 (M, "Víbora con orificios", "Mordisco", [E("Veneno", "veneno", effect=VENENO)]),
 (M, "Draco", "Aguijón", [E("Veneno", "veneno", effect="Quien falla la salvación muere en 1d6 asaltos.")]),
 (M, "Escorpión gigante", "Aguijón", [E("Veneno", "veneno", effect="Quien falla la salvación muere en 1d4 asaltos.")]),
 (M, "Medusa", "Mordedura", [E("Veneno", "veneno", effect="Quien falla la salvación muere en un turno.")]),
 (M, "Necrófago", ".*", [E("Parálisis", "paralisis", effect="Inmovilizada 2d4 asaltos, salvo que se cure mágicamente.")]),
 (M, "Necrario", ".*", [E("Parálisis", "paralisis", effect="Paralizada 2d4 asaltos; afecta incluso a los elfos.")]),
 (M, "Gusano carroñero", "Tentáculos", [E("Parálisis", "paralisis", effect="Queda paralizada y será devorada en tres asaltos si no se ataca al gusano; la salvación permite liberarse de la presa. Sin magia, la parálisis desaparece a los 2d4 turnos.")]),
 (M, "Cubo gelatinoso", "Golpetazo", [E("Parálisis", "paralisis", effect="Inmovilizada 2d4 asaltos; solo la magia la cura antes.")]),
 (M, "Fantasma", "Toque o mirada", [E("Mirada", "conjuros", effect="Quien falla la salvación contra conjuros queda paralizado 2d4 asaltos.")]),
 (M, "Liche", "Toque", [E("Parálisis", "paralisis", effect="Inmovilizada durante 1d100 días.")]),
 (M, "Cocatriz", "Picotazo", [E("Petrificación", "paralisis", effect="Quien falla la salvación queda petrificado.")]),
 (M, "Otyugh", "Tentáculos|Mordisco", [E("Fiebre de la mugre", "veneno", effect="Solo con el primer ataque con éxito: enfermedad mortal que quita 1d4 puntos de vida cada día hasta la muerte.")]),
 (M, "Momia", "Toque", [E("Enfermedad", effect="Enfermedad sin tirada de salvación: no admite curación mágica; solo Quitar maldición la elimina.")]),
 (M, "Hormiga gigante", "Mordisco", [E("Ácido fórmico", damage="1d4", type="Ácido", effect="Daño adicional de las hormigas soldado.")]),
 # ---- Crónicas de la Marca ----
 (C, "Araña pequeña", "Mordisco", [E("Veneno", "con", damage="1d2", type="Veneno", effect="Segundo asalto: 1d2 de daño y −1d2 FUE durante 1d12 horas. Se inocula en cada ataque con éxito.")]),
 (C, "Araña mediana", "Mordisco", [E("Veneno", "con", damage="1d6", type="Veneno", effect="Segundo asalto: 1d4 de daño y parálisis durante 2d6 horas. Se inocula en cada ataque con éxito.")]),
 (C, "Araña grande", "Mordisco", [E("Veneno", "con", damage="1d10", type="Veneno", effect="Segundo asalto: 1d8 de daño y parálisis durante 3d6 horas. Se inocula en cada ataque con éxito.")]),
 (C, "Ciempiés gigante", "Mordisco", [E("Veneno", "con", damage="1d4", type="Veneno", effect="Se aplica siempre que la mordedura cause daño.")]),
 (C, "Cubo gelatinoso", "Golpetazo", [E("Ácido", damage="1d6", type="Ácido", effect="Daño adicional por ácido."), E("Parálisis", "con", effect="Inmovilizada 2d4 asaltos; solo la magia la revierte antes. La engulle en el asalto siguiente y sufre 1d6 de ácido por asalto.")]),
 (C, "Cieno gris", "Golpetazo", [E("Ácido", damage="1d8", type="Ácido", effect="Mientras siga en contacto causa 1d8 por asalto y corroe armas y armaduras.")]),
 (C, "Draco", "Aguijonazo", [E("Veneno", "con", effect="Quien falla la salvación fallece en 1d6 asaltos.")]),
 (C, "Serpiente", "Mordisco", [E("Veneno", "con", damage="1d8", type="Veneno", effect="Quien falla la salvación muere 1d6 asaltos después.")]),
 (C, "Medusa", "Serpientes", [E("Veneno", "con", effect="Quien falla la salvación muere sin remedio en 1d4 minutos.")]),
 (C, "Necrófago", ".*", [E("Parálisis", "fue", effect="Inmovilizada 2d4 asaltos, salvo que se cure mágicamente.")]),
 (C, "Necrario", ".*", [E("Parálisis", "fue", effect="Paralizada 1d4 minutos.")]),
 (C, "Thoul", "Golpetazo.*", [E("Parálisis", "fue", effect="Paraliza como un necrófago.")]),
 (C, "Liche", "Toque", [E("Miedo", "car", effect="Huye durante 2d4 asaltos (el mismo efecto que su aura de miedo).")]),
]
import re

# ---- Suplementos de Aventuras (monstruo -> {posición del arma en la ficha: efectos}), leídos de cada ficha del manual ----
VENENO_SUP = [E("Veneno", "veneno", effect=VENENO)]
SUP = {
 "Abeja gigante asesina": {0: [E("Veneno mortal", "veneno", effect="Quien falla la salvación contra veneno muere en 1d4+1 asaltos.")]},
 "Acosador": {0: [E("Veneno paralizante", effect="Veneno paralizante; el manual no detalla la salvación.")]},
 "Alice, la mujer araña": {0: VENENO_SUP},
 "Anfisbaena": {0: [E("Veneno mortal", "veneno", effect="Quien sufre el mordisco debe superar una salvación para no morir al instante.")]},
 "Anubiano": {1: [E("Parálisis", "paralisis", effect="Mordedura paralizante como la del necrófago (2d4 asaltos).")]},
 "Anémona gigante": {0: [E("Parálisis", "paralisis", effect="La víctima apresada queda paralizada y es engullida; sufre 1d12 de daño por asalto.")]},
 "Aranea": {0: [E("Veneno", "veneno", effect="Puede resultar letal si se falla la salvación contra veneno.")]},
 "Araña camaleón": {0: [E("Veneno", "veneno", effect="Quien falla la salvación contra veneno muere en 1d4 horas.")]},
 "Araña de las arenas": {0: [E("Veneno", "veneno", effect="Picadura venenosa si no se supera la salvación contra veneno.")]},
 "Araña gigantesca": {0: [E("Veneno", "veneno", effect="Quien falla la salvación contra veneno cae inconsciente en 1d10 turnos.")]},
 "Athach": {3: [E("Veneno", "veneno", effect="Salvación con −4: quien falla queda indefenso 1d6 turnos.")]},
 "Basilisco mayor": {0: [E("Veneno", "veneno", effect="Garras venenosas: salvación contra veneno con +4.")], 1: [E("Veneno", "veneno", effect="Garras venenosas: salvación contra veneno con +4.")]},
 "Cildabrin": {0: [E("Pinza", "paralisis", effect="Quien falla sufre 1d6+6 de daño automático en cada asalto siguiente; puede intentar escapar de nuevo.")],
               1: [E("Veneno paralizante", "veneno", effect="Tarda 2d12 asaltos en surtir efecto y dura 2d6 horas; se supera con una salvación contra venenos.")]},
 "Dracoescorpión": {1: [E("Veneno", "veneno", effect="Paraliza de inmediato y la víctima muere en 1d4 asaltos.")]},
 "Draña": {3: [E("Veneno mortal", "veneno", effect="Mortal si se falla la salvación.")]},
 "Euríale, la encantadora de serpientes": {0: VENENO_SUP},
 "Gusano púrpura": {1: [E("Veneno", "veneno", effect="Quien falla la salvación contra venenos muere.")]},
 "Hombre escorpión": {1: VENENO_SUP},
 "Lobo mutado": {0: VENENO_SUP},
 "Naga de perdición": {0: VENENO_SUP, 1: VENENO_SUP},
 "Nalfeshnee": {2: VENENO_SUP},
 "Príncipe Demonio, Demogorgón": {1: [E("Veneno letal", "veneno", effect="El aguijón inocula un veneno letal.")]},
 "Príncipe Demonio, Orcus": {1: [E("Veneno mortal", "veneno", effect="La cola inocula un veneno mortal si se falla la salvación.")]},
 "Rana enorme": {1: [E("Veneno", "veneno", damage="1d6", type="Veneno", effect="Daño adicional del escupitajo venenoso.")]},
 "Ranas enormes": {1: [E("Veneno", "veneno", damage="1d6", type="Veneno", effect="Daño adicional del escupitajo venenoso.")]},
 "Sapo gigante": {0: [E("Veneno", damage="1d6", type="Veneno", effect="Con un crítico engulle a la víctima: 1d10 + 1d6 de veneno + 3d6 de ácido.")]},
 "Tarántula": {0: [E("Veneno", effect="No mata: espasmos musculares que incapacitan de inmediato. Quien los contemple debe superar una salvación contra conjuros o caerá en el mismo frenesí.")]},
 "Trácnido": {2: VENENO_SUP},
 "Vyacheslav, el Innombrable (liche)": {0: [E("Parálisis", "paralisis", effect="Quien falla queda paralizado durante 1d100 días.")]},
 "Vyacheslav (Liche)": {0: [E("Parálisis", "paralisis", effect="Quien falla queda paralizado durante 1d100 días.")]},
 "Jesker Xor`Adar": {0: [E("Veneno", "veneno", effect="La espada está emponzoñada con un veneno a elección del Narrador o al azar.")]},
}

def extras_para(rs, monstruo, ataque, pos=None):
    """Efectos del manual para un ataque de un monstruo (lista vacía si el manual no los da)."""
    if rs == M and pos is not None and monstruo in SUP and pos in SUP[monstruo]: return SUP[monstruo][pos]
    for r, m, pat, ex in TABLA:
        if r == rs and m == monstruo and (re.fullmatch(pat, ataque) or (pat == "Serpientes" and ataque.startswith("Serpientes"))): return ex
    return []

if __name__ == "__main__":
    seco = "--seco" in sys.argv; root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "packs")
    pend = {(r, m, a) for r, m, a, _ in TABLA if m != "Jesker Xor`Adar"} | {("sup", n) for n in SUP}; armas = 0; cambiados = set()
    for f in sorted(glob.glob(os.path.join(root, "*", "*.json"))):
        if "bestiario" not in f: continue
        sup = "suplemento" in f
        d = json.load(open(f, encoding="utf-8"))
        if d.get("type") != "npc": continue
        rs = d["system"].get("ruleset"); cambio = False
        if sup:
            armas_i = [it for it in d["items"] if it["type"] == "weapon"]
            for k, ex in SUP.get(d["name"], {}).items():
                if armas_i[k]["system"].get("extras") != ex: armas_i[k]["system"]["extras"] = ex; cambio = True; armas += 1
                pend.discard(("sup", d["name"]))
            if cambio:
                cambiados.add(d["name"])
                if not seco: json.dump(d, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            continue
        for it in d.get("items", []):
            if it.get("type") != "weapon": continue
            for r, m, pat, ex in TABLA:
                if r == rs and m == d["name"] and (re.fullmatch(pat, it["name"]) or (pat == "Serpientes" and it["name"].startswith("Serpientes"))):
                    if it["system"].get("extras") != ex: it["system"]["extras"] = ex; cambio = True; armas += 1
                    pend.discard((r, m, pat))
        if cambio:
            cambiados.add(d["name"])
            if not seco: json.dump(d, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(cambiados)} monstruos, {armas} armas con efectos")
    if pend: print("SIN ENCONTRAR:", sorted(pend))
