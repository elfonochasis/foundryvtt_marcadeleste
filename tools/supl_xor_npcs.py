"""Personalidades de Xorandor (XR1, pp. 74-78): fichas con Prestigio, resistencia a la magia y listas de hechizos/poderes."""
import re, json, os
KEYS = {"Prestigio": "prestigio", "Clase de armadura": "ca", "Dados de golpe": "dg", "Movimiento": "mov", "Ataque": "atq", "Daño": "dano", "Salvación": "salv", "Moral": "moral",
        "Valor del tesoro": "tesoro", "Valor de tesoro": "tesoro", "Alineamiento": "al", "Valor PX": "px", "Resistencia a la magia": "rm", "Resistencia mágica": "rm"}
def npcs(txt):
    i = txt.find("Beltaor Ver’Han"); j = txt.find("=====PAGE 79=====", i)
    lines = [l.strip() for l in txt[i:j].split("\n")]
    lines = [l for l in lines if l and not re.fullmatch(r"\d+", l) and not l.startswith("=====")]
    out = []; cur = None
    for k, l in enumerate(lines):
        if k + 1 < len(lines) and lines[k + 1].startswith("Prestigio:") and ":" not in l:
            cur = {"name": l, "text": []}; out.append(cur); continue
        if cur is None: continue
        m = re.match(r"([A-ZÁÉÍÓÚa-záéíóúñ ]+):\s*(.*)", l)
        if m and m.group(1) in KEYS and KEYS[m.group(1)] not in cur: cur[KEYS[m.group(1)]] = m.group(2).strip(); continue
        cur["text"].append(l)
    for c in out:
        t = []; 
        for l in c["text"]:
            if t and (t[-1].endswith("-") and not t[-1].endswith(" -")): t[-1] = t[-1][:-1] + l
            else: t.append(l)
        c["text"] = "\n".join(t)
    return out
if __name__ == "__main__":
    txt = open("/tmp/sup/xr1-la-ciudad-de-xorandor.txt").read(); r = npcs(txt)
    json.dump(r, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "suplemento_xor_npcs.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for c in r: print(c["name"], c.get("dg"), c.get("ca"), c.get("px"), c.get("salv"), len(c["text"]))
