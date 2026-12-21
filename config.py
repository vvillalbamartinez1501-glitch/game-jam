import pyxel


WIDTH = 160
HEIGHT = 144
FPS = 30
TITLE = "PRISON BREAKDOWN"

COLORS = {
    "black": 0,
    "navy": 1,
    "purple": 2,
    "green": 3,
    "brown": 4,
    "gray": 5,
    "light_gray": 6,
    "white": 7,
    "red": 8,
    "orange": 9,
    "yellow": 10,
    "lime": 11,
    "cyan": 12,
    "blue": 13,
    "pink": 14,
    "peach": 15,
}

PLAYER_CONTROLS = (
    (pyxel.KEY_A, pyxel.KEY_D, pyxel.KEY_W, pyxel.KEY_S, pyxel.KEY_Q, pyxel.KEY_E),
    (pyxel.KEY_J, pyxel.KEY_L, pyxel.KEY_I, pyxel.KEY_K, pyxel.KEY_U, pyxel.KEY_O),
    (
        (pyxel.KEY_KP_4, pyxel.KEY_LEFT),
        (pyxel.KEY_KP_6, pyxel.KEY_RIGHT),
        (pyxel.KEY_KP_8, pyxel.KEY_UP),
        (pyxel.KEY_KP_5, pyxel.KEY_DOWN),
        (pyxel.KEY_KP_7, pyxel.KEY_MINUS),
        (pyxel.KEY_KP_9, pyxel.KEY_RSHIFT),
    ),
)

PLAYER_CONTROL_LABELS = (
    "P1 WASD; PODER Q/E",
    "P2 IJKL; PODER U/O",
    "P3 NUMPAD 8456; PODER 7/9",
    "ALT FLECHAS; PODER -/SHIFT DER.",
)

