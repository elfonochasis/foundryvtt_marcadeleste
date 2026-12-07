"""Clase Armónico de Hueso y tablas aleatorias de «Agitando pozas de mugre» (Pozasdemugre)."""
FUENTE = "Agitando pozas de mugre (anexos)"
MUT = ["Tienes un tercer brazo.", "Tienes antenas receptoras y ojos compuestos.", "Tienes las costillas articuladas y las puedes mover a voluntad.", "Tus articulaciones rotan por completo.",
       "Dentro de tu boca hay tres lenguas retráctiles y prensiles.", "Tienes otra cara en la mejilla (puedes conversar con ella o cantar a dos voces)."]
OBJ = ["5 monedas de oro.", "Un tique para el tranvía.", "Una hoja con unos huevos extraños en el anverso.", "Una lista de la compra.", "Un rollo de tela que contiene una pequeña colección de anzuelos.",
       "Una flor seca conservada entre dos pequeñas planchas de cristal.", "Una botella de cristal con agua del pantano.", "Un saquito bien lleno de botones.", "Una pluma de escribir de gran artesanía.", "10 monedas de oro.",
       "Dos pociones (1-2: Resistencia al ácido, 3-4: Curación [1d4], 5-6: Invisibilidad).", "Un hacha de leña con el cabezal suelto.", "Un pañuelo de vestir que está un poco sucio, pero que se puede lavar.",
       "Un tarro con un puñado de cascarones de insecto.", "Una pieza de cubertería de plata.", "Un par de sandalias para andar por el barro.",
       "Un pequeño vial con sangre (si se consume, la persona contraerá vampirismo y entrará en contacto con su sire al instante).",
       "Un arma de la conveniencia de quien la encuentre. Está oxidada y no tardará en romperse, pero hasta entonces provoca +1d4 de daño.", "Un pergamino con un hechizo de mago de un solo uso.", "Tira dos veces e ignora este resultado."]
NOM = ["Clima", "Rotulina", "Rodaja", "Cuento", "Tiko", "Leko", "Occipitán", "Yunque", "Dako", "Lechuga"]
CIU = [(1, 2, "Zelislava Morozoff / Bohumer Antokolskiy"), (3, 4, "Elka Kraykowski / Zrinoslav Bondar"), (5, 6, "Grozdana Kondratienko / Lyuben Podolan"), (7, 8, "Mirna Czjzek / Cescimer Maslovaric"), (9, 10, "Ljupka Stamenkovikj / Jaroslaw Markovic")]
RASGOS = [("Armonía de lo lúgubre", "Puede hacer destacar la belleza de cualquier cosa en cualquier situación, por horrible que sea el sujeto de sus armonías.", 1),
          ("Susurros de la muerte", "Mediante una tirada de SAB o INT con la dificultad que imponga el Narrador, conoce las desgracias más recientes o importantes de la zona (y sus causas, si el Narrador lo considera).", 1),
          ("Asustar persona o monstruo", "Una vez al día inspira temor en otra persona o monstruo, que decide no acercarse a él mientras dure el efecto (no cambia su conducta hacia el resto del grupo). Dos veces al día a nivel 3, cuatro a nivel 6 y seis a nivel 9.", 1),
          ("Lengua lúgubre", "Lee y entiende las lenguas de los distintos no muertos y de las civilizaciones desaparecidas de las que haya constancia; puede interpelar de forma sencilla a los cadáveres que encuentre.", 1),
          ("Usar pergaminos de magia", "Puede usar pergaminos de las distintas escuelas de magia con una tirada de 1d20 sin modificador y con una dificultad impuesta por el Narrador. Un fallo hace polvo el pergamino e interrumpe el descanso de los cadáveres y no muertos de la zona.", 1)]
def build(g):
    add, A, req, prog0, p, tbl = g["add"], g["A"], g["req"], g["prog0"], g["p"], g["_tbl"]
    S = "aventuras-suplemento-"; base = {d["name"]: d["system"]["progression"] for d in g["packs"]["aventuras-clases"]}
    mago, ladron = base["Mago"], base["Ladrón"]; pr = prog0()
    for r, m, l in zip(pr, mago, ladron):
        r["xp"], r["saves"] = m["xp"], m["saves"]; r["ba"], r["thac0"] = l["ba"], l["thac0"]
    desc = ("<p><b>Requisito:</b> CAR 9. <b>Dado de golpe:</b> 1d6. Sube de nivel y tira las salvaciones como un mago; ataca como un ladrón y tiene sus restricciones de armadura y equipo. "
            "Artista típico del pueblo de Pozasdemugre: junta lo lúgubre y lo bello del pantano en una armonía de ritmo hipnótico y relajante, cuyas melodías trascienden lo mortal y deleitan a quienes, incluso muertos, moran a su alrededor. Una suerte de bardo que no encandila a los vivos.</p>"
            "<p>Al crearlo, el personaje se ha expuesto a las influencias del pantano: tira 1d6 en la tabla «Mutaciones del pantano».</p>")
    feats = [{"name": n, "description": p(t), "level": lv} for n, t, lv in RASGOS]
    for n, t, lv in RASGOS:
        add(S + "rasgos", A, "feature", f"{n} (Armónico de hueso)", {"description": p(t), "source": "Clase: Armónico de hueso", "level": lv}, seed=f"{S}rasgos:Armonico:{n}")
    add(S + "clases", A, "class", "Armónico de hueso", {"description": desc + f"<p><em>Fuente: {FUENTE}.</em></p>", "hitDie": 6, "primaryAbility": "car", "requirements": req(car=9), "casting": "", "armorText": "Como el ladrón", "weaponText": "Como el ladrón",
        "alignmentText": "", "xpIncrement": 0, "maxLevel": 0, "hpFixedFrom": 0, "hpFixed": 0, "progression": pr, "secondary": False, "features": feats})
    tbl(S + "tablas", "aventuras", "Mutaciones del pantano (Pozasdemugre)", "1d6", "Mutación del Armónico de hueso por la influencia del pantano.", [(i + 1, i + 1, t) for i, t in enumerate(MUT)])
    tbl(S + "tablas", "aventuras", "Objetos hallados en el pantano (Pozasdemugre)", "1d20", "«Rebusco por la zona o los cuerpos».", [(i + 1, i + 1, t) for i, t in enumerate(OBJ)])
    tbl(S + "tablas", "aventuras", "Nombres de las gentes de Pozasdemugre", "1d10", "Nombres para las gentes de Pozasdemugre y las Gentes del Musgo.", [(i + 1, i + 1, t) for i, t in enumerate(NOM)])
    tbl(S + "tablas", "aventuras", "Nombres de la antigua ciudad (Pozasdemugre)", "1d10", "Nombres femeninos / masculinos para los habitantes de la antigua ciudad.", CIU)
