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
Tres presos se fugan a la vez, pero solo uno cruza la puerta **EXIT** del tejado.
La partida son **3 rondas**; los puntos se acumulan y gana quien mas tenga al final.
Cada ronda es mas dura: mas guardias, mas rapidos y menos tiempo.

| Jugador | Mover | Saltar | Bajar | Dash | Escudo |
|---------|-------|--------|-------|------|--------|
| P1 | A / D | W | S | Q | E |
| P2 | J / L | I | K | U | O |
| P3 | Flechas ← → | ↑ | ↓ | - | Shift der. |

- **Menu:** W/S o flechas + ENTER. `H` historia, `I` controles, ESC sale.
- **Partida:** `P` pausa (ESC en pausa vuelve al menu). ENTER avanza entre rondas.
- **Fin:** ENTER / R jugar de nuevo, M menu.
- **Objetos:** rayo amarillo (+300 y recarga dash), corazon (+1 vida), estrella (aturde rivales).
- **Puntos:** +50 por cada piso nuevo, +1000 y bonus de tiempo al escapar, -100 al ser golpeado.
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

## Equipo
Rellenad aqui los nombres y roles (programacion, arte, sonido, niveles, lore).
