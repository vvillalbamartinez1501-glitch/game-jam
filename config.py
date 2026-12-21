import os
import pyxel

WIDTH = 640
HEIGHT = 360
FPS = 30
TITLE = "PRISON BREAKDOWN"

# Partida arcade: varias rondas, cada una mas dificil.
MAX_ROUNDS = 5           # un nivel distinto por ronda (ver levels/)
ROUND_SECONDS = 60       # duracion de la ronda 1
ROUND_TIME_STEP = 5      # segundos que se restan en cada ronda siguiente
START_LIVES = 3
POWERUP_SPAWN_SECONDS = 10
BOOST_DURATION_SECONDS = 8
TROLL_DURATION_SECONDS = 6

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
HISCORE_FILE = os.path.join(BASE_DIR, "hiscore.txt")

# Teclas: izquierda, derecha, salto, bajar, dash/Boost, usar Boost, usar Troll
PLAYER_CONTROLS = [
    (pyxel.KEY_A, pyxel.KEY_D, pyxel.KEY_W, pyxel.KEY_S, pyxel.KEY_Q, pyxel.KEY_Q, pyxel.KEY_E),
    (pyxel.KEY_J, pyxel.KEY_L, pyxel.KEY_I, pyxel.KEY_K, pyxel.KEY_U, pyxel.KEY_U, pyxel.KEY_O),
    (pyxel.KEY_LEFT, pyxel.KEY_RIGHT, pyxel.KEY_UP, pyxel.KEY_DOWN, pyxel.KEY_MINUS, pyxel.KEY_MINUS, pyxel.KEY_RSHIFT),
]
# Nombre de cada tecla para la pantalla de controles, en el mismo orden que arriba
# (mover, saltar, bajar, dash, Boost, Troll). Si cambias una tecla, cambia tambien su nombre.
PLAYER_KEY_LABELS = [
    ("A/D", "W", "S", "Q", "Q", "E"),
    ("J/L", "I", "K", "U", "U", "O"),
    ("IZQ/DER", "ARRIBA", "ABAJO", "-", "-", "RSHIFT"),
]
PLAYER_COLORS = [11, 12, 14]
