"""Habilidades de clase de Aventuras en la Marca del Este que el manual da en prosa sin título propio
(se resumen aquí con redacción propia; las que tienen título se leen del PDF con class_features_pdf.py).
Formato: clase -> [(nombre, texto)]"""
A_MANUAL = {
 "Clérigo": [
  ("Expulsar muertos vivientes", None),   # texto íntegro del PDF
  ("Restricción de armas", "Puede usar cualquier armadura, pero solo armas contundentes (martillos, mazas, hondas…); las de filo cortante están prohibidas (regla opcional: permitirlas)."),
 ],
 "Elfo": [
  ("Infravisión", "Ve en la oscuridad hasta 20 metros."),
  ("Detectar puertas secretas", "Detecta puertas secretas y compartimientos ocultos con 1-2 en 1d6."),
  ("Inmunidad a la parálisis", "Es inmune a la parálisis."),
  ("Conjuros de elfo", "Lanza conjuros como un mago, usando su tabla de progresión pero solo hasta el nivel 10 de la tabla."),
 ],
 "Enano": [
  ("Infravisión", "Ve en la oscuridad hasta 20 metros."),
  ("Detectar construcciones", "Detecta trampas, muros falsos, pendientes y construcciones ocultas con 1-2 en 1d6."),
  ("Fortaleza enana", "Su tabla de tiradas de salvación refleja su férrea voluntad, sobre todo frente a la magia."),
  ("Idiomas subterráneos", "Puede comunicarse de forma básica con goblins, kobolds, gnomos y orcos."),
  ("Tamaño pequeño", "No puede usar armas grandes de dos manos ni arcos largos."),
 ],
 "Explorador": [
  ("Enemigos favoritos", "+1 por nivel al ataque contra goblinoides y gigantes (osgos, orcos, kobolds, goblins, hobgoblins, ogros, ettins, gigantes y trolls)."),
  ("Difícil de sorprender", "Solo es sorprendido con un 1 en 1d6 y sorprende a los demás con 1-3 en 1d6."),
  ("Rastrear", "Identifica y sigue rastros: 1-5 en 1d6 al aire libre y 1-4 en 1d6 en grutas y cavernas."),
  ("Compañero animal", "Al nivel 8 atrae a un animal de compañía (rapaz, perro, lobo, felino…) que puede entrenar. Si muere, no podrá atraer otro hasta pasado un mes."),
 ],
 "Guerrero": [
  ("Ataques adicionales", "A nivel 5 obtiene un ataque adicional por asalto y otro más cada cinco niveles desde el 15, hasta un máximo de cuatro ataques por asalto."),
 ],
 "Halfling": [
  ("Camuflaje", "Se oculta en la naturaleza o entre sombras con 1-4 en 1d6, siempre que actúe con sigilo."),
  ("Puntería", "+1 a las tiradas de ataque a distancia."),
  ("Pequeño", "+2 a la CA (CA −2) contra criaturas mayores que un humano."),
  ("Iniciativa", "+1 a la iniciativa por su tamaño."),
  ("Armas pequeñas", "No usa armas grandes de dos manos; las de tamaño medio (espada larga) las maneja a dos manos."),
 ],
 "Mago": [
  ("Libro de conjuros", "Necesita un libro de conjuros donde anota los que conoce; cada día solo lanza los que memoriza según su nivel."),
  ("Sin armadura", "No puede llevar armadura ni escudo; solo armas pequeñas (dagas, bastones, ballestas ligeras, arcos cortos)."),
 ],
 "Paladín": [
  ("Imposición de manos", "Una vez al día cura 2 PG por nivel a quien imponga las manos."),
  ("Curar enfermedad", "Sana una enfermedad una vez al día por cada cinco niveles. Es inmune a enfermedades convencionales y mágicas."),
  ("Detectar el mal", "Detecta el mal en 20 metros (como el conjuro) y emite un aura permanente de Protección contra el mal en 3 metros."),
  ("Bendición divina", "+2 a todas sus tiradas de salvación."),
  ("Expulsar muertos vivientes", "Desde el nivel 3 expulsa muertos vivientes como un clérigo de dos niveles menos."),
  ("Conjuros de clérigo", "Desde el nivel 9 lanza conjuros de clérigo (no puede usar pergaminos)."),
  ("Diezmo", "Debe donar a la caridad el 20 % de todo el tesoro que obtenga."),
 ],
 "Bárbaro": [
  ("Escalar", "Escala como un ladrón de un nivel superior al suyo."),
  ("Rastrear", "Sigue rastros: 1-4 en 1d6 al aire libre y 1-2 en 1d6 en grutas y cavernas."),
  ("Moverse en silencio", "Se mueve en silencio como un ladrón."),
  ("Resistencia al veneno", "+1 a las tiradas de salvación contra veneno."),
  ("Furia desatada", "Una vez al día, hasta 10 asaltos: +2 al ataque y al daño cuerpo a cuerpo, +5 PG y +2 a las salvaciones contra conjuros y miedo; pero empeora su CA en 2 puntos."),
  ("Doble ataque", "Desde el nivel 8 realiza dos ataques por asalto."),
  ("Pobreza inicial", "Tira dos veces el dinero inicial y se queda con el menor (3d6 mo en vez de 3d8×10). Usa la tabla de ataque del guerrero."),
 ],
 "Druida": [
  ("Lenguaje druídico", "Habla la lengua druídica; al nivel 3 aprende otro idioma a su elección (a discreción del Narrador)."),
  ("Resistencia elemental", "+2 a las salvaciones contra electricidad y fuego."),
  ("Sin poder sobre muertos vivientes", "No puede expulsar, destruir ni controlar muertos vivientes. Usa objetos mágicos de clérigo pero no pergaminos."),
  ("Identificar naturaleza", "Desde el nivel 3 identifica cualquier animal o planta y sabe si el agua o la comida están envenenadas."),
  ("Forma animal", "Desde el nivel 7, tres veces al día adopta la forma de un animal normal (de tamaño de rata a oso), conserva su mente pero no puede lanzar conjuros; el cambio le cura 1d8 PG."),
  ("Inmunidad a encantamientos de la naturaleza", "Desde el nivel 8 es inmune a los encantamientos de seres de la naturaleza."),
  ("Aprendices", "Al nivel 9 atrae 1d6 aprendices de druida (50 % de nivel 1 y 50 % de nivel 2)."),
 ],
 "Semiorco": [
  ("Infravisión", "Ve en la oscuridad hasta 20 metros."),
  ("Aspecto temible", "+1 al ataque durante el primer asalto de un encuentro por el temor que provoca."),
  ("Furia incontrolada", "Desde el nivel 5 tiene un 35 % de probabilidad de entrar en furia en combate: un ataque extra con +2 al ataque y al daño a cambio de perder 1 punto de CA (2 si el Narrador lo decide)."),
  ("Ataque extra", "Al nivel 9 gana un ataque extra. Usa la tabla de ataque del guerrero."),
 ],
}

# Rasgos que el manual cita pero que no están en las tablas de la clase; se añaden a los ya leídos del PDF (Compendio y Caja Roja)
A_EXTRA = {
 "Ladrón": [("Apuñalar por la espalda", "Si sorprende a la víctima usando moverse en silencio y esconderse en las sombras, recibe +4 al ataque y multiplica el daño por 2.")],
 "Gnomo": [("Infravisión", "Ve en la oscuridad hasta 30 metros."),
           ("Comunicación con mamíferos de madriguera", "Puede comunicarse con tejones, hurones, topos y otros pequeños mamíferos que habitan en madrigueras; alguno puede convertirse en su animal de compañía, a discreción del Narrador.")],
 "Semielfo": [("Infravisión", "Ve en la oscuridad hasta 20 metros.")],
 "Elfo Oscuro": [("Infravisión", "Ve en la oscuridad hasta 30 metros.")],
}
