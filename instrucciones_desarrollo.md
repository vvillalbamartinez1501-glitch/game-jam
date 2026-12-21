# Instrucciones de desarrollo — Prison Breakdown

## 1. Objetivo del proyecto

Desarrollar un juego arcade de plataformas multijugador local para hasta tres jugadores, hecho en Python con Pyxel. Los jugadores compiten por alcanzar la salida de cada nivel antes que sus rivales, mientras evitan enemigos y recogen poderes. La presentación debe mantener una estética de recreativa de los años 80: pixel art, partidas rápidas, controles directos y puntuación visible.

## 2. Historia

Los jugadores eran socios e intentaron robar un banco, pero el plan fracasó y acabaron atrapados en una cárcel digital. Para conseguir la libertad deben superar una sucesión de niveles temáticos. Cooperan para avanzar, pero compiten entre sí: solo quien llegue primero a la parte superior de cada nivel obtiene la victoria de esa ronda.

El primer nivel transcurre en la cárcel. Los niveles posteriores deben cambiar de ambientación, obstáculos y tipos de enemigos, manteniendo las reglas básicas de movimiento y competición.

## 3. Bucle completo del juego

Implementar un flujo que permita completar varias partidas sin cerrar el programa:

1. **Menú principal:** empezar una partida o consultar los controles.
2. **Partida:** jugar los niveles en orden, mostrar nivel, tiempo y puntuación.
3. **Fin de nivel:** anunciar quién escapó primero; si nadie llega a la salida antes de agotarse el tiempo, registrar la ronda como empate.
4. **Progresión:** cargar el siguiente nivel y conservar los resultados acumulados de la partida.
5. **Fin de partida:** mostrar ganador y resultados finales, con opciones para reintentar o volver al menú.

Al empezar una partida nueva o reintentar, reiniciar correctamente jugadores, puntuaciones, vidas o estados, enemigos, poderes, temporizadores y progreso de nivel. No reutilizar entidades con estado de la partida anterior.

## 4. Reglas de juego

- Los jugadores se desplazan horizontalmente, saltan entre plataformas y pueden caer.
- El objetivo de cada nivel es alcanzar la salida situada en la zona superior antes que los demás.
- El contacto con un enemigo penaliza al jugador y lo devuelve a su punto de aparición, según las reglas de la partida.
- Los poderes recogibles pueden beneficiar a quien los recoge o dificultar el avance de sus rivales.
- El tiempo límite debe impedir que una ronda se prolongue indefinidamente.
- Mostrar con claridad la puntuación y el estado de cada jugador activo.
- Cada nivel debe definir sus propias plataformas, salida, enemigos, objetos, límite de tiempo y ambientación.

## 5. Regla obligatoria de accesibilidad de plataformas

**En todos los niveles, todas las plataformas deben quedar al alcance del salto máximo del jugador, descontando la altura del personaje.** Para diseñar y revisar un salto vertical, medir la diferencia de altura entre la superficie de despegue y la superficie de aterrizaje. Esa diferencia no puede superar:

```text
alcance vertical permitido = altura máxima de salto del jugador - altura del jugador
```

Aplicar el límite a cada transición necesaria para avanzar por el nivel y a cada jugador, no solo a la distancia entre plataformas cercanas en horizontal. Verificar también que el ancho y la separación horizontal permitan completar el salto con la velocidad y la trayectoria reales del juego. No colocar plataformas obligatorias detrás de saltos imposibles ni depender de poderes temporales para hacer accesible la ruta principal.

La altura máxima debe medirse con la física real del personaje (impulso de salto y gravedad), no estimarse visualmente. Si cambian esos parámetros o la altura del personaje, volver a validar todos los niveles. Las plataformas opcionales también deben ser alcanzables si se espera que el jugador pueda usarlas o recoger objetos sobre ellas.

## 6. Jugadores y controles

El juego admite hasta tres jugadores en el mismo teclado. Distribución prevista:

| Jugador | Movimiento | Poderes |
|---|---|---|
| P1 | A/D para izquierda/derecha, W para saltar, S para bajar | Q y E |
| P2 | J/L para izquierda/derecha, I para saltar, K para bajar | U y O |
| P3 | Numpad 4/6 para izquierda/derecha, 8 para saltar, 5 para bajar (flechas como alternativa) | Numpad 7 y 9 (alternativas: - y Shift derecho) |

P3 usa las teclas dedicadas del numpad, no los números de la fila superior. La pantalla de instrucciones debe coincidir con la configuración efectiva del juego y los controles deben poder consultarse desde el menú.

## 7. Niveles, enemigos y poderes

### Niveles

- El nivel 1 es la cárcel y sirve para enseñar las mecánicas básicas.
- Añadir niveles con temáticas distintas y elementos visuales y enemigos coherentes con cada una.
- Diseñar primero la ruta obligatoria hasta la salida; después añadir rutas alternativas y coleccionables.
- Aplicar la regla de accesibilidad de plataformas de la sección 5 a cada nivel antes de integrarlo.
- Aumentar el reto gradualmente mediante el diseño del recorrido, el tiempo o el comportamiento de los enemigos, sin crear saltos obligatorios que excedan el alcance permitido.

### Enemigos

- Los enemigos patrullan zonas delimitadas y deben ser visibles y distinguibles del escenario.
- Ajustar velocidad y recorrido por nivel para que supongan un reto evitable y justo.
- Comprobar colisiones, reinicio del jugador y penalizaciones de puntuación.

### Poderes

El prototipo contempla velocidad, escudo y confusión de rivales. Definir para cada poder su efecto, duración, presentación visual y reglas de interacción. Un poder no debe bloquear permanentemente el progreso ni invalidar la accesibilidad de la ruta principal. Mostrar su efecto de manera comprensible y probar que no se aplica repetidamente por una sola recogida.

## 8. Puntuación y resultados

- Otorgar puntos por llegar primero a la salida y por recoger poderes, de acuerdo con el balance de cada partida.
- Aplicar las penalizaciones definidas al caer o tocar enemigos, sin permitir puntuaciones inferiores a cero si esa es la regla elegida.
- Conservar la puntuación entre niveles durante la misma partida.
- Al terminar, presentar el ganador y la puntuación de todos los jugadores. Definir y mostrar un criterio de desempate para resultados acumulados iguales.
- Reiniciar las puntuaciones al iniciar una partida nueva.

## 9. Arquitectura y organización

Mantener el proyecto modular y coherente con esta estructura:

- `main.py`: inicialización de Pyxel y bucle principal.
- `config.py`: resolución, frecuencia de actualización, título y paleta.
- `scenes/`: menú, instrucciones, juego, transición entre niveles y resultados.
- `entities/`: jugadores, enemigos y poderes.
- `assets/`: recursos propios de gráficos, mapas y audio.

Separar los datos de cada nivel de la lógica común de la partida para que añadir escenarios no requiera duplicar el bucle de juego. Mantener una única fuente de verdad para los controles y reutilizarla en el juego y en las instrucciones. Las escenas deben cambiar de forma explícita y liberar o reiniciar el estado que ya no corresponda.

## 10. Arte, sonido y presentación

- Crear o personalizar los sprites, escenarios, mapas y sonidos para el juego.
- Usar pixel art y una paleta retro coherente; diferenciar jugadores mediante colores y enemigos mediante formas o animaciones reconocibles.
- Mantener legibles los textos de instrucciones, nivel, tiempo y puntuación dentro de la resolución de juego.
- Incorporar efectos de sonido y música chiptune cuando estén disponibles, sin ocultar información importante de juego.
- Evitar que los efectos visuales dificulten ver plataformas, peligros o la salida.

## 11. Plan de desarrollo

1. Consolidar el movimiento, salto, colisiones y controles de los jugadores.
2. Medir el salto máximo con la física implementada y aplicar la regla de accesibilidad a la geometría del nivel 1.
3. Completar la ronda: enemigos, poderes, puntuación, temporizador y salida.
4. Implementar progresión entre niveles y resultados acumulados.
5. Crear y validar nuevos niveles temáticos, cada uno con sus enemigos y ajustes de dificultad.
6. Completar la interfaz, instrucciones integradas, arte, audio y reinicio de partida.
7. Probar partidas completas con uno, dos y tres jugadores, incluido el caso de empate y el reintento.

## 12. Criterios de aceptación y pruebas

Una versión se considera lista cuando:

- Se puede iniciar, jugar, terminar y volver a empezar sin reiniciar la aplicación.
- Los controles reales coinciden con los mostrados y no hay teclas ambiguas.
- Todos los jugadores pueden completar la ruta obligatoria de cada nivel con el salto normal.
- Cada salto obligatorio respeta el límite de altura de la sección 5 y es viable horizontalmente con la física real.
- Los jugadores, enemigos y poderes colisionan y se reinician de forma consistente.
- La progresión conserva los resultados de la partida y un reintento comienza con el estado limpio.
- La interfaz permite entender el objetivo, el tiempo restante y quién va ganando.
- Se han probado caídas, colisiones, recogida única de poderes, victoria, empate y cambios de nivel.

## 13. Estado actual del proyecto

El repositorio contiene un prototipo con menú, pantalla de controles, una escena de cárcel, tres jugadores, enemigos, poderes y una pantalla de resultados. La progresión a través de varios niveles y la partida completa descrita aquí son objetivos de desarrollo, no deben darse por implementados hasta probarlos. Revisar además el salto de la geometría actual: los cambios de altura entre plataformas deben ajustarse a la regla obligatoria de la sección 5.
