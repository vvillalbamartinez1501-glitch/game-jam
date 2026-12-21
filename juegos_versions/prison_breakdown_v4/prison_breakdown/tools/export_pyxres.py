"""Exporta los sprites y sonidos del juego a assets/arcade.pyxres.

Uso (desde la carpeta del juego):  python tools/export_pyxres.py
Despues se puede abrir con:        pyxel edit assets/arcade.pyxres
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pyxel
import assets

pyxel.init(16, 16, title="export")
assets.load()
pyxel.save(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "arcade.pyxres"))
print("Exportado assets/arcade.pyxres")
