"""Tablas aleatorias y vehículos de Aventuras en la Marca Estelar (transcritos del manual, caps. 4, 5 y 8)."""
MUTACIONES = [(1,4,"Alas"),(5,7,"Aliento de Fuego"),(8,11,"Amortiguador Psiónico"),(12,14,"Branquias"),(15,18,"Brazos Extra"),(19,22,"Brazos Hipertrofiados"),(23,25,"Brazos Telescópicos"),
 (26,28,"Cola"),(29,31,"Cola Prensil"),(32,34,"Cuernos"),(35,37,"Curación Rápida"),(38,41,"Enorme"),(42,44,"Escupitajo de Ácido"),(45,48,"Fotosíntesis Dermal"),(49,52,"Garras"),
 (53,56,"Gigantismo"),(57,60,"Mutante Empático"),(61,63,"Órganos Redundantes"),(64,66,"Piel de Camaleón"),(67,70,"Piel de Piedra"),(71,73,"Piel Dura"),(74,77,"Piernas de Doble Articulación"),
 (78,81,"Piernas Extra"),(82,86,"Piernas Hipertrofiadas"),(87,90,"Pinzas"),(91,93,"Segundo Cerebro"),(94,96,"Vampiro"),(97,100,"Visión en la Oscuridad")]   # 97-00 en el manual
DEFORMACIONES = ["Alas","Amortiguador Psiónico","Boca del Glotón","Brazos Extra","Brazos Hipertrofiados","Cambio Corporal","Caparazón","Cola Vestigial","Enanismo","Fotosíntesis Dermal",
 "Garras","Gigantismo","Piel Blanda","Piel de Piedra","Piernas Extra","Piernas Hipertrofiadas","Pinzas","Pústulas Malolientes","Pústulas Venenosas","Sentido Disminuido"]
CAMBIO_CORPORAL = ["Antenas","Cráneo con protuberancias óseas","Sin pelo en todo el cuerpo","Cresta correosa por toda la espalda","6 dedos en cada mano y pie","Lengua viperina",
 "4 dedos en una mano y 6 dedos en la otra","Rasgos faciales cambiados de lugar","Cabeza incrustada en el pecho o barriga (¡Kuato!)","Color de piel extraño","Color de pelo extraño",
 "Todo el cuerpo cubierto de pelo","Escamas en vez de piel","Todo el cuerpo cubierto de plumas","Un tercer ojo","Piel trasparente","Alas vestigiales","Pies y manos palmeados","A elección del Narrador"]  # 2..20
SENTIDO = ["Vista: no distingue los colores (lo ve todo en blanco y negro) y no ve nada a una distancia igual o superior a 30 + (5 × NMut) metros.",
 "Oído: incapaz de escuchar cualquier ruido que se produzca a más de 30 + (5 × NMut) metros.",
 "Tacto: no tiene sentido del tacto ni siente las heridas (aunque le causan daño igualmente).",
 "Olfato: incapaz de oler cualquier olor a más de 30 + (5 × NMut) metros.",
 "Gusto: incapaz de distinguir sabores; jamás sabrá por el gusto si lo que ha tomado es un veneno.",
 "El jugador escoge el sentido disminuido."]
REACCION = [(2,2,"Amistoso, servicial"),(3,5,"Indiferente, desinteresado"),(6,8,"Neutral, incierto"),(9,11,"Intratable, puede atacar"),(12,12,"Hostil, ataca")]
PSICOLICHE = [(1,5,"Esqueleto (1d20)"),(6,9,"Zombie (1d20)"),(10,12,"Necrófago (1d10)"),(13,15,"Sombra (1d10)"),(16,17,"Momia (1d4)"),(18,18,"Fantasma (1d4)"),(19,19,"Vampiro (1d6)"),(20,20,"Ojo Tirano no muerto")]
# nombre, tripulación, pasajeros, aceleración UA/día, vel. máx UA/día, carga kg, CA, PE (mín-máx)
VEHICULOS = [("Moto Espacial",1,1,"1",15,200,11,"3-6"),("Lanzadera",3,75,"2",20,2000,12,"65-80"),("Nave Espacial Grande",4,50,"7",70,15000,15,"125-180"),
 ("Nave Espacial Pequeña",2,10,"5",50,5000,14,"65-90"),("Nave de Transporte",6,6,"5",50,30000,13,"125-180"),("Patrullera",2,10,"1",15,1500,12,"20-45"),
 ("Cápsula de Escape",1,2,"0,5",5,750,11,"12-18"),("Caza",1,1,"1",10,300,13,"5-10"),("Fragata",40,200,"7",75,20000,16,"95-120"),("Corveta",15,90,"8",85,10000,18,"75-100"),
 ("Destructor",50,400,"10",100,30000,20,"125-150")]
ARMAS_VEHICULO = [("Cañón Láser","Cadencia de fuego variable: 1/5 asaltos con cuatro tripulantes de dotación, 1/8 con tres y 1/10 con dos. Radio de acción efectivo: 0 a 4 UA. Ataca como un guerrero de nivel igual a la dotación de la pieza. Daño: 3d6 PE (×5 para PV normales)."),
 ("Misil de Protones","Cadencia de fuego variable: 1/5 asaltos con cuatro tripulantes de dotación, 1/8 con tres y 1/10 con dos. Radio de acción efectivo: 3 a 10 UA. Ataca como un guerrero de nivel igual a la dotación de la pieza. Daño: 1d6 PE (×5 para PV normales).")]

def tablas():
    """(nombre, fórmula, descripción, filas[(lo,hi,texto)], enlace a compendio o None)"""
    uno = lambda lst, base=1: [(i + base, i + base, t) for i, t in enumerate(lst)]
    return [
     ("Reacción de los enemigos", "2d6", "Reacción de una criatura en un encuentro (cap. 4).", REACCION, None),
     ("Mutaciones", "1d100", "Tabla de Mutaciones de los mutantes (cap. 2 y 5). Se tira tantas veces como indica el nivel de mutación; 97-00 se lee como 97-100.", MUTACIONES, "estelar-rasgos"),
     ("Deformaciones", "1d20", "Tabla de Deformaciones de los mutados (cap. 5).", uno(DEFORMACIONES), "estelar-rasgos"),
     ("Cambio corporal", "2d10", "Cambio estético de la deformación «Cambio Corporal» (cap. 5).", uno(CAMBIO_CORPORAL, 2), None),
     ("Sentido disminuido", "1d6", "Sentido afectado por la deformación «Sentido Disminuido» (cap. 5).", uno(SENTIDO), None),
     ("Muertos vivientes invocados por un psicoliche", "1d20", "Criatura convocada por un psicoliche (cap. 8).", PSICOLICHE, None),
    ]
