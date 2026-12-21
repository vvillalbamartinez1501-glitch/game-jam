# Bases y Requisitos Oficiales · Arcade 80s Game Jam (Pyxel + Python)

Bienvenidos a la **Arcade 80s Game Jam**. Vuestra misión es rendir homenaje a las míticas salas recreativas de los años 80 diseñando y programando vuestro propio videojuego retro en equipo con **Python + Pyxel**.

A continuación se detallan las normas de **cumplimiento obligatorio** que regirán el desarrollo y la evaluación de todos los proyectos.

---

## 1. Requisitos técnicos y de arquitectura

* **Motor y lenguaje obligatorios (`Python + Pyxel`):** El videojuego debe desarrollarse íntegramente en **Python** utilizando el motor retro **Pyxel** para el bucle principal, el renderizado y el audio. No está permitido emplear motores externos ni mezclar otros frameworks gráficos.
* **Diseño por componentes (arquitectura modular):** El código no podrá entregarse como un único archivo monolítico. Deberéis organizar el proyecto de forma modular, separando claramente **entidades, escenas, recursos y configuración** en componentes independientes y reutilizables (por ejemplo: `main.py`, `config.py`, `assets/`, `entities/` y `scenes/`).
* **Flujo completo de pantallas:** Vuestro juego debe implementar obligatoriamente un ciclo cerrado y funcional sin necesidad de reiniciar el programa:
**Menú de inicio → Juego → Pantalla de fin (*Game Over* / Victoria) → Opción de reintentar.**
Al seleccionar reintentar, el estado de la partida (puntuación, vidas, entidades, temporizadores y niveles) deberá reiniciarse correctamente.

---

## 2. Diseño, jugabilidad y narrativa

* **Homenaje a los años 80:** La obra debe evocar el espíritu de las salas recreativas ochenteras: estética *pixel art*, paleta con aire retro/neón, ritmo ágil y presentación visual coherente con la época.
* **Jugabilidad *Arcade*:** Buscamos experiencias directas e inmediatas. El juego deberá ofrecer:
* **Partidas rápidas** y acceso ágil a la acción.
* **Sistema de puntuación** visible durante la partida.
* **Reto creciente** (aumento progresivo de velocidad, enemigos o dificultad).
* **Alta rejugabilidad**, invitando al jugador a volver a pulsar *Start*.


* **Lore e instrucciones integradas:** El propio videojuego deberá incluir su **historia (lore)** y las **instrucciones y controles** necesarios para jugar. No se aceptará depender de un PDF externo ni de documentación fuera del juego para que el jugador entienda qué tiene que hacer.

---

## 3. Arte y sonido propios

* **Personalización total de recursos:** Todos los **sprites, tilemaps y efectos de sonido** deben estar creados o personalizados por el equipo para darle vuestro sello propio. Recomendamos utilizar el **editor integrado de Pyxel** (`.pyxres`) para gestionar gráficos, mapas, efectos SFX y música chiptune en un único archivo ligero.

---

## 4. Equipos y organización

* **Grupos de 3 a 4 personas:** La participación es exclusivamente en equipo. Deberéis organizar el trabajo repartiendo de forma equilibrada los siguientes roles:

| Rol | Responsabilidades principales |
| --- | --- |
| **Programación y arquitectura** | Bucle principal, gestión de escenas, físicas, colisiones y modularidad del código |
| **Arte y gráficos** | Diseño *pixel art*, sprites, animaciones, escenarios y estilo visual retro |
| **Sonido** | Efectos de sonido (SFX) y ambientación musical chiptune |
| **Diseño de niveles y lore** | Curva de dificultad, sistema de puntuación, historia e instrucciones integradas |

*(En equipos de 3 personas, uno o varios miembros asumirán de forma compartida las tareas de diseño, niveles, lore y pruebas).*

---

## 5. Regla de oro

> **No se puede usar IA de pago.**
> Solo están permitidos **recursos gratuitos** y vuestra propia creatividad.

---

## 6. Logística y entrega *(pendiente de concretar por la organización)*

Para completar la convocatoria antes de su publicación definitiva, añade aquí:

* **Fecha límite y duración** de la Jam.
* **Formato y canal de entrega** (enlace a repositorio, archivo `.zip` o versión web).
* **Criterios de evaluación** y peso de cada apartado.
* **Aclaración sobre IA gratuita**, en caso de que queráis limitar o permitir su uso como apoyo en código, ideas o recursos.

*PRESS START · GOOD LUCK & HAVE FUN!*