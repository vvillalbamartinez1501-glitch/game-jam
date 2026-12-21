"""Sprites y tiles propios, dibujados pixel a pixel en el banco de imagenes 0.

Cada fila es una cadena de digitos hexadecimales (0-f = colores de la paleta
de Pyxel). El color 0 es transparente. El cuerpo del preso usa el color 11 y se
cambia con pyxel.pal() para dar un color distinto a cada jugador.
"""
import pyxel

PLAYER_W, PLAYER_H = 10, 13
GUARD_W, GUARD_H = 10, 11

_HEAD = [
    "0007777000",
    "00ffffff00",
    "00f5ff5f00",
    "00ffffff00",
]
_BODY = [
    "0bbbbbbbb0",
    "fb7b7b7bbf",
    "fbbbbbbbbf",
    "fb7b7b7bbf",
    "0bbbbbbbb0",
    "00bbbbbb00",
]
PLAYER_FRAMES = {
    "idle": _HEAD + _BODY + ["00bb00bb00", "00bb00bb00", "0666006660"],
    "walk1": _HEAD + _BODY + ["0bb0000bb0", "0bb0000bb0", "0660000660"],
    "walk2": _HEAD + _BODY + ["000bbbb000", "000bbbb000", "0006666000"],
    "jump": _HEAD + [
        "fbbbbbbbbf", "fb7b7b7bbf", "0bbbbbbbb0", "0b7b7b7bb0", "0bbbbbbbb0",
        "00bbbbbb00", "0bb0000bb0", "0660000660", "0000000000",
    ],
}
PLAYER_UV = {"idle": (0, 0), "walk1": (10, 0), "walk2": (20, 0), "jump": (30, 0)}

_GUARD_TOP = [
    "0055555500",
    "00ffffff00",
    "00f5ff5f00",
    "0888888880",
    "f88877888f",
    "f88888888f",
    "0899999980",
    "0888888880",
    "0088888800",
]
GUARD_FRAMES = [
    _GUARD_TOP + ["0088008800", "0055005500"],
    _GUARD_TOP + ["0880000880", "0550000550"],
]
GUARD_UV = [(0, 16), (10, 16)]

ITEM_FRAMES = {
    "energy": [
        "aaaaaaaaa", "a000aa00a", "a00aa000a", "a0aaaaa0a", "a000aa00a",
        "a00aa000a", "a0a00000a", "a0000000a", "aaaaaaaaa",
    ],
    "heart": [
        "888888888", "800000008", "808808808", "808888808", "800888008",
        "800080008", "800000008", "800000008", "888888888",
    ],
    "zap": [
        "ccccccccc", "c000c000c", "c0c0c0c0c", "c00ccc00c", "c0ccccc0c",
        "c00ccc00c", "c0c0c0c0c", "c000c000c", "ccccccccc",
    ],
}
ITEM_UV = {"energy": (0, 32), "heart": (9, 32), "zap": (18, 32)}
ITEM_SIZE = 9

BRICK_UV = (0, 48)      # 16x16
PLATFORM_UV = (16, 48)  # 8x6
LADDER_UV = (24, 48)    # 9x8
HEART_UV = (40, 48)     # 5x5
HEART_ROWS = ["08080", "88888", "88888", "08880", "00800"]


def _put(img, u, v, rows):
    width = len(rows[0])
    for row in rows:
        if len(row) != width:
            raise ValueError("Sprite con filas de distinta anchura: " + row)
    img.set(u, v, rows)


def build():
    img = pyxel.images[0]
    img.cls(0)
    for name, rows in PLAYER_FRAMES.items():
        _put(img, PLAYER_UV[name][0], PLAYER_UV[name][1], rows)
    for i, rows in enumerate(GUARD_FRAMES):
        _put(img, GUARD_UV[i][0], GUARD_UV[i][1], rows)
    for name, rows in ITEM_FRAMES.items():
        _put(img, ITEM_UV[name][0], ITEM_UV[name][1], rows)
    _put(img, HEART_UV[0], HEART_UV[1], HEART_ROWS)

    # Tile de ladrillo de la pared de la carcel (16x16).
    u0, v0 = BRICK_UV
    for y in range(16):
        for x in range(16):
            offset = 8 if y >= 8 else 0
            mortar = (y % 8 == 7) or ((x + offset) % 16 == 15)
            img.pset(u0 + x, v0 + y, 1 if mortar else 2)
    # Tile de plataforma (8x6): borde naranja arriba, hierro marron debajo.
    u0, v0 = PLATFORM_UV
    for y in range(6):
        for x in range(8):
            col = 9 if y < 2 else 4
            if y >= 2 and x == 0:
                col = 5
            img.pset(u0 + x, v0 + y, col)
    img.pset(u0 + 4, v0 + 3, 5)
    # Escalera (9x8).
    u0, v0 = LADDER_UV
    for y in range(8):
        img.pset(u0, v0 + y, 10)
        img.pset(u0 + 8, v0 + y, 10)
    for x in range(9):
        img.pset(u0 + x, v0 + 3, 10)


def draw_player(x, y, frame, color, flip=False, player_id=1):
    u, v = PLAYER_UV[frame]
    pyxel.pal(11, color)
    pyxel.blt(x, y, 0, u, v, -PLAYER_W if flip else PLAYER_W, PLAYER_H, 0)
    pyxel.pal()
    # Accesorios unicos: se reconocen incluso cuando los jugadores se cruzan.
    if player_id == 1:       # gorra roja
        pyxel.rect(x + 1, y, 8, 2, 8)
        pyxel.rect(x + 6, y + 2, 4, 1, 9)
    elif player_id == 2:     # cinta azul y visor
        pyxel.rect(x + 1, y + 2, 8, 1, 13)
        pyxel.rect(x + 2, y + 4, 6, 1, 7)
    else:                    # pañuelo rosa y mechon
        pyxel.rect(x, y + 1, 3, 2, 14)
        pyxel.pset(x + 8, y + 2, 15)


def draw_guard(x, y, frame, flip=False):
    u, v = GUARD_UV[frame % 2]
    pyxel.blt(x, y, 0, u, v, -GUARD_W if flip else GUARD_W, GUARD_H, 0)


def draw_item(x, y, kind):
    u, v = ITEM_UV[kind]
    pyxel.blt(x, y, 0, u, v, ITEM_SIZE, ITEM_SIZE, 0)


def draw_heart(x, y, full=True):
    if not full:
        pyxel.pal(8, 5)
    pyxel.blt(x, y, 0, HEART_UV[0], HEART_UV[1], 5, 5, 0)
    pyxel.pal()


def draw_bricks(x0, y0, x1, y1):
    """Muro de prisión 16-bit: ladrillos sombreados, juntas y luces."""
    for y in range(y0, y1, 16):
        offset = 8 if ((y - y0) // 16) % 2 else 0
        for x in range(x0 - offset, x1, 16):
            # Sombra y volumen del ladrillo.
            pyxel.rect(x + 1, y + 1, 15, 15, 1)
            pyxel.rect(x, y, 14, 13, 5)
            pyxel.rect(x + 1, y + 1, 12, 3, 6)
            pyxel.rect(x + 1, y + 5, 12, 7, 2)
            pyxel.line(x + 2, y + 12, x + 12, y + 12, 1)
            pyxel.pset(x + 3, y + 6, 13)
            pyxel.pset(x + 10, y + 4, 13)
    # Juntas profundas para que el patrón no se convierta en ruido.
    for y in range(y0, y1, 16):
        pyxel.line(x0, y, x1, y, 0)


def draw_platform(p):
    """Plataforma metálica con borde iluminado, remaches y sombra."""
    x, y, w, h = p["x"], p["y"], p["w"], p["h"]
    pyxel.rect(x, y + 2, w, max(1, h - 2), 1)
    pyxel.rect(x, y, w, 2, 10)
    pyxel.line(x, y + 2, x + w - 1, y + 2, 9)
    pyxel.rect(x, y + 4, w, max(1, h - 4), 5)
    pyxel.line(x + 2, y + 5, x + w - 3, y + 5, 4)
    for xx in range(x + 5, x + w - 3, 16):
        pyxel.pset(xx, y + 1, 7)
        pyxel.pset(xx, y + min(h - 1, 5), 13)

def draw_ladder(x, y0, y1):
    for yy in range(y0, y1, 8):
        pyxel.blt(x, yy, 0, LADDER_UV[0], LADDER_UV[1], 9, min(8, y1 - yy), 0)
