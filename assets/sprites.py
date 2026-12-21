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

ITEM_SIZE = 9


def _boxed_item(rows, frame_color):
    if len(rows) != ITEM_SIZE - 2 or any(
            len(row) != ITEM_SIZE - 2 for row in rows):
        raise ValueError("El icono interior debe medir 7x7")
    return ([frame_color * ITEM_SIZE]
            + [frame_color + row + frame_color for row in rows]
            + [frame_color * ITEM_SIZE])


ITEM_FRAMES = {
    "boost_steal": _boxed_item([
        "0000000", "0a00000", "aa77777", "0000000",
        "77777aa", "00000a0", "0000000",
    ], "8"),
    "boost_threat": _boxed_item([
        "000a000", "00a8a00", "0a888a0", "a88888a",
        "a88a88a", "a88888a", "aaaaaaa",
    ], "a"),
    "boost_shield": _boxed_item([
        "00aaa00", "0a777a0", "a77777a", "a77777a",
        "0a777a0", "00a7a00", "000a000",
    ], "9"),
    "boost_ghost": _boxed_item([
        "0aaaaa0", "a77777a", "a70707a", "a77777a",
        "a77777a", "a70707a", "0a0a0a0",
    ], "7"),
    "boost_teleport": _boxed_item([
        "00aaa00", "0a777a0", "a7007a0", "a7a77a0",
        "a700aa7", "0a777a7", "00aaa00",
    ], "d"),
    "boost_checkpoint": _boxed_item([
        "a000000", "aa77700", "a777700", "aa77700",
        "a000000", "a000000", "aaaaaaa",
    ], "b"),
    "troll_honey": _boxed_item([
        "00aaa00", "0a777a0", "a7aaa7a", "a7a7a7a",
        "0a777a0", "00a0a00", "000a000",
    ], "a"),
    "troll_earthquake": _boxed_item([
        "0000000", "000d000", "00d2d00", "0d222d0",
        "d22d22d", "222d222", "00d0d00",
    ], "d"),
    "troll_lightning": _boxed_item([
        "000a900", "00a9900", "0a99900", "aaa9000",
        "0099900", "0099000", "0090000",
    ], "c"),
    "troll_invert": _boxed_item([
        "0a000a0", "aa000aa", "0aaaaa0", "a77777a",
        "0aaaaa0", "aa000aa", "0a000a0",
    ], "e"),
    "troll_attack_horizontal": _boxed_item([
        "00a0000", "0a98000", "a999aaa", "7777777",
        "a999aaa", "0a98000", "00a0000",
    ], "8"),
    "troll_attack_vertical": _boxed_item([
        "000c000", "000c000", "000c000", "000c000",
        "0c0c0c0", "00ccc00", "000c000",
    ], "c"),
    "troll_together": _boxed_item([
        "0a000a0", "a7777a0", "a7070a0", "0a777a0",
        "00a7a00", "00a7a00", "000a000",
    ], "d"),
}
ITEM_UV = {name: (index * 9, 32) for index, name in enumerate(ITEM_FRAMES)}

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
