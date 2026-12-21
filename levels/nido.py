"""Nivel 4: NIDO DE ARANAS. Solo datos: la logica comun esta en scenes/game.py.

Cueva de las aranas: en vez de guardias patrullan aranas, mas rapidas.
Para comprobar los saltos:  python tools/check_levels.py
"""

LEVEL = {
    "name": "NIDO DE ARANAS",
    # Fondo que dibuja scenes/game.py (patio, bloque, torre o nido).
    "theme": "nido",
    # Plataformas: x, y (borde superior), ancho, alto. "solid" = no se atraviesa al bajar.
    "platforms": [
        {"x": 0, "y": 222, "w": 320, "h": 18, "solid": True},
        {"x": 8, "y": 183, "w": 92, "h": 7},
        {"x": 220, "y": 183, "w": 92, "h": 7},
        {"x": 108, "y": 153, "w": 104, "h": 7},
        {"x": 22, "y": 116, "w": 112, "h": 7},
        {"x": 186, "y": 116, "w": 112, "h": 7},
        {"x": 82, "y": 78, "w": 156, "h": 7},
        {"x": 12, "y": 42, "w": 92, "h": 7},
        {"x": 216, "y": 42, "w": 92, "h": 7},
    ],
    # Rampas: (x1, y1, x2, y2). Se recorren andando y unen dos alturas.
    "ramps": [
        (40, 183, 82, 153), (270, 183, 230, 153), (100, 116, 140, 78), (220, 116, 180, 78),
    ],
    # Escaleras: x = borde izquierdo, y0 = arriba, y1 = abajo, w = ancho de la zona de subida.
    "ladders": [
        {"x": 38, "y0": 183, "y1": 222, "w": 39},
        {"x": 255, "y0": 183, "y1": 222, "w": 39},
        {"x": 145, "y0": 153, "y1": 183, "w": 30},
        {"x": 50, "y0": 116, "y1": 153, "w": 38},
        {"x": 245, "y0": 116, "y1": 153, "w": 38},
        {"x": 140, "y0": 78, "y1": 116, "w": 38},
        {"x": 48, "y0": 42, "y1": 78, "w": 36},
        {"x": 250, "y0": 42, "y1": 78, "w": 36},
    ],
    # Puerta de salida: el jugador escapa al tocar este rectangulo (x, y, ancho, alto).
    "exit": {"x": 145, "y": 13, "w": 30, "h": 26},
    # Punto de aparicion de P1, P2 y P3.
    "spawns": [(24, 209), (155, 209), (286, 209)],
    # Tipo de enemigo: "guard" (guardia) o "spider" (arana).
    "enemy": "spider",
    # Enemigos: x, y, limite izquierdo, limite derecho, velocidad.
    "guards": [
        (22, 158, 8, 100, 0.88),
        (238, 158, 220, 312, 0.94),
        (120, 128, 108, 212, 0.82),
        (35, 91, 22, 134, 0.90),
        (205, 91, 186, 298, 0.98),
        (135, 57, 82, 238, 1.02),
        (144, 206, 0, 320, 0.92),
        (10, 25, 8, 105, 0.76),
        (226, 25, 216, 312, 0.86),
    ],
}
