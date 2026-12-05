#!/usr/bin/env python3
"""Aventuras en la Marca Estelar: objetos alienígenas y tesoro (cap. 7) -> tools/data/estelar_objetos.json
Los precios salen de las tablas impresas; las descripciones, del texto del capítulo.
Uso: python3 -I tools/estelar_objetos.py LaMarcaEstelar_web.pdf"""
import sys, re, json, os, unicodedata
import pymupdf as fitz

def norm(s):
    """minúsculas sin acentos, carácter a carácter (conserva la longitud para poder recortar el texto original)"""
    return "".join(unicodedata.normalize("NFD", c)[0] for c in s).lower()

# categoría -> [(nombre, precio en créditos, clave de descripción)]
ARMAS = [("Linterna", 1000), ("Alcance Mejorado", 2000), ("Arma +1", 2500), ("Penetrante", 5000), ("Arma +2", 10000), ("Arma +3", 20000), ("Detectar Alienígena", 20000), ("Detectar Humano", 20000),
         ("Detectar Muertos vivientes", 20000), ("Defensiva", 40000), ("Arma +4", 40000), ("Arma +5", 80000), ("Vorpalina", 80000)]
ARMADURAS = [(f"Armadura +{n}", p) for n, p in zip(range(1, 6), (2000, 6000, 12000, 24000, 48000))] + [(f"Escudo +{n}", p) for n, p in zip(range(1, 6), (2000, 6000, 12000, 24000, 48000))]
BIOGELES = [(1, "Curar Heridas Leves", 150), (1, "Purificar Agua y Comida", 50), (1, "Quitar el miedo", 50), (1, "Resistencia al Frío", 100), (1, "Resistencia al Fuego", 100),
            (2, "Crecimiento Animal", 300), (2, "Curar enfermedad", 750), (2, "Curar Heridas Graves", 750), (2, "Neutralizar Veneno", 500),
            (3, "Curar Heridas Críticas", 1500), (3, "Revivir a los Muertos", 5000), (4, "Sanar", 10000), (4, "Restablecimiento", 20000), (4, "Resurrección", 25000)]
DROGAS = [("Aceite de Resistencia al Ácido", 15000), ("Aceite de Resistencia a la Electricidad", 10000), ("Aceite de Resistencia al Fuego", 15000), ("Aceite de Resistencia al Frío", 10000),
          ("Aceite de Resistencia a la Radiación", 15000), ("Aceite de Resistencia al Sonido", 10000), ("Droga de Aliento de Ácido", 30000), ("Droga de Aliento de Electricidad", 20000),
          ("Droga de Aliento de Fuego", 30000), ("Droga de Aliento de Frío", 20000), ("Droga de Aliento de Radiación", 30000), ("Droga de Aliento de Sonido", 20000),
          ("Líquido de Disminución", 5000), ("Líquido de Aceleración", 10000), ("Líquido de Velocidad", 50000)]
JOYAS = [("Acción Libre", 40000), ("Caída de Pluma", 2200), ("Caminar sobre el Agua", 2500), ("Collar de Proyectiles", 50000), ("Devolver Poderes Psiónicos", 40000), ("Gema de Protección +1", 2000),
         ("Gema de Protección +2", 8000), ("Gema de Protección +3", 18000), ("Invisibilidad", 20000), ("Joya de la Falsa Verdad", 25000), ("Joya de la Verdad", 25000), ("Joya del Escudo Psíquico", 80000),
         ("Joya de Intelecto", 5000), ("Joya de Sabiduría", 5000), ("Nadar", 2500), ("Piedra de la Buena Suerte", 10000), ("Piedras de Poder", 80000), ("Resistencia a los Elementos", 50000),
         ("Teseracto de Salto", 2500), ("Teseracto de Telequinesis", 25000)]
OBJETOS = [("Bolsa de Tíndalos", 0), ("Botas de Levitar", 7500), ("Botas de Movimiento Acelerado", 12000), ("Botas de Salto", 5000), ("Brazales +4", 32000), ("Brazales +8", 64000),
           ("Brazales de Destreza", 5000), ("Brazales de Fuerza", 5000), ("Capa Alada", 25000), ("Capa de Profundo", 10000), ("Capa de Protección +1", 10000), ("Capa de Protección +2", 30000),
           ("Capa de Protección +3", 50000), ("Cinturón de Constitución", 7000), ("Cuerda de Escalada", 4000), ("Cuerno Sónico", 20000), ("Disco Volador", 50000), ("Esfera cristalina de Dzinj", 50000),
           ("Figuritas de Invocación Alienígena", 20000), ("Gafas Alienígenas", 2000), ("Máscara de Comprender Lenguajes", 5000), ("Máscara de Disfraz", 18000),
           ("Rifle desintegrador tulsan", 40000), ("Toga de resistencia a poderes psiónicos", 50000)]
# nombre (o prefijo) -> texto con el que empieza su descripción en el capítulo; varios objetos pueden compartirla
HEAD = {"Aceite de Resistencia": "aceite de resistencia al acido", "Droga de Aliento": "droga de aliento de acido", "Gema de Protección": "gema de proteccion (+1", "Capa de Protección": "capa de proteccion",
        "Brazales +": "brazales +4", "Piedras de Poder": "piedras de poder", "Brazales de ": None}

def build(pdf):
    d = fitz.open(pdf)
    txt = ""
    for i in range(104, 114):
        t = d[i].get_text().replace("\xad\n", "")
        t = re.sub(r"\n(OBJETOS ALIENÍGENAS Y TESORO|CAPÍTULO 7º)\n", "\n", t)
        txt += " " + re.sub(r"\s*\n\s*", " ", t)
    N = norm(txt)
    allnames = [n for g in (ARMAS, DROGAS, JOYAS, OBJETOS) for n, _ in g]
    marks = []
    for n in allnames:
        key = norm(n)
        for m in re.finditer(re.escape(key) + r"[^:\.]{0,32}: ", N): marks.append((m.start(), m.end(), n))
    for k in ("gema de proteccion", "capa de proteccion", "brazales +4", "aceite de resistencia al", "droga de aliento de"):
        for m in re.finditer(re.escape(k) + r"[^:\.]{0,70}: ", N): marks.append((m.start(), m.end(), k))
    marks = sorted(set(marks))
    desc = {}
    for j, (a, b, n) in enumerate(marks):
        nxt = next((x[0] for x in marks[j + 1:] if x[0] > b), len(N))
        raw = txt[b:nxt] if len(txt) == len(N) else None
        desc.setdefault(n, (b, nxt))
    # el texto normalizado puede diferir en longitud (acentos compuestos): se recorta sobre `txt` con la misma posición si coinciden
    same = len(txt) == len(N)
    def get(n):
        for key in (n, norm(n), re.sub(r" \+\d$", "", n).lower()):
            if key in desc and same: b, e = desc[key]; return txt[b:e].strip()
        for k in ("gema de proteccion", "capa de proteccion", "brazales +4", "aceite de resistencia al", "droga de aliento de"):
            if norm(n).startswith(k.split(" +")[0]) and k in desc and same: b, e = desc[k]; return txt[b:e].strip()
        return ""
    res = {"armas": [{"name": n, "price": p, "text": get(n)} for n, p in ARMAS], "armaduras": [{"name": n, "price": p} for n, p in ARMADURAS],
           "biogeles": [{"name": n, "price": p, "potencia": pot} for pot, n, p in BIOGELES], "drogas": [{"name": n, "price": p, "text": get(n)} for n, p in DROGAS],
           "joyas": [{"name": n, "price": p, "text": get(n)} for n, p in JOYAS], "objetos": [{"name": n, "price": p, "text": get(n)} for n, p in OBJETOS], "same": same}
    return res

if __name__ == "__main__":
    res = build(sys.argv[1])
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "estelar_objetos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(res["same"], {k: len(v) for k, v in res.items() if isinstance(v, list)})
    for k in ("armas", "drogas", "joyas", "objetos"):
        print("##", k, [e["name"] for e in res[k] if not e["text"]])
