# Prison Breakdown

Prototipo arcade retro multijugador para Python y Pyxel.

## Historia

Erais socios y intentasteis robar un banco, pero el plan fracasó. Ahora os encontráis atrapados en una cárcel digital y vuestra única salida es superar niveles juntos, aunque solo uno pueda escapar de cada uno.

## Ejecutar

```powers
pip install -r requirements.txt
python main.py
```

## Controles

| Jugador | Movimiento | Poder 1 | Poder 2 |
|---|---|---|---|
| P1 | WASD | Q | E |
| P2 | J/K/L/U* | U | O |
| P3 | 4/5/6/8 | 7 | 9 |

\*P2 usa J izquierda, L derecha, U arriba y K abajo.

## Estructura

- `main.py`: arranque y bucle principal.
- `config.py`: resolución, FPS y paleta.
- `entities/`: jugador, enemigos y power-ups.
- `scenes/`: menú, instrucciones, partida y resultados.
- `assets/`: recursos gráficos y de audio del proyecto.