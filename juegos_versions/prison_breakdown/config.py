import pyxel

WIDTH = 240
HEIGHT = 180
FPS = 30
TITLE = "PRISON BREAKDOWN"

COLORS = {
    "black": 0, "navy": 1, "purple": 2, "green": 3,
    "brown": 4, "gray": 5, "light_gray": 6, "white": 7,
    "red": 8, "orange": 9, "yellow": 10, "lime": 11,
    "cyan": 12, "blue": 13, "pink": 14, "peach": 15,
}

# Teclas: izquierda, derecha, salto, bajar, habilidad 1, habilidad 2
PLAYER_CONTROLS = [
    (pyxel.KEY_A, pyxel.KEY_D, pyxel.KEY_W, pyxel.KEY_S, pyxel.KEY_Q, pyxel.KEY_E),
    (pyxel.KEY_J, pyxel.KEY_L, pyxel.KEY_I, pyxel.KEY_K, pyxel.KEY_U, pyxel.KEY_O),
    (pyxel.KEY_4, pyxel.KEY_6, pyxel.KEY_8, pyxel.KEY_5, pyxel.KEY_7, pyxel.KEY_9),
]
PLAYER_COLORS = [11, 12, 14]
