import pyxel
import config
import ui
from assets import audio, sprites
from core import hiscore
from entities.player import HIT, SHIELDED, DASH_COOLDOWN
from entities.enemy import Guard, Spider
from entities.powerup import PowerUp, create_random_powerup

LEVEL_BY_Y = {
    222: 0,
    180: 1, 184: 1, 188: 1, 183: 1,
    158: 2, 140: 2, 153: 2, 148: 2,
    119: 3, 100: 3, 116: 3, 112: 3,
    82: 4, 60: 4, 78: 4, 76: 4,
    48: 5, 42: 5,
}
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
        # Cuatro mapas realmente distintos. El mundo ocupa 320x240 px (antes 240x180).
        # Las rampas son superficies transitables y las escaleras conectan alturas.
        layouts = {
            1: ([
                {"x":0,"y":222,"w":320,"h":18,"solid":True},
                {"x":12,"y":180,"w":112,"h":7}, {"x":196,"y":180,"w":112,"h":7},
                {"x":74,"y":140,"w":172,"h":7},
                {"x":12,"y":100,"w":112,"h":7}, {"x":196,"y":100,"w":112,"h":7},
                {"x":86,"y":60,"w":148,"h":7}],
                [(35,180,35,222),(245,180,35,222),(110,140,30,180),(180,140,30,180),(40,100,30,140),(250,100,30,140),(115,60,35,100),(205,60,35,100)]),
            2: ([
                {"x":0,"y":222,"w":320,"h":18,"solid":True},
                {"x":10,"y":184,"w":78,"h":7},{"x":232,"y":184,"w":78,"h":7},
                {"x":92,"y":158,"w":136,"h":7},{"x":15,"y":119,"w":105,"h":7},
                {"x":200,"y":119,"w":105,"h":7},{"x":82,"y":82,"w":156,"h":7},
                {"x":12,"y":48,"w":88,"h":7},{"x":220,"y":48,"w":88,"h":7}],
                [(42,184,38,222),(245,184,38,222),(105,158,26,184),(35,119,38,158),(245,119,38,158),(105,82,35,119),(45,48,35,82),(245,48,35,82)]),
            3: ([
                {"x":0,"y":222,"w":320,"h":18,"solid":True},
                {"x":18,"y":188,"w":284,"h":7},{"x":20,"y":148,"w":92,"h":7},
                {"x":208,"y":148,"w":92,"h":7},{"x":104,"y":112,"w":112,"h":7},
                {"x":12,"y":76,"w":100,"h":7},{"x":208,"y":76,"w":100,"h":7},
                {"x":104,"y":42,"w":112,"h":7}],
                [(45,188,38,222),(245,188,38,222),(55,148,35,188),(245,148,35,188),(140,112,35,148),(45,76,35,112),(245,76,35,112),(140,42,35,76)]),
            4: ([
                {"x":0,"y":222,"w":320,"h":18,"solid":True},
                {"x":8,"y":183,"w":92,"h":7},{"x":220,"y":183,"w":92,"h":7},
                {"x":108,"y":153,"w":104,"h":7},{"x":22,"y":116,"w":112,"h":7},
                {"x":186,"y":116,"w":112,"h":7},{"x":82,"y":78,"w":156,"h":7},
                {"x":12,"y":42,"w":92,"h":7},{"x":216,"y":42,"w":92,"h":7}],
                [(38,183,39,222),(255,183,39,222),(145,153,30,183),(50,116,38,153),(245,116,38,153),(140,78,38,116),(48,42,36,78),(250,42,36,78)])
        }
        self.platforms, ladder_data = layouts[min(self.round, 4)]
        # Rampas diagonales largas que crean rutas alternativas entre niveles.
        ramps = {
            1: [(116,180,158,140),(204,140,244,100),(80,100,118,60),(20,222,72,180)],
            2: [(55,184,100,158),(228,158,270,119),(100,119,140,82),(190,82,235,48)],
            3: [(60,188,100,148),(245,148,205,112),(110,112,65,76),(210,76,165,42)],
            4: [(40,183,82,153),(270,183,230,153),(100,116,140,78),(220,116,180,78)]
        }
        for x1, y1, x2, y2 in ramps[min(self.round, 4)]:
            # Normaliza las rampas que suben hacia la izquierda: el ancho
            # siempre debe ser positivo para la colision y el dibujo.
            if x2 < x1:
                x1, y1, x2, y2 = x2, y2, x1, y1
            width = x2 - x1
            if width > 0:
                self.platforms.append({
                    "x": x1, "y": y1, "w": width, "y2": y2, "slope": True
                })

        # Los datos actuales de escalera usan (x, y_superior, ancho, y_inferior).
        # Tambien aceptamos el formato antiguo de tres valores (x, y0, y1).
        self.ladders = []
        for ladder in ladder_data:
            if isinstance(ladder, dict):
                x = ladder["x"]
                y0 = ladder["y0"]
                y1 = ladder["y1"]
                width = ladder.get("w", 9)
            elif len(ladder) == 3:
                x, y0, y1 = ladder
                width = 9
            elif len(ladder) == 4:
                x, y0, width, y1 = ladder
            else:
                raise ValueError(
                    "Escalera invalida: se esperaban 3 o 4 valores, "
                    f"pero se recibieron {len(ladder)}"
                )
            self.ladders.append({
                "x": x, "y0": y0, "y1": y1, "w": width
            })
        self.players = match.players
        for p in self.players:
            p.new_round()
        # Los enemigos cambian de tipo, cantidad y recorrido según el mapa.
        if self.round >= 4:
            self.guards = [
                Spider(22, 158, 8, 100, 0.88), Spider(238, 158, 220, 312, 0.94),
                Spider(120, 128, 108, 212, 0.82), Spider(35, 91, 22, 134, 0.90),
                Spider(205, 91, 186, 298, 0.98), Spider(135, 57, 82, 238, 1.02),
                Spider(144, 206, 0, 320, 0.92), Spider(10, 25, 8, 105, 0.76),
                Spider(226, 25, 216, 312, 0.86)]
        else:
            patrols = {
                1: [(25,168,12,124),(220,168,196,308),(130,128,74,246),(35,88,12,124),(230,88,196,308)],
                2: [(20,172,10,88),(255,172,232,310),(120,146,92,228),(35,107,15,120),(230,107,200,305),(120,70,82,238)],
                3: [(40,176,18,302),(35,136,20,112),(245,136,208,300),(145,100,104,216),(35,64,12,112),(245,64,208,308)]}
            self.guards = [Guard(*args, 0.58 + i*0.035) for i,args in enumerate(patrols[min(self.round,3)])]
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
            if player.y + player.HEIGHT <= 39 and player.x + player.WIDTH > 145 and player.x < 175:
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
            platforms = [
                platform for platform in self.platforms
                if not platform.get("slope")
                and LEVEL_BY_Y.get(platform["y"]) == target_level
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
                     if not platform.get("slope")
                     and platform["w"] >= PowerUp.SIZE]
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
        if self.round >= 4:
            # Cueva de las arañas: piedra violeta, telarañas gigantes y ojos en la oscuridad.
            pyxel.cls(0)
            sprites.draw_bricks(0, 8, config.WIDTH, config.HEIGHT - 18)
            for x, y in ((8, 20), (270, 18), (18, 188), (278, 145), (140, 80), (185, 32)):
                for r in range(4):
                    pyxel.line(x, y + r * 3, x + 34 - r * 5, y + 26, 13)
                    pyxel.line(x + 34 - r * 5, y, x, y + 26 - r * 3, 5)
                pyxel.line(x + 17, y, x + 17, y + 28, 13)
            for x in range(20, 310, 34):
                pyxel.circ(x, 30 + (x % 5) * 17, 2, 8)
                pyxel.pset(x + 1, 30 + (x % 5) * 17, 7)
            pyxel.rect(0, 8, config.WIDTH, 2, 5)
        elif self.round == 3:
            # Torre exterior: cielo nocturno, ventanas y silueta de torres.
            pyxel.cls(1)
            for x, h in ((0,55),(42,80),(88,48),(220,72),(270,95)):
                pyxel.rect(x, 12, 34, h, 0)
                for wy in range(22, 12+h-8, 15):
                    pyxel.rect(x+8, wy, 5, 7, 5)
                    pyxel.rect(x+20, wy, 5, 7, 5)
            for x in range(8, 320, 29):
                pyxel.pset(x, 24 + (x % 4) * 9, 7)
            sprites.draw_bricks(0, 105, config.WIDTH, 117)
        elif self.round == 2:
            # Bloque de máxima seguridad: hormigón frío, barrotes y luces rojas.
            pyxel.cls(13)
            sprites.draw_bricks(0, 8, config.WIDTH, config.HEIGHT - 18)
            for x in range(24, 320, 42):
                pyxel.rect(x, 15, 3, 195, 5)
                pyxel.rect(x + 13, 15, 3, 195, 5)
            for x in (45, 270):
                pyxel.rect(x, 26, 13, 5, 8 if pyxel.frame_count % 24 < 12 else 2)
        else:
            pyxel.cls(1)
            sprites.draw_bricks(0, 8, config.WIDTH, config.HEIGHT - 18)
            for x in range(18, 310, 48):
                pyxel.rect(x, 24, 18, 25, 5)
                pyxel.rect(x + 4, 28, 10, 17, 10)
        # Salida centrada en la parte superior.
        pyxel.rect(145, 13, 30, 28, 0)
        pyxel.rectb(143, 11, 34, 32, 10)
        pyxel.rect(150, 23, 20, 18, 3)
        pyxel.text(153, 16, "EXIT", 10 if pyxel.frame_count % 30 < 20 else 9)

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
                if p.get("slope"):
                    pyxel.line(p["x"], p["y"] - 1,
                               p["x"] + p["w"], p["y2"] - 1, 10)
                else:
                    pyxel.line(p["x"], p["y"] - 1,
                               p["x"] + p["w"] - 1, p["y"] - 1, 10)
        for lad in self.ladders:
            # El sprite de escalera mide 9 px; se centra en el area de subida.
            ladder_x = lad["x"] + (lad.get("w", 9) - 9) / 2
            sprites.draw_ladder(int(ladder_x), lad["y0"], lad["y1"])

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
        pyxel.text(274, 3, "TIME " + str(secs).zfill(2), 8 if warn else 10)
        count = len(self.players)
        slot = 312 // count
        for i, p in enumerate(self.players):
            x = 4 + i * slot
            pyxel.rect(x, 229, 98, 10, 0)
            pyxel.text(x + 2, 230, "P" + str(p.index), p.color)
            for h in range(config.START_LIVES):
                sprites.draw_heart(x + 12 + h * 6, 230, h < p.lives)
            pyxel.text(x + 31, 230, str(p.score), 7)
            for index, category in enumerate(("boost", "troll")):
                item_x = x + 65 + index * 10
                item = p.powerup_slots[category]
                pyxel.rectb(item_x, 229, 9, 9, 10 if item else 5)
                if item is not None:
                    item.draw_icon(item_x, 229)
            dash = 1 - p.cooldown_dash / DASH_COOLDOWN
            pyxel.rect(x + 2, 238, int(30 * dash), 1, 10 if dash >= 1 else 5)
            boost_effect = max(
                p.boost_speed_timer, p.boost_jump_timer,
                p.boost_threat_timer, p.boost_ghost_timer,
                config.BOOST_DURATION_SECONDS * config.FPS if p.boost_shield else 0,
            )
            troll_effect = max(
                p.troll_slow_timer, p.troll_honey_timer,
                p.troll_jump_weak_timer, p.troll_invert_timer,
            )
            boost_ratio = boost_effect / (config.BOOST_DURATION_SECONDS * config.FPS)
            troll_ratio = troll_effect / (config.TROLL_DURATION_SECONDS * config.FPS)
            effect_ratio = min(1.0, max(boost_ratio, troll_ratio))
            pyxel.rect(x + 2, 236, int(30 * effect_ratio), 1, 12 if effect_ratio else 5)

    def draw_countdown(self):
        title = "NIDO DE ARANAS" if self.round >= 4 else "NIVEL " + str(self.round)
        ui.big_text_c(46, title, 3, (7, 12), shadow=2)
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
