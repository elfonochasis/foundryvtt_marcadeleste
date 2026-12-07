"""Fichas con el formato «Clase de armadura: / Dados de golpe: …» (una línea por campo) de En compañía de cuervos, Incursión a la tierra del dios azul y El dios del río.
Entrada: texto de pdftotext en el directorio dado (por defecto /tmp/bb). Salida: tools/data/suplemento_modulos3.json."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = {"0f0df98e-k1-en-compania-de-cuervos": "En compañía de cuervos", "e84329ed-b5-incursion-a-la-tierra-del-dios-azul": "Incursión a la tierra del dios azul", "EL_DIOS_DEL_RIO": "El dios del río"}
ORDEN = {  # nombre de cada ficha en orden de aparición (None = relleno repetido del módulo, se omite)
 "0f0df98e-k1-en-compania-de-cuervos": ["Escolta kenku", "Bezerber", "Ascuas", "Picotorcido", "Masrahir", "Eduron, el alguacil", "Gidha", "Ropjak", "Diezpasos", "Corchea", "Penikre", "Alselmus", "Ezibel", "Shnap «Plumas Frías»", "Turgra de Ofir", "Oryx", "Capitán Balgoro", "Chimizu", "Ojos de grifo"],
 "e84329ed-b5-incursion-a-la-tierra-del-dios-azul": ["Soldado elfo espacial", "Psiónico elfo espacial", "Lobo mutado", "Ogro mutado", "Nómada mutante", "Astronauta zombi", "Robot pequeño", "Robot grande", "Limo verde", "Alienígena saltador", "Alienígena toro", "Acosador", "Flailsnail", "Sapo vampírico", "Sproutkin", "Alienígena blindado (cría)", "Alienígena blindado"],
 "EL_DIOS_DEL_RIO": [None, None, None, None, "Monstruo del lago subterráneo", "Estatua de minotauro", "Estatua de ojo tirano"]}
FIX = {"Capitán Balgoro": "CA: 6 [13]; DG: 9; PG: 68; Mov: 9 metros; Ataque: 1 con arma; BA: +4; Daño: según arma; Salvación: G9; Moral: 7; Tesoro: Ninguno; Alineamiento: Neutral; PX: 900",
       "Acosador": "CA: 5; DG: 4; PG: 20; Mov: 12 metros flotando; Ataque: aguijón; BA: +3; Daño: 2d4 + veneno paralizante; Salvación: G4; Moral: 8; Tesoro: Ninguno; Alineamiento: Neutral; PX: 125",
       "Sproutkin": "CA: 10; DG: 2; PG: 10; Mov: 10 metros; Ataque: armas improvisadas; BA: +1; Daño: 1d6-1; Salvación: G1; Moral: 6; Tesoro: Ninguno; Alineamiento: Neutral; PX: 20",
       "Alienígena blindado": "CA: -8/0; DG: 4; PG: 20; Mov: 5 metros; Ataque: 2 pinzas; BA: +3; Daño: 1d8/1d8; Salvación: G4; Moral: 6 (12 si protege a sus crías); Tesoro: Ninguno; Alineamiento: Neutral; PX: 125",
       "Estatua de ojo tirano": "CA: 3; DG: 7; Mov: 9 metros; Ataque: 1 mordisco + especial; BA: +6; Daño: 2d8 + especial; Salvación: G10; Moral: 12; Tesoro: Ninguno; Alineamiento: Caótico; PX: 800"}
EXTRA = {"Capitán Balgoro": "Ataque: 1 con arma; Daño: según arma; Salvación: G9; Moral: 7; Alineamiento: Neutral; PX: 900"}
MANUAL = [("El dios del río", "Bandido", "CA: 5 [14]; DG: 1; PG: 5; Mov: 12 metros; Ataque: 1 espada o 2 armas (arco corto y daga); BA: +0; Daño: espada 1d6, arco corto 1d6, daga 1d4; Salvación: G1; Moral: 6; Tesoro: 17 mo; Alineamiento: Neutral (caótico); PX: 10")]
POZAS = "Agitando pozas de mugre"
MANUAL += [(POZAS, "Jackalope", "CA: 6 [14]; DG: 2; PG: 9; Mov: 12 metros; Ataque: 1 astas; BA: +1; Daño: 2d4; Salvación: G1; Moral: 8; Alineamiento: Neutral"),
 (POZAS, "Gente del musgo", "CA: 6 [14]; DG: 1-1; PG: 3; Mov: 9 metros; Ataque: 1 chatarra; BA: +0; Daño: 1d6-1; Salvación: G1; Moral: 6; Alineamiento: Caótico"),
 (POZAS, "Nutria gigante", "CA: 4 [16]; DG: 5; PG: 22; Mov: 12 metros; Ataque: 1 mordida; BA: +4; Daño: 2d6; Salvación: G5; Moral: 9; Alineamiento: Neutral"),
 (POZAS, "Pantano viviente", "CA: 9 [11]; DG: 2; PG: 9; Mov: 6 metros; Ataque: 1 flagelo; BA: +1; Daño: 1d4; Salvación: E1; Moral: 8; Alineamiento: Neutral"),
 (POZAS, "Garrapata gigante", "CA: 6 [14]; DG: 1; PG: 4; Mov: 9 metros; Ataque: 1 mordida; BA: +0; Daño: 1d3 + drenaje y enfermedad; Salvación: G1; Moral: 9; Alineamiento: Neutral"),
 (POZAS, "Cosechado", "CA: 7 [13]; DG: 2; PG: 9; Mov: 9 metros; Ataque: 1 atravesar víctima; BA: +1; Daño: 0 (la víctima no puede dormir hasta que le quiten la maldición); Salvación: M2; Moral: 10; Alineamiento: Caótico"),
 (POZAS, "La Dama del Pantano", "CA: 0 [20]; DG: 14; PG: 63; Mov: 9 metros; Ataque: 1 farola; BA: +11; Daño: 1d10+3 mágico; Salvación: G15; Moral: 12; Alineamiento: Neutral"),
 (POZAS, "Pregona-muertes", "CA: 7 [13]; DG: 1; PG: 4; Mov: 9 metros; Ataque: 1 campanada; BA: +0; Daño: 0 (la víctima queda ensordecida hasta que le quiten la maldición); Salvación: G1; Moral: 12; Alineamiento: Caótico"),
 (POZAS, "Capitán del Musgo", "CA: 4 [16]; DG: 6; PG: 27; Mov: 9 metros; Ataque: 1 gran arma oxidada / 1 mordida; BA: +5; Daño: 2d6 / 1d10; Salvación: G6; Moral: 10; Alineamiento: Caótico. Se regenera 1 PG por ronda; al llegar a 0 PG se estabiliza pasadas 2d6 rondas"),
 (POZAS, "Hongoñeco", "CA: 7 [13]; DG: 1; PG: 4; Mov: 9 metros; Ataque: 1 palo puntiagudo; BA: +0; Daño: 1d4; Salvación: E0; Moral: 5; Alineamiento: Neutral"),
 (POZAS, "Botín animado", "CA: 2 [18]; DG: 2+2; PG: 11; Mov: 6 metros; Ataque: 1 manotazo / 1 cañonazo (dispara un objeto de su interior al coste de 1 PG); BA: +1; Daño: 1d4+1 / 1d6+1; Salvación: G2; Moral: 12; Alineamiento: Neutral")]
SAL = {"guerrero": "G", "mago": "M", "maga": "M", "clérigo": "C", "ladrón": "L", "mediano": "H", "elfo": "E", "explorador": "G"}
def bloque(L, i):
    out = []
    for x in L[i:i + 14]:
        x = x.strip()
        if not x and out and any(k in " ".join(out) for k in ("PX", "P.X")): break
        if x: out.append(x)
    return out
def main(src="/tmp/bb"):
    res = []
    for f, mod in SRC.items():
        L = open(os.path.join(src, f + ".txt"), encoding="utf-8").read().split("\n"); k = 0
        for i, l in enumerate(L):
            if not l.strip().startswith("Clase de armadura"): continue
            pre = [x.strip() for x in L[max(0, i - 4):i] if x.strip()]
            name = ORDEN[f][k] if k < len(ORDEN[f]) else ""; k += 1
            if not name: continue
            b = bloque(L, i); campos = []
            for x in b:
                m = re.match(r"(Clase de armadura|Dados de [Gg]olpe|Movimiento|Ataque|Daño|Salvación|Moral|Valor de[l]? tesoro|Alineamiento|Valor P\.?X\.?|PX):?\s*(.*)", x)
                if m: campos.append((m.group(1), m.group(2).strip()))
                elif campos and not re.match(r"^\d+$", x) and len(campos) < 12 and not x[0].isupper(): campos[-1] = (campos[-1][0], campos[-1][1] + " " + x)
                else: 
                    if campos and campos[-1][0] in ("Alineamiento", "Valor P.X", "Valor P.X.", "PX", "Valor PX"): break
            d = dict(campos)
            ca = re.search(r"(-?\d+)", d.get("Clase de armadura", ""))
            dg = d.get("Dados de golpe") or d.get("Dados de Golpe") or ""
            px = next((v for kk, v in campos if kk.startswith("Valor P") or kk == "PX"), "")
            pxn = re.search(r"([\d.]+)", px)
            if name in EXTRA: d.update({kk.strip(): vv.strip() for kk, vv in (x.split(": ", 1) for x in EXTRA[name].split("; "))}); campos = list(d.items())
            sal = d.get("Salvación", ""); m = re.match(r"(?:Como|como) (?:un |una )?(\w+) de nivel (\d+)", sal)
            if m: sal = f"{SAL.get(m.group(1), 'G')}{m.group(2)}"
            ata = d.get("Ataque", ""); ba = re.search(r"BA (-?\d+)", ata)
            pgm = re.search(r"\((\d+)(?: PG| puntos de golpe)?\)", dg); dgm = re.match(r"(\d+)(\+\d+)?", dg)
            if name in FIX: stat = FIX[name]; ba = re.search(r"BA: \+(\d+)", stat); pxn = re.search(r"PX: ([\d.]+)", stat); pgm = re.search(r"PG: (\d+)", stat); ca = re.search(r"CA: (-?\d+)", stat); dgm = re.search(r"DG: (\d+(?:\+\d+)?)", stat)
            else: stat = "; ".join(x for x in [f"CA: {ca.group(1) if ca else ''}", f"DG: {dgm.group(0) if dgm else dg}", f"Mov: {d.get('Movimiento', '9 metros')}", f"Ataque: {re.sub(r' ?\(BA -?\d+\)', '', ata)}", f"BA: +{ba.group(1) if ba else 0}", f"Daño: {d.get('Daño', '')}", f"Salvación: {sal}", f"Moral: {d.get('Moral', '8')}", f"Tesoro: {d.get('Valor de tesoro') or d.get('Valor del tesoro') or d.get('Tesoro') or 'Ninguno'}", f"Alineamiento: {d.get('Alineamiento', '')}", f"PX: {pxn.group(1) if pxn else ''}"])
            pxv = int(pxn.group(1).replace(".", "")) if pxn and pxn.group(1).replace(".", "") else None
            res.append({"mod": mod, "name": name, "stat": stat, "desc": "", "ca": int(ca.group(1)) if ca else None, "dg": (dgm.group(1) if name in FIX else dgm.group(0)) if dgm else "1", "pg": int(pgm.group(1)) if pgm else None, "ba": int(ba.group(1)) if ba else max(0, int(re.match(r"\d+", dgm.group(0) if dgm else "1").group()) - 1), "px": pxv, "estimado": name in FIX or pxv is None})
    XP = {1: 10, 2: 20, 3: 35, 4: 75, 5: 175, 6: 275, 7: 450, 8: 650, 9: 900, 10: 1100, 11: 1350, 12: 1600, 13: 1750, 14: 1900, 15: 2050}
    for mod, name, stat in MANUAL:
        ca = int(re.search(r"CA: (-?\d+)", stat).group(1)); dg = re.search(r"DG: (\d+)(?:([+-]\d+))?", stat); hd = int(dg.group(1)); pg = int(re.search(r"PG: (\d+)", stat).group(1)); ba = int(re.search(r"BA: \+(\d+)", stat).group(1))
        px = re.search(r"PX: ([\d.]+)", stat); est = px is None
        res.append({"mod": mod, "name": name, "stat": stat, "desc": "", "ca": ca, "dg": f"{hd}" + (dg.group(2) if dg.group(2) and dg.group(2).startswith("+") else ""), "pg": pg, "ba": ba, "px": int(px.group(1).replace(".", "")) if px else XP.get(hd, 10) , "estimado": est and mod == POZAS})
    json.dump(res, open(os.path.join(HERE, "data", "suplemento_modulos3.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(len(res))
if __name__ == "__main__": main(*sys.argv[1:])
