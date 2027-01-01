# -*- coding: utf-8 -*-
"""Añade «Efectos añadidos» (system.extras) a las armas de ataque de los monstruos ya generados en src/packs,
leyendo la nota del ataque («1d6 + veneno»). Es idempotente: no toca las armas que ya tienen efectos.
Uso: python3 tools/aplicar_efectos.py [--seco]"""
import glob, json, os, re, sys
A = "aventuras"
EFECTOS = [(r"veneno(?! paraliz)", "Veneno", "Veneno", "veneno", "con"), (r"par[aá]lisis|paraliz", "Parálisis", "", "paralisis", "con"),
           (r"fuego|llamas", "Fuego", "Fuego", "", ""), (r"[aá]cido", "Ácido", "Ácido", "", ""), (r"\bfr[ií]o|hielo", "Frío", "Frío", "", ""), (r"electricidad|rayo", "Electricidad", "Electricidad", "", "")]

def efectos_de(rs, dmg, props):
    txt = re.sub(r"<[^>]+>", "", props or "")
    rest = txt.replace(dmg, "", 1) if dmg and dmg != "0" else txt
    dice = re.findall(r"\b\d+d\d+(?:[+-]\d+)?", rest)
    out = []
    for pat, label, typ, s_osr, s_d20 in EFECTOS:
        if not re.search(pat, txt, re.I): continue
        save = s_osr if rs == A else s_d20
        out.append({"label": label, "damage": "", "type": typ, "save": save, "onSave": "negates" if save else "", "effect": ""})
    if out and dice: out[0]["damage"] = dice[0]
    return out

if __name__ == "__main__":
    seco = "--seco" in sys.argv; root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "packs")
    armas = monstruos = 0
    for f in sorted(glob.glob(os.path.join(root, "*", "*.json"))):
        if "estelar" in f: continue                       # los ataques de Estelar no traen efectos en el manual
        d = json.load(open(f, encoding="utf-8"))
        if d.get("type") != "npc": continue
        rs = d["system"].get("ruleset"); cambio = False
        for it in d.get("items", []):
            if it.get("type") != "weapon" or it["system"].get("extras"): continue
            ex = efectos_de(rs, it["system"].get("damage", ""), it["system"].get("properties", ""))
            if ex: it["system"]["extras"] = ex; armas += 1; cambio = True
        if cambio:
            monstruos += 1
            if not seco: json.dump(d, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{monstruos} monstruos, {armas} armas con efectos")
