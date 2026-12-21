# PRISON BREAKDOWN — Arcade 80s Game Jam

Juego arcade competitivo local para 3 jugadores, hecho con **Python + Pyxel**.
Homenaje a las recreativas de los 80: pixel art, neones, partidas rapidas y puntuacion.

## Ejecutar
```bash
py -3.12 -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

## Como se juega
Elige 1, 2 o 3 participantes antes de empezar. Los presos se fugan en una carrera competitiva hacia la puerta **EXIT** del tejado.
La partida son **5 rondas**, cada una en un nivel distinto: Patio de prision, Bloque de maxima, Torre nocturna, Nido de aranas y Neon Club. Los puntos se acumulan y gana quien mas tenga al final.
Cada ronda es mas dura: enemigos mas rapidos y menos tiempo. En el Nido de aranas patrullan aranas; en Neon Club los bartenders lanzan hielos y vasos que ruedan por las plataformas. Las rampas se recorren andando y unen pisos. La partida se muestra a pantalla completa en formato panoramico, con los niveles centrados y los sprites al mismo tamano.

| Jugador | Mover | Saltar | Bajar | Dash / Boost | Usar Troll |
|---------|-------|--------|-------|--------------|------------|
| P1 | A / D | W | S | Q | E |
| P2 | J / L | I | K | U | O |
| P3 | Flechas ← → | ↑ | ↓ | - | Shift der. |

- **Menu:** W/S o flechas + ENTER. ELEGIR NIVEL permite empezar la partida en cualquiera de los 5 niveles. `H` historia, `I` controles. SALIR pide confirmacion: `Y` confirma y `N`/ESC cancela.
- **Seleccion de jugadores:** flechas izquierda/derecha eligen 1, 2 o 3; ENTER confirma.
- **Partida:** `P` pausa (ESC en pausa vuelve al menu). ENTER avanza entre rondas. Si todos pierden sus vidas aparece GAME OVER.
- **Fin:** ENTER / R jugar de nuevo (con el mismo numero de jugadores), M menu. Si hay empate a puntos gana quien haya escapado mas veces.
- **Power-ups:** cada jugador tiene dos espacios independientes (Boost y Troll), visibles junto a las vidas y la puntuacion. Pulsa Q (P1), U (P2) o - (P3) para usar Boost; esas teclas tambien hacen Dash. Pulsa E (P1), O (P2) o Shift derecho (P3) para usar Troll. Cada poder aplica un efecto aleatorio. Los Boost incluyen: Manos largas (roba un boost guardado o transfiere los efectos activos de un rival aleatorio), Amenazante (los guardias te evitan durante 8 segundos), Escudo (absorbe el siguiente golpe), Fantasmon (durante 8 segundos permite saltar atravesando la cara inferior de plataformas), Teletransporte (te lleva al rival activo mas cercano a la salida, salvo que ya seas tu) y Spawnpoint (coloca un banderin; la siguiente perdida de vida te devuelve ahi y consume el checkpoint). Los Troll incluyen: Suelo de miel (pega a los rivales a las superficies, reduce su salto un 20% durante 6 segundos y cubre las plataformas), Terremoto (baja un nivel a los rivales y sacude la pantalla), Rayo (reduce su velocidad un 30% durante 6 segundos), Ambizurdo (invierte izquierda/derecha durante 6 segundos), Ataque horizontal (franja de fuego de lado a lado que quita una vida a los rivales alcanzados) y Ataque vertical (franja de hielo de arriba abajo que quita una vida a los rivales alcanzados), y Juntos para siempre (teletransporta al rival mas cercano a la salida hasta el mas lejano, sin contar al usuario). Aparece un poder en cada plataforma solida al iniciar la ronda y aparece otro cada 2 segundos en una plataforma aleatoria, en todos los niveles. Un espacio ocupado no impide recoger el otro tipo. Al usarlo se muestra el jugador, el nombre del poder y su efecto.
- **Puntos:** +50 por cada piso nuevo, +1000 y bonus de tiempo al escapar, -100 al ser golpeado.
- Bajar (S/K/↓) atraviesa las plataformas finas. En una escalera, salto sube y bajar baja; izquierda/derecha la suelta.

## Cumplimiento de las reglas de la jam
| Requisito | Donde |
|-----------|-------|
| Homenaje a los 80 | Fondo synthwave, neones, estetica pixel art |
| Tipo arcade | Rondas cortas, puntuacion, hi-score guardado, dificultad creciente |
| Graficos y sonidos propios | `assets/sprites.py` (sprites y tiles) y `assets/audio.py` (17 efectos + 2 musicas chiptune) |
| Menu y pantalla de fin | `scenes/menu.py` -> `scenes/game.py` -> `scenes/gameover.py` (Victoria / Game Over + reintentar) |
| Pyxel + Python | Solo Python y Pyxel, sin IA de pago |
| Lore e instrucciones en el juego | `scenes/lore.py` e `scenes/instructions.py` (controles y reglas, 2 paginas) |
| Diseno por componentes | `entities/`, `scenes/`, `levels/`, `assets/`, `core/`, `config.py`, `ui.py` |

## Estructura
```
main.py            arranque y cambio de escena
config.py          constantes, controles y nombres de las teclas
ui.py              texto grande, paneles, fondo synthwave
assets/            sprites.py, audio.py (recursos propios)
core/              match.py (estado de partida), hiscore.py
entities/          player.py, enemy.py, powerup.py
levels/            datos de cada nivel (patio, bloque, torre, nido) y registro de niveles
scenes/            menu, lore, instructions, game, gameover
tools/export_pyxres.py   exporta los recursos a un .pyxres editable con `pyxel edit`
tools/check_levels.py    comprueba que todas las plataformas se alcanzan con el salto real
```

## Anadir un nivel
1. Copia `levels/patio.py` con otro nombre y cambia plataformas, rampas, escaleras, salida, enemigos (`"guard"` o `"spider"`), fondo (`theme`) y puntos de aparicion.
2. Anadelo a la lista `LEVELS` de `levels/__init__.py` (ronda 1 = primer nivel, ronda 2 = segundo...).
3. Ejecuta `python tools/check_levels.py`: comprueba la regla de saltos de `instrucciones_desarrollo.md` (seccion 5) con la fisica real del jugador.

## Power-ups: tipos y aparición
`BoostPowerUp` y `TrollPowerUp` están definidos en `entities/powerup.py`, separados de los niveles. Cada instancia elige un efecto de su categoría. Boost solo afecta a quien lo usa (Manos largas puede transferir un boost rival); Troll afecta a los demás jugadores activos. Cada jugador tiene un espacio independiente por categoría. `GameScene` genera un power-up en cada plataforma solida al iniciar cada ronda y otro cada 2 segundos sobre una plataforma aleatoria, en todos los niveles.

## Equipo
Rellenad aqui los nombres y roles (programacion, arte, sonido, niveles, lore).
