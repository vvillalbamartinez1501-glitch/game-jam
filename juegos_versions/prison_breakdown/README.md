# PRISON BREAKDOWN — Arcade build

Juego arcade competitivo local para 3 jugadores, creado con Python + Pyxel.

## Ejecutar
```bash
pip install -r requirements.txt
python main.py
```

## Controles
- P1: A/D mover, W saltar, Q dash, E escudo.
- P2: J/L mover, I saltar, U dash, O escudo.
- P3: 4/6 mover, 8 saltar, 7 dash, 9 escudo. K/5 baja (reservado).
- ENTER: avanzar a resultados / iniciar; R o ENTER reintentar en resultados; M menú.

## Cómo se juega
Llega a la puerta EXIT en la parte superior antes que tus rivales. Tienes 3 vidas.
Evita a los guardias, recoge objetos y usa el dash y el escudo con cabeza.
La velocidad de los guardias aumenta a medida que pasa el tiempo.

## Reglas técnicas
- Solo Python + Pyxel para el motor, gráficos y audio.
- Arquitectura modular: configuración, entidades y escenas.
- `update()` contiene lógica; `draw()` contiene renderizado.
- Flujo menú → partida → resultados → reintentar.
- Gráficos originales dibujados con primitivas Pyxel; no se usan assets comerciales.
