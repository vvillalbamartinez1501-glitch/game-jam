import pyxel
import config
import ui
from assets import audio, sprites
from core import hiscore
from entities.player import HIT, SHIELDED, DASH_COOLDOWN
from entities.enemy import ENEMY_TYPES
from entities.ice_cube import IceCube
from entities.powerup import PowerUp, create_random_powerup
import levels

COUNTDOWN_FRAMES = 110
END_INPUT_DELAY = 45   # 1.5 s antes de aceptar ENTER al acabar la ronda (P3 usa ENTER como Boost)


class GameScene:
    def __init__(self, game, match, level_index=None):
        self.game = game
        self.match = match
        self.round = match.round
        self.level_index = self.round if level_index is None else level_index
        self.match.level_index = self.level_index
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
        # Los niveles se disenan en 320x240 y se centran en el lienzo panoramico.
        self.offset_x = (config.WIDTH - 320) // 2
        self.offset_y = (config.HEIGHT - 240) // 2
        self.level = levels.get_level(self.round, self.level_index)
        self.is_neon_club = self.level.get("theme") == "neon_club"
        for platform in self.level["platforms"]:
            platform["x"] += self.offset_x
            platform["y"] += self.offset_y
            if "y2" in platform:
                platform["y2"] += self.offset_y
        for ladder in self.level["ladders"]:
            ladder["x"] += self.offset_x
            ladder["y0"] += self.offset_y
            ladder["y1"] += self.offset_y
        self.level["exit"]["x"] += self.offset_x
        self.level["exit"]["y"] += self.offset_y
        self.level["spawns"] = [
            (x + self.offset_x, y + self.offset_y)
            for x, y in self.level["spawns"]
        ]
        self.level["guards"] = [
            (x + self.offset_x, y + self.offset_y,
             left + self.offset_x, right + self.offset_x, speed)
            for x, y, left, right, speed in self.level["guards"]
        ]
        self.level["floor_index"] = {
            y + self.offset_y: floor
            for y, floor in self.level["floor_index"].items()
        }
        self.platforms = self.level["platforms"]
        self.ladders = self.level["ladders"]
        self.exit = self.level["exit"]
        self.players = match.players
        for p in self.players:
            p.new_round(self.level["spawns"][p.index - 1])
        enemy = ENEMY_TYPES[self.level["enemy"]]
        self.guards = [enemy(*data) for data in self.level["guards"]]
        self.powerups = []
        self.powerup_spawn_timer = 0
        for platform in self.powerup_platforms():
            self.spawn_powerup(platform)
        self.ice_cubes = []
        self.ice_spawn_timer = 45 if self.is_neon_club else 0
        self.drinks = []
        self.drink_spawn_timer = 80 if self.is_neon_club else 0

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
        if self.is_neon_club:
            self.ice_spawn_timer += 1
            if self.ice_spawn_timer >= 2 * config.FPS:
                self.throw_ice()
                self.ice_spawn_timer = 0
            self.drink_spawn_timer += 1
            if self.drink_spawn_timer >= int(2.4 * config.FPS):
                self.throw_drink()
                self.drink_spawn_timer = 0
            for hazard in self.ice_cubes + self.drinks:
                hazard.update(self.platforms)
            self.ice_cubes = [hazard for hazard in self.ice_cubes if hazard.active]
            self.drinks = [hazard for hazard in self.drinks if hazard.active]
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
            if self.touches_exit(player):
                bonus = 1000 + (self.timer // config.FPS) * 10
                player.score += bonus
                self.match.escapes[player.index - 1] += 1
                self.finish(player, "ESCAPE", bonus)
                return

        if self.timer <= 0:
            self.finish(None, "TIME")
        elif not any(p.active for p in self.players):
            self.finish(None, "DEAD")

    def touches_exit(self, player):
        """La puerta superior es la meta: exige tocarla, no solo saltar alto."""
        ex = self.exit
        return (player.y + player.HEIGHT <= ex["y"] + ex["h"]
                and player.x + player.WIDTH > ex["x"] and player.x < ex["x"] + ex["w"])

    def check_level(self, player):
        floors = self.level["floor_index"]
        if player.on_ground and player.ground_y in floors:
            level = floors[player.ground_y]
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
            floors = self.level["floor_index"]
            platforms = [
                platform for platform in self.platforms
                if not platform.get("slope")
                and floors.get(platform["y"]) == target_level
                and platform["w"] >= player.WIDTH
            ]
            if not platforms:
                continue
            platform = min(
                platforms,
                key=lambda item: max(
                    item["x"] - player.x,
                    0,
                    player.x + player.WIDTH - (item["x"] + item["w"]),
                ) + abs(item["y"] - (player.y + player.HEIGHT)),
            )
            target_y = platform["y"]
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
            dx = target.x + target.WIDTH / 2 - self.exit["x"] - self.exit["w"] / 2
            dy = target.y + target.HEIGHT / 2 - self.exit["y"] - self.exit["h"] / 2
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
            dx = player.x + player.WIDTH / 2 - self.exit["x"] - self.exit["w"] / 2
            dy = player.y + player.HEIGHT / 2 - self.exit["y"] - self.exit["h"] / 2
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

    def powerup_platforms(self):
        return [platform for platform in self.platforms
                if not platform.get("slope") and platform["w"] >= PowerUp.SIZE]

    def spawn_powerup(self, platform=None):
        if platform is None:
            platforms = self.powerup_platforms()
            platform = platforms[pyxel.rndi(0, len(platforms) - 1)]
        x = pyxel.rndi(platform["x"], platform["x"] + platform["w"] - PowerUp.SIZE)
        y = platform["y"] - PowerUp.SIZE
        self.powerups.append(create_random_powerup(x, y))

    def throw_ice(self):
        center = self.exit["x"] + self.exit["w"] // 2
        lane = pyxel.rndi(0, 2)
        velocity = (-1.6, 0.0, 0.9)[lane]
        self.ice_cubes.append(IceCube(center - 4, self.offset_y + 30, velocity))

    def throw_drink(self):
        start_x = self.exit["x"] + self.exit["w"] // 2 + 14
        start_y = self.offset_y + 30
        target = self.platforms[pyxel.rndi(0, len(self.platforms) - 1)]
        target_x = pyxel.rndi(target["x"] + 3, target["x"] + target["w"] - 3)
        delta_y = max(1, target["y"] - start_y)
        gravity, initial_vy = 0.24, -0.8
        flight = (-initial_vy + (initial_vy ** 2 + 2 * gravity * delta_y) ** 0.5) / gravity
        velocity = max(-3.2, min(3.2, (target_x - start_x) / flight))
        colors = (8, 9, 10, 11, 12, 14)
        color = colors[pyxel.rndi(0, len(colors) - 1)]
        self.drinks.append(IceCube(start_x, start_y, velocity, kind="drink", color=color, initial_vy=initial_vy))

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
        if self.end_timer > END_INPUT_DELAY and (pyxel.btnp(pyxel.KEY_RETURN) or pyxel.btnp(pyxel.KEY_SPACE)):
            audio.play("select")
            if self.match.game_over or self.round >= self.match.max_rounds:
                from scenes.gameover import GameOverScene
                self.game.change_scene(GameOverScene(self.game, self.match))
            else:
                self.match.round += 1
                from scenes.level_select import LevelSelectScene
                next_level = self.level_index % len(levels.LEVELS) + 1
                audio.play_music("menu")
                self.game.change_scene(
                    LevelSelectScene(
                        self.game,
                        match=self.match,
                        initial_level=next_level,
                    )
                )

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
        theme = self.level.get("theme")
        brick_bottom = self.offset_y + 240
        brick_top = self.offset_y + 8
        if theme == "nido":
            # Cueva de las aranas: piedra violeta, telaranas gigantes y ojos en la oscuridad.
            pyxel.cls(0)
            sprites.draw_bricks(0, brick_top, config.WIDTH, brick_bottom - brick_top)
            for x, y in (
                (8, 20), (config.WIDTH - 50, 18), (18, 188),
                (config.WIDTH - 62, 145), (config.WIDTH // 2 - 20, 80),
                (config.WIDTH // 2 + 25, 32),
            ):
                y += self.offset_y
                for r in range(4):
                    pyxel.line(x, y + r * 3, x + 34 - r * 5, y + 26, 13)
                    pyxel.line(x + 34 - r * 5, y, x, y + 26 - r * 3, 5)
                pyxel.line(x + 17, y, x + 17, y + 28, 13)
            for x in range(20, config.WIDTH, 34):
                y = self.offset_y + 30 + (x % 5) * 17
                pyxel.circ(x, y, 2, 8)
                pyxel.pset(x + 1, y, 7)
            pyxel.rect(0, brick_top, config.WIDTH, 2, 5)
        elif theme == "neon_club":
            pyxel.cls(0)
            club_top = self.offset_y + 12
            club_bottom = self.offset_y + 56
            pyxel.rect(0, club_top, config.WIDTH, club_bottom - club_top, 1)
            for i, x in enumerate(range(32, config.WIDTH, 96)):
                color = (8, 10, 12, 14)[(i + pyxel.frame_count // 12) % 4]
                pyxel.line(
                    x, club_top + 4,
                    x + ((pyxel.frame_count // 5 + i * 19) % 70) - 35,
                    club_bottom - 2, color,
                )
                pyxel.circ(x, club_top + 4, 3, color)
            center = self.exit["x"] + self.exit["w"] // 2
            pyxel.rect(center - 42, club_top - 10, 84, 7, 5)
            pyxel.rectb(center - 42, club_top - 10, 84, 7, 10)
            pyxel.text(center - 28, club_top - 9, "NEON CLUB", 10)
            sprites.draw_bartender(center - 34, self.offset_y + 22)
            sprites.draw_bartender(center + 20, self.offset_y + 22)
        elif theme == "torre":
            # Torre exterior: cielo nocturno, ventanas y silueta de torres.
            pyxel.cls(1)
            for x in range(0, config.WIDTH, 90):
                height = 48 + (x % 5) * 12
                pyxel.rect(x, self.offset_y + 12, 70, height, 0)
                for wy in range(self.offset_y + 22, self.offset_y + 12 + height - 8, 15):
                    pyxel.rect(x + 12, wy, 7, 8, 5)
                    pyxel.rect(x + 48, wy, 7, 8, 5)
            for x in range(8, config.WIDTH, 29):
                pyxel.pset(x, self.offset_y + 24 + (x % 4) * 9, 7)
            sprites.draw_bricks(0, self.offset_y + 105, config.WIDTH, brick_bottom - self.offset_y - 105)
        elif theme == "bloque":
            # Bloque de máxima seguridad: hormigón frío, barrotes y luces rojas.
            pyxel.cls(13)
            sprites.draw_bricks(0, brick_top, config.WIDTH, brick_bottom - brick_top)
            for x in range(24, config.WIDTH, 42):
                pyxel.rect(x, self.offset_y + 15, 3, brick_bottom - self.offset_y - 30, 5)
                pyxel.rect(x + 13, self.offset_y + 15, 3, brick_bottom - self.offset_y - 30, 5)
            for x in (45, config.WIDTH - 58):
                pyxel.rect(x, self.offset_y + 26, 13, 5, 8 if pyxel.frame_count % 24 < 12 else 2)
        else:
            # Patio: ladrillo, ventanas con luz y las dos alarmas de siempre.
            pyxel.cls(1)
            sprites.draw_bricks(0, brick_top, config.WIDTH, brick_bottom - brick_top)
            for x in range(18, config.WIDTH, 48):
                pyxel.rect(x, self.offset_y + 24, 18, 25, 5)
                pyxel.rect(x + 4, self.offset_y + 28, 10, 17, 10)
        x, y, w, h = self.exit["x"], self.exit["y"], self.exit["w"], self.exit["h"]
        pyxel.rect(x, y, w, h + 2, 0)
        pyxel.rectb(x - 2, y - 2, w + 4, h + 6, 10)
        pyxel.rect(x + 5, y + 10, w - 10, h - 8, 3)
        pyxel.text(x + 8, y + 3, "EXIT", 10 if pyxel.frame_count % 30 < 20 else 9)

    def draw_platforms(self):
        for p in self.platforms:
            if p.get("slope"):
                x1, y1 = p["x"], p["y"]
                x2, y2 = x1 + p["w"], p["y2"]
                pyxel.line(x1, y1, x2, y2, 9)
                pyxel.line(x1, y1 + 2, x2, y2 + 2, 4)
                for k in range(0, p["w"], 8):
                    yy = int(y1 + (y2 - y1) * (k / p["w"]))
                    pyxel.line(x1 + k, yy + 3, x1 + k + 4, yy + 3, 5)
            else:
                sprites.draw_platform(p)
        if any(player.troll_honey_timer for player in self.players):
            for platform in self.platforms:
                end_y = platform.get("y2", platform["y"])
                pyxel.line(
                    platform["x"], platform["y"] - 1,
                    platform["x"] + platform["w"] - 1, end_y - 1, 10,
                )
        for lad in self.ladders:
            # El sprite de escalera mide 9 px; se centra en la zona de subida.
            ladder_x = lad["x"] + (lad["w"] - 9) // 2
            sprites.draw_ladder(ladder_x, lad["y0"], lad["y1"])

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
        stage_name = "NEON CLUB" if self.is_neon_club else "RONDA " + str(self.round)
        pyxel.text(4, 3, stage_name + " " + str(self.round) + "/" + str(self.match.max_rounds), 7)
        best = max([self.best] + [p.score for p in self.players])
        ui.text_c(3, "HI " + str(best).zfill(5), 12)
        secs = max(0, self.timer // config.FPS)
        warn = secs <= 10 and pyxel.frame_count % 20 < 10
        pyxel.text(config.WIDTH - 46, 3, "TIME " + str(secs).zfill(2), 8 if warn else 10)
        count = len(self.players)
        slot = (config.WIDTH - 8) // count
        hud_y = config.HEIGHT - 11
        for i, p in enumerate(self.players):
            x = 4 + i * slot
            pyxel.rect(x, hud_y, 98, 10, 0)
            pyxel.text(x + 2, hud_y + 1, "P" + str(p.index), p.color)
            for h in range(config.START_LIVES):
                sprites.draw_heart(x + 12 + h * 6, hud_y + 1, h < p.lives)
            pyxel.text(x + 31, hud_y + 1, str(p.score), 7)
            for index, category in enumerate(("boost", "troll")):
                item_x = x + 65 + index * 10
                item = p.powerup_slots[category]
                pyxel.rectb(item_x, hud_y, 9, 9, 10 if item else 5)
                if item is not None:
                    item.draw_icon(item_x, hud_y)
            dash = 1 - p.cooldown_dash / DASH_COOLDOWN
            pyxel.rect(x + 2, hud_y + 9, int(30 * dash), 1, 10 if dash >= 1 else 5)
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
            pyxel.rect(x + 48, hud_y + 9, int(30 * effect_ratio), 1, 12 if effect_ratio else 5)

    def draw_countdown(self):
        named_level = self.level.get("theme") in ("nido", "neon_club")
        title = self.level["name"] if named_level else "NIVEL " + str(self.round)
        ui.big_text_c(self.offset_y + 46, title, 3, (7, 12), shadow=2)
        if not named_level:
            ui.text_c(self.offset_y + 70, self.level["name"], 10)
        if self.count < 90:
            ui.big_text_c(self.offset_y + 80, str(3 - self.count // 30), 5, (10, 9, 8), shadow=2)
        else:
            ui.big_text_c(self.offset_y + 80, "GO!", 5, (11, 3), shadow=1)

    def draw_end(self):
        panel_x = (config.WIDTH - 160) // 2
        panel_y = (config.HEIGHT - 50) // 2
        ui.panel(panel_x, panel_y, 160, 50, 10)
        if self.reason == "ESCAPE":
            ui.text_c(panel_y + 6, "PRESO " + str(self.winner.index) + " ESCAPA!", self.winner.color)
            ui.text_c(panel_y + 17, "BONUS +" + str(self.bonus), 10)
        elif self.reason == "TIME":
            ui.text_c(panel_y + 6, "TIEMPO AGOTADO", 8)
            ui.text_c(panel_y + 17, "NADIE HA ESCAPADO", 7)
        else:
            ui.text_c(panel_y + 6, "TODOS CAPTURADOS", 8)
            ui.text_c(panel_y + 17, "GAME OVER", 7)
        last = self.match.game_over or self.round >= self.match.max_rounds
        if self.end_timer > END_INPUT_DELAY and ui.blink(30, 20):
            ui.text_c(panel_y + 34, "ENTER: " + ("RESULTADOS" if last else "SIGUIENTE RONDA"), 12)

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
        for hazard in self.ice_cubes + self.drinks:
            hazard.draw()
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
            ui.panel((config.WIDTH - 212) // 2, 15, 212, 25, 10)
            ui.text_c(19, title, color)
            ui.text_c(29, description, 7)
        if self.paused:
            panel_x = (config.WIDTH - 120) // 2
            panel_y = (config.HEIGHT - 40) // 2
            ui.panel(panel_x, panel_y, 120, 40, 10)
            ui.text_c(panel_y + 8, "PAUSA", 10)
            ui.text_c(panel_y + 20, "P SEGUIR   ESC MENU", 7)
