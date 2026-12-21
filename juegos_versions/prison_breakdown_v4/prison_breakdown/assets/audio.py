"""Efectos de sonido y musica chiptune propios, definidos con Sound/Music de Pyxel."""
import pyxel

SFX = {
    "jump": 0, "dash": 1, "shield": 2, "hit": 3, "pickup": 4, "heart": 5,
    "zap": 6, "move": 7, "select": 8, "beep": 9, "go": 10, "win": 11,
    "gameover": 12, "level": 13, "fall": 14, "stun": 15, "warning": 16,
}
MUSIC = {"game": 0, "menu": 1}
SFX_CHANNEL = 3          # los canales 0-2 los usa la musica
_current_music = None


def _snd(idx, notes, tones, volumes, effects, speed):
    pyxel.sounds[idx].set(notes, tones, volumes, effects, speed)


def build():
    # --- Efectos ---
    _snd(0, "c2g2c3", "p", "6", "s", 5)                    # salto
    _snd(1, "c3c2", "n", "5", "f", 6)                      # dash
    _snd(2, "e3g3b3e4", "t", "5", "v", 5)                  # escudo
    _snd(3, "c2g1c1", "n", "7", "f", 8)                    # golpe
    _snd(4, "c3e3g3c4", "s", "5", "n", 4)                  # objeto energia
    _snd(5, "e3g3c4e4g4", "t", "6", "n", 5)                # vida
    _snd(6, "c4g3c4g3c4g3", "p", "5", "v", 3)              # rayo
    _snd(7, "c3", "s", "4", "f", 4)                        # mover menu
    _snd(8, "c3g3c4", "s", "5", "n", 5)                    # seleccionar
    _snd(9, "c3", "s", "6", "f", 10)                       # cuenta atras
    _snd(10, "c4", "s", "7", "f", 18)                      # GO
    _snd(11, "c3e3g3c4rg3c4e4g4", "t", "6", "n", 9)        # victoria
    _snd(12, "c3b2a2g2e2c2", "t", "6", "f", 14)            # game over
    _snd(13, "e3b3", "s", "4", "n", 4)                     # subir de nivel
    _snd(14, "c3g2e2c2", "t", "5", "s", 5)                 # caida / tiempo
    _snd(15, "g2f2g2f2", "p", "4", "v", 4)                 # aturdido
    _snd(16, "a3", "s", "5", "f", 8)                       # aviso de tiempo

    # --- Musica de partida (La menor, 32 notas por canal) ---
    bass = "a1a1a2a1" * 4 + "f1f1f2f1f1f1f2f1" + "g1g1g2g1g1g1g2g1"
    lead = ("a3rc4re4rc4ra3rc4re4rg4e4" + "f3ra3rc4ra3rg3rb3rd4rb3r")
    arp = "a2c3e3c3" * 4 + "f2a2c3a2f2a2c3a2" + "g2b2d3b2g2b2d3b2"
    _snd(32, bass, "t", "5", "n", 14)
    _snd(33, lead, "p", "4", "n", 14)
    _snd(34, arp, "s", "2", "n", 14)
    pyxel.musics[0].set([32], [33], [34], [])

    # --- Musica de menu (mas lenta) ---
    mbass = "a1ra1ra1ra1rf1rf1rg1rg1r"
    mlead = "e4rrg4rra4rrb4rrg4rra4"
    marp = "a2c3e3c3a2c3e3c3f2a2c3a2g2b2d3b2"
    _snd(35, mbass, "t", "5", "n", 20)
    _snd(36, mlead, "p", "4", "v", 20)
    _snd(37, marp, "s", "2", "n", 20)
    pyxel.musics[1].set([35], [36], [37], [])


def play(name):
    pyxel.play(SFX_CHANNEL, SFX[name])


def play_music(name):
    global _current_music
    if _current_music == name:
        return
    _current_music = name
    pyxel.playm(MUSIC[name], loop=True)


def stop_music():
    global _current_music
    _current_music = None
    pyxel.stop()
