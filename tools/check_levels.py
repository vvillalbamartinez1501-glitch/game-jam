"""Comprueba que todas las plataformas de todos los niveles se pueden alcanzar.

Regla de instrucciones_desarrollo.md (seccion 5):
    alcance vertical permitido = altura maxima de salto - altura del jugador

La altura del salto se mide simulando la fisica real de entities/player.py.
Uso (desde la carpeta del juego):  python tools/check_levels.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import levels
from entities.player import Player

WALK_SPEED = 1.55   # velocidad horizontal normal (sin dash ni power-ups)


def simulate_jump(jump_speed):
    """Devuelve la lista de alturas de los pies en cada frame del salto (subida y bajada)."""
    vy, height, heights = -jump_speed, 0.0, []
    while True:
        vy = min(vy + Player.GRAVITY, Player.MAX_FALL_SPEED)
        height -= vy
        if height < 0:
            return heights
        heights.append(height)


def horizontal_gap(a, b):
    """Distancia horizontal entre dos plataformas (0 si se solapan)."""
    return max(0, max(a["x"], b["x"]) - min(a["x"] + a["w"], b["x"] + b["w"]))


def check_level(level, heights, allowed):
    problems = []
    # Las rampas no son destino: son caminos que llegan a una plataforma.
    platforms = [p for p in level["platforms"] if not p.get("slope")]
    ramp_ends = []
    for r in level["platforms"]:
        if r.get("slope"):
            ramp_ends += [(r["x"], r["y"]), (r["x"] + r["w"], r["y2"])]
    ladder_tops = {(lad["y0"], lad["x"] + lad.get("w", 9) / 2) for lad in level["ladders"]}
    bottom = max(p["y"] for p in platforms)
    for target in platforms:
        if target["y"] == bottom:
            continue
        by_ladder = any(y0 == target["y"] and target["x"] <= x <= target["x"] + target["w"]
                        for y0, x in ladder_tops)
        by_ramp = any(y == target["y"] and target["x"] - 4 <= x <= target["x"] + target["w"] + 4
                      for x, y in ramp_ends)
        by_jump = False
        for start in platforms:
            dy = start["y"] - target["y"]
            if dy <= 0 or dy > allowed:
                continue
            # Frames en los que los pies estan por encima de la plataforma destino.
            frames_above = sum(1 for h in heights if h >= dy)
            if horizontal_gap(start, target) <= WALK_SPEED * frames_above:
                by_jump = True
                break
        if not by_jump:
            how = ("solo por escalera" if by_ladder else
                   "solo por rampa" if by_ramp else "INALCANZABLE")
            problems.append("  plataforma x=%d y=%d w=%d: %s" % (target["x"], target["y"], target["w"], how))
    top = min(p["y"] for p in platforms)
    exit_bottom = level["exit"]["y"] + level["exit"]["h"]
    if top - exit_bottom > max(heights):
        problems.append("  la puerta EXIT esta demasiado alta: no se puede tocar saltando")
    return problems


def main():
    heights = simulate_jump(Player.JUMP_SPEED)
    max_jump = max(heights)
    allowed = max_jump - Player.HEIGHT
    print("Salto maximo: %.1f px   altura del jugador: %d px   alcance permitido: %.1f px"
          % (max_jump, Player.HEIGHT, allowed))
    failed = False
    seen = set()
    for round_number in range(1, len(levels.LEVELS) + 1):
        level = levels.get_level(round_number)
        if level["name"] in seen:
            continue
        seen.add(level["name"])
        problems = check_level(level, heights, allowed)
        unreachable = [p for p in problems if "INALCANZABLE" in p or "EXIT" in p]
        print("\nNivel %s: %s" % (level["name"], "OK" if not problems else ""))
        for line in problems:
            print(line)
        failed = failed or bool(unreachable)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
