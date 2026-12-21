import pyxel
import config
from entities.player import Player
from entities.enemy import Guard
from entities.powerup import PowerUp


class GameScene:
    def __init__(self, game):
        self.game = game
        self.timer = 60 * config.FPS
        self.frame = 0
        self.finished = False
        self.winner = None
        self.difficulty = 1.0
        self.message_timer = 90
        self.platforms = [
            {"x": 0, "y": 162, "w": 240, "h": 18},
            {"x": 8, "y": 132, "w": 82, "h": 6},
            {"x": 150, "y": 132, "w": 82, "h": 6},
            {"x": 55, "y": 103, "w": 130, "h": 6},
            {"x": 8, "y": 74, "w": 82, "h": 6},
            {"x": 150, "y": 74, "w": 82, "h": 6},
            {"x": 48, "y": 43, "w": 144, "h": 6},
        ]
        self.players = [Player(1, 18, 149), Player(2, 115, 149), Player(3, 211, 149)]
        self.guards = [
            Guard(28, 121, 8, 88, 0.55),
            Guard(169, 121, 150, 232, 0.62),
            Guard(82, 92, 55, 185, 0.48),
            Guard(20, 63, 8, 90, 0.58),
            Guard(180, 63, 150, 232, 0.66),
        ]
        self.powerups = [
            PowerUp(35, 119, "energy"),
            PowerUp(192, 119, "heart"),
            PowerUp(111, 90, "zap"),
            PowerUp(35, 61, "heart"),
            PowerUp(190, 61, "energy"),
        ]
        self.particles = []

    def update(self):
        if self.finished:
            if pyxel.btnp(pyxel.KEY_RETURN):
                self.show_results()
            return
        self.frame += 1
        self.timer -= 1
        self.difficulty = 1.0 + (60 * config.FPS - self.timer) / (60 * config.FPS) * 0.85
        if self.message_timer:
            self.message_timer -= 1

        # Actualizar cada entidad una sola vez por frame.
        for guard in self.guards:
            guard.update(self.difficulty)
        for item in self.powerups:
            item.update()

        for player in self.players:
            if not player.active:
                continue
            player.update(self.platforms)
            for guard in self.guards:
                if guard.hits(player) and player.take_hit():
                    player.score = max(0, player.score - 100)
                    self.burst(player.x + 4, player.y + 6, player.color)
            for item in self.powerups:
                if item.hits(player):
                    item.collected = True
                    if item.kind == "energy":
                        player.score += 300
                        player.cooldown_dash = 0
                    elif item.kind == "heart":
                        player.lives = min(3, player.lives + 1)
                        player.score += 100
                    else:
                        player.score += 150
                        for rival in self.players:
                            if rival is not player and rival.active:
                                rival.stun_timer = max(rival.stun_timer, 35)
                    self.burst(item.x + 4, item.y + 4, 10)

            # La puerta superior es la meta: exige tocarla, no solo saltar alto.
            if player.y + player.HEIGHT <= 39 and player.x + player.WIDTH > 105 and player.x < 135:
                player.score += 1000
                self.finish(player)
                break

        if self.timer <= 0:
            alive = [p for p in self.players if p.active]
            self.finish(max(alive, key=lambda p: p.score) if alive else None)

        self.update_particles()

        if sum(1 for p in self.players if p.active) == 0 and not self.finished:
            self.finish(None)

    def burst(self, x, y, color):
        for i in range(5):
            self.particles.append([float(x), float(y), (i - 2) * 0.45, -1.0 - (i % 2) * 0.4, 18, color])

    def update_particles(self):
        for p in self.particles:
            p[0] += p[2]
            p[1] += p[3]
            p[3] += 0.08
            p[4] -= 1
        self.particles = [p for p in self.particles if p[4] > 0]

    def finish(self, winner):
        if self.finished:
            return
        self.finished = True
        self.winner = winner
        for p in self.players:
            if p is not winner:
                p.active = False

    def show_results(self):
        from scenes.gameover import GameOverScene
        self.game.change_scene(GameOverScene(self.game, self.winner, self.players))

    def draw_background(self):
        pyxel.cls(1)
        # Bloques de pared y pequeñas luces de alarma.
        for x in range(0, config.WIDTH, 20):
            pyxel.line(x, 8, x, 161, 2)
        for y in range(12, 160, 20):
            pyxel.line(0, y, config.WIDTH, y, 2)
        for x in (12, 220):
            pyxel.rect(x, 18, 8, 3, 8 if pyxel.frame_count % 20 < 10 else 9)
        # Ventana de la salida
        pyxel.rect(105, 13, 30, 28, 0)
        pyxel.rectb(103, 11, 34, 32, 10)
        pyxel.rect(110, 17, 20, 24, 3)
        pyxel.text(111, 5, "EXIT", 10)

    def draw_platforms(self):
        for p in self.platforms:
            pyxel.rect(p["x"], p["y"], p["w"], p["h"], 4)
            pyxel.rect(p["x"], p["y"], p["w"], 2, 9)
            for x in range(p["x"] + 5, p["x"] + p["w"] - 2, 12):
                pyxel.line(x, p["y"] + 3, x, p["y"] + p["h"] - 1, 5)
        # Escaleras decorativas y transitables visualmente.
        for x, y0, y1 in [(98, 132, 162), (132, 103, 132), (98, 74, 103), (132, 43, 74)]:
            pyxel.line(x, y0, x, y1, 10)
            pyxel.line(x + 8, y0, x + 8, y1, 10)
            for yy in range(y0 + 4, y1, 6):
                pyxel.line(x, yy, x + 8, yy, 10)

    def draw_hud(self):
        pyxel.rect(0, 0, config.WIDTH, 11, 0)
        pyxel.text(4, 2, "PRISON BREAKDOWN", 7)
        pyxel.text(174, 2, "TIME " + str(max(0, self.timer // config.FPS)).zfill(2), 10)
        for i, p in enumerate(self.players):
            x = 4 + i * 79
            pyxel.rect(x, 169, 72, 9, 0)
            pyxel.text(x + 2, 170, "P" + str(p.index), p.color)
            for heart in range(3):
                pyxel.pset(x + 16 + heart * 5, 173, 8 if heart < p.lives else 5)
            pyxel.text(x + 34, 170, str(p.score), 7)

    def draw(self):
        self.draw_background()
        self.draw_platforms()
        self.draw_hud()
        for item in self.powerups:
            item.draw()
        for guard in self.guards:
            guard.draw()
        for player in self.players:
            player.draw()
        for p in self.particles:
            pyxel.pset(int(p[0]), int(p[1]), p[5])
        if self.message_timer:
            pyxel.rect(52, 48, 136, 17, 0)
            pyxel.rectb(52, 48, 136, 17, 10)
            pyxel.text(61, 54, "ESCAPA Y NO CONFIES EN NADIE", 7)
        if self.finished:
            pyxel.rect(53, 78, 134, 27, 0)
            pyxel.rectb(53, 78, 134, 27, 10)
            pyxel.text(77, 84, "RONDA TERMINADA", 10)
            pyxel.text(67, 94, "ENTER: RESULTADOS", 7)
