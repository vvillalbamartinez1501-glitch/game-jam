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
La partida son **3 rondas**; los puntos se acumulan y gana quien mas tenga al final.
Cada ronda es mas dura: mas guardias, mas rapidos y menos tiempo.

| Jugador | Mover | Saltar | Bajar | Dash | Usar Boost | Usar Troll |
|---------|-------|--------|-------|------|------------|------------|
| P1 | A / D | W | S | Q | F | E |
| P2 | J / L | I | K | U | H | O |
| P3 | Flechas ← → | ↑ | ↓ | - | ENTER | Shift der. |

- **Menu:** W/S o flechas + ENTER. `H` historia, `I` controles. SALIR pide confirmacion: `Y` confirma y `N`/ESC cancela.
- **Seleccion de jugadores:** flechas izquierda/derecha eligen 1, 2 o 3; ENTER confirma.
- **Partida:** `P` pausa (ESC en pausa vuelve al menu). ENTER avanza entre rondas. Si todos pierden sus vidas aparece GAME OVER.
- **Fin:** ENTER / R jugar de nuevo (con el mismo numero de jugadores), M menu. Si hay empate a puntos gana quien haya escapado mas veces.
- **Power-ups:** cada jugador tiene dos espacios independientes (Boost y Troll), visibles junto a las vidas y la puntuacion. Boost mejora durante 8 segundos al jugador que lo usa; Troll perjudica durante 6 segundos al resto. Los efectos posibles son aumento de velocidad o salto, y ralentizacion o bloqueo del salto. Aparece uno al iniciar cada ronda y luego cada 10 segundos, en una plataforma aleatoria. Un espacio ocupado no impide recoger el otro tipo.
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
levels/            datos de cada nivel (carcel.py) y registro de niveles
scenes/            menu, lore, instructions, game, gameover
tools/export_pyxres.py   exporta los recursos a un .pyxres editable con `pyxel edit`
tools/check_levels.py    comprueba que todas las plataformas se alcanzan con el salto real
```

## Anadir un nivel
1. Copia `levels/carcel.py` con otro nombre y cambia plataformas, escaleras, salida, guardias y puntos de aparicion.
2. Anadelo a la lista `LEVELS` de `levels/__init__.py` (ronda 1 = primer nivel, ronda 2 = segundo...).
3. Ejecuta `python tools/check_levels.py`: comprueba la regla de saltos de `instrucciones_desarrollo.md` (seccion 5) con la fisica real del jugador.

## Power-ups: tipos y aparición
`BoostPowerUp` y `TrollPowerUp` están definidos en `entities/powerup.py`, separados de los niveles. Cada instancia elige un efecto temporal de su categoría. Boost solo afecta a quien lo usa; Troll afecta a los demás jugadores activos. Cada jugador tiene un espacio independiente por categoría. `GameScene` genera un power-up al iniciar cada ronda y cada 10 segundos sobre una plataforma.

## Equipo
Rellenad aqui los nombres y roles (programacion, arte, sonido, niveles, lore).
