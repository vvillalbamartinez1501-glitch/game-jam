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
La primera ronda transcurre en la prisión. En la segunda se abre **SPIDER CAVE**, una cueva con babas tóxicas deslizantes y una araña gigante como jefe. Para vencerla, salta sobre su cabeza tres veces; tocarla por los lados te hará daño. La victoria contra la araña cierra la campaña y muestra los resultados.

| Jugador | Mover | Saltar | Bajar | Dash | Escudo |
|---------|-------|--------|-------|------|--------|
| P1 | A / D | W | S | Q | E |
| P2 | J / L | I | K | U | O |
| P3 | Flechas ← → | ↑ | ↓ | - | Shift der. |

- **Menu:** W/S o flechas + ENTER. `H` historia, `I` controles. SALIR pide confirmacion: `Y` confirma y `N`/ESC cancela.
- **Seleccion de jugadores:** flechas izquierda/derecha eligen 1, 2 o 3; ENTER confirma.
- **Partida:** `P` pausa (ESC en pausa vuelve al menu). ENTER avanza entre rondas. Si todos pierden sus vidas aparece GAME OVER.
- **Fin:** ENTER / R jugar de nuevo, M menu.
- **Objetos:** rayo amarillo (+300 y recarga dash), corazón (+1 vida), estrella (aturde rivales). En ambos niveles están colocados en distintos pisos; al tocarlos se recogen y reaparecen a los 10 segundos. En SPIDER CAVE también hay babas tóxicas que se deslizan por las plataformas.
- **Puntos:** +50 por cada piso nuevo, bonus por escapar, +500 por cada pisotón a la araña y -75/-100 al recibir daño.
- El escudo bloquea **un** golpe. Bajar (S/K/↓) atraviesa las plataformas finas. En una escalera, salto sube y bajar baja; izquierda/derecha la suelta.

## Cumplimiento de las reglas de la jam
| Requisito | Donde |
|-----------|-------|
| Homenaje a los 80 | Fondo synthwave, neones, estetica pixel art |
| Tipo arcade | Rondas cortas, puntuacion, hi-score guardado, dificultad creciente |
| Graficos y sonidos propios | `assets/sprites.py` (sprites y tiles) y `assets/audio.py` (17 efectos + 2 musicas chiptune) |
| Menu y pantalla de fin | `scenes/menu.py` -> `scenes/game.py` -> `scenes/gameover.py` (Victoria / Game Over + reintentar) |
| Pyxel + Python | Solo Python y Pyxel, sin IA de pago |
| Lore e instrucciones en el juego | `scenes/lore.py` e `scenes/instructions.py` |
| Diseno por componentes | `entities/`, `scenes/`, `assets/`, `core/`, `config.py`, `ui.py` |

## Estructura
```
main.py            arranque y cambio de escena
config.py          constantes y controles
ui.py              texto grande, paneles, fondo synthwave
assets/            sprites.py, audio.py (recursos propios)
core/              match.py (estado de partida), hiscore.py
entities/          player.py, enemy.py, powerup.py
scenes/            menu, lore, instructions, game, gameover
tools/export_pyxres.py   exporta los recursos a un .pyxres editable con `pyxel edit`
```

## Power-ups: dónde aparecen
Los tres objetos aparecen flotando en el escenario, no se crean desde un menú externo. Sus posiciones iniciales están declaradas en `scenes/game.py`, dentro de `self.powerups`. Cada objeto se instancia con `PowerUp(x, y, "energy"/"heart"/"zap")`. La lógica de recogida está en `GameScene.collect()` y el dibujo en `entities/powerup.py` + `assets/sprites.py`.

## Equipo
Rellenad aqui los nombres y roles (programacion, arte, sonido, niveles, lore).
