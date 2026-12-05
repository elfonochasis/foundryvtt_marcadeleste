#!/usr/bin/env python3
"""Aventuras en la Marca Estelar: mutaciones, deformaciones, poderes psiónicos y biogeles (cap. 5) -> tools/data/estelar_poderes.json
Uso: python3 -I tools/estelar_poderes.py LaMarcaEstelar_web.pdf"""
import sys, re, json, os
import pymupdf as fitz

MUT = ["Alas", "Aliento de Fuego", "Amortiguador Psiónico", "Boca del Glotón", "Branquias", "Brazos Extra", "Brazos Hipertrofiados", "Brazos Telescópicos", "Cambio Corporal",
       "Caparazón", "Cola", "Cola Prensil", "Cola Vestigial", "Cuernos", "Curación Rápida", "Enanismo", "Enorme", "Escupitajo de Ácido", "Fotosíntesis Dermal", "Garras", "Gigantismo",
       "Mutante Empático", "Órganos Redundantes", "Piel Blanda", "Piel de Camaleón", "Piel de Piedra", "Piel Dura", "Piernas de Doble Articulación", "Piernas Extra", "Piernas Hipertrofiadas",
       "Pinzas", "Pústulas Malolientes", "Pústulas Venenosas", "Segundo Cerebro", "Sentido Disminuido", "Vampiro", "Visión en la Oscuridad"]
PSI = ["Amortiguación Psiónica", "Arma Psiónica", "Ataque Cerebral", "Aumentar Característica Física", "Campo de Fuerza", "Curación Acelerada", "Disipar Poderes Psiónicos", "Dormir", "Empatía",
       "Empatía Defensiva de Combate", "Empatía Ofensiva de Combate", "Empujón Mental", "Enlace Telepático", "Entender Lenguas", "Escudo Mental", "Falsa Amistad", "Forma Astral", "Imagen Reflejada",
       "Infravisión", "Invisibilidad", "Percepción Extrasensorial", "Rayo Mental", "Rayo Radiactivo", "Salto Psiónico", "Sanguijuela", "Telepatía", "Teleportación", "Telequinesis", "Visión Psiónica", "Vuelo Psiónico"]
BIO = {1: ["Curar Heridas Leves", "Purificar agua y comida", "Resistencia al frío", "Quitar el miedo", "Resistencia al fuego"],
       2: ["Animar a los muertos", "Crecimiento animal", "Curar enfermedad", "Crear comida y agua", "Curar heridas graves", "Neutralizar veneno"],
       3: ["Curar heridas críticas", "Revivir a los muertos"], 4: ["Sanar", "Restablecimiento", "Resurrección"]}
HEAD = re.compile(r"^(Alcance|Duración|Área de [Ee]fecto)\s*:\s*(.*)$")
NOISE = re.compile(r"^(MUTACIONES, PODERES PSIÓNICOS Y BIOGELES|CAPÍTULO 5º|\d{2,3})$")

def text(d, a, b):
    out = []
    for i in range(a, b + 1):
        t = d[i].get_text().replace("\xad\n", "")
        out += [l.rstrip() for l in t.split("\n") if l.strip() and not NOISE.match(l.strip())]
    return out

def split(lines, titles, start=0):
    pos = []
    for t in titles:
        for j in range(start, len(lines)):
            if re.sub(r"\s+", " ", lines[j].strip()) == t or (j + 1 < len(lines) and re.sub(r"\s+", " ", lines[j].strip() + " " + lines[j + 1].strip()) == t):
                pos.append((t, j, 2 if re.sub(r"\s+", " ", lines[j].strip()) != t else 1)); break
        else: raise SystemExit(f"no encuentro «{t}»")
    srt = sorted(pos, key=lambda x: x[1])
    ends = {t: (srt[i + 1][1] if i + 1 < len(srt) else len(lines)) for i, (t, j, w) in enumerate(srt)}
    return [(t, lines[j + w:ends[t]]) for t, j, w in pos]

def entry(name, body):
    kind, head, desc, i = "", {}, [], 0
    if body and re.match(r"^\((Mutaci|Deformaci)", body[0].strip()):
        kind = body[0].strip().strip("()"); i = 1
    while i < len(body):
        m = HEAD.match(body[i].strip())
        if not m: break
        v = m.group(2).strip()
        # valores partidos en dos líneas («Duración: Tantos minutos como el / NPP con…»)
        if (re.search(r"(como el|igual a|como|hasta|de|a|el|la|en|por|\()$", v) or v.count("(") > v.count(")")) and i + 1 < len(body) and not HEAD.match(body[i + 1].strip()):
            i += 1; v += " " + body[i].strip()
        if i + 1 < len(body) and not HEAD.match(body[i + 1].strip()) and len(body[i + 1].split()) <= 2 and body[i + 1].strip().islower(): i += 1; v += " " + body[i].strip()
        head[m.group(1).lower().replace("área de efecto", "area").replace("área de  efecto", "area").replace("area de efecto", "area")] = v; i += 1
    paras, cur = [], ""
    for l in body[i:]:
        cur += (" " if cur else "") + l.strip()
        if re.search(r"[\.\)]$", l.strip()) and len(l.strip()) < 52: paras.append(cur); cur = ""
    if cur: paras.append(cur)
    return {"name": name, "kind": kind, "alcance": head.get("alcance", ""), "duracion": head.get("duración", ""), "area": head.get("area", ""), "text": "\n".join(paras) if paras else ""}

def build(pdf):
    d = fitz.open(pdf)
    res = {}
    L = text(d, 74, 80)
    j = next(i for i, l in enumerate(L) if l.startswith("Lista de Mutaciones"))
    end = next(i for i, l in enumerate(L) if l.startswith("Poderes") and i > j)
    res["mutaciones"] = [entry(n, b) for n, b in split(L[j + 1:end], MUT)]
    L = text(d, 82, 88)
    j = next(i for i, l in enumerate(L) if l.strip().startswith("Amortiguación Psiónica"))
    end = next(i for i, l in enumerate(L) if l.strip() == "Biogel")
    res["poderes"] = [entry(n, b) for n, b in split(L[j:end], PSI)]
    L = text(d, 88, 94)
    allb = [(p, n) for p, ns in BIO.items() for n in ns]
    j = next(i for i, l in enumerate(L) if l.startswith("Lista de Biogeles"))
    # las cabeceras «Lista de Biogeles de Potencia N» se intercalan entre los títulos: se retiran
    L2 = [l for l in L[j:] if not re.match(r"^(Lista de Biogeles|de Potencia \d)", l.strip())]
    end = next((i for i, l in enumerate(L2) if l.strip().startswith("AVENTURAS Y") or l.strip() == "CAPÍTULO 6º"), len(L2))
    out = []
    for (p, n), (t, b) in zip(allb, split(L2[:end], [n for _, n in allb])):
        e = entry(n, b); e["potencia"] = p; out.append(e)
    res["biogeles"] = out
    return res

if __name__ == "__main__":
    res = build(sys.argv[1])
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "estelar_poderes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, v in res.items(): print(k, len(v))
