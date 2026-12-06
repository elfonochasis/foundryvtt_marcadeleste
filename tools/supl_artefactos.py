"""Artefactos mágicos del Compendio de reglas (pp. 227-229)."""
import fitz, re, json, os, sys
NAMES = ["Baraja de Nébula", "Bastón de Azathoth", "Cuerno de Leviatán", "Diadema y el ojo de Penumbra", "Martillo de Moru", "Mazo de los titanes"]
def artefactos(base):
    d = fitz.open(os.path.join(base, "compendium-de-reglas.pdf")); txt = ""
    for pn in (226, 227, 228, 229): txt += "\n" + d[pn].get_text()
    txt = re.sub(r"\s+", " ", txt.replace("­", "")); txt = txt[txt.find("Artefactos mágicos"):]
    pos = [m.start() for n in NAMES for m in re.finditer(re.escape(n), txt)]; pos = sorted(set(pos))
    cuts = pos + [len(txt)]
    segs = [txt[a:b] for a, b in zip(cuts, cuts[1:])]
    out = {}
    for s in segs:
        n = next(n for n in NAMES if s.startswith(n)); body = s[len(n):].strip()
        body = re.sub(r"\s*\b2\d\d\b\s*$", "", body); body = body.split(" Capitulo 13")[0]
        body = re.sub(r"\s*\b2\d\d\s*$", "", body)
        out[n] = (out.get(n, "") + " " + body).strip()
    b = out["Baraja de Nébula"]; k = b.find("uno de los ojos de la criatura")
    if k > 0: out["Diadema y el ojo de Penumbra"] += " " + b[k:]; b = b[:k]
    b = b.replace("La siguiente tabla explica los efectos benévolos de las cartas:", "Efectos benévolos de las cartas: El mago, +2 a Inteligencia; La sacerdotisa, 1d4 deseos; La emperatriz, 100.000 mo; El emperador, un objeto mágico de hasta 50.000 mo; El sacerdote, +2 a Sabiduría; El enamorado, +2 a Carisma; El carro, +2 a Destreza; La justicia, el arma se vuelve mágica +5; El ermitaño, +2 a Constitución; La fortuna, sube un nivel; La fuerza, +2 a Fuerza. Las otras 11 cartas son malignas: el Narrador inventa sus consecuencias.")
    b = re.sub(r"Buenas Malas Carta Efecto.*$", "", b).strip(); b = re.sub(r"\s*\b2\d\d\b\s*(?=Efectos|$)", " ", b)
    out["Baraja de Nébula"] = re.sub(r"\s+", " ", b)
    return [{"name": n, "text": t, "page": 227} for n, t in out.items()]
if __name__ == "__main__":
    r = artefactos(sys.argv[1]); json.dump(r, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "suplemento_artefactos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for c in r: print(c["name"], len(c["text"]), "|", c["text"][-100:])
