"""Record de puntos guardado en un fichero de texto junto al juego."""
import config


def load():
    try:
        with open(config.HISCORE_FILE, "r", encoding="utf-8") as f:
            return max(0, int(f.read().strip()))
    except (OSError, ValueError):
        return 0


def save(value):
    try:
        with open(config.HISCORE_FILE, "w", encoding="utf-8") as f:
            f.write(str(int(value)))
    except OSError:
        pass  # si no se puede escribir, el juego sigue sin record persistente
