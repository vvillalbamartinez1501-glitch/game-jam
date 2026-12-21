import pyxel
import config
import ui
from assets import audio, sprites
from core import hiscore
from entities.player import HIT, DASH_COOLDOWN
from entities.enemy import Guard
from entities.ice_cube import IceCube
from entities.powerup import PowerUp, create_random_powerup

LEVEL_BY_Y = {162: 0, 132: 1, 103: 2, 74: 3, 43: 4}
COUNTDOWN_FRAMES = 110


class GameScene:
    def __init__(self, game, match):
        self.game = game
        self.match = match
        self.round = match.round
        self.is_disco = self.round == 2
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
        self.powerup_notice = None
        self.powerup_notice_timer = 0
        self.players = match.players
        prison_platforms = [
            {"x": 0, "y": 162, "w": 240, "h": 18, "solid": True},
            {"x": 8, "y": 132, "w": 82, "h": 6},
            {"x": 150, "y": 132, "w": 82, "h": 6},
            {"x": 55, "y": 103, "w": 130, "h": 6},
            {"x": 8, "y": 74, "w": 82, "h": 6},
            {"x": 150, "y": 74, "w": 82, "h": 6},
            {"x": 48, "y": 43, "w": 144, "h": 6},
        ]
        # Escaleras: cada una une dos plataformas (x = borde izquierdo, y0 = arriba, y1 = abajo).
        prison_ladders = [
            {"x": 72, "y0": 132, "y1": 162}, {"x": 159, "y0": 132, "y1": 162},
            {"x": 62, "y0": 103, "y1": 132}, {"x": 170, "y0": 103, "y1": 132},
            {"x": 70, "y0": 74, "y1": 103}, {"x": 160, "y0": 74, "y1": 103},
            {"x": 60, "y0": 43, "y1": 74}, {"x": 170, "y0": 43, "y1": 74},
        ]
        if self.is_disco:
            self.platforms = [
                {"x": 20, "y": 43, "w": 80, "h": 6},
                {"x": 150, "y": 43, "w": 70, "h": 6},
                {"x": 40, "y": 74, "w": 90, "h": 6},
                {"x": 170, "y": 74, "w": 60, "h": 6},
                {"x": 80, "y": 103, "w": 80, "h": 6},
                {"x": 8, "y": 132, "w": 92, "h": 6},
                {"x": 140, "y": 132, "w": 92, "h": 6},
                {"x": 72, "y": 162, "w": 96, "h": 18, "solid": True},
            ]
            self.ladders = [
                {"x": 58, "y0": 43, "y1": 74}, {"x": 181, "y0": 43, "y1": 74},
                {"x": 88, "y0": 74, "y1": 103}, {"x": 150, "y0": 74, "y1": 103},
                {"x": 88, "y0": 103, "y1": 132}, {"x": 150, "y0": 103, "y1": 132},
                {"x": 82, "y0": 132, "y1": 162}, {"x": 155, "y0": 132, "y1": 162},
            ]
            self.exit_rect = (190, 11, 30, 30)
            disco_spawns = [(83, 149), (115, 149), (147, 149)]
            for p, spawn in zip(self.players, disco_spawns):
                p.spawn_x, p.spawn_y = map(float, spawn)
        else:
            self.platforms = prison_platforms
            self.ladders = prison_ladders
            self.exit_rect = (103, 11, 34, 32)
            prison_spawns = [(18, 149), (115, 149), (211, 149)]
            for p, spawn in zip(self.players, prison_spawns):
                p.spawn_x, p.spawn_y = map(float, spawn)
        for p in self.players:
            p.new_round()
        self.guards = [] if self.is_disco else [
            Guard(28, 121, 8, 88, 0.55),
            Guard(169, 121, 150, 232, 0.62),
            Guard(82, 92, 55, 185, 0.48),
            Guard(20, 63, 8, 90, 0.58),
            Guard(180, 63, 150, 232, 0.66),
        ]
        if not self.is_disco and self.round >= 2:
            self.guards.append(Guard(70, 32, 48, 192, 0.5))     # vigila la puerta
        if not self.is_disco and self.round >= 3:
            self.guards.append(Guard(60, 151, 0, 240, 0.55))    # ronda por el patio
        self.powerups = []
        self.powerup_spawn_timer = 0
        self.spawn_powerup()
        self.ice_cubes = []
        self.ice_spawn_timer = 45 if self.is_disco else 0
        self.drinks = []
        self.drink_spawn_timer = 80 if self.is_disco else 0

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
        self.powerup_spawn_timer += 1
        if self.powerup_spawn_timer >= config.POWERUP_SPAWN_SECONDS * config.FPS:
            self.spawn_powerup()
            self.powerup_spawn_timer = 0
        elapsed = self.round_frames - self.timer
        self.difficulty = self.base_speed * (1.0 + elapsed / self.round_frames * 0.85)
        if self.timer <= 10 * config.FPS and self.timer > 0 and self.timer % config.FPS == 0:
            audio.play("warning")

        for guard in self.guards:
            guard.update(self.difficulty)
        if self.is_disco:
            self.ice_spawn_timer += 1
            if self.ice_spawn_timer >= 2 * config.FPS:
                self.throw_ice()
                self.ice_spawn_timer = 0
            self.drink_spawn_timer += 1
            if self.drink_spawn_timer >= int(2.4 * config.FPS):
                self.throw_drink()
                self.drink_spawn_timer = 0
            for cube in self.ice_cubes:
                cube.update(self.platforms)
            self.ice_cubes = [cube for cube in self.ice_cubes if cube.active]
            for drink in self.drinks:
                drink.update(self.platforms)
            self.drinks = [drink for drink in self.drinks if drink.active]
        for item in self.powerups:
            item.update()

        for player in self.players:
            if not player.active:
                continue
            if pyxel.btnp(player.boost_key):
                self.use_powerup(player, "boost")
            if pyxel.btnp(player.troll_key):
                self.use_powerup(player, "troll")
            player.update(self.platforms, self.ladders)
            if player.dash_timer and pyxel.frame_count % 2 == 0:
                self.particles.append([player.x + 4, player.y + 7, -player.facing * 0.6, 0.0, 10, player.color])
            self.check_level(player)
            for guard in self.guards + self.ice_cubes + self.drinks:
                if guard.hits(player):
                    result = player.take_hit()
                    if result == HIT:
                        player.score = max(0, player.score - 100)
                        self.burst(player.x + 4, player.y + 6, player.color)
                        self.shake = 8
                        audio.play("hit")
                        self.popup(player.x, player.y - 4, "-100", 8)
                    if result:
                        break
            if not player.active:
                audio.play("fall")
                self.popup(player.x, player.y, "FUERA", 8)
            for item in tuple(self.powerups):
                if item.hits(player):
                    self.collect(item, player)
            # La puerta superior es la meta: exige tocarla, no solo saltar alto.
            ex, ey, ew, eh = self.exit_rect
            if (player.y + player.HEIGHT <= ey + eh and player.y < ey + eh
                    and player.x + player.WIDTH > ex and player.x < ex + ew):
                bonus = 1000 + (self.timer // config.FPS) * 10
                player.score += bonus
                self.match.escapes[player.index - 1] += 1
                self.finish(player, "ESCAPE", bonus)
                return

        if self.timer <= 0:
            self.finish(None, "TIME")
        elif not any(p.active for p in self.players):
            self.finish(None, "DEAD")

    def check_level(self, player):
        if player.on_ground and player.ground_y in LEVEL_BY_Y:
            level = LEVEL_BY_Y[player.ground_y]
            if level > player.level:
                player.level = level
                player.score += 50
                self.popup(player.x, player.y - 6, "+50", player.color)
                audio.play("level")

    def collect(self, item, player):
        if player.powerup_slots[item.category] is not None or item not in self.powerups:
            return
        player.powerup_slots[item.category] = item
        self.powerups.remove(item)
        audio.play("pickup")
        self.burst(item.x + 4, item.y + 4, 10)

    def use_powerup(self, player, category):
        powerup = player.powerup_slots[category]
        if powerup is None:
            return
        player.powerup_slots[category] = None
        targets = ([player] if category == "boost" else
                   [target for target in self.players
                    if target is not player and target.active])
        powerup.apply(targets)
        self.powerup_notice = (
            "JUGADOR P" + str(player.index) + " USA " + powerup.name,
            powerup.description,
            player.color,
        )
        self.powerup_notice_timer = 3 * config.FPS
        audio.play("select")

    def spawn_powerup(self):
        platforms = [platform for platform in self.platforms
                     if platform["w"] >= PowerUp.SIZE]
        if self.is_disco:
            platforms = [platform for platform in platforms if platform["y"] >= 117]
        platform = platforms[pyxel.rndi(0, len(platforms) - 1)]
        x = pyxel.rndi(platform["x"], platform["x"] + platform["w"] - PowerUp.SIZE)
        y = platform["y"] - PowerUp.SIZE
        self.powerups.append(create_random_powerup(x, y))

    def throw_ice(self):
        # Trayectoria tipo Donkey Kong: cada lanzamiento busca uno de los tres
        # pisos superiores antes de rodar por su borde y continuar cayendo.
        lane = pyxel.rndi(0, 2)
        velocity = (-1.6, 0.0, 0.9)[lane]
        self.ice_cubes.append(IceCube(116, 22, velocity))

    def throw_drink(self):
        # El bartender derecho lanza vasos hacia una plataforma aleatoria.
        target = self.platforms[pyxel.rndi(0, len(self.platforms) - 1)]
        target_x = pyxel.rndi(target["x"] + 3, target["x"] + target["w"] - 3)
        target_y = target["y"]
        start_x, start_y = 130, 22
        gravity, initial_vy = 0.24, -0.8
        delta_y = max(1, target_y - start_y)
        flight_time = ( -initial_vy + (initial_vy ** 2 + 2 * gravity * delta_y) ** 0.5) / gravity
        velocity = max(-3.2, min(3.2, (target_x - start_x) / flight_time))
        colors = (8, 9, 10, 11, 12, 14)
        color = colors[pyxel.rndi(0, len(colors) - 1)]
        self.drinks.append(IceCube(start_x, start_y, velocity, kind="drink",
                                   color=color, initial_vy=initial_vy))

    def finish(self, winner, reason, bonus=0):
        self.state = "end"
        self.end_timer = 0
        self.winner = winner
        self.reason = reason
        self.bonus = bonus
        audio.stop_music()
        if reason == "ESCAPE":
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
        if self.powerup_notice_timer:
            self.powerup_notice_timer -= 1
        if self.shake:
            self.shake -= 1

    # ------------------------------------------------------------ dibujo
    def draw_background(self):
        if self.is_disco:
            pyxel.cls(0)
            pyxel.rect(0, 12, config.WIDTH, 29, 1)
            # Focos y rayos de color recorren la pared como luces de discoteca.
            light_colors = (8, 10, 12, 14)
            for i, x in enumerate((25, 68, 172, 214)):
                color = light_colors[(i + pyxel.frame_count // 12) % len(light_colors)]
                pyxel.line(x, 15, x + ((pyxel.frame_count // 5 + i * 19) % 35) - 17, 40, color)
                pyxel.circ(x, 15, 2, color)
            pyxel.rect(88, 8, 64, 5, 5)
            pyxel.rectb(88, 8, 64, 5, 10)
            pyxel.text(101, 9, "NEON CLUB", 10)
            sprites.draw_bartender(94, 22)
            sprites.draw_bartender(126, 22)
            pyxel.text(93, 39, "BARTENDER", 7)
            pyxel.text(129, 39, "BARTENDER", 7)
            # Suelo de baile con baldosas que parpadean.
            for x in range(0, config.WIDTH, 12):
                color = 2 if (x // 12 + pyxel.frame_count // 8) % 3 else 13
                pyxel.line(x, 164, 120 + (x - 120) // 2, 179, color)
            ex, ey, ew, eh = self.exit_rect
            pyxel.rect(ex, ey, ew, eh, 0)
            pyxel.rectb(ex, ey, ew, eh, 10)
            pyxel.rect(ex + 5, ey + 11, ew - 10, eh - 11, 3)
            pyxel.text(ex + 7, ey + 4, "EXIT", 10 if pyxel.frame_count % 30 < 20 else 9)
            return
        pyxel.cls(1)
        sprites.draw_bricks(0, 8, config.WIDTH, 162)
        for x in (12, 220):
            pyxel.rect(x, 18, 8, 3, 8 if pyxel.frame_count % 20 < 10 else 9)
        # Puerta de salida
        pyxel.rect(105, 13, 30, 28, 0)
        pyxel.rectb(103, 11, 34, 32, 10)
        pyxel.rect(110, 23, 20, 18, 3)
        pyxel.text(113, 16, "EXIT", 10 if pyxel.frame_count % 30 < 20 else 9)

    def draw_platforms(self):
        for p in self.platforms:
            if self.is_disco:
                pyxel.rect(p["x"], p["y"], p["w"], p["h"], 1)
                pyxel.line(p["x"], p["y"], p["x"] + p["w"] - 1, p["y"],
                           (10, 12, 14)[(p["y"] // 10) % 3])
                if p.get("solid"):
                    for x in range(p["x"], p["x"] + p["w"], 12):
                        pyxel.line(x, p["y"] + 5, x + 5, p["y"] + p["h"] - 1, 13)
            else:
                sprites.draw_platform(p)
        for lad in self.ladders:
            sprites.draw_ladder(lad["x"], lad["y0"], lad["y1"])

    def draw_hud(self):
        pyxel.rect(0, 0, config.WIDTH, 11, 0)
        stage_name = "DISCO" if self.is_disco else "RONDA " + str(self.round)
        pyxel.text(4, 3, stage_name + " " + str(self.round) + "/" + str(self.match.max_rounds), 7)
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
                sprites.draw_heart(x + 12 + h * 6, 170, h < p.lives)
            pyxel.text(x + 31, 170, str(p.score), 7)
            for index, category in enumerate(("boost", "troll")):
                item_x = x + 53 + index * 10
                item = p.powerup_slots[category]
                pyxel.rectb(item_x, 169, 9, 9, 10 if item else 5)
                if item is not None:
                    item.draw_icon(item_x, 169)
            dash = 1 - p.cooldown_dash / DASH_COOLDOWN
            pyxel.rect(x + 2, 177, int(30 * dash), 1, 10 if dash >= 1 else 5)
            boost_effect = max(p.boost_speed_timer, p.boost_jump_timer)
            troll_effect = max(p.troll_slow_timer, p.troll_no_jump_timer)
            boost_ratio = boost_effect / (config.BOOST_DURATION_SECONDS * config.FPS)
            troll_ratio = troll_effect / (config.TROLL_DURATION_SECONDS * config.FPS)
            effect_ratio = min(1.0, max(boost_ratio, troll_ratio))
            pyxel.rect(x + 38, 177, int(30 * effect_ratio), 1, 12 if effect_ratio else 5)

    def draw_countdown(self):
        ui.big_text_c(46, "RONDA " + str(self.round), 3, (7, 12), shadow=2)
        if self.count < 90:
            ui.big_text_c(80, str(3 - self.count // 30), 5, (10, 9, 8), shadow=2)
        else:
            ui.big_text_c(80, "GO!", 5, (11, 3), shadow=1)

    def draw_end(self):
        ui.panel(40, 62, 160, 50, 10)
        if self.reason == "ESCAPE":
            ui.text_c(68, "PRESO " + str(self.winner.index) + " ESCAPA!", self.winner.color)
            ui.text_c(79, "BONUS +" + str(self.bonus), 10)
        elif self.reason == "TIME":
            ui.text_c(68, "TIEMPO AGOTADO", 8)
            ui.text_c(79, "NADIE HA ESCAPADO", 7)
        else:
            ui.text_c(68, "TODOS CAPTURADOS", 8)
            ui.text_c(79, "GAME OVER", 7)
        last = self.match.game_over or self.round >= self.match.max_rounds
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
        for cube in self.ice_cubes:
            cube.draw()
        for drink in self.drinks:
            drink.draw()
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
        if self.powerup_notice_timer and self.powerup_notice:
            title, description, color = self.powerup_notice
            ui.panel(14, 15, 212, 25, 10)
            ui.text_c(19, title, color)
            ui.text_c(29, description, 7)
        if self.paused:
            ui.panel(60, 70, 120, 40, 10)
            ui.text_c(78, "PAUSA", 10)
            ui.text_c(90, "P SEGUIR   ESC MENU", 7)
