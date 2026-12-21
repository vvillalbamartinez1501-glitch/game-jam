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
    "boost_steal": [
        "000880000", "008990800", "089aaa980", "89aaaaa98", "089aaa980",
        "008990800", "000880000", "000000000", "000000000",
    ],
    "boost_threat": [
        "008888800", "089999980", "89a8a8a98", "89aaaaa98", "089a8a980",
        "008a8a800", "000a0a000", "000000000", "000000000",
    ],
    "boost_shield": [
        "000888000", "008999800", "089aaa980", "89aaaaa98", "89aaaaa98",
        "089aaa980", "008aaa800", "000a9a000", "000080000",
    ],
    "boost_ghost": [
        "008888800", "089999980", "89aaaaa98", "89a9aaa98", "89aaaaa98",
        "89a9aaa98", "89aaaaa98", "089a9a980", "008000800",
    ],
    "boost_teleport": [
        "000800000", "008900000", "089a88800", "89aaaaa98", "089a88800",
        "008900000", "000800000", "000000000", "000000000",
    ],
    "boost_checkpoint": [
        "088000000", "08a800000", "08aaa8000", "08a9a9800", "08aaa8000",
        "08a800000", "088000000", "088888880", "000000000",
    ],
    "troll_honey": [
        "000cc0000", "00c11c000", "0c1221c00", "c122221c0", "0c1221c00",
        "00c11c000", "000cc0000", "000000000", "000000000",
    ],
    "troll_earthquake": [
        "0000c0000", "00c0dc000", "0c0dddc00", "c0dd2dd2c", "0dc2d2dc0",
        "00d2d2d00", "00cd2dc00", "00c000c00", "000000000",
    ],
    "troll_lightning": [
        "0000c0000", "000cc0000", "00c2c0000", "0c22c0000", "0222c0000",
        "0002c0000", "000cc0000", "000c00000", "000000000",
    ],
    "troll_invert": [
        "000c00000", "00c2c0000", "0c222c000", "c22222c00", "002220000",
        "002220000", "00c222c00", "000c2c000", "0000c0000",
    ],
    "troll_attack_horizontal": [
        "000000000", "000c00000", "00c2c0000", "0c222c000", "c2222222c",
        "0c222c000", "00c2c0000", "000c00000", "000000000",
    ],
    "troll_attack_vertical": [
        "0000c0000", "000c2c000", "000c2c000", "00c222c00", "00c222c00",
        "0c22222c0", "0c22222c0", "c2222222c", "000000000",
    ],
    "troll_together": [
        "00c000c00", "0c20002c0", "c2200022c", "c2200022c", "0c20002c0",
        "00c000c00", "000c2c000", "0000c0000", "000000000",
    ],
}
ITEM_UV = {name: (index * 9, 32) for index, name in enumerate(ITEM_FRAMES)}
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


def draw_bartender(x, y):
    """Bartender pixelado en la cabina superior de la discoteca."""
    pyxel.rect(x + 2, y + 2, 10, 7, 9)
    pyxel.rect(x + 3, y, 8, 3, 7)
    pyxel.rect(x + 4, y + 4, 2, 2, 0)
    pyxel.rect(x + 8, y + 4, 2, 2, 0)
    pyxel.rect(x + 1, y + 9, 12, 4, 12)
    pyxel.rect(x, y + 13, 14, 2, 7)
    pyxel.rect(x + 11, y + 8, 5, 2, 6)


def draw_ice_cube(x, y, spin=0):
    """Cubo brillante con una pequeña marca que gira mientras rueda."""
    pyxel.rect(x, y + 1, 6, 5, 12)
    pyxel.rect(x + 1, y, 4, 6, 7)
    pyxel.rect(x + 1, y + 1, 2, 2, 6)
    pyxel.pset(x + 2 + ((spin // 5) % 3), y + 4, 12)


def draw_drink(x, y, color, spin=0):
    # Vaso pixelado con bebida de color; se inclina visualmente al rodar.
    pyxel.rect(x + 1, y, 5, 1, 7)
    pyxel.rect(x + 1, y + 1, 5, 4, color)
    pyxel.line(x + 1, y + 5, x + 5, y + 5, 7)
    pyxel.line(x + 2 + ((spin // 5) % 3), y, x + 4, y - 2, 10)


def draw_item(x, y, kind):
    u, v = ITEM_UV[kind]
    pyxel.blt(x, y, 0, u, v, ITEM_SIZE, ITEM_SIZE, 0)


def draw_heart(x, y, full=True):
    if not full:
        pyxel.pal(8, 5)
    pyxel.blt(x, y, 0, HEART_UV[0], HEART_UV[1], 5, 5, 0)
    pyxel.pal()


def draw_bricks(x0, y0, x1, y1):
    for x in range(x0, x1, 16):
        for y in range(y0, y1, 16):
            pyxel.blt(x, y, 0, BRICK_UV[0], BRICK_UV[1], 16, 16)


def draw_platform(p):
    """Dibuja una plataforma: fila de tiles arriba y relleno si es gruesa."""
    x, y, w, h = p["x"], p["y"], p["w"], p["h"]
    for tx in range(x, x + w, 8):
        pyxel.blt(tx, y, 0, PLATFORM_UV[0], PLATFORM_UV[1], min(8, x + w - tx), 6)
    if h > 6:
        pyxel.rect(x, y + 6, w, h - 6, 4)
        pyxel.rect(x, y + 6, w, 1, 1)


def draw_ladder(x, y0, y1):
    for yy in range(y0, y1, 8):
        pyxel.blt(x, yy, 0, LADDER_UV[0], LADDER_UV[1], 9, min(8, y1 - yy), 0)
