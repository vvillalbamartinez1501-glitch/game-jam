import pyxel
import config
import ui
from assets import audio, sprites
from core import hiscore
from entities.player import HIT, BLOCKED, DASH_COOLDOWN, SHIELD_COOLDOWN
from entities.enemy import Guard
from entities.powerup import PowerUp

LEVEL_BY_Y = {162: 0, 132: 1, 103: 2, 74: 3, 43: 4}
COUNTDOWN_FRAMES = 110


class GameScene:
    def __init__(self, game, match):
        self.game = game
        self.match = match
        self.round = match.round
        self.round_frames = (config.ROUND_SECONDS - config.ROUND_TIME_STEP * (self.round - 1)) * config.FPS
        self.timer = self.round_frames
        self.base_speed = 1.0 + 0.18 * (self.round - 1)
        self.difficulty = self.base_speed
        self.state = "countdown"      # countdown -> play -> end
        self.count = 0
        self.paused = False
        self.shake = 0
        self.end_timer = 0
        self.winner = None
        self.reason = ""
        self.bonus = 0
        self.best = hiscore.load()
        self.particles = []
        self.popups = []
        self.platforms = [
            {"x": 0, "y": 162, "w": 240, "h": 18, "solid": True},
            {"x": 8, "y": 132, "w": 82, "h": 6},
            {"x": 150, "y": 132, "w": 82, "h": 6},
            {"x": 55, "y": 103, "w": 130, "h": 6},
            {"x": 8, "y": 74, "w": 82, "h": 6},
            {"x": 150, "y": 74, "w": 82, "h": 6},
            {"x": 48, "y": 43, "w": 144, "h": 6},
        ]
        # Escaleras: cada una une dos plataformas (x = borde izquierdo, y0 = arriba, y1 = abajo).
        self.ladders = [
            {"x": 72, "y0": 132, "y1": 162}, {"x": 159, "y0": 132, "y1": 162},
            {"x": 62, "y0": 103, "y1": 132}, {"x": 170, "y0": 103, "y1": 132},
            {"x": 70, "y0": 74, "y1": 103}, {"x": 160, "y0": 74, "y1": 103},
            {"x": 60, "y0": 43, "y1": 74}, {"x": 170, "y0": 43, "y1": 74},
        ]
        self.players = match.players
        self.is_spider_cave = self.round >= 2
        for p in self.players:
            p.new_round()

        if self.is_spider_cave:
            self.platforms = [
                {"x": 0, "y": 162, "w": 240, "h": 18, "solid": True},
                {"x": 10, "y": 132, "w": 78, "h": 6},
                {"x": 152, "y": 132, "w": 78, "h": 6},
                {"x": 55, "y": 103, "w": 130, "h": 6},
                {"x": 8, "y": 74, "w": 78, "h": 6},
                {"x": 154, "y": 74, "w": 78, "h": 6},
                {"x": 72, "y": 43, "w": 96, "h": 6},
            ]
            self.ladders = [
                {"x": 70, "y0": 132, "y1": 162}, {"x": 160, "y0": 132, "y1": 162},
                {"x": 62, "y0": 103, "y1": 132}, {"x": 170, "y0": 103, "y1": 132},
                {"x": 65, "y0": 74, "y1": 103}, {"x": 165, "y0": 74, "y1": 103},
                {"x": 112, "y0": 43, "y1": 74},
            ]
            self.spider = {"x": 104.0, "y": 24.0, "direction": 1, "hp": 3, "flash": 0}
            self.slimes = [
                {"x": 20.0, "y": 121.0, "min": 10, "max": 88, "speed": 0.72, "dir": 1, "phase": 0},
                {"x": 165.0, "y": 63.0, "min": 154, "max": 232, "speed": 0.88, "dir": -1, "phase": 0},
                {"x": 83.0, "y": 92.0, "min": 55, "max": 185, "speed": 0.62, "dir": 1, "phase": 0},
            ]
            self.guards = []
            self.powerups = [
                PowerUp(30, 119, "energy"), PowerUp(194, 119, "heart"),
                PowerUp(114, 90, "zap"), PowerUp(30, 61, "heart"),
                PowerUp(196, 61, "energy"),
            ]
        else:
            self.guards = [
                Guard(28, 121, 8, 88, 0.55),
                Guard(169, 121, 150, 232, 0.62),
                Guard(82, 92, 55, 185, 0.48),
                Guard(20, 63, 8, 90, 0.58),
                Guard(180, 63, 150, 232, 0.66),
            ]
            if self.round >= 2:
                self.guards.append(Guard(70, 32, 48, 192, 0.5))
            if self.round >= 3:
                self.guards.append(Guard(60, 151, 0, 240, 0.55))
            self.powerups = [
                PowerUp(35, 119, "energy"), PowerUp(192, 119, "heart"),
                PowerUp(111, 90, "zap"), PowerUp(35, 61, "heart"),
                PowerUp(190, 61, "energy"),
            ]

    # ------------------------------------------------------------ logica
    def update(self):
        if self.state == "end":
            self.update_end()
            return
        if pyxel.btnp(pyxel.KEY_P):
            self.paused = not self.paused
            audio.play("move")
        if self.paused:
            if pyxel.btnp(pyxel.KEY_ESCAPE):
                self.to_menu()
            return
        self.update_fx()
        if self.state == "countdown":
            self.update_countdown()
        else:
            self.update_play()

    def update_countdown(self):
        if self.count % 30 == 0 and self.count < 90:
            audio.play("beep")
        if self.count == 90:
            audio.play("go")
        self.count += 1
        if self.count >= COUNTDOWN_FRAMES:
            self.state = "play"
            audio.play_music("game")
            for p in self.players:
                p.invuln = 45

    def update_play(self):
        self.timer -= 1
        elapsed = self.round_frames - self.timer
        self.difficulty = self.base_speed * (1.0 + elapsed / self.round_frames * 0.85)
        if self.timer <= 10 * config.FPS and self.timer > 0 and self.timer % config.FPS == 0:
            audio.play("warning")

        for guard in self.guards:
            guard.update(self.difficulty)
        if self.is_spider_cave:
            self.update_cave_enemies()
        for item in self.powerups:
            item.update()

        for player in self.players:
            if not player.active:
                continue
            player.update(self.platforms, self.ladders)
            if player.dash_timer and pyxel.frame_count % 2 == 0:
                self.particles.append([player.x + 4, player.y + 7, -player.facing * 0.6, 0.0, 10, player.color])
            self.check_level(player)
            for guard in self.guards:
                if guard.hits(player):
                    result = player.take_hit()
                    if result == HIT:
                        player.score = max(0, player.score - 100)
                        self.burst(player.x + 4, player.y + 6, player.color)
                        self.shake = 8
                        audio.play("hit")
                        self.popup(player.x, player.y - 4, "-100", 8)
                    elif result == BLOCKED:
                        self.burst(player.x + 4, player.y + 6, 12)
                        audio.play("shield")
                    if result:
                        break
            if self.is_spider_cave and player.active:
                self.check_slime_hits(player)
                if player.active:
                    self.check_spider_hit(player)
            if not player.active:
                audio.play("fall")
                self.popup(player.x, player.y, "FUERA", 8)
            for item in self.powerups:
                if item.hits(player):
                    self.collect(item, player)
            # La puerta superior es la meta: exige tocarla, no solo saltar alto.
            if not self.is_spider_cave and player.y + player.HEIGHT <= 39 and player.x + player.WIDTH > 105 and player.x < 135:
                bonus = 1000 + (self.timer // config.FPS) * 10
                player.score += bonus
                self.match.escapes[player.index - 1] += 1
                self.finish(player, "ESCAPE", bonus)
                return

        if self.timer <= 0:
            self.finish(None, "TIME")
        elif not any(p.active for p in self.players):
            self.finish(None, "DEAD")

    def update_cave_enemies(self):
        for slime in self.slimes:
            slime["phase"] = (slime["phase"] + 1) % 24
            slime["x"] += slime["speed"] * self.difficulty * slime["dir"]
            if slime["x"] <= slime["min"] or slime["x"] + 11 >= slime["max"]:
                slime["dir"] *= -1
                slime["x"] = max(slime["min"], min(slime["max"] - 11, slime["x"]))
        if self.spider["flash"]:
            self.spider["flash"] -= 1
        self.spider["x"] += 0.48 * self.difficulty * self.spider["direction"]
        if self.spider["x"] < 77 or self.spider["x"] > 153:
            self.spider["direction"] *= -1

    def check_slime_hits(self, player):
        for slime in self.slimes:
            sx, sy = slime["x"], slime["y"] + (1 if slime["phase"] < 12 else 0)
            if (player.x < sx + 11 and player.x + player.WIDTH > sx
                    and player.y < sy + 8 and player.y + player.HEIGHT > sy):
                result = player.take_hit()
                if result == HIT:
                    player.score = max(0, player.score - 75)
                    self.burst(player.x + 4, player.y + 6, 11)
                    self.popup(player.x, player.y - 5, "TOXICO -75", 11)
                    self.shake = 5
                    audio.play("hit")
                elif result == BLOCKED:
                    self.burst(player.x + 4, player.y + 6, 12)
                    audio.play("shield")
                if result:
                    break

    def check_spider_hit(self, player):
        spider = self.spider
        sx, sy = spider["x"], spider["y"]
        overlap_x = player.x + player.WIDTH > sx + 9 and player.x < sx + 29
        old_bottom = player.y + player.HEIGHT - player.vy
        if overlap_x and player.vy > 0 and old_bottom <= sy + 3 and player.y + player.HEIGHT >= sy + 3:
            player.y = sy + 3 - player.HEIGHT
            player.vy = -3.2
            spider["hp"] -= 1
            spider["flash"] = 12
            player.score += 500
            self.burst(sx + 19, sy + 7, 10)
            self.popup(sx + 8, sy - 5, "BOING! +500", 10)
            self.shake = 7
            audio.play("hit")
            if spider["hp"] <= 0:
                player.score += 1500
                self.match.escapes[player.index - 1] += 1
                self.finish(player, "SPIDER", 1500)
        elif (player.x < sx + 38 and player.x + player.WIDTH > sx
              and player.y < sy + 22 and player.y + player.HEIGHT > sy + 5):
            result = player.take_hit()
            if result == HIT:
                player.score = max(0, player.score - 100)
                self.burst(player.x + 4, player.y + 6, 8)
                self.popup(player.x, player.y - 5, "PICADURA", 8)
                audio.play("hit")
            elif result == BLOCKED:
                self.burst(player.x + 4, player.y + 6, 12)
                audio.play("shield")

    def draw_slime(self, slime):
        x, y = int(slime["x"]), int(slime["y"] + (1 if slime["phase"] < 12 else 0))
        pyxel.rect(x + 2, y + 3, 7, 5, 3)
        pyxel.rect(x + 1, y + 2, 9, 5, 11)
        pyxel.rect(x + 3, y, 5, 3, 11)
        pyxel.pset(x + 3, y + 3, 0)
        pyxel.pset(x + 7, y + 3, 0)
        pyxel.line(x + 1, y + 7, x + 10, y + 7, 3)
        if pyxel.frame_count % 12 < 6:
            pyxel.pset(x + 5, y - 2, 11)

    def draw_spider(self):
        spider = self.spider
        x, y = int(spider["x"]), int(spider["y"])
        body = 5 if spider["flash"] and pyxel.frame_count % 2 == 0 else 0
        for side in (-1, 1):
            for i in range(4):
                leg_y = y + 5 + i * 3
                leg_x = x + (5 if side < 0 else 32)
                bend_x = leg_x + side * (7 + (i % 2) * 2)
                foot_x = bend_x + side * 5
                foot_y = leg_y + (4 if (pyxel.frame_count // 6 + i) % 2 else -1)
                pyxel.line(leg_x, leg_y, bend_x, leg_y + 2, 0)
                pyxel.line(bend_x, leg_y + 2, foot_x, foot_y, 5)
                pyxel.pset(foot_x, foot_y, 7)
        pyxel.elli(x + 4, y + 5, 30, 17, body)
        pyxel.elli(x + 8, y + 2, 22, 16, body)
        pyxel.elli(x + 12, y + 7, 5, 5, 8)
        pyxel.elli(x + 22, y + 7, 5, 5, 8)
        pyxel.pset(x + 13, y + 8, 7)
        pyxel.pset(x + 23, y + 8, 7)
        pyxel.rect(x + 4, y - 7, 30, 3, 0)
        pyxel.rectb(x + 4, y - 7, 30, 3, 7)
        pyxel.rect(x + 5, y - 6, max(0, 28 * spider["hp"] // 3), 1, 8)

    def check_level(self, player):
        if player.on_ground and player.ground_y in LEVEL_BY_Y:
            level = LEVEL_BY_Y[player.ground_y]
            if level > player.level:
                player.level = level
                player.score += 50
                self.popup(player.x, player.y - 6, "+50", player.color)
                audio.play("level")

    def collect(self, item, player):
        item.collected = True
        item.respawn_timer = 10 * config.FPS
        if item.kind == "energy":
            player.score += 300
            player.cooldown_dash = 0
            audio.play("pickup")
            self.popup(player.x, player.y - 6, "+300", 10)
        elif item.kind == "heart":
            player.lives = min(config.START_LIVES, player.lives + 1)
            player.score += 100
            audio.play("heart")
            self.popup(player.x, player.y - 6, "+1UP", 8)
        else:
            player.score += 150
            audio.play("zap")
            self.popup(player.x, player.y - 6, "+150", 12)
            for rival in self.players:
                if rival is not player and rival.active:
                    rival.stun_timer = max(rival.stun_timer, 35)
        self.burst(item.x + 4, item.y + 4, 10)

    def finish(self, winner, reason, bonus=0):
        self.state = "end"
        self.end_timer = 0
        self.winner = winner
        self.reason = reason
        self.bonus = bonus
        audio.stop_music()
        if reason in ("ESCAPE", "SPIDER"):
            audio.play("win")
        else:
            audio.play("gameover" if reason == "DEAD" else "fall")
        if reason == "DEAD":
            self.match.game_over = True

    def update_end(self):
        self.end_timer += 1
        self.update_fx()
        if self.end_timer > 25 and (pyxel.btnp(pyxel.KEY_RETURN) or pyxel.btnp(pyxel.KEY_SPACE)):
            audio.play("select")
            if self.match.game_over or self.round >= self.match.max_rounds:
                from scenes.gameover import GameOverScene
                self.game.change_scene(GameOverScene(self.game, self.match))
            else:
                self.match.round += 1
                self.game.change_scene(GameScene(self.game, self.match))

    def to_menu(self):
        from scenes.menu import MenuScene
        audio.stop_music()
        self.game.change_scene(MenuScene(self.game))

    # ------------------------------------------------------------ efectos
    def burst(self, x, y, color):
        for i in range(6):
            self.particles.append([float(x), float(y), (i - 2.5) * 0.45, -1.0 - (i % 2) * 0.4, 18, color])

    def popup(self, x, y, text, color):
        self.popups.append([x, y, text, color, 40])

    def update_fx(self):
        for p in self.particles:
            p[0] += p[2]
            p[1] += p[3]
            p[3] += 0.08
            p[4] -= 1
        self.particles = [p for p in self.particles if p[4] > 0]
        for pop in self.popups:
            pop[1] -= 0.4
            pop[4] -= 1
        self.popups = [pop for pop in self.popups if pop[4] > 0]
        if self.shake:
            self.shake -= 1

    # ------------------------------------------------------------ dibujo
    def draw_background(self):
        pyxel.cls(1)
        if self.is_spider_cave:
            pyxel.rect(0, 8, config.WIDTH, 154, 1)
            for x in range(0, config.WIDTH, 16):
                pyxel.line(x, 8, x + 7, 24 + (x % 3) * 3, 2)
                pyxel.line(x + 8, 162, x + 15, 145 - (x % 4) * 2, 2)
            for x, y in [(22, 35), (202, 48), (35, 91), (210, 105), (118, 148)]:
                pyxel.line(x, y, x + 4, y + 10, 5)
                pyxel.line(x + 4, y + 10, x + 8, y, 5)
            for x, y in [(18, 54), (216, 81), (40, 145), (190, 25)]:
                pyxel.pset(x, y, 12)
                pyxel.pset(x + 1, y + 1, 13)
            for x, y, flip in [(4, 12, 1), (206, 12, -1), (4, 142, 1), (218, 142, -1)]:
                for k in range(4):
                    pyxel.line(x, y, x + flip * (k * 4 + 3), y + k * 3, 6)
        else:
            # Paredes de ladrillo con zócalo de hormigón y focos cálidos.
            sprites.draw_bricks(0, 8, config.WIDTH, 162)
            pyxel.rect(0, 8, config.WIDTH, 2, 13)
            pyxel.rect(0, 155, config.WIDTH, 7, 1)
            pyxel.line(0, 155, config.WIDTH, 155, 5)
            # Ventanas altas enrejadas y conductos laterales.
            for wx in (18, 198):
                pyxel.rect(wx, 31, 24, 25, 1)
                pyxel.rectb(wx, 31, 24, 25, 13)
                pyxel.rect(wx + 2, 33, 20, 21, 12)
                pyxel.line(wx + 8, 33, wx + 8, 54, 1)
                pyxel.line(wx + 16, 33, wx + 16, 54, 1)
                pyxel.line(wx + 2, 43, wx + 21, 43, 1)
            # Tuberías y pequeñas luces de ambiente.
            pyxel.rect(3, 62, 3, 83, 5)
            pyxel.rect(4, 62, 1, 83, 13)
            pyxel.rect(234, 62, 3, 83, 5)
            pyxel.rect(234, 62, 1, 83, 13)
            for lx in (12, 220):
                pyxel.rect(lx, 18, 8, 3, 8)
                pyxel.rect(lx + 2, 21, 4, 2, 10 if pyxel.frame_count % 24 < 18 else 9)
                pyxel.line(lx + 4, 23, lx - 3, 38, 6)
                pyxel.line(lx + 4, 23, lx + 11, 38, 6)
        for x in (12, 220):
            pyxel.rect(x, 18, 8, 3, 8 if pyxel.frame_count % 20 < 10 else 9)
        if self.is_spider_cave:
            pyxel.text(8, 15, "SPIDER CAVE", 12)
        else:
            pyxel.rect(105, 13, 30, 28, 0)
            pyxel.rectb(103, 11, 34, 32, 10)
            pyxel.rect(110, 23, 20, 18, 3)
            pyxel.text(113, 16, "EXIT", 10 if pyxel.frame_count % 30 < 20 else 9)

    def draw_platforms(self):
        for p in self.platforms:
            if self.is_spider_cave:
                pyxel.rect(p["x"], p["y"], p["w"], p["h"], 2)
                pyxel.rect(p["x"], p["y"], p["w"], 2, 5)
                for xx in range(p["x"] + 4, p["x"] + p["w"], 13):
                    pyxel.pset(xx, p["y"] + 3, 6)
            else:
                sprites.draw_platform(p)
        for lad in self.ladders:
            if self.is_spider_cave:
                for yy in range(lad["y0"], lad["y1"], 7):
                    pyxel.line(lad["x"], yy, lad["x"], min(yy + 7, lad["y1"]), 5)
                    pyxel.line(lad["x"] + 8, yy, lad["x"] + 8, min(yy + 7, lad["y1"]), 5)
                    pyxel.line(lad["x"], yy + 3, lad["x"] + 8, yy + 3, 6)
            else:
                sprites.draw_ladder(lad["x"], lad["y0"], lad["y1"])

    def draw_hud(self):
        pyxel.rect(0, 0, config.WIDTH, 12, 1)
        pyxel.rect(0, 11, config.WIDTH, 1, 5)
        pyxel.text(4, 3, "FUGA DE PRISION", 10)
        best = max([self.best] + [p.score for p in self.players])
        ui.text_c(3, "HI " + str(best).zfill(5), 12)
        secs = max(0, self.timer // config.FPS)
        warn = secs <= 10 and pyxel.frame_count % 20 < 10
        pyxel.text(194, 3, "TIME " + str(secs).zfill(2), 8 if warn else 10)
        count = len(self.players)
        slot = 232 // count
        for i, p in enumerate(self.players):
            x = 4 + i * slot
            pyxel.rect(x, 169, 72, 10, 0)
            pyxel.text(x + 2, 170, "P" + str(p.index), p.color)
            for h in range(config.START_LIVES):
                sprites.draw_heart(x + 14 + h * 6, 170, h < p.lives)
            pyxel.text(x + 36, 170, str(p.score), 7)
            dash = 1 - p.cooldown_dash / DASH_COOLDOWN
            shield = 1 - p.cooldown_shield / SHIELD_COOLDOWN
            pyxel.rect(x + 2, 177, int(30 * dash), 1, 10 if dash >= 1 else 5)
            pyxel.rect(x + 38, 177, int(30 * shield), 1, 12 if shield >= 1 else 5)

    def draw_countdown(self):
        ui.big_text_c(46, "FUGA", 3, (7, 12), shadow=2)
        if self.count < 90:
            ui.big_text_c(80, str(3 - self.count // 30), 5, (10, 9, 8), shadow=2)
        else:
            ui.big_text_c(80, "GO!", 5, (11, 3), shadow=1)

    def draw_end(self):
        ui.panel(40, 62, 160, 50, 10)
        if self.reason == "SPIDER":
            ui.text_c(69, "ARANA DERROTADA!", 10)
            ui.text_c(79, "PRESO " + str(self.winner.index) + " GANA", self.winner.color)
        elif self.reason == "ESCAPE":
            ui.text_c(68, "PRESO " + str(self.winner.index) + " ESCAPA!", self.winner.color)
            ui.text_c(79, "BONUS +" + str(self.bonus), 10)
        elif self.reason == "TIME":
            ui.text_c(68, "TIEMPO AGOTADO", 8)
            ui.text_c(79, "NADIE HA ESCAPADO", 7)
        else:
            ui.text_c(68, "TODOS CAPTURADOS", 8)
            ui.text_c(79, "GAME OVER", 7)
        last = self.match.game_over or self.round >= self.match.max_rounds or self.reason == "SPIDER"
        if self.end_timer > 25 and ui.blink(30, 20):
            ui.text_c(96, "ENTER: " + ("RESULTADOS" if last else "SIGUIENTE RONDA"), 12)

    def draw(self):
        sx = pyxel.rndi(-2, 2) if self.shake else 0
        sy = pyxel.rndi(-2, 2) if self.shake else 0
        pyxel.camera(sx, sy)
        self.draw_background()
        self.draw_platforms()
        for item in self.powerups:
            item.draw()
        for guard in self.guards:
            guard.draw()
        if self.is_spider_cave:
            for slime in self.slimes:
                self.draw_slime(slime)
            self.draw_spider()
        for player in self.players:
            player.draw()
        for p in self.particles:
            pyxel.pset(int(p[0]), int(p[1]), p[5])
        for x, y, text, color, life in self.popups:
            pyxel.text(int(x), int(y), text, color)
        pyxel.camera()
        self.draw_hud()
        if self.state == "countdown":
            self.draw_countdown()
        elif self.state == "end":
            self.draw_end()
        if self.paused:
            ui.panel(60, 70, 120, 40, 10)
            ui.text_c(78, "PAUSA", 10)
            ui.text_c(90, "P SEGUIR   ESC MENU", 7)
