"""Poderes psiónicos del Manual de psiónica (PS1): disciplina, maestría/competencia, alcance, duración, área y texto."""
import re, json, os, sys
DISC = ["Psicometabólica", "Presciencia", "Psicokinética", "Telepatía", "Psicoteleportación", "Metapsiónica", "Deífica"]
ATAQUE = {"Golpe mental", "Instigación del subconsciente", "Látigo del ego", "Explosión psiónica", "Ruina psíquica"}
def powers(txt):
    txt = txt.replace("­", "")
    lines = [l.strip() for l in txt.split("\n")]
    start = next(i for i, l in enumerate(lines) if l == "Psicometabólica" and i + 3 < len(lines) and lines[i + 1] == "Maestrías")
    out = []; disc = kind = None; cur = None; buf = []
    def flush():
        if cur is not None: cur["text"] += " " + " ".join(buf)
    i = start
    while i < len(lines):
        l = lines[i]; i += 1
        if not l or re.fullmatch(r"\d+", l) or l.startswith("====="): continue
        if l in DISC and i < len(lines) and lines[i].strip() in ("Maestrías", "Competencias"): disc = l; continue
        if l in ("Maestrías", "Competencias"): kind = "Maestría" if l == "Maestrías" else "Competencia"; continue
        if l.startswith("Alcance:"):
            name = buf.pop() if buf else "?"; cost = None
            if name.startswith("Coste en PFP"): cost = name; name = buf.pop() if buf else "?"
            if buf and len(buf[-1]) < 25 and not buf[-1].endswith((".", ",", ";", ":")) and buf[-1][:1].isupper() and name[:1].islower(): name = buf.pop() + " " + name
            flush(); buf = []
            cur = {"name": name, "disc": disc, "kind": kind, "range": l[8:].strip(), "dur": "", "area": "", "text": "", "cost": cost}; out.append(cur); continue
        if cur is not None and not cur["dur"] and l.startswith("Duración:"): cur["dur"] = l[9:].strip(); continue
        if cur is not None and not cur["area"] and l.startswith("Área de efecto:"): cur["area"] = l[15:].strip(); continue
        buf.append(l)
    flush()
    for c in out:
        c["text"] = re.sub(r"\s+", " ", c["text"]).strip()
        if c["name"] == "Trance de combate":
            c["text"] = c["text"].split("Esta disciplina únicamente puede llegar a ser conocida")[0].split("Deífica")[0].strip()
            k = c["text"].find("El combate psiónico")
            if k > 0: c["text"] = c["text"][:k].strip()
        if c["cost"]: c["disc"] = "Combate psiónico"; c["kind"] = "Modo de ataque" if c["name"] in ATAQUE else "Modo de defensa"
    return out
if __name__ == "__main__":
    t = open("/tmp/sup/PS1-manual-de-psionica.txt").read()
    r = powers(t)
    for c in r: c["text"] = re.sub(r"\s+", " ", c["text"]).strip()
    json.dump(r, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "suplemento_psi.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for c in r: print(c["disc"], c["kind"], "|", c["name"], "|", c["range"], "|", c["dur"], "|", len(c["text"]))
