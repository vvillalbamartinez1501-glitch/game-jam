"""Nivel 2: BLOQUE DE MAXIMA. Solo datos: la logica comun esta en scenes/game.py.

Bloque de maxima seguridad: hormigon frio, barrotes y luces rojas.
Para comprobar los saltos:  python tools/check_levels.py
"""

LEVEL = {
    "name": "BLOQUE DE MAXIMA",
    # Fondo que dibuja scenes/game.py (patio, bloque, torre o nido).
    "theme": "bloque",
    # Plataformas: x, y (borde superior), ancho, alto. "solid" = no se atraviesa al bajar.
    "platforms": [
        {"x": 0, "y": 222, "w": 320, "h": 18, "solid": True},
        {"x": 10, "y": 184, "w": 78, "h": 7},
        {"x": 232, "y": 184, "w": 78, "h": 7},
        {"x": 92, "y": 158, "w": 136, "h": 7},
        {"x": 15, "y": 119, "w": 105, "h": 7},
        {"x": 200, "y": 119, "w": 105, "h": 7},
        {"x": 82, "y": 82, "w": 156, "h": 7},
        {"x": 12, "y": 48, "w": 88, "h": 7},
        {"x": 220, "y": 48, "w": 88, "h": 7},
    ],
    # Rampas: (x1, y1, x2, y2). Se recorren andando y unen dos alturas.
    "ramps": [
        (55, 184, 100, 158), (228, 158, 270, 119), (100, 119, 140, 82), (190, 82, 235, 48),
    ],
    # Escaleras: x = borde izquierdo, y0 = arriba, y1 = abajo, w = ancho de la zona de subida.
    "ladders": [
        {"x": 42, "y0": 184, "y1": 222, "w": 38},
        {"x": 245, "y0": 184, "y1": 222, "w": 38},
        {"x": 105, "y0": 158, "y1": 184, "w": 26},
        {"x": 35, "y0": 119, "y1": 158, "w": 38},
        {"x": 245, "y0": 119, "y1": 158, "w": 38},
        {"x": 105, "y0": 82, "y1": 119, "w": 35},
        {"x": 45, "y0": 48, "y1": 82, "w": 35},
        {"x": 245, "y0": 48, "y1": 82, "w": 35},
    ],
    # Puerta de salida: el jugador escapa al tocar este rectangulo (x, y, ancho, alto).
    "exit": {"x": 145, "y": 13, "w": 30, "h": 26},
    # Punto de aparicion de P1, P2 y P3.
    "spawns": [(24, 209), (155, 209), (286, 209)],
    # Tipo de enemigo: "guard" (guardia) o "spider" (arana).
    "enemy": "guard",
    # Enemigos: x, y, limite izquierdo, limite derecho, velocidad.
    "guards": [
        (20, 172, 10, 88, 0.580),
        (255, 172, 232, 310, 0.615),
        (120, 146, 92, 228, 0.650),
        (35, 107, 15, 120, 0.685),
        (230, 107, 200, 305, 0.720),
        (120, 70, 82, 238, 0.755),
    ],
}
