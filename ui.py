"""Utilidades de dibujo compartidas por las escenas (texto, paneles, fondo retro)."""
import random
import pyxel
import config

_glyph_cache = {}
_rng = random.Random(1984)
_STARS = [(_rng.randrange(config.WIDTH), _rng.randrange(0, 92), _rng.randrange(3)) for _ in range(40)]


def text(x, y, s, col, shadow=None):
    if shadow is not None:
        pyxel.text(x + 1, y + 1, s, shadow)
    pyxel.text(x, y, s, col)


# Las pantallas de menu se disenaron para 240 px de ancho: OX las centra en la pantalla actual.
OX = (config.WIDTH - 240) // 2


def text_c(y, s, col, shadow=None):
    text((config.WIDTH - len(s) * 4) // 2, y, s, col, shadow)


def panel(x, y, w, h, border=10, fill=0):
    pyxel.rect(x, y, w, h, fill)
    pyxel.rectb(x, y, w, h, border)


def _glyphs(s):
    pts = _glyph_cache.get(s)
    if pts is None:
        img = pyxel.images[2]            # banco 2 = lienzo auxiliar para texto grande
        img.rect(0, 0, len(s) * 4 + 4, 8, 0)
        img.text(0, 0, s, 7)
        pts = [(x, y) for y in range(6) for x in range(len(s) * 4) if img.pget(x, y) == 7]
        _glyph_cache[s] = pts
    return pts


def big_text(x, y, s, scale=2, colors=(10,), shadow=None):
    """Texto ampliado con degradado vertical opcional (estilo neon de los 80)."""
    pts = _glyphs(s)
    if shadow is not None:
        for px, py in pts:
            pyxel.rect(x + px * scale + 2, y + py * scale + 2, scale, scale, shadow)
    for px, py in pts:
        col = colors[min(py * len(colors) // 6, len(colors) - 1)]
        pyxel.rect(x + px * scale, y + py * scale, scale, scale, col)


def big_text_c(y, s, scale=2, colors=(10,), shadow=None):
    big_text((config.WIDTH - len(s) * 4 * scale) // 2, y, s, scale, colors, shadow)


def blink(period=30, on=20):
    return pyxel.frame_count % period < on


def synth_bg(horizon=104):
    """Fondo synthwave: estrellas, sol rayado y rejilla en perspectiva."""
    pyxel.cls(0)
    for x, y, ph in _STARS:
        if (pyxel.frame_count // 15 + ph) % 3:
            pyxel.pset(x, y, 7 if ph else 6)
    cx = config.WIDTH // 2
    pyxel.circ(cx, horizon, 32, 8)
    pyxel.circ(cx, horizon, 26, 9)
    pyxel.circ(cx, horizon, 17, 10)
    for dy, h in ((-22, 1), (-17, 2), (-12, 2), (-7, 3), (-3, 3)):
        pyxel.rect(cx - 34, horizon + dy, 68, h, 0)
    pyxel.rect(0, horizon, config.WIDTH, config.HEIGHT - horizon, 0)
    pyxel.line(0, horizon, config.WIDTH, horizon, 14)
    shift = (pyxel.frame_count * 0.04) % 1.0
    for k in range(11):
        z = k + shift
        y = horizon + int(z * z * 0.75) + 1
        if y < config.HEIGHT:
            pyxel.line(0, y, config.WIDTH, y, 2)
    for i in range(-12, 13):
        pyxel.line(cx + i * 3, horizon, cx + i * 34, config.HEIGHT, 14 if i % 4 == 0 else 2)
