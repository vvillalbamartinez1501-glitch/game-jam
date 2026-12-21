"""Recursos propios del juego: sprites, tiles y sonidos creados por el equipo."""
from assets import sprites, audio


def load():
    sprites.build()
    audio.build()
