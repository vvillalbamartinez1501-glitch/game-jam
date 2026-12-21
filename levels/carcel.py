"""Nivel 1: la carcel. Solo datos: la logica comun esta en scenes/game.py.

Para crear un nivel nuevo, copia este archivo, cambia los datos y registralo
en levels/__init__.py. Despues comprueba los saltos con:
    python tools/check_levels.py
"""

LEVEL = {
    "name": "CARCEL",
    # Plataformas: x, y (borde superior), ancho, alto. "solid" = no se atraviesa al bajar.
    "platforms": [
        {"x": 0, "y": 162, "w": 240, "h": 18, "solid": True},
        {"x": 8, "y": 132, "w": 82, "h": 6},
        {"x": 150, "y": 132, "w": 82, "h": 6},
        {"x": 55, "y": 103, "w": 130, "h": 6},
        {"x": 8, "y": 74, "w": 82, "h": 6},
        {"x": 150, "y": 74, "w": 82, "h": 6},
        {"x": 48, "y": 43, "w": 144, "h": 6},
    ],
    # Escaleras: x = borde izquierdo, y0 = arriba, y1 = abajo.
    "ladders": [
        {"x": 72, "y0": 132, "y1": 162}, {"x": 159, "y0": 132, "y1": 162},
        {"x": 62, "y0": 103, "y1": 132}, {"x": 170, "y0": 103, "y1": 132},
        {"x": 70, "y0": 74, "y1": 103}, {"x": 160, "y0": 74, "y1": 103},
        {"x": 60, "y0": 43, "y1": 74}, {"x": 170, "y0": 43, "y1": 74},
    ],
    # Puerta de salida: el jugador escapa al tocar este rectangulo (x, y, ancho, alto).
    "exit": {"x": 105, "y": 13, "w": 30, "h": 26},
    # Punto de aparicion de P1, P2 y P3.
    "spawns": [(18, 149), (115, 149), (211, 149)],
    # Guardias: x, y, limite izquierdo, limite derecho, velocidad.
    "guards": [
        (28, 121, 8, 88, 0.55),
        (169, 121, 150, 232, 0.62),
        (82, 92, 55, 185, 0.48),
        (20, 63, 8, 90, 0.58),
        (180, 63, 150, 232, 0.66),
    ],
    # Guardias que se suman a partir de cierta ronda (reto creciente).
    "extra_guards": {
        2: [(70, 32, 48, 192, 0.5)],      # vigila la puerta
        3: [(60, 151, 0, 240, 0.55)],     # ronda por el patio
    },
}
