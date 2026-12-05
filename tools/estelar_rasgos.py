"""Rasgos de clase de La Marca Estelar, transcritos del texto de cada clase (cap. 2). (clase, nombre, nivel, texto)"""
import re, json, os
F = [
 ("Aventurero/a Espacial", "Ataques adicionales", 5, "A nivel 5 tienen derecho a un ataque adicional por asalto. Ganan un ataque extra cada cinco niveles a partir del 5 (niveles 10, 15 y 20), hasta un máximo de cuatro ataques por asalto."),
 ("Aventurero/a Espacial", "Efecto Chainmail Bikini (Paradoja de Barbarella)", 1, "Si el personaje es de sexo femenino se le llama aventurera espacial. Siempre que la jugadora describa que se le han rasgado las vestiduras tras un ataque, caída o evento similar, o la describa vestida con muy poca ropa, la aventurera tiene un bonificador adicional a la CA igual a su ajuste de reacción por CAR."),
 ("Cantante de Rock", "Inspirar", 1, "Prueba de CAR contra dificultad 10 + el número de aliados a los que afecte. Los aliados deben escucharle y observarle. Dura tantos asaltos como el modificador de CAR. Un aliado inspirado gana +2 en ataque, daño y tiradas de salvación. No puede inspirarse a sí mismo y puede inspirar a un número de aliados igual a su nivel de clase. Solo puede mantener una canción a la vez."),
 ("Cantante de Rock", "Confundir", 1, "Prueba de CAR contra dificultad 10 + el número de enemigos a los que quiera afectar. Los enemigos deben escucharle y observarle. Dura tantos asaltos como el modificador de CAR. Un enemigo confundido sufre −1 en ataque, daño y tiradas de salvación. Afecta como máximo a un número de enemigos igual a su nivel de cantante de rock."),
 ("Cantante de Rock", "Sugestión", 1, "Los objetivos deben escucharle actuar durante un minuto completo; prueba de CAR contra dificultad 10 + el número de objetivos. Dura tantos asaltos como el modificador de CAR. La siguiente tirada de Persuasión del cantante o de un aliado sobre los sugestionados tiene +2 al nivel de habilidad, pudiendo llegar a nivel 7."),
 ("Cantante de Rock", "Instrumentos musicales", 1, "Usan la habilidad Comunicaciones para tocar instrumentos musicales si necesitan hacer alguna tirada al respecto."),
 ("Explorador Estelar", "Cazador de no humanoides", 1, "Reciben un bonificador +2 al ataque y al daño cuando atacan a criaturas que no sean humanoides."),
 ("Explorador Estelar", "Siempre preparados", 1, "Es difícil sorprenderlos y pueden empuñar su arma con celeridad, sin sufrir el penalizador por desenfundar un arma y atacar en la misma acción."),
 ("Macarra Espacial", "Intimidar gratuito", 1, "Empiezan con la habilidad Intimidar a nivel 2, sin coste alguno."),
 ("Macarra Espacial", "Implantes", 1, "A primer nivel el jugador escoge dos de los siguientes implantes: implantes subcutáneos de armadura (+1 a la CA); visores oculares (ven en la oscuridad perfectamente); navaja subcutánea retráctil (vibrodaga +1, 1d6 de daño, oculta en el antebrazo); sistema subcutáneo palmar y dactilar (interactuar con cerraduras electrónicas y sistemas de seguridad y alarmas, y detectar mecanismos ocultos y trampas); filtros nasales (respirar bajo el agua y evitar los efectos de gases tóxicos)."),
 ("Macarra Espacial", "Híper-furia", 1, "Una vez en combate, el macarra tira 1d6 cada turno; con un 1 o un 2 entra en híper-furia (+2 al ataque y al daño, −2 a la CA) hasta que no quede ningún enemigo en pie."),
 ("Marine Espacial", "Biogel curativo", 1, "Los exoesqueletos de los marines generan biogel cada día y pueden curar hasta 3 puntos de vida por nivel. Al nivel 5 también puede sanar a una persona enferma al día (como el biogel curar enfermedad), a 2 personas a nivel 10, a 3 a nivel 15 y a 4 a nivel 20."),
 ("Marine Espacial", "Servoarmadura inmune a enfermedad", 1, "Mientras lleve puesta la servoarmadura, el marine espacial es inmune a toda enfermedad."),
 ("Marine Espacial", "Bonificador a las salvaciones", 1, "Los marines espaciales reciben un +2 a todas sus tiradas de salvación."),
 ("Marine Espacial", "Sojourn", 1, "Pueden emplear su equipo, incluyendo la servoarmadura, mientras su unidad esté desmovilizada o inactiva. Durante su Sojourn están obligados a donar al ejército un 20 % de todo el tesoro que consigan."),
 ("Médico", "Biogel", 1, "Cantidad de usos diarios de biogel según la tabla de progresión de aplicaciones de biogel. El médico elige cómo emplear el biogel entre todas las opciones de que dispone, siempre antes de su aplicación."),
 ("Mutante", "Mutaciones de nacimiento", 1, "Los mutantes tiran 2d6+6 en la característica de mutación (MUT); ese valor indica su Nivel de Mutación (NMut) y la cantidad de tiradas en la Tabla de Mutaciones."),
 ("Mutante", "Inmune a mutágenos", 1, "Sufren el daño de exposición a cualquier agente mutágeno, pero no mutan más allá de lo que ya mutaron de nacimiento y no acumulan puntos de mutación por daño de radiación o semejante."),
 ("Piloto", "Armamento montado", 1, "Reciben un bonificador +2 al ataque cuando usan armamento montado en vehículos."),
 ("Piloto", "Ataques adicionales con vehículo", 10, "A nivel 10 tienen derecho a un ataque adicional por asalto con el armamento de un vehículo que piloten, y un segundo ataque extra a nivel 20."),
 ("Pirata Espacial", "Apuñalar por la espalda", 1, "Deben sorprender a la víctima usando Sigilo. Si logran esconderse, reciben un bonificador +4 al ataque y multiplican el daño por 2."),
 ("Pirata Espacial", "Carguero espacial", 1, "Siempre que el Narrador lo considere adecuado, comienza con un viejo carguero espacial de pequeño tamaño en propiedad."),
 ("Psíquico", "Característica psiónica", 1, "En lugar de 1d6, lanzan 2d6+6 para la característica de Psiónica. El valor indica su nivel de poder psiónico, los poderes iniciales y las tiradas en la Tabla de Deformaciones. Los puntos de poder dependen del nivel (cada poder cuesta tantos puntos como el nivel de poder con que se use)."),
 ("Robot", "Reparación", 1, "Los robots no se curan de manera normal: solo mediante tiradas de Reparar. Con materiales, una tirada de Reparar cura tantos d6 de PV como nivel tenga la habilidad. Repararse a uno mismo reduce el nivel de habilidad en 2."),
 ("Robot", "Sin necesidades orgánicas", 1, "No duermen, comen ni respiran. Necesitan 1 hora de recarga por cada 100 horas de funcionamiento. Si no lo hacen, tiran Aguante cada hora o entran en recarga 1 hora + 10 minutos por cada hora adicional sin recargar."),
 ("Robot", "Inmunidades", 1, "Inmune al veneno, la enfermedad, la radiación, los peligros no corrosivos atmosféricos, los críticos, el vacío y cualquier efecto que solo afecte a seres orgánicos."),
 ("Robot", "Capacidades de robot", 1, "Elige 3 capacidades de la lista del manual y una adicional a nivel 4, 8 y 12 (ver rasgos «Capacidad de robot»)."),
]
def capacidades(classes_json):
    t = json.load(open(classes_json, encoding="utf-8"))["Robot"]["text"]
    t = t[t.index("Capacidades de Robot"):]
    names = ["Apéndices telescópicos", "Batería secundaria", "Escudo Enorme", "Escudo Retráctil", "Garras Enormes", "Garras Retráctiles", "Maestría en los Lenguajes", "Mecanismo de Resorte", "Pinza en vez de Mano",
             "Puños Aplastadores", "Robot Blindado", "Robot Flotante", "Robot Sobre Orugas", "Robot Sobre Ruedas", "Robot Súper-Blindado", "Reprogramable", "Sistema de Autodestrucción",
             "Sistemas de Diagnóstico Informático Avanzado", "Sistemas de Sensores Avanzados", "Sistemas de Reparación Avanzados", "Visión en la Oscuridad"]
    pos = [(t.index(n + ":"), n) for n in names]; pos.sort(); out = []
    for (a, n), nxt in zip(pos, pos[1:] + [(len(t), "")]):
        out.append((n, t[a + len(n) + 1:nxt[0]].strip()))
    return out
