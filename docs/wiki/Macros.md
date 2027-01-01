# Macros

Cada juego trae su compendio **Macros** (Aventuras, Crónicas y Estelar) con scripts listos para arrastrar a la barra de macros. Actúan sobre los tokens seleccionados o, si no hay ninguno, sobre tu personaje. Las marcadas «solo Director» avisan si las usa un jugador.

| Carpeta | Macros |
|---|---|
| Tiradas | Prueba de característica, tirada de salvación, tirada de grupo (con opción secreta), tirada de habilidad (Estelar), iniciativa de los seleccionados (crea el combate y tira), reacción de encuentro, moral, distancia inicial y sorpresa |
| Combate | Atacar con un arma, daño con un arma, lanzar un conjuro (o poder), daño o curación rápida (completo, mitad, no letal, curación), aplicar condición, asignar bando, desarmar, presa y expulsar muertos vivientes |
| Personaje | Descansar, conceder PX (repartidos o por cabeza), subir de nivel, pagar, cobrar, nota de diario y recuperar puntos de poder (Estelar) |
| Director | Herramientas del Director, descanso del grupo, resumen del grupo en el chat, turno de exploración, encender antorcha o linterna, avanzar el tiempo, tirar en una tabla del juego y tesoro (tirar y crear los objetos en un personaje) |
| Ayuda | Ayuda del sistema |

También puedes escribir tus propias macros con la API del sistema: `game.marca.rollAttack(actor, arma)`, `game.marca.rollSave(actor, clave)`, `game.marca.rest(actor)`, `game.marca.awardXP(actor, px)`, `game.marca.advanceTurn(n)`, `game.marca.light("torch")`, `game.marca.groupRoll(actores, "save", clave)`, etc.
