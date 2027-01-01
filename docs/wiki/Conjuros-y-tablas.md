# Conjuros y tablas

![Pestaña Conjuros](https://raw.githubusercontent.com/elfonochasis/foundryvtt_marcadeleste/main/docs/img/spells.png)

- **Memorización:** arrastra el conjuro del libro a su nivel; los puntos (●) indican los memorizados y gastados. Respeta las ranuras por día calculadas desde la clase (límite desactivable).
- **Lanzar** gasta un uso y publica una tarjeta con alcance, duración, descripción, botón de daño/curación si la fórmula lo permite y botón de salvación para los objetivos.
- **Concentración (Crónicas):** tirada de INT/SAB en la pestaña Conjuros y recordatorio en los conjuros de duración «concentración».
- **Descansar** recupera conjuros, usos diarios y PG.

### Tablas de conjuros y rasgos
Los conjuros que remiten a una tabla del manual muestran en su tarjeta un botón **«Tirar en la tabla»** que hace la tirada en el chat:

| Aventuras | Crónicas |
|---|---|
| Confusión (clérigo), Encontrar familiar, Rayos multicolores, Reencarnación de Usher, Puño golpeador de Fistan, Quitar maldición | Confusión, Enjambre, Encontrar familiar, Rociada prismática, Quitar maldición |

En la hoja de cualquier conjuro o rasgo, el campo **Tabla asociada** admite el nombre o el UUID de otra tabla para enlazar las tuyas.

![Tarjetas de chat de Aventuras](https://raw.githubusercontent.com/elfonochasis/foundryvtt_marcadeleste/main/docs/img/chat.png) ![Tarjetas de chat de Crónicas](https://raw.githubusercontent.com/elfonochasis/foundryvtt_marcadeleste/main/docs/img/chat-cronicas.png) ![Tarjetas de chat de La Marca Estelar](https://raw.githubusercontent.com/elfonochasis/foundryvtt_marcadeleste/main/docs/img/chat-estelar.png)

### Expulsar muertos vivientes
El rasgo del clérigo y el del paladín se resuelve con la regla de cada manual:

- **Aventuras (Caja Roja):** eliges los DG de los muertos (1–9 o *Infernal*) y se consulta la **tabla de expulsar muertos vivientes** según el nivel del clérigo (el paladín cuenta como clérigo de dos niveles menos, desde el nivel 3). Una cifra se debe igualar o superar con 2d6; **T** es éxito automático; **D** destruye; **–** significa que no tiene poder sobre ellos. Si funciona, otro 2d6 indica los DG afectados.
- **Crónicas:** prueba de SAB contra ND 12 + DG del grupo; afecta a 1d12 + CAR criaturas; si el nivel supera en 5 los DG las destruye (máximo posible, 12 + CAR, si los supera en 10). Con un fallo no se puede reintentar con ese grupo en 24 horas.

Consume un uso del rasgo si tiene límite. Se desactiva con el ajuste **Tablas de conjuros y rasgos**.
