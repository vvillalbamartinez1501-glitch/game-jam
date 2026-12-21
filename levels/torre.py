"""Nivel 3: TORRE NOCTURNA. Solo datos: la logica comun esta en scenes/game.py.

Torre exterior de noche: plataformas largas y siluetas de torres.
Para comprobar los saltos:  python tools/check_levels.py
"""

LEVEL = {
    "name": "TORRE NOCTURNA",
    # Fondo que dibuja scenes/game.py (patio, bloque, torre o nido).
    "theme": "torre",
    # Plataformas: x, y (borde superior), ancho, alto. "solid" = no se atraviesa al bajar.
    "platforms": [
        {"x": 0, "y": 222, "w": 320, "h": 18, "solid": True},
        {"x": 18, "y": 188, "w": 284, "h": 7},
        {"x": 20, "y": 148, "w": 92, "h": 7},
        {"x": 208, "y": 148, "w": 92, "h": 7},
        {"x": 104, "y": 112, "w": 112, "h": 7},
        {"x": 12, "y": 76, "w": 100, "h": 7},
        {"x": 208, "y": 76, "w": 100, "h": 7},
        {"x": 104, "y": 42, "w": 112, "h": 7},
    ],
    # Rampas: (x1, y1, x2, y2). Se recorren andando y unen dos alturas.
    "ramps": [
        (60, 188, 100, 148), (245, 148, 205, 112), (110, 112, 65, 76), (210, 76, 165, 42),
    ],
    # Escaleras: x = borde izquierdo, y0 = arriba, y1 = abajo, w = ancho de la zona de subida.
    "ladders": [
        {"x": 45, "y0": 188, "y1": 222, "w": 38},
        {"x": 245, "y0": 188, "y1": 222, "w": 38},
        {"x": 55, "y0": 148, "y1": 188, "w": 35},
        {"x": 245, "y0": 148, "y1": 188, "w": 35},
        {"x": 140, "y0": 112, "y1": 148, "w": 35},
        {"x": 45, "y0": 76, "y1": 112, "w": 35},
        {"x": 245, "y0": 76, "y1": 112, "w": 35},
        {"x": 140, "y0": 42, "y1": 76, "w": 35},
    ],
    # Puerta de salida: el jugador escapa al tocar este rectangulo (x, y, ancho, alto).
    "exit": {"x": 145, "y": 13, "w": 30, "h": 26},
    # Punto de aparicion de P1, P2 y P3.
    "spawns": [(24, 209), (155, 209), (286, 209)],
    # Tipo de enemigo: "guard" (guardia) o "spider" (arana).
    "enemy": "guard",
    # Enemigos: x, y, limite izquierdo, limite derecho, velocidad.
    "guards": [
        (40, 176, 18, 302, 0.580),
        (35, 136, 20, 112, 0.615),
        (245, 136, 208, 300, 0.650),
        (145, 100, 104, 216, 0.685),
        (35, 64, 12, 112, 0.720),
        (245, 64, 208, 308, 0.755),
    ],
}
