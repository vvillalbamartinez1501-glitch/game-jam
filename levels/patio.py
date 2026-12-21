"""Nivel 1: PATIO DE PRISION. Solo datos: la logica comun esta en scenes/game.py.

Patio de la prision: el mapa base, simetrico, con rampas entre pisos.
Para comprobar los saltos:  python tools/check_levels.py
"""

LEVEL = {
    "name": "PATIO DE PRISION",
    # Fondo que dibuja scenes/game.py (patio, bloque, torre o nido).
    "theme": "patio",
    # Plataformas: x, y (borde superior), ancho, alto. "solid" = no se atraviesa al bajar.
    "platforms": [
        {"x": 0, "y": 222, "w": 320, "h": 18, "solid": True},
        {"x": 12, "y": 180, "w": 112, "h": 7},
        {"x": 196, "y": 180, "w": 112, "h": 7},
        {"x": 74, "y": 140, "w": 172, "h": 7},
        {"x": 12, "y": 100, "w": 112, "h": 7},
        {"x": 196, "y": 100, "w": 112, "h": 7},
        {"x": 86, "y": 60, "w": 148, "h": 7},
    ],
    # Rampas: (x1, y1, x2, y2). Se recorren andando y unen dos alturas.
    "ramps": [
        (116, 180, 158, 140), (204, 140, 244, 100), (80, 100, 118, 60), (20, 222, 72, 180),
    ],
    # Escaleras: x = borde izquierdo, y0 = arriba, y1 = abajo, w = ancho de la zona de subida.
    "ladders": [
        {"x": 35, "y0": 180, "y1": 222, "w": 35},
        {"x": 245, "y0": 180, "y1": 222, "w": 35},
        {"x": 110, "y0": 140, "y1": 180, "w": 30},
        {"x": 180, "y0": 140, "y1": 180, "w": 30},
        {"x": 40, "y0": 100, "y1": 140, "w": 30},
        {"x": 250, "y0": 100, "y1": 140, "w": 30},
        {"x": 115, "y0": 60, "y1": 100, "w": 35},
        {"x": 205, "y0": 60, "y1": 100, "w": 35},
    ],
    # Puerta de salida: el jugador escapa al tocar este rectangulo (x, y, ancho, alto).
    "exit": {"x": 145, "y": 13, "w": 30, "h": 26},
    # Punto de aparicion de P1, P2 y P3.
    "spawns": [(24, 209), (155, 209), (286, 209)],
    # Tipo de enemigo: "guard" (guardia) o "spider" (arana).
    "enemy": "guard",
    # Enemigos: x, y, limite izquierdo, limite derecho, velocidad.
    "guards": [
        (25, 168, 12, 124, 0.580),
        (220, 168, 196, 308, 0.615),
        (130, 128, 74, 246, 0.650),
        (35, 88, 12, 124, 0.685),
        (230, 88, 196, 308, 0.720),
    ],
}
