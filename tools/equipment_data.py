"""Equipo transcrito de las tablas de los PDF oficiales (Caja Roja pp. 38-43 y Crónicas pp. 49-57).
Formato de línea: nombre | coste | ...   (coste: «8 mo», «5 mp», «3 mc»; todo se guarda en monedas de oro).
Pesos en kg. Crónicas añade VE (valor de estorbo)."""
import re

def oro(txt):
    """'1.000 mo' / '5 mp' / '3 mc' -> monedas de oro (float)."""
    m = re.match(r"([\d.]+)\s*(mo|mp|mc)", txt.strip())
    n = float(m.group(1).replace(".", ""))
    return round(n * {"mo": 1, "mp": 0.1, "mc": 0.01}[m.group(2)], 2)

def kg(txt):
    t = txt.strip().replace("kilos", "").replace("kilo", "").replace("Kg.", "").strip()
    if t in ("", "–", "-"): return 0.0
    t = t.replace("½", "0.5").replace("1/2", "0.5").replace(",", ".")
    return float(t)

def rows(block):
    return [[c.strip() for c in l.split("|")] for l in block.strip().splitlines() if l.strip()]

# ---------------------------------------------------------------- AVENTURAS (Caja Roja)
# nombre | coste | daño | peso | tipo (M cuerpo a cuerpo, A proyectil, L arrojadiza) | alcance (corta/media/larga)
A_ARMAS = rows("""
Alabarda | 8 mo | 1d8 | 5 Kg. | M |
Arco largo | 25 mo | 1d8 | 1,5 Kg. | A | 25 / 45 / 70
Arco corto | 15 mo | 1d6 | 1 Kg. | A | 15 / 30 / 50
Ballesta pesada | 40 mo | 1d8 | 2 Kg. | A | 25 / 50 / 80
Ballesta ligera | 25 mo | 1d6 | 1 Kg. | A | 20 / 40 / 60
Ballesta de repetición | 200 mo | 1d8 | 3 Kg. | A | 25 / 50 / 80
Bastón | 4 mo | 1d4 | 4 Kg. | M |
Bumerán | 5 mo | 1d4 | 1 Kg. | M |
Cachiporra | 2 mo | 1d6 | 2 Kg. | M |
Cerbatana | 4 mo | 1d4 | 1,5 Kg. | A | 4 / 8 / 15
Cimitarra | 15 mo | 1d8 | 2 Kg. | M |
Daga | 3 mo | 1d4 | ½ Kg. | L | 3 / 7 / 10
Daga de plata | 30 mo | 1d4 | ½ Kg. | L | 3 / 7 / 10
Dardo | 5 mp | 1d4 | ½ Kg. | L | 5 / 10 / 15
Espada corta | 5 mo | 1d6 | 1 Kg. | M |
Espada larga | 10 mo | 1d8 | 2 Kg. | M |
Espada bastarda | 20 mo | 2d4 | 3 Kg. | M |
Espada de dos manos | 15 mo | 1d10 | 8 Kg. | M |
Garrote | 3 mo | 1d4 | 1 Kg. | M |
Hacha de batalla | 7 mo | 1d10 | 3 Kg. | M |
Hacha de mano | 4 mo | 1d8 | 2 Kg. | M |
Hacha arrojadiza | 3 mo | 1d6 | 1,5 Kg. | L | 3 / 7 / 10
Honda | 2 mo | 1d4 | 0 Kg. | A | 12 / 25 / 50
Jabalina | 1 mo | 1d6 | 1 Kg. | L | 7 / 12 / 20
Lanza | 4 mo | 1d6 | 4 Kg. | L | 7 / 12 / 20
Látigo | 3 mo | 1d6 | 2 Kg. | M |
Lucero del alba | 5 mo | 1d6 | 3 Kg. | M |
Martillo ligero | 1 mo | 1d4 | 1 Kg. | M |
Martillo de guerra | 7 mo | 1d6 | 3 Kg. | M |
Maza | 5 mo | 1d6 | 2 Kg. | M |
Pica pesada | 8 mo | 1d8 | 3 Kg. | M |
Pica ligera | 5 mo | 1d6 | 2 Kg. | M |
Sable | 8 mo | 1d8 | 2 Kg. | M |
Tridente | 4 mo | 1d6 | 2 Kg. | M |
""")
A_MUNICION = rows("""
Flechas (10) | 3 mo | ½ Kg. | Arco corto y arco largo
Virotes (20) | 5 mo | 1 Kg. | Ballesta ligera, pesada y de repetición
""")
# nombre | coste | CA descendente | peso   (acBonus = 9 − CA)
A_ARMADURAS = rows("""
Armadura de cuero | 20 mo | 7 | 8 Kg.
Cuero tachonado | 30 mo | 6 | 10 Kg.
Armadura de hueso | 75 mo | 6 | 15 Kg.
Armadura de escamas | 65 mo | 5 | 20 Kg.
Cota de mallas | 150 mo | 5 | 15 Kg.
Armadura de varillas | 200 mo | 4 | 20 Kg.
Armadura de bandas | 250 mo | 4 | 17 Kg.
Armadura de placas | 600 mo | 3 | 25 Kg.
""")
A_ESCUDO = ("Escudo", "10 mo", 1, "5 Kg.")   # reduce la CA en 1
# nombre | coste | peso | descripción | consumible (1/0)
A_EQUIPO = rows("""
Aceite (frasco) | 1 mp | ½ Kg. | Recarga un farol. Como arma incendiaria de oportunidad causa 1d8 por turno que se esté en llamas si impacta. | 1
Ajo (3 cabezas) | 5 mo | 0 Kg. | Excepcionalmente caro en la Marca del Este por su escasez. | 1
Agua bendita (frasco) | 25 mo | ½ Kg. | Agua bendecida por un clérigo; muy eficaz contra no muertos (1d8 de daño si impacta). | 1
Alforjas | 1 mp | ½ Kg. | Para acomodar equipo sobre una montura. | 0
Antorchas (8) | 3 mp | 4 Kg. | Ilumina 10 m de radio durante 1 hora. Como arma causa 1d4 y puede prender objetos inflamables. | 1
Árnica | 10 mo | 0 Kg. | Planta medicinal para inflamaciones y contusiones. | 1
Barra | 2 mo | 2 Kg. | Palanqueta de hierro para forzar puertas o cofres cerrados. | 0
Botella de vino, cristal | 2 mo | ½ Kg. | | 0
Cadena (3 m) | 30 mo | 2 Kg. | | 0
Catalejo | 1.000 mo | ½ Kg. | | 0
Cerrojo | 20 mo | ½ Kg. | | 0
Cuerda (15 m) | 1 mo | 5 Kg. | | 0
Escala (3 m) | 1 mo | 2 Kg. | | 0
Escarpia | 1 mo | ½ Kg. | Clavo de hierro para anclar una cuerda o trepar. | 0
Espejo | 5 mo | ½ Kg. | | 0
Estacas (3) | 5 mc | ½ Kg. | | 0
Estuche (mapa, pergamino) | 1 mo | ½ Kg. | | 0
Farol de aceite | 9 mo | 1 Kg. | Ilumina 10 m de radio, unas 4 horas por carga de aceite. Puede cerrarse para ocultar la luz. | 0
Frasco (vacío) | 3 mc | ½ Kg. | | 0
Grilletes | 15 mo | 1 Kg. | | 0
Herramientas de ladrón | 30 mo | 1 Kg. | Ganzúas, punzones, agujas, llaves maestras y demás útiles. | 0
Libro de conjuros | 15 mo | 1 Kg. | Unos cien pergaminos en blanco; un conjuro ocupa tantas páginas como su nivel. | 0
Manta | 5 mp | 1 Kg. | | 0
Martillo | 5 mp | 1 Kg. | Herramienta; como arma causa 1d4. | 0
Mochila (vacía) | 1 mo | 1 Kg. | Hasta 20 kg de material. | 0
Silla de monta | 25 mo | 15 Kg. | | 0
Odre | 1 mo | 2 Kg. | Hasta 2 litros de bebida. | 0
Pala | 2 mo | 4 Kg. | | 0
Pergamino | 4 mp | 0 Kg. | | 1
Pértiga (3 m) | 2 mp | 4 Kg. | | 0
Petate | 1 mp | 2 Kg. | | 0
Pica (escalada) | 3 mo | 5 Kg. | | 0
Pluma | 1 mp | 0 Kg. | | 1
Polea | 5 mo | 2 Kg. | | 0
Púas/abrojos (12 piezas) | 1 mo | 3 Kg. | | 1
Ración de comida | 4 mp | ½ Kg. | | 1
Saco grande | 2 mp | ½ Kg. | Hasta 30 kg. | 0
Saco pequeño | 1 mp | ½ Kg. | Hasta 10 kg. | 0
Símbolo sagrado, madera | 1 mo | 0 Kg. | | 0
Símbolo sagrado, plata | 25 mo | ½ Kg. | | 0
Tinta (vial) | 8 mo | 0 Kg. | | 1
Velas (10) | 10 mc | 0 Kg. | Cada una ilumina 2 m de radio durante 1 hora. | 1
Vial (vacío) | 1 mo | ½ Kg. | Un cuarto de litro. | 0
Vino (2 pintas) | 1 mo | ½ Kg. | | 1
Yesca y pedernal | 1 mo | 0 Kg. | Encender un fuego lleva un turno completo. | 0
""")
# nombre | coste | descripción
A_TRANSPORTE = rows("""
Burro | 8 mo | Animal de carga.
Caballo | 75 mo | Hasta ~100 kg a unos 40 m de movimiento; con más carga, a la mitad.
Caballo de guerra | 250 mo | Montura de combate.
Mula | 30 mo | Animal de carga.
Poni | 30 mo | Animal de carga pequeño.
Perro | 3 mp |
Perro guardián | 25 mo |
Pienso (por día) | 5 mc |
Barda para montura | 150 mo | Armadura para monturas: CA 5 [14]. Pesa unos 30 kg.
Carro | 100 mo | Hasta 250 kg de carga; unos 20 m por asalto.
Carromato | 200 mo | Dos monturas acarrean 800 kg; cuatro, 2.500 kg.
Balsa | 5 mo | Hasta 500 kg y 6 humanoides. Tripulación 1.
Barcaza | 17.000 mo | 2.000 kg de carga; tripulación 75. CA 8, 65 PGE.
Barco de vela, grande | 22.000 mo | 15.000 kg; tripulación 80. CA 7, 125-180 PGE.
Barco de vela, pequeño | 7.000 mo | 5.000 kg; tripulación 12. CA 8, 65-90 PGE.
Barco de vela para transporte | 30.000 mo | 15.000 kg; tripulación 12. CA 7, 125-180 PGE.
Bote | 3.000 mo | 1.500 kg; tripulación 10. CA 8, 20-45 PGE.
Bote salvavidas | 800 mo | 750 kg; tripulación 1. CA 9, 12-18 PGE.
Canoa | 55 mo | 300 kg; tripulación 1. CA 9, 5-10 PGE.
Galera grande | 32.000 mo | 2.000 kg; tripulación 250. CA 7, 95-120 PGE.
Galera pequeña | 12.000 mo | 1.000 kg; tripulación 90. CA 8, 75-100 PGE.
Galera de guerra | 65.000 mo | 3.000 kg; tripulación 400. CA 7, 125-150 PGE.
""")

# ---------------------------------------------------------------- CRÓNICAS
# nombre | coste | daño | peso | VE | alcance base (m) | notas ((1) versátil, (2) dos manos, (a) asta, (m) caballería)
C_ARMAS = rows("""
Alabarda | 8 mo | 1d10 | 5 kilos | 5 | | a,2
Arco corto | 15 mo | 1d6 | 1 kilo | 3 | 20 | 2
Arco corto compuesto | 25 mo | 1d8 | 1 kilo | 3 | 25 | 2
Arco largo | 25 mo | 1d6 | 1,5 kilos | 4 | 30 | 2
Arco largo compuesto | 50 mo | 1d8 | 1,5 kilos | 4 | 35 | 2
Ballesta ligera | 25 mo | 1d6 | 3 kilos | 4 | 25 | 2
Ballesta de mano | 100 mo | 1d4 | 1,5 kilos | 2 | 10 |
Ballesta pesada | 40 mo | 1d10 | 4,5 kilos | 5 | 40 | 2
Ballesta de repetición | 200 mo | 1d8 | 5 kilos | 5 | 30 | 2,*
Bastón | 4 mo | 1d8 | 3 kilos | 4 | | 2
Cachiporra | 2 mo | 1d6 | 1 kilo | 2 | |
Cerbatana | 4 mo | 1d4 | 0,5 kilos | 1 | 15 |
Cimitarra | 15 mo | 1d6 | 1,5 kilos | 3 | |
Daga | 3 mo | 1d4 | 0,5 kilos | 1 | 6 |
Daga de plata | 30 mo | 1d4 | 0,5 kilos | 1 | 6 |
Dardo | 5 mp | 1d3 | 0,25 kilos | 1 | 6 |
Espada corta | 5 mo | 1d6 | 1 kilo | 2 | |
Espada larga | 10 mo | 1d8 | 1,5 kilos | 3 | | 1:2d4
Espada bastarda | 20 mo | 1d10 | 2 kilos | 4 | | 1:1d12
Espada a dos manos | 15 mo | 2d6 | 3 kilos | 5 | | 2
Estoque | 15 mo | 1d6 | 1 kilo | 3 | |
Garrote | 3 mo | 1d4 | 1 kilo | 2 | |
Guadaña | 18 mo | 2d4 | 6 kilos | 4 | | 2
Gran hacha | 20 mo | 1d12 | 3,5 kilos | 4 | | 2
Hacha de batalla | 7 mo | 1d8 | 2 kilos | 3 | |
Hacha de mano | 4 mo | 1d6 | 1,5 kilos | 2 | 6 |
Honda | 2 mo | 1d4 | 0 kilos | 1 | 15 |
Hoz | 6 mo | 1d4 | 1,5 kilos | 3 | |
Jabalina | 1 mo | 1d4 | 1 kilo | 2 | 9 |
Lanza | 4 mo | 1d6 | 1,5 kilos | 2 | 9 | a
Lanza de caballería | 10 mo | 1d8 | 5 kilos | 7 | | m
Látigo | 3 mo | 1d3 | 1 kilo | 2 | 4 |
Lucero del alba | 5 mo | 2d4 | 4 kilos | 3 | |
Martillo de guerra | 7 mo | 1d8 | 4 kilos | 4 | |
Martillo ligero | 1 mo | 1d4 | 1 kilo | 2 | 9 |
Maza | 5 mo | 1d6 | 3 kilos | 3 | |
Pica | 8 mo | 1d8 | 7 kilos | 6 | | a,2
Tridente | 4 mo | 1d8 | 2,5 kilos | 5 | 3 | a,2
""")
C_MUNICION = rows("""
Dardos (20) | 10 mo | 0,5 kilos | 1 | Para cerbatana
Flechas (10) | 3 mo | 0,5 kilos | 1 | Para todo tipo de arcos
Virotes (20) | 5 mo | 1 kilo | 2 | Ballestas ligera, pesada y de repetición
Virotes ligeros (20) | 5 mo | 0,5 kilos | 1 | Ballesta de mano
""")
# nombre | coste | bonificador CA | peso | VE | nota
C_ARMADURAS = rows("""
Armadura de cuero acolchado | 5 mo | 1 | 5 kilos | 2 |
Armadura de cuero endurecido | 20 mo | 2 | 7 kilos | 2 |
Armadura de cuero tachonado | 30 mo | 3 | 10 kilos | 3 |
Cota de escamas | 65 mo | 4 | 16 kilos | 4 | Incluye cofia de cuero.
Armadura de anillas | 85 mo | 4 | 14 kilos | 3 |
Camisote de mallas | 100 mo | 4 | 12 kilos | 3 |
Armadura de varillas | 200 mo | 4 | 10 kilos | 3 |
Armadura laminada | 100 mo | 5 | 22 kilos | 4 |
Cota de mallas | 150 mo | 5 | 18 kilos | 4 | Incluye cofia de mallas.
Peto de coraza | 300 mo | 5 | 15 kilos | 3 |
Cota de bandas | 250 mo | 6 | 20 kilos | 4 |
Armadura de placas y mallas | 600 mo | 7 | 22 kilos | 4 | Incluye yelmo.
Armadura completa | 1.000 mo | 8 | 25 kilos | 4 | Incluye yelmo completo.
""")
# nombre | coste | CA (solo contra golpes a la cabeza) | peso | VE
C_YELMOS = rows("""
Cofia de cuero | 4 mo | 1 | 1 kilo | 1
Bacinete | 15 mo | 2 | 2 kilos | 1
Celada | 5 mo | 3 | 3 kilos | 1
Cofia de mallas | 15 mo | 4 | 2,5 kilos | 1
Yelmo | 10 mo | 5 | 2 kilos | 1
Yelmo completo | 20 mo | 7 | 4 kilos | 2
""")
# nombre | coste | CA | atacantes | peso | VE
C_ESCUDOS = rows("""
Broquel/Rodela | 2 mo | 1 | 1 | 1 kilo | 2
Escudo pequeño de madera | 3 mo | 1 | 1 | 1,5 kilos | 2
Escudo pequeño de metal | 10 mo | 1 | 1 | 2,5 kilos | 2
Escudo medio de madera | 5 mo | 1 | 2 | 3 kilos | 3
Escudo medio de metal | 15 mo | 1 | 2 | 5 kilos | 3
Escudo pesado de madera | 7 mo | 1 | 3 | 5 kilos | 4
Escudo pesado de metal | 20 mo | 1 | 3 | 8 kilos | 4
Escudo pavés | 55 mo | 6 | todos | 22 kilos | 12
""")
# nombre | coste | peso | VE | CAP | descripción | consumible
C_EQUIPO = rows("""
Aceite (frasco) | 1 mo | 0,5 kilos | 1 | | Recarga un farol; arrojado y prendido causa 1d6 de daño por fuego. | 1
Ajo (3 cabezas) | 5 mo | – | 0 | | Muy raro y apreciado en Valion; se cree que ahuyenta a las criaturas de Penumbra. | 1
Agua bendita (frasco) | 25 mo | 0,5 kilos | 1 | | Eficaz contra muertos vivientes (1d8 de daño si impacta). | 1
Alforjas | 1 mp | 4 kilos | 1 | 3 | Para acomodar equipo sobre una montura. | 0
Antorchas (4) | 2 mp | 2 kilos | 1 | | Ilumina 10 m de radio durante 1 hora. Como arma causa 1d4. | 1
Árnica | 10 mo | – | 0 | | Cataplasma para inflamaciones, contusiones y hemorragias. | 1
Barra | 2 mo | 2,5 kilos | 2 | | Palanqueta para forzar puertas o cofres cerrados. | 0
Botella 1 litro (cristal, vacía) | 2 mo | 0,25 kilos | 1 | 1 | | 0
Cadena (3 metros) | 30 mo | 2 kilos | 1 | | | 0
Catalejo | 1.000 mo | 0,5 kilos | 1 | | Dobla el tamaño de los objetos observados. | 0
Cerrojo | 20 mo | 0,5 kilos | 1 | | | 0
Cuerda – cáñamo (15 metros) | 1 mo | 5 kilos | 3 | | | 0
Cuerda – seda (15 metros) | 10 mo | 3 kilos | 2 | | | 0
Escala (3 metros) | 1 mo | 8 kilos | 3 | | | 0
Escarpias (12) | 1 mo | 3 kilos | 2 | | | 0
Espejo de metal pulido | 5 mo | 0,25 kilos | 1 | | | 0
Estacas (3) | 5 mc | 0,5 kilos | 1 | | | 0
Estuche (10 hojas: mapas, pergaminos, etc.) | 1 mo | 0,25 kilos | 1 | | | 0
Farol de aceite (con capuchón) | 9 mo | 1 kilo | 2 | | Ilumina 10 m de radio, unas 4 horas por carga. | 0
Frasco (0,5 litros, vacío) | 3 mc | 0,25 kilos | 1 | | | 0
Grilletes | 15 mo | 1 kilo | 1 | | | 0
Herramientas de ladrón | 30 mo | 0,5 kilos | 1 | | | 0
Libro de conjuros (vacío) | 15 mo | 1 kilo | 1 | | 100 pergaminos en blanco; un conjuro ocupa tantas páginas como su nivel. | 0
Manta | 5 mp | 1,5 kilos | 2 | | | 0
Martillo | 5 mp | 1 kilo | 2 | | Herramienta; causa 1d4 como arma. | 0
Mochila (vacía) | 1 mo | 1 kilo | 2 | 8 | Un único objeto de hasta 7 VE o varios que sumen 8 VE. | 0
Odre (2 litros) | 1 mo | 2 kilos | 3 | | | 0
Pala | 2 mo | 4 kilos | 3 | | | 0
Pergamino (1 hoja) | 4 mp | – | 0 | | | 1
Pértiga (3 metros) | 2 mp | 4 kilos | 5 | | | 0
Petate | 1 mp | 2,5 kilos | 3 | | | 0
Pica (escalada) | 3 mo | 5 kilos | 3 | | | 0
Pluma | 1 mp | – | 0 | | | 1
Polea | 5 mo | 2 kilos | 2 | | Permite izar cuatro veces el peso que levantaría una persona. | 0
Púas (12 unidades) | 1 mo | 1 kilo | 1 | | Abrojos para retrasar el paso. | 1
Ración de comida (1 día) | 5 mp | 0,5 kilos | 1 | | | 1
Saco grande | 2 mp | 0,5 kilos | 2 | 10 | | 0
Saco pequeño | 1 mp | 0,25 kilos | 1 | 6 | | 0
Símbolo sagrado, madera | 1 mo | 0,25 kilos | 1 | | | 0
Símbolo sagrado, plata | 25 mo | 0,5 kilos | 1 | | | 0
Tinta (vial, 30 mililitros) | 8 mo | – | 0 | | | 1
Tiza (1 pieza grande) | 1 mc | 0,25 kilos | 1 | | | 1
Velas (10) | 1 mp | – | 1 | | Cada una ilumina 2 m de radio durante 1 hora. | 1
Vial (30 mililitros, vacío) | 1 mp | – | 0 | | | 0
Yesca y pedernal | 1 mo | 0,25 kilos | 0 | | Encender un fuego lleva 1 minuto. | 0
""")
# nombre | coste | peso | VE | notas
C_TRANSPORTE = rows("""
Balsa | 5 mo | 35 kilos | 25 | 1-6 tripulantes, hasta 500 kilos (50 VE) de carga
Barcaza | 17.000 mo | – | 0 | 75 tripulantes, hasta 2.000 kilos (200 VE) de carga
Barco de vela, grande | 22.000 mo | – | 0 | 80 tripulantes, hasta 15.000 kilos (1.500 VE) de carga
Barco de vela, para transporte | 30.000 mo | – | 0 | 80 tripulantes, hasta 15.000 kilos (1.500 VE) de carga
Barco de vela, pequeño | 7.000 mo | – | 0 | 60 tripulantes, hasta 5.000 kilos (500 VE) de carga
Barda, cuero | 50 mo | 25 kilos | 5 | +3 a la CA del animal; reduce 5 m su movimiento
Barda, metal | 500 mo | 60 kilos | 6 | +5 a la CA del animal; reduce 5 m su movimiento
Bote, de transporte | 3.000 mo | – | 0 | 2-12 tripulantes, hasta 1.500 kilos (150 VE) de carga
Bote, salvavidas | 800 mo | – | 0 | 1-6 tripulantes, hasta 750 kilos (75 VE) de carga
Brida, bocados y riendas | 1 mo | 1 kilo | 2 |
Burro | 8 mo | – | 0 | Puede transportar hasta 75 kilos (24 VE)
Caballo, de monta | 75 mo | – | 0 | Puede transportar hasta 120 kilos (38 VE)
Caballo, de guerra | 250 mo | – | 0 | Puede transportar hasta 240 kilos (70 VE)
Canoa | 55 mo | 25 kilos | 23 | 1-4 tripulantes, hasta 300 kilos (30 VE) de carga
Carro | 100 mo | 150 kilos | 0 | Puede cargar entre 75 y 250 kilos (15-20 VE); rango de movimiento 20 m
Carromato | 200 mo | – | 0 | Puede cargar entre 750 y 2.500 kilos (75-250 VE)
Galera, de guerra | 65.000 mo | – | 0 | 400 tripulantes, hasta 3.000 kilos (300 VE) de carga
Galera, grande | 32.000 mo | – | 0 | 250 tripulantes, hasta 2.000 kilos (200 VE) de carga
Galera, pequeña | 12.000 mo | – | 0 | 90 tripulantes, 1.000 kilos (100 VE) de carga
Mula | 30 mo | – | 0 | Puede transportar hasta 180 kilos (50 VE)
Perro | 3 mp | – | 0 | Puede cargar hasta con 12 kilos (VE 4)
Perro guardián | 25 mo | – | 0 | Puede cargar hasta con 15 kilos (VE 5)
Pienso (por día) | 5 mc | 5 kilos | 2 |
Poni | 30 mo | – | 0 | Puede transportar hasta 40 kilos (12 VE)
Silla de montar | 25 mo | 15 kilos | 6 | Cuesta y pesa la mitad para animales pequeños
Comida de taberna, buena | 1 mo | – | 0 | Servicio
Comida de taberna, común | 2 mp | – | 0 | Servicio
Hospedaje, posada buena | 2 mo | – | 0 | Servicio (por noche)
Hospedaje, posada común | 5 mp | – | 0 | Servicio (por noche)
Hospedaje, sala común | 1 mp | – | 0 | Servicio (por noche)
Jarra de cerveza | 2 mc | 0,5 kilos | 1 |
Muda de ropa, común | 2 mo | 4 kilos | 3 |
Muda de ropa, buena | 10 mo | 3 kilos | 2 |
Muda de ropa, noble | 50 mo | 4 kilos | 3 |
Vino común, vaso | 2 mp | 0,25 kilos | 1 |
Vino común, botella (1 litro) | 4 mp | 1 kilo | 1 |
Vino de calidad, vaso | 10 mo | 0,25 kilos | 1 |
""")
