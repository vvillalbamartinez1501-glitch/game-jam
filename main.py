import pyxel

import config
from scenes.menu import MenuScene


class Game:
    def __init__(self):
        pyxel.init(config.WIDTH, config.HEIGHT, title=config.TITLE, fps=config.FPS)
        pyxel.mouse(False)
        self.scene = MenuScene(self)
        pyxel.run(self.update, self.draw)

    def change_scene(self, scene):
        self.scene = scene

    def update(self):
        self.scene.update()

    def draw(self):
        pyxel.cls(config.COLORS["navy"])
        self.scene.draw()


if __name__ == "__main__":
    Game()

