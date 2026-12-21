import pyxel
import config
import ui
from assets import audio, sprites
from core import hiscore
from entities.player import HIT, SHIELDED, DASH_COOLDOWN
from entities.enemy import Guard
from entities.powerup import PowerUp, create_random_powerup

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
        self.attack_effect = None
        self.powerup_notice = None
        self.powerup_notice_timer = 0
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
        for p in self.players:
            p.new_round()
        self.guards = [
            Guard(28, 121, 8, 88, 0.55),
            Guard(169, 121, 150, 232, 0.62),
            Guard(82, 92, 55, 185, 0.48),
            Guard(20, 63, 8, 90, 0.58),
            Guard(180, 63, 150, 232, 0.66),
        ]
        if self.round >= 2:
            self.guards.append(Guard(70, 32, 48, 192, 0.5))     # vigila la puerta
        if self.round >= 3:
            self.guards.append(Guard(60, 151, 0, 240, 0.55))    # ronda por el patio
        self.powerups = []
        self.powerup_spawn_timer = 0
        self.spawn_powerup()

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
            guard.update(self.difficulty, self.players)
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
            for guard in self.guards:
                if guard.hits(player):
                    result = player.take_hit()
                    if result == HIT:
                        player.score = max(0, player.score - 100)
                        self.burst(player.x + 4, player.y + 6, player.color)
                        self.shake = 8
                        audio.play("hit")
                        self.popup(player.x, player.y - 4, "-100", 8)
                    elif result == SHIELDED:
                        self.burst(player.x + 4, player.y + 6, 10)
                        self.popup(player.x, player.y - 4, "ESCUDO", 10)
                    if result:
                        break
            if not player.active:
                audio.play("fall")
                self.popup(player.x, player.y, "FUERA", 8)
            for item in tuple(self.powerups):
                if item.hits(player):
                    self.collect(item, player)
            # La puerta superior es la meta: exige tocarla, no solo saltar alto.
            if player.y + player.HEIGHT <= 39 and player.x + player.WIDTH > 105 and player.x < 135:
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
        powerup.apply(targets, self, player)
        self.powerup_notice = (
            "JUGADOR " + str(player.index) + " USA " + powerup.name,
            powerup.description,
            player.color,
        )
        self.powerup_notice_timer = 3 * config.FPS
        audio.play("select")

    def steal_boost(self, player):
        boost_timers = (
            "boost_speed_timer",
            "boost_jump_timer",
            "boost_threat_timer",
            "boost_ghost_timer",
        )
        rivals = [
            rival for rival in self.players
            if rival is not player and rival.active
            and (rival.powerup_slots["boost"] is not None
                 or rival.boost_shield
                 or any(getattr(rival, timer) for timer in boost_timers))
        ]
        if not rivals:
            return "NINGUN RIVAL TIENE UN BOOST QUE ROBAR"
        rival = rivals[pyxel.rndi(0, len(rivals) - 1)]
        item = rival.powerup_slots["boost"]
        if item is not None:
            rival.powerup_slots["boost"] = None
            player.powerup_slots["boost"] = item
        else:
            for timer in boost_timers:
                setattr(player, timer, max(getattr(player, timer), getattr(rival, timer)))
                setattr(rival, timer, 0)
            if rival.boost_shield:
                rival.boost_shield = False
                player.boost_shield = True
        return "ROBA EL BOOST DE JUGADOR " + str(rival.index)

    def drop_players_one_level(self, players):
        for player in players:
            if not player.active or player.level <= 0:
                continue
            target_level = player.level - 1
            target_y = next(
                y for y, level in LEVEL_BY_Y.items() if level == target_level
            )
            platforms = [
                platform for platform in self.platforms
                if platform["y"] == target_y and platform["w"] >= player.WIDTH
            ]
            platform = min(
                platforms,
                key=lambda item: max(
                    item["x"] - player.x,
                    0,
                    player.x + player.WIDTH - (item["x"] + item["w"]),
                ),
            )
            player.x = max(
                platform["x"],
                min(player.x, platform["x"] + platform["w"] - player.WIDTH),
            )
            player.y = target_y - player.HEIGHT
            player.vx = player.vy = 0
            player.drop = 0
            player.ladder = None
            player.on_ground = True
            player.ground_y = target_y
            player.ground_solid = bool(platform.get("solid"))
            player.level = target_level
        self.shake = max(self.shake, 12)

    def teleport_to_exit_leader(self, player):
        active = [target for target in self.players if target.active]
        if not any(target is not player for target in active):
            return "NO HAY OTRO JUGADOR ACTIVO"

        def distance_to_exit(target):
            dx = target.x + target.WIDTH / 2 - 120
            dy = target.y + target.HEIGHT / 2 - 26
            return dx * dx + dy * dy

        nearest_distance = min(distance_to_exit(target) for target in active)
        if distance_to_exit(player) <= nearest_distance:
            return "YA ERES EL MAS CERCANO A LA SALIDA"
        target = min(active, key=distance_to_exit)
        player.x, player.y = target.x, target.y
        player.vx = player.vy = 0
        player.on_ground = target.on_ground
        player.ground_y = target.ground_y
        player.ground_solid = target.ground_solid
        player.level = target.level
        player.ladder = None
        player.drop = 0
        return "TE TELETRANSPORTAS AL JUGADOR " + str(target.index)

    def teleport_nearest_to_farthest(self, players):
        if len(players) < 2:
            return "SE NECESITAN DOS RIVALES ACTIVOS"

        def distance_to_exit(player):
            dx = player.x + player.WIDTH / 2 - 120
            dy = player.y + player.HEIGHT / 2 - 26
            return dx * dx + dy * dy

        nearest = min(players, key=distance_to_exit)
        farthest = max(players, key=distance_to_exit)
        if nearest is farthest:
            farthest = max(
                (player for player in players if player is not nearest),
                key=distance_to_exit,
            )
        if (nearest.x, nearest.y) == (farthest.x, farthest.y):
            return "YA ESTAN EN LA MISMA POSICION"
        nearest.x, nearest.y = farthest.x, farthest.y
        nearest.vx = nearest.vy = 0
        nearest.on_ground = farthest.on_ground
        nearest.ground_y = farthest.ground_y
        nearest.ground_solid = farthest.ground_solid
        nearest.level = farthest.level
        nearest.ladder = None
        nearest.drop = 0
        return (
            "JUGADOR " + str(nearest.index) + " VA CON EL " + str(farthest.index)
        )

    def create_checkpoint(self, player):
        player.checkpoint = (player.x, player.y)
        self.popup(player.x, player.y - 6, "CHECKPOINT", 10)

    def attack_players(self, axis, owner, targets):
        center_x = owner.x + owner.WIDTH / 2
        center_y = owner.y + owner.HEIGHT / 2
        for target in targets:
            if not target.active:
                continue
            target_x = target.x + target.WIDTH / 2
            target_y = target.y + target.HEIGHT / 2
            hit = (
                abs(target_y - center_y) <= 6 if axis == "horizontal"
                else abs(target_x - center_x) <= 6
            )
            if not hit:
                continue
            result = target.take_hit()
            if result == HIT:
                target.score = max(0, target.score - 100)
                self.burst(target.x + 4, target.y + 6, target.color)
                self.popup(target.x, target.y - 4, "-100", 8)
                audio.play("hit")
            elif result == SHIELDED:
                self.burst(target.x + 4, target.y + 6, 10)
                self.popup(target.x, target.y - 4, "ESCUDO", 10)

        self.attack_effect = {
            "axis": axis,
            "x": center_x,
            "y": center_y,
            "timer": 12,
        }
        self.shake = max(self.shake, 4)

    def spawn_powerup(self):
        platforms = [platform for platform in self.platforms
                     if platform["w"] >= PowerUp.SIZE]
        platform = platforms[pyxel.rndi(0, len(platforms) - 1)]
        x = pyxel.rndi(platform["x"], platform["x"] + platform["w"] - PowerUp.SIZE)
        y = platform["y"] - PowerUp.SIZE
        self.powerups.append(create_random_powerup(x, y))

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
        if self.attack_effect:
            self.attack_effect["timer"] -= 1
            if self.attack_effect["timer"] <= 0:
                self.attack_effect = None

    # ------------------------------------------------------------ dibujo
    def draw_background(self):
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
            sprites.draw_platform(p)
        if any(player.troll_honey_timer for player in self.players):
            for platform in self.platforms:
                pyxel.line(
                    platform["x"], platform["y"] - 1,
                    platform["x"] + platform["w"] - 1, platform["y"] - 1, 10,
                )
        for lad in self.ladders:
            sprites.draw_ladder(lad["x"], lad["y0"], lad["y1"])

    def draw_checkpoints(self):
        for player in self.players:
            if player.checkpoint is None:
                continue
            x, y = player.checkpoint
            pole_x = int(x + player.WIDTH // 2)
            foot_y = int(y + player.HEIGHT)
            pyxel.line(pole_x, foot_y, pole_x, foot_y - 20, 10)
            pyxel.rect(pole_x + 1, foot_y - 20, 8, 5, player.color)

    def draw_attack_effect(self):
        if self.attack_effect is None:
            return
        effect = self.attack_effect
        color = 8 if effect["axis"] == "horizontal" else 12
        if effect["axis"] == "horizontal":
            y = int(effect["y"])
            for offset in (-4, 0, 4):
                pyxel.line(0, y + offset, config.WIDTH - 1, y + offset, color)
        else:
            x = int(effect["x"])
            for offset in (-4, 0, 4):
                pyxel.line(x + offset, 0, x + offset, config.HEIGHT - 1, color)

    def draw_hud(self):
        pyxel.rect(0, 0, config.WIDTH, 11, 0)
        pyxel.text(4, 3, "RONDA " + str(self.round) + "/" + str(self.match.max_rounds), 7)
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
            boost_effect = max(
                p.boost_speed_timer, p.boost_jump_timer, p.boost_threat_timer,
                p.boost_ghost_timer,
                config.BOOST_DURATION_SECONDS * config.FPS if p.boost_shield else 0,
            )
            troll_effect = max(
                p.troll_slow_timer, p.troll_honey_timer,
                p.troll_jump_weak_timer, p.troll_invert_timer,
            )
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
        self.draw_checkpoints()
        for item in self.powerups:
            item.draw()
        for guard in self.guards:
            guard.draw()
        for player in self.players:
            player.draw()
        self.draw_attack_effect()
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
