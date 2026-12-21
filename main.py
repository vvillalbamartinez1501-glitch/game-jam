import pyxel
import config
import assets
from scenes.menu import MenuScene


class Game:
    def __init__(self):
        # quit_key=NONE: ESC se usa para volver atras en los menus (por defecto Pyxel cerraria el juego).
        pyxel.init(config.WIDTH, config.HEIGHT, title=config.TITLE, fps=config.FPS,
                   quit_key=pyxel.KEY_NONE)
        pyxel.fullscreen(True)
        pyxel.mouse(False)
        assets.load()
        self.scene = MenuScene(self)
        pyxel.run(self.update, self.draw)

    def change_scene(self, scene):
        self.scene = scene

    def update(self):
        self.scene.update()

    def draw(self):
        self.scene.draw()


if __name__ == "__main__":
    Game()
