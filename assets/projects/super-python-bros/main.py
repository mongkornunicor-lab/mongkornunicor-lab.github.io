import pygame
import math
import array
import threading
import time
import sys


def create_sine_sound(frequency=440, duration=0.5, volume=1.0, sample_rate=44100):
    # create a mono 16-bit PCM sine wave and return a pygame Sound
    n_samples = int(sample_rate * duration)
    amplitude = int(32767 * 0.5)
    samples = array.array('h')
    for i in range(n_samples):
        t = i / sample_rate
        v = int(amplitude * math.sin(2 * math.pi * frequency * t) * volume)
        samples.append(v)
    try:
        return pygame.mixer.Sound(buffer=samples.tobytes())
    except Exception:
        return None


class UIApp:
    def __init__(self, w=800, h=600):
        pygame.init()
        pygame.mixer.init(frequency=44100, size=-16, channels=1)
        self.screen = pygame.display.set_mode((w, h))
        pygame.display.set_caption('Main Opening Page')
        self.clock = pygame.time.Clock()
        self.running = True

        # UI state
        self.volume = 0.8
        self.graphics = 'High'  # Low, Medium, High
        self.walk_enabled = True
        self.walking = False

        # Character
        self.char_x = 50
        self.char_y = h - 120
        self.char_speed = 200  # pixels per second

        # Slider geometry
        self.slider_rect = pygame.Rect(50, 60, 300, 20)
        self.slider_handle_x = self.slider_rect.x + int(self.volume * self.slider_rect.w)
        self.dragging = False

        # Buttons
        self.play_sound_btn = pygame.Rect(380, 50, 120, 30)
        self.walk_btn = pygame.Rect(520, 50, 100, 30)
        self.graphics_buttons = {
            'Low': pygame.Rect(50, 120, 80, 30),
            'Medium': pygame.Rect(140, 120, 100, 30),
            'High': pygame.Rect(250, 120, 80, 30),
        }

        # Prepare a test sound
        self.test_sound = create_sine_sound(440, 0.5, volume=self.volume)

    def draw_button(self, rect, text, active=False):
        color = (70, 130, 180) if active else (100, 100, 100)
        pygame.draw.rect(self.screen, color, rect)
        font = pygame.font.SysFont(None, 20)
        txt = font.render(text, True, (255, 255, 255))
        self.screen.blit(txt, (rect.x + 6, rect.y + 6))

    def draw(self):
        self.screen.fill((30, 30, 30))

        font = pygame.font.SysFont(None, 24)
        title = font.render('Main Opening Page - Adjust settings', True, (240, 240, 240))
        self.screen.blit(title, (50, 20))

        # Volume slider
        vol_label = font.render(f'Volume: {int(self.volume*100)}%', True, (220, 220, 220))
        self.screen.blit(vol_label, (50, 40))
        pygame.draw.rect(self.screen, (80, 80, 80), self.slider_rect)
        handle_x = self.slider_rect.x + int(self.volume * self.slider_rect.w)
        pygame.draw.circle(self.screen, (200, 200, 200), (handle_x, self.slider_rect.y + self.slider_rect.h//2), 8)

        # Play sound button
        self.draw_button(self.play_sound_btn, 'Play Test Sound')

        # Walk controls
        walk_status = 'Enabled' if self.walk_enabled else 'Disabled'
        walk_label = font.render(f'Walk: {walk_status}', True, (220, 220, 220))
        self.screen.blit(walk_label, (380, 20))
        self.draw_button(self.walk_btn, 'Walk')

        # Graphics buttons
        g_label = font.render('Graphics Quality:', True, (220, 220, 220))
        self.screen.blit(g_label, (50, 90))
        for name, rect in self.graphics_buttons.items():
            self.draw_button(rect, name, active=(name == self.graphics))

        # Character (draw differently depending on graphics setting)
        if self.graphics == 'High':
            pygame.draw.circle(self.screen, (255, 200, 0), (int(self.char_x), int(self.char_y)), 28)
            # eyes
            pygame.draw.circle(self.screen, (0, 0, 0), (int(self.char_x-8), int(self.char_y-4)), 4)
            pygame.draw.circle(self.screen, (0, 0, 0), (int(self.char_x+8), int(self.char_y-4)), 4)
        elif self.graphics == 'Medium':
            pygame.draw.rect(self.screen, (255, 200, 0), (int(self.char_x)-20, int(self.char_y)-20, 40, 40))
        else:
            pygame.draw.rect(self.screen, (255, 200, 0), (int(self.char_x)-12, int(self.char_y)-12, 24, 24))

        # Footer hints
        hint = font.render('Click and drag the volume handle. Toggle graphics. Click Walk to animate.', True, (160, 160, 160))
        self.screen.blit(hint, (50, self.screen.get_height() - 40))

        pygame.display.flip()

    def play_test_sound(self):
        if not self.test_sound:
            return
        try:
            self.test_sound.set_volume(self.volume)
            self.test_sound.play()
        except Exception:
            pass

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos
            if self.slider_rect.collidepoint(mx, my):
                self.dragging = True
                self.update_volume_from_mouse(mx)
            elif self.play_sound_btn.collidepoint(mx, my):
                # play sound in separate thread to avoid blocking
                threading.Thread(target=self.play_test_sound, daemon=True).start()
            elif self.walk_btn.collidepoint(mx, my):
                if self.walk_enabled:
                    self.walking = True
            else:
                for name, rect in self.graphics_buttons.items():
                    if rect.collidepoint(mx, my):
                        self.graphics = name
        elif event.type == pygame.MOUSEBUTTONUP:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION:
            if self.dragging:
                mx, my = event.pos
                self.update_volume_from_mouse(mx)
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                self.walking = True

    def update_volume_from_mouse(self, mx):
        rel = mx - self.slider_rect.x
        rel = max(0, min(self.slider_rect.w, rel))
        self.volume = rel / self.slider_rect.w
        # regenerate test sound with new volume (keeps waveform amplitude consistent)
        self.test_sound = create_sine_sound(440, 0.5, volume=1.0)

    def update(self, dt):
        if self.walking:
            distance = self.char_speed * dt
            self.char_x += distance
            if self.char_x > self.screen.get_width() + 50:
                self.char_x = -50
                self.walking = False

    def run(self):
        last = time.time()
        while self.running:
            now = time.time()
            dt = now - last
            last = now
            for event in pygame.event.get():
                self.handle_event(event)

            self.update(dt)
            self.draw()
            # frame rate depends on graphics quality
            if self.graphics == 'High':
                self.clock.tick(60)
            elif self.graphics == 'Medium':
                self.clock.tick(45)
            else:
                self.clock.tick(30)


if __name__ == '__main__':
    try:
        app = UIApp(800, 600)
        app.run()
    except Exception as e:
        print('Error launching app:', e)
    finally:
        pygame.quit()
"""
Classic Mario-Inspired Platformer
Single-file Pygame game with procedural graphics, audio, and level design.
Controls: W = Jump, A = Left, D = Right, S = Crouch (optional)
"""

import pygame
import sys
import math
import struct
import random

# ---------------------------------------------------------------------------
# Initialization
# ---------------------------------------------------------------------------
pygame.init()
pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
TILE = 16               # Logical tile size in pixels
SCALE = 3               # Pixel scaling factor
VW, VH = 256, 240       # Virtual screen size (NES resolution)
W, H = VW * SCALE, VH * SCALE
FPS = 60

GRAVITY = 0.55
MAX_FALL = 10.0
PLAYER_ACC = 0.45
PLAYER_MAX = 3.2
PLAYER_RUN_MAX = 4.2
PLAYER_FRICTION = 0.82
PLAYER_JUMP = -9.6
PLAYER_JUMP_HOLD = -0.35
PLAYER_JUMP_HOLD_FRAMES = 10

# Tile codes
T_EMPTY = 0
T_GROUND = 1
T_BRICK = 2
T_QCOIN = 3       # Question block with coin
T_QMUSH = 4       # Question block with mushroom
T_USED = 5        # Used question block
T_PIPE_TL = 6     # Pipe top-left
T_PIPE_TR = 7     # Pipe top-right
T_PIPE_BL = 8     # Pipe body-left
T_PIPE_BR = 9     # Pipe body-right
T_FLAG_POLE = 10
T_FLAG_TOP = 11
T_INVISIBLE = 12  # Solid but invisible (for level bounds)

SOLID_TILES = {T_GROUND, T_BRICK, T_QCOIN, T_QMUSH, T_USED,
               T_PIPE_TL, T_PIPE_TR, T_PIPE_BL, T_PIPE_BR,
               T_FLAG_POLE, T_FLAG_TOP, T_INVISIBLE}

# ---------------------------------------------------------------------------
# NES-style color palette
# ---------------------------------------------------------------------------
C_SKY        = (92, 148, 252)
C_WHITE      = (252, 252, 252)
C_BLACK      = (0, 0, 0)
C_RED        = (224, 32, 32)
C_DARK_RED   = (168, 16, 16)
C_BROWN      = (188, 100, 40)
C_DARK_BROWN = (120, 60, 20)
C_GREEN      = (0, 168, 0)
C_DARK_GREEN = (0, 88, 0)
C_LT_GREEN   = (128, 224, 128)
C_YELLOW     = (252, 216, 168)
C_ORANGE     = (248, 120, 40)
C_SKIN       = (252, 188, 120)
C_BLUE       = (40, 80, 200)
C_DARK_BLUE  = (20, 40, 120)
C_GRAY       = (128, 128, 128)
C_DARK_GRAY  = (64, 64, 64)
C_LT_GRAY    = (200, 200, 200)
C_HILL_GREEN = (80, 180, 80)
C_HILL_DARK  = (40, 120, 40)
C_CLOUD      = (252, 252, 252)
C_CLOUD_SHD  = (200, 220, 252)
C_BUSH_LT    = (80, 200, 80)
C_BUSH_DK    = (0, 140, 0)
C_PIPE_LT    = (80, 232, 80)
C_PIPE_DK    = (0, 120, 0)
C_BRICK_LT   = (216, 132, 72)
C_BRICK_DK   = (140, 68, 28)
C_Q_YELLOW   = (252, 188, 0)
C_Q_ORANGE   = (200, 100, 0)
C_Q_DARK     = (120, 60, 0)
C_FLAG_WHITE = (252, 252, 252)

# ---------------------------------------------------------------------------
# Sprite data (pixel art as strings)
# Characters: '.' = transparent, others map to palette entries
# ---------------------------------------------------------------------------

# Mario 14x16 (simplified but recognizable)
# R=red, B=blue, S=skin, H=hair(brown), Y=yellow(buttons), K=black
MARIO_STAND = [
    "....RRRRR.....",
    "...RRRRRRRRR..",
    "...HHHSSSHS...",
    "..HSHSSSHSSS..",
    "..HSHHSSSSHSS.",
    "..HHSSSSSSSHH.",
    "....SSSSSSSS..",
    "...RRBRRRRR...",
    "..RRRBRRRBRRR.",
    ".SSRRYYYYYRRSS",
    ".SSSYYYYYYYSSS",
    ".SSYYYYYYYYYSS",
    "..YYY...YYY...",
    ".HHH.....HHH..",
    "HHHH.....HHHH.",
]

MARIO_WALK1 = [
    "....RRRRR.....",
    "...RRRRRRRRR..",
    "...HHHSSSHS...",
    "..HSHSSSHSSS..",
    "..HSHHSSSSHSS.",
    "..HHSSSSSSSHH.",
    "....SSSSSSSS..",
    "...RRRBRRRR...",
    "RRRRBRRRRBRRR.",
    "SSRRYYYYYRRRSS",
    "SSSYYYYYYYSSS.",
    ".SSYYYYYYYSS..",
    "..YYYY..YYY...",
    "......HHHH....",
    "......HHHHH...",
    ".......HHHH...",
]

MARIO_WALK2 = [
    "....RRRRR.....",
    "...RRRRRRRRR..",
    "...HHHSSSHS...",
    "..HSHSSSHSSS..",
    "..HSHHSSSSHSS.",
    "..HHSSSSSSSHH.",
    "....SSSSSSSS..",
    ".RRRRBRRRR....",
    "RRRBRRRRBRRR..",
    "SSRRYYYYYRRRSS",
    ".SSYYYYYYYSSS.",
    "..SSYYYYYYSS..",
    "...YYY..YYY...",
    "..HHHH........",
    ".HHHHH........",
    "..HHHH........",
]

MARIO_JUMP = [
    ".....RRRRR....",
    "....RRRRRRRR..",
    "....HHHSSSHS..",
    "...HSHSSSHSSS.",
    "...HSHHSSSSHS.",
    "...HHSSSSSSH..",
    "....SSSSSSS...",
    "..RRRBRRRRR...",
    ".RRRBRRRBRRR..",
    "SSRRYYYYYRRSS.",
    "SSSYYYYYYYSS..",
    ".SSYYYYYYYSS..",
    "..HHH..HHH....",
    ".HHHH..HHHH...",
    "HHHH....HHHH..",
    "HHH......HHH..",
]

MARIO_DIE = [
    "....RRRRR.....",
    "...RRRRRRRRR..",
    "...HHHSSSHS...",
    "..HSHSSSHSSS..",
    "..HSHHSSSSHSS.",
    "..HHSSSSSSSHH.",
    "....SSSSSSSS..",
    ".KKRRBRRRRRKK.",
    "KRRRBRRRRBRRK.",
    "SSRRYYYYYRRRSS",
    "SSSYYYYYYYSSS.",
    ".SSYYYYYYYSS..",
    "..YYY...YYY...",
    ".HHH.....HHH..",
    "HHHH.....HHHH.",
]

MARIO_PALETTE = {
    'R': C_RED, 'B': C_BLUE, 'S': C_SKIN, 'H': C_DARK_BROWN,
    'Y': C_YELLOW, 'K': C_BLACK,
}

# Goomba 14x16
GOOMBA_1 = [
    "....BBBBBB....",
    "...BBBBBBBB...",
    "..BBBBBBBBBB..",
    ".BBBWWBBWWBBB.",
    ".BBWKWBBWKBW.",
    ".BBWKWBBWKBW.",
    "BBBWWBBWWBBBB.",
    "BBBBBBBBBBBBB.",
    "BBSSSSSSSSSBB.",
    "BBSSSSSSSSSBB.",
    ".SSSSSSSSSSS..",
    "..SSSSSSSSS...",
    "..SSSSSSSSS...",
    ".KKK.....KKK..",
    "KKKK.....KKKK.",
    "KKKKK...KKKKK.",
]

GOOMBA_2 = [
    "....BBBBBB....",
    "...BBBBBBBB...",
    "..BBBBBBBBBB..",
    ".BBBWWBBWWBBB.",
    ".BBWKWBBWKBW.",
    ".BBWKWBBWKBW.",
    "BBBWWBBWWBBBB.",
    "BBBBBBBBBBBBB.",
    "BBSSSSSSSSSBB.",
    "BBSSSSSSSSSBB.",
    ".SSSSSSSSSSS..",
    "..SSSSSSSSS...",
    "..SSSSSSSSS...",
    "..KKK...KKK...",
    ".KKKK...KKKK..",
    "KKKKK...KKKKK.",
]

GOOMBA_SQUASH = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "..BBBBBBBBBB....",
    ".BBWWBBBBWWBB...",
    "BBBWKWBBWKBWBB..",
    "BBBBBBBBBBBBBBB.",
]

GOOMBA_PALETTE = {
    'B': C_BROWN, 'W': C_WHITE, 'K': C_BLACK, 'S': C_DARK_BROWN,
}

# Mushroom 14x16
MUSHROOM = [
    "....RRRRRR....",
    "...RRRRRRRR...",
    "..RRWWRRRRWR..",
    ".RRWWWWRRWWWR.",
    ".RRWWWWRRWWWR.",
    "RRRRRRRRRRRRRR",
    "RRRRRRRRRRRRRR",
    "RRRRRRRRRRRRRR",
    "..SSSSSSSSSS..",
    "..SSSSSSSSSS..",
    ".SSSSSSSSSSSS.",
    ".SSSSSSSSSSSS.",
    ".SSSSSSSSSSSS.",
    "..SSSSSSSSSS..",
    "..SSSSSSSSSS..",
    "...SSSSSSSS...",
]

MUSHROOM_PALETTE = {
    'R': C_RED, 'W': C_WHITE, 'S': C_SKIN,
}

# Coin 10x14 (for animation)
COIN_1 = [
    "..YYYYYY..",
    ".YYYYYYYY.",
    "YYYOOYYYY.",
    "YYYOOYYYY.",
    "YYYOOYYYY.",
    "YYYOOYYYY.",
    "YYYOOYYYY.",
    "YYYOOYYYY.",
    "YYYOOYYYY.",
    "YYYOOYYYY.",
    "YYYOOYYYY.",
    ".YYYYYYYY.",
    "..YYYYYY..",
]

COIN_2 = [
    "...YYYY...",
    "..YYYYYY..",
    ".YYOOYYY..",
    ".YYOOYYY..",
    ".YYOOYYY..",
    ".YYOOYYY..",
    ".YYOOYYY..",
    ".YYOOYYY..",
    ".YYOOYYY..",
    ".YYOOYYY..",
    "..YYYYYY..",
    "...YYYY...",
]

COIN_3 = [
    "..YY..",
    ".YYYY.",
    "YOOOY.",
    "YOOOY.",
    "YOOOY.",
    "YOOOY.",
    "YOOOY.",
    "YOOOY.",
    "YOOOY.",
    "YOOOY.",
    ".YYYY.",
    "..YY..",
]

COIN_PALETTE = {
    'Y': C_Q_YELLOW, 'O': C_Q_ORANGE,
}

# ---------------------------------------------------------------------------
# Sprite factory
# ---------------------------------------------------------------------------
def make_sprite(data, palette, scale=1):
    """Convert a list-of-strings sprite into a pygame.Surface."""
    h = len(data)
    w = max(len(row) for row in data)
    surf = pygame.Surface((w * scale, h * scale), pygame.SRCALPHA)
    for y, row in enumerate(data):
        for x, ch in enumerate(row):
            if ch != '.' and ch in palette:
                pygame.draw.rect(surf, palette[ch],
                                 (x * scale, y * scale, scale, scale))
    return surf

def make_tile_16(draw_func):
    """Create a 16x16 tile using a drawing function."""
    surf = pygame.Surface((16, 16))
    draw_func(surf)
    return surf

# ---------------------------------------------------------------------------
# Tile graphics
# ---------------------------------------------------------------------------
def draw_ground(s):
    s.fill(C_ORANGE)
    pygame.draw.rect(s, C_BROWN, (0, 0, 16, 4))
    pygame.draw.rect(s, C_DARK_BROWN, (0, 4, 16, 1))
    for x in range(0, 16, 4):
        pygame.draw.rect(s, C_DARK_BROWN, (x, 0, 1, 4))
    # texture dots
    for (x, y) in [(3, 7), (10, 9), (6, 12), (13, 14)]:
        s.set_at((x, y), C_DARK_BROWN)

def draw_brick(s):
    s.fill(C_BRICK_LT)
    pygame.draw.rect(s, C_BRICK_DK, (0, 0, 16, 16), 1)
    pygame.draw.line(s, C_BRICK_DK, (0, 7), (16, 7))
    pygame.draw.line(s, C_BRICK_DK, (0, 15), (16, 15))
    pygame.draw.line(s, C_BRICK_DK, (7, 0), (7, 7))
    pygame.draw.line(s, C_BRICK_DK, (11, 8), (11, 15))
    pygame.draw.line(s, C_BRICK_DK, (3, 8), (3, 15))
    # highlight
    pygame.draw.line(s, C_WHITE, (1, 1), (6, 1))
    pygame.draw.line(s, C_WHITE, (1, 8), (2, 8))
    pygame.draw.line(s, C_WHITE, (8, 8), (10, 8))

def draw_question(s, frame=0):
    s.fill(C_Q_YELLOW)
    pygame.draw.rect(s, C_Q_DARK, (0, 0, 16, 16), 1)
    pygame.draw.rect(s, C_Q_ORANGE, (1, 1, 14, 14), 1)
    # rivets
    for (x, y) in [(2, 2), (13, 2), (2, 13), (13, 13)]:
        s.set_at((x, y), C_Q_DARK)
    # question mark
    color = C_WHITE if frame == 0 else C_Q_DARK
    pygame.draw.rect(s, color, (6, 4, 4, 1))
    pygame.draw.rect(s, color, (9, 5, 1, 2))
    pygame.draw.rect(s, color, (7, 7, 2, 1))
    pygame.draw.rect(s, color, (7, 8, 1, 2))
    pygame.draw.rect(s, color, (7, 11, 1, 1))

def draw_used(s):
    s.fill(C_DARK_BROWN)
    pygame.draw.rect(s, C_BROWN, (0, 0, 16, 16), 1)
    pygame.draw.rect(s, C_BROWN, (2, 2, 12, 12), 1)
    for (x, y) in [(3, 3), (12, 3), (3, 12), (12, 12)]:
        s.set_at((x, y), C_BLACK)

def draw_pipe_tl(s):
    s.fill(C_PIPE_LT)
    pygame.draw.rect(s, C_PIPE_DK, (0, 0, 16, 16))
    pygame.draw.rect(s, C_PIPE_LT, (1, 1, 14, 14))
    pygame.draw.rect(s, C_PIPE_DK, (0, 14, 16, 2))
    pygame.draw.rect(s, C_LT_GREEN, (2, 2, 3, 12))
    pygame.draw.rect(s, C_PIPE_DK, (13, 2, 2, 12))

def draw_pipe_tr(s):
    s.fill(C_PIPE_LT)
    pygame.draw.rect(s, C_PIPE_DK, (0, 0, 16, 16))
    pygame.draw.rect(s, C_PIPE_LT, (1, 1, 14, 14))
    pygame.draw.rect(s, C_PIPE_DK, (0, 14, 16, 2))
    pygame.draw.rect(s, C_PIPE_DK, (1, 2, 2, 12))
    pygame.draw.rect(s, C_LT_GREEN, (11, 2, 3, 12))

def draw_pipe_bl(s):
    s.fill(C_PIPE_DK)
    pygame.draw.rect(s, C_PIPE_LT, (2, 0, 12, 16))
    pygame.draw.rect(s, C_LT_GREEN, (3, 0, 3, 16))
    pygame.draw.rect(s, C_PIPE_DK, (13, 0, 2, 16))

def draw_pipe_br(s):
    s.fill(C_PIPE_DK)
    pygame.draw.rect(s, C_PIPE_LT, (2, 0, 12, 16))
    pygame.draw.rect(s, C_PIPE_DK, (2, 0, 2, 16))
    pygame.draw.rect(s, C_LT_GREEN, (10, 0, 3, 16))

def draw_flag_pole(s):
    s.fill((0, 0, 0, 0))
    pygame.draw.rect(s, C_GRAY, (7, 0, 2, 16))
    pygame.draw.rect(s, C_LT_GRAY, (7, 0, 1, 16))

def draw_flag_top(s):
    s.fill((0, 0, 0, 0))
    pygame.draw.rect(s, C_GRAY, (7, 0, 2, 16))
    pygame.draw.rect(s, C_LT_GRAY, (7, 0, 1, 16))
    pygame.draw.circle(s, C_LT_GREEN, (8, 4), 3)

# ---------------------------------------------------------------------------
# Build tile cache
# ---------------------------------------------------------------------------
TILES = {}
def build_tiles():
    TILES[T_GROUND] = make_tile_16(draw_ground)
    TILES[T_BRICK] = make_tile_16(draw_brick)
    TILES[T_QCOIN] = make_tile_16(lambda s: draw_question(s, 0))
    TILES[T_QMUSH] = make_tile_16(lambda s: draw_question(s, 1))
    TILES[T_USED] = make_tile_16(draw_used)
    TILES[T_PIPE_TL] = make_tile_16(draw_pipe_tl)
    TILES[T_PIPE_TR] = make_tile_16(draw_pipe_tr)
    TILES[T_PIPE_BL] = make_tile_16(draw_pipe_bl)
    TILES[T_PIPE_BR] = make_tile_16(draw_pipe_br)
    TILES[T_FLAG_POLE] = make_tile_16(draw_flag_pole)
    TILES[T_FLAG_TOP] = make_tile_16(draw_flag_top)

build_tiles()

# Animated question block frames
Q_FRAMES = [make_tile_16(lambda s: draw_question(s, 0)),
            make_tile_16(lambda s: draw_question(s, 1))]

# ---------------------------------------------------------------------------
# Entity sprites
# ---------------------------------------------------------------------------
MARIO_SPRITES = {
    'stand': make_sprite(MARIO_STAND, MARIO_PALETTE),
    'walk1': make_sprite(MARIO_WALK1, MARIO_PALETTE),
    'walk2': make_sprite(MARIO_WALK2, MARIO_PALETTE),
    'jump':  make_sprite(MARIO_JUMP, MARIO_PALETTE),
    'die':   make_sprite(MARIO_DIE, MARIO_PALETTE),
}

GOOMBA_SPRITES = {
    'walk1': make_sprite(GOOMBA_1, GOOMBA_PALETTE),
    'walk2': make_sprite(GOOMBA_2, GOOMBA_PALETTE),
    'squash': make_sprite(GOOMBA_SQUASH, GOOMBA_PALETTE),
}

MUSHROOM_SPRITE = make_sprite(MUSHROOM, MUSHROOM_PALETTE)

COIN_SPRITES = [
    make_sprite(COIN_1, COIN_PALETTE),
    make_sprite(COIN_2, COIN_PALETTE),
    make_sprite(COIN_3, COIN_PALETTE),
    make_sprite(COIN_2, COIN_PALETTE),
]

# ---------------------------------------------------------------------------
# Pixel font (5x7)
# ---------------------------------------------------------------------------
FONT_DATA = {
    '0': ["01110","10001","10011","10101","11001","10001","01110"],
    '1': ["00100","01100","00100","00100","00100","00100","01110"],
    '2': ["01110","10001","00001","00110","01000","10000","11111"],
    '3': ["01110","10001","00001","00110","00001","10001","01110"],
    '4': ["00010","00110","01010","10010","11111","00010","00010"],
    '5': ["11111","10000","11110","00001","00001","10001","01110"],
    '6': ["00110","01000","10000","11110","10001","10001","01110"],
    '7': ["11111","00001","00010","00100","01000","01000","01000"],
    '8': ["01110","10001","10001","01110","10001","10001","01110"],
    '9': ["01110","10001","10001","01111","00001","00010","01100"],
    'A': ["01110","10001","10001","11111","10001","10001","10001"],
    'B': ["11110","10001","10001","11110","10001","10001","11110"],
    'C': ["01110","10001","10000","10000","10000","10001","01110"],
    'D': ["11110","10001","10001","10001","10001","10001","11110"],
    'E': ["11111","10000","10000","11110","10000","10000","11111"],
    'F': ["11111","10000","10000","11110","10000","10000","10000"],
    'G': ["01110","10001","10000","10111","10001","10001","01110"],
    'H': ["10001","10001","10001","11111","10001","10001","10001"],
    'I': ["01110","00100","00100","00100","00100","00100","01110"],
    'J': ["00111","00010","00010","00010","00010","10010","01100"],
    'K': ["10001","10010","10100","11000","10100","10010","10001"],
    'L': ["10000","10000","10000","10000","10000","10000","11111"],
    'M': ["10001","11011","10101","10101","10001","10001","10001"],
    'N': ["10001","11001","10101","10011","10001","10001","10001"],
    'O': ["01110","10001","10001","10001","10001","10001","01110"],
    'P': ["11110","10001","10001","11110","10000","10000","10000"],
    'Q': ["01110","10001","10001","10001","10101","10010","01101"],
    'R': ["11110","10001","10001","11110","10100","10010","10001"],
    'S': ["01111","10000","10000","01110","00001","00001","11110"],
    'T': ["11111","00100","00100","00100","00100","00100","00100"],
    'U': ["10001","10001","10001","10001","10001","10001","01110"],
    'V': ["10001","10001","10001","10001","10001","01010","00100"],
    'W': ["10001","10001","10001","10101","10101","11011","10001"],
    'X': ["10001","10001","01010","00100","01010","10001","10001"],
    'Y': ["10001","10001","01010","00100","00100","00100","00100"],
    'Z': ["11111","00001","00010","00100","01000","10000","11111"],
    ' ': ["00000","00000","00000","00000","00000","00000","00000"],
    ':': ["00000","00100","00000","00000","00000","00100","00000"],
    '-': ["00000","00000","00000","11111","00000","00000","00000"],
    '.': ["00000","00000","00000","00000","00000","00000","00100"],
    '!': ["00100","00100","00100","00100","00100","00000","00100"],
    '*': ["00000","10101","01110","11111","01110","10101","00000"],
}

def draw_text(surface, text, x, y, color=C_WHITE, scale=1):
    """Draw pixel text on a surface."""
    cx = x
    for ch in text.upper():
        glyph = FONT_DATA.get(ch)
        if glyph is None:
            cx += 4 * scale
            continue
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == '1':
                    pygame.draw.rect(surface, color,
                                     (cx + gx * scale, y + gy * scale,
                                      scale, scale))
        cx += 6 * scale

def text_width(text, scale=1):
    return len(text) * 6 * scale - scale

# ---------------------------------------------------------------------------
# Audio generation (procedural retro sounds)
# ---------------------------------------------------------------------------
def make_tone(freq, duration, volume=0.25, wave='square', fade=0.0):
    """Generate a mono 16-bit PCM sound as a pygame.Sound."""
    sr = 22050
    n = int(sr * duration)
    buf = bytearray(n * 2)
    for i in range(n):
        t = i / sr
        # envelope
        env = 1.0
        if fade > 0:
            env = max(0.0, 1.0 - t / duration)
        if wave == 'square':
            v = 1.0 if math.sin(2 * math.pi * freq * t) >= 0 else -1.0
        elif wave == 'noise':
            v = random.uniform(-1, 1)
        else:
            v = math.sin(2 * math.pi * freq * t)
        v *= volume * env
        v = max(-1.0, min(1.0, v))
        struct.pack_into('<h', buf, i * 2, int(v * 30000))
    return pygame.mixer.Sound(buffer=bytes(buf))

def make_sweep(f1, f2, duration, volume=0.25, wave='square'):
    """Generate a frequency sweep."""
    sr = 22050
    n = int(sr * duration)
    buf = bytearray(n * 2)
    for i in range(n):
        t = i / n
        freq = f1 + (f2 - f1) * t
        tt = i / sr
        if wave == 'square':
            v = 1.0 if math.sin(2 * math.pi * freq * tt) >= 0 else -1.0
        else:
            v = math.sin(2 * math.pi * freq * tt)
        env = max(0.0, 1.0 - t)
        v *= volume * env
        struct.pack_into('<h', buf, i * 2, int(v * 30000))
    return pygame.mixer.Sound(buffer=bytes(buf))

def make_multitone(notes, volume=0.2):
    """Concatenate a list of (freq, duration) notes."""
    sr = 22050
    total = sum(d for _, d in notes)
    n = int(sr * total)
    buf = bytearray(n * 2)
    off = 0
    for freq, dur in notes:
        m = int(sr * dur)
        for i in range(m):
            t = i / sr
            v = 1.0 if math.sin(2 * math.pi * freq * t) >= 0 else -1.0
            v *= volume
            struct.pack_into('<h', buf, (off + i) * 2, int(v * 30000))
        off += m
    return pygame.mixer.Sound(buffer=bytes(buf))

# Sound effects
SFX = {}
def build_sfx():
    SFX['jump'] = make_sweep(400, 700, 0.15, 0.2)
    SFX['stomp'] = make_sweep(300, 100, 0.12, 0.25)
    SFX['coin'] = make_multitone([(988, 0.06), (1319, 0.18)], 0.2)
    SFX['bump'] = make_tone(180, 0.08, 0.2, 'square')
    SFX['powerup'] = make_multitone(
        [(523, 0.05), (659, 0.05), (784, 0.05), (1047, 0.1)], 0.2)
    SFX['death'] = make_sweep(600, 100, 0.6, 0.25, 'square')
    SFX['win'] = make_multitone(
        [(523, 0.08), (659, 0.08), (784, 0.08), (1047, 0.15),
         (784, 0.08), (1047, 0.2)], 0.22)
    SFX['break'] = make_tone(120, 0.1, 0.2, 'noise')

build_sfx()

# ---------------------------------------------------------------------------
# Level design
# ---------------------------------------------------------------------------
# 15 rows tall x 210 columns wide
# Row 0 is top, row 14 is bottom. Ground is rows 13-14.
LEVEL_STR = [
    #0         1         2         3         4         5         6         7         8         9         10        11        12        13        14        15        16        17        18        19        20
    #012345678901234567890123456789012345678901234567890123456789012345678901234567890123456789012345678901234567890123456789012345678901234567890123456789012345678901234567890123456789012345678901234567890
    "                                                                                                                                                                                                                                            ",  # 0
    "                                                                                                                                                                                                                                            ",  # 1
    "                                                                                                                                                                                                                                            ",  # 2
    "                                                                                                                                                                                                                                            ",  # 3
    "                                                                                                                                                                                                                                            ",  # 4
    "                                                                                                                                                                                                                                            ",  # 5
    "                                                                                                                                                                                                                                            ",  # 6
    "                                                                                                                                                                                                                                            ",  # 7
    "                                                                                                                                                                                                                                            ",  # 8
    "                                                                                                                                                                                                                                            ",  # 9
    "                                                                                                                                                                                                                                            ",  # 10
    "                                                                                                                                                                                                                                            ",  # 11
    "                                                                                                                                                                                                                                            ",  # 12
    "                                                                                                                                                                                                                                            ",  # 13
    "GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG......",  # 14
]

# We'll build the actual tile grid from a more readable description
def build_level():
    """Return a 2D list of tile codes, plus spawn info."""
    W_L = 210
    H_L = 15
    grid = [[T_EMPTY] * W_L for _ in range(H_L)]

    def fill_ground(x1, x2):
        for x in range(x1, x2 + 1):
            grid[13][x] = T_GROUND
            grid[14][x] = T_GROUND

    def place(x, y, t):
        if 0 <= x < W_L and 0 <= y < H_L:
            grid[y][x] = t

    def pipe(x, y, h=2):
        # y is top row of pipe; pipe is 2 wide, h tiles tall (top+body)
        place(x, y, T_PIPE_TL)
        place(x + 1, y, T_PIPE_TR)
        for i in range(1, h):
            place(x, y + i, T_PIPE_BL)
            place(x + 1, y + i, T_PIPE_BR)

    def stair(x, y, height, direction=1):
        # direction=1: ascending to the right; -1: ascending to the left
        for step in range(height):
            if direction == 1:
                col = x + step
            else:
                col = x - step
            for row in range(y - step, y + 1):
                if 0 <= row < H_L:
                    place(col, row, T_GROUND)

    # Ground sections (with gaps)
    fill_ground(0, 68)
    fill_ground(71, 85)
    fill_ground(88, 152)
    fill_ground(155, 209)

    # Question blocks and bricks - first area
    place(16, 9, T_QCOIN)
    place(20, 9, T_BRICK)
    place(21, 9, T_QMUSH)   # mushroom!
    place(22, 9, T_BRICK)
    place(23, 9, T_QCOIN)
    place(24, 9, T_BRICK)

    place(22, 5, T_QCOIN)   # high secret

    # Pipes
    pipe(28, 11, 2)
    pipe(38, 10, 3)
    pipe(46, 9, 4)
    pipe(56, 9, 4)

    # Floating platform area
    place(64, 9, T_BRICK)
    place(65, 9, T_BRICK)
    place(66, 9, T_QCOIN)
    place(67, 9, T_BRICK)

    # After first gap - more blocks
    place(77, 9, T_BRICK)
    place(78, 9, T_QMUSH)
    place(79, 9, T_BRICK)

    place(80, 5, T_BRICK)
    place(81, 5, T_BRICK)
    place(82, 5, T_BRICK)
    place(83, 5, T_BRICK)
    place(84, 5, T_BRICK)
    place(85, 5, T_BRICK)
    place(86, 5, T_BRICK)
    place(87, 5, T_BRICK)

    # Staircase before second gap
    stair(91, 12, 4, 1)

    # After second gap
    place(100, 9, T_BRICK)
    place(101, 9, T_QCOIN)
    place(102, 9, T_BRICK)

    place(105, 9, T_QCOIN)
    place(106, 9, T_BRICK)
    place(107, 9, T_QCOIN)

    pipe(112, 11, 2)
    pipe(120, 10, 3)

    # Long brick platform
    for x in range(128, 140):
        place(x, 9, T_BRICK)
    place(132, 9, T_QMUSH)
    place(135, 9, T_QCOIN)

    # Staircase up to flag
    stair(175, 12, 8, 1)

    # Flag pole at column 188, from row 4 to 12
    for y in range(4, 13):
        place(188, y, T_FLAG_POLE)
    place(188, 3, T_FLAG_TOP)

    # Spawn info
    spawns = {
        'player': (3 * TILE, 11 * TILE),
        'enemies': [
            (22 * TILE, 12 * TILE),
            (40 * TILE, 12 * TILE),
            (51 * TILE, 12 * TILE),
            (52.5 * TILE, 12 * TILE),
            (80 * TILE, 12 * TILE),
            (97 * TILE, 12 * TILE),
            (109 * TILE, 12 * TILE),
            (115 * TILE, 12 * TILE),
            (125 * TILE, 12 * TILE),
            (140 * TILE, 12 * TILE),
            (145 * TILE, 12 * TILE),
            (160 * TILE, 12 * TILE),
            (165 * TILE, 12 * TILE),
        ],
        'flag_x': 188 * TILE,
    }
    return grid, spawns

# ---------------------------------------------------------------------------
# Decorative background (clouds, hills, bushes) - generated per level
# ---------------------------------------------------------------------------
def make_cloud(w=3):
    """Cloud of width 1..3 tiles."""
    surf = pygame.Surface((w * TILE, 2 * TILE), pygame.SRCALPHA)
    positions = []
    if w == 1:
        positions = [(1, 0), (0, 1), (1, 1), (2, 1)]
    elif w == 2:
        positions = [(1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (3, 1)]
    else:
        positions = [(1, 0), (2, 0), (3, 0),
                     (0, 1), (1, 1), (2, 1), (3, 1), (4, 1)]
    for (x, y) in positions:
        pygame.draw.ellipse(surf, C_CLOUD,
                            (x * TILE, y * TILE, TILE, TILE))
        pygame.draw.ellipse(surf, C_CLOUD_SHD,
                            (x * TILE + 2, y * TILE + TILE - 4,
                             TILE - 4, 3))
    return surf

def make_hill(big=True):
    w = 5 * TILE if big else 3 * TILE
    h = 3 * TILE if big else 2 * TILE
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.ellipse(surf, C_HILL_GREEN, (0, 0, w, h * 2))
    pygame.draw.ellipse(surf, C_HILL_DARK, (0, h, w, h))
    # highlight
    pygame.draw.ellipse(surf, C_LT_GREEN,
                        (w // 4, h // 3, w // 3, h // 2))
    return surf

def make_bush(w=2):
    surf = pygame.Surface((w * TILE, TILE), pygame.SRCALPHA)
    for i in range(w):
        pygame.draw.ellipse(surf, C_BUSH_LT,
                            (i * TILE, 0, TILE, TILE))
        pygame.draw.ellipse(surf, C_BUSH_DK,
                            (i * TILE + 2, TILE - 4, TILE - 4, 3))
    return surf

# ---------------------------------------------------------------------------
# Entity classes
# ---------------------------------------------------------------------------
class Entity:
    def __init__(self, x, y, w, h):
        self.rect = pygame.Rect(x, y, w, h)
        self.vx = 0.0
        self.vy = 0.0
        self.alive = True
        self.on_ground = False

class Player(Entity):
    def __init__(self, x, y):
        super().__init__(x, y, 12, 15)
        self.facing = 1
        self.state = 'stand'  # stand, walk, jump, die
        self.walk_frame = 0
        self.walk_timer = 0
        self.jump_held = 0
        self.dead = False
        self.death_timer = 0
        self.invuln = 0
        self.win_mode = False
        self.win_timer = 0

    def get_sprite(self):
        if self.dead:
            return MARIO_SPRITES['die']
        if not self.on_ground:
            return MARIO_SPRITES['jump']
        if self.state == 'walk':
            return MARIO_SPRITES['walk1'] if self.walk_frame == 0 else MARIO_SPRITES['walk2']
        return MARIO_SPRITES['stand']

class Enemy(Entity):
    def __init__(self, x, y):
        super().__init__(x, y, 14, 14)
        self.vx = -0.8
        self.walk_frame = 0
        self.walk_timer = 0
        self.squash_timer = 0
        self.squashed = False

    def get_sprite(self):
        if self.squashed:
            return GOOMBA_SPRITES['squash']
        return GOOMBA_SPRITES['walk1'] if self.walk_frame == 0 else GOOMBA_SPRITES['walk2']

class Mushroom(Entity):
    def __init__(self, x, y):
        super().__init__(x, y, 14, 14)
        self.vx = 1.5
        self.state = 'pop'      # pop -> walk
        self.pop_timer = 0
        self.start_y = y
        self.collected = False

class Block:
    """Represents a dynamic block (question/brick) that can be bumped."""
    def __init__(self, tile_x, tile_y, kind):
        self.tile_x = tile_x
        self.tile_y = tile_y
        self.kind = kind        # T_BRICK, T_QCOIN, T_QMUSH
        self.bump_offset = 0.0
        self.bump_vel = 0.0
        self.used = False
        self.broken = False
        self.break_parts = []

    def bump(self, game):
        if self.used or self.broken:
            SFX['bump'].play()
            self.start_bump()
            return
        self.start_bump()
        if self.kind == T_QCOIN:
            self.used = True
            game.on_coin_collected(self.tile_x * TILE + 4,
                                   self.tile_y * TILE - 12)
            SFX['coin'].play()
        elif self.kind == T_QMUSH:
            self.used = True
            game.spawn_mushroom(self.tile_x * TILE, self.tile_y * TILE)
            SFX['powerup'].play()

    def start_bump(self):
        self.bump_vel = -3.0

    def update(self):
        if self.bump_vel != 0 or self.bump_offset != 0:
            self.bump_offset += self.bump_vel
            self.bump_vel += 0.6
            if self.bump_offset >= 0:
                self.bump_offset = 0
                self.bump_vel = 0

    def draw(self, surface, cam_x, cam_y, q_frame):
        if self.broken:
            for p in self.break_parts:
                pygame.draw.rect(surface, C_BRICK_LT,
                                 (int(p[0] - cam_x), int(p[1] - cam_y), 4, 4))
            return
        tx = self.tile_x * TILE - int(cam_x)
        ty = self.tile_y * TILE - int(cam_y) + int(self.bump_offset)
        if self.used:
            surface.blit(TILES[T_USED], (tx, ty))
        elif self.kind == T_BRICK:
            surface.blit(TILES[T_BRICK], (tx, ty))
        else:
            surface.blit(Q_FRAMES[q_frame], (tx, ty))

# ---------------------------------------------------------------------------
# Particle for coin pop / brick break
# ---------------------------------------------------------------------------
class CoinPop:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.vy = -6.0
        self.life = 30
        self.frame = 0

    def update(self):
        self.y += self.vy
        self.vy += 0.4
        self.life -= 1
        self.frame = (self.frame + 1) % len(COIN_SPRITES)

    def draw(self, surface, cam_x, cam_y):
        s = COIN_SPRITES[self.frame]
        surface.blit(s, (int(self.x - cam_x), int(self.y - cam_y)))

class BrickPart:
    def __init__(self, x, y, vx, vy):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.life = 40

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.4
        self.life -= 1

# ---------------------------------------------------------------------------
# Flag
# ---------------------------------------------------------------------------
class Flag:
    def __init__(self, x, top_y):
        self.x = x
        self.top_y = top_y
        self.y = top_y
        self.sliding = False

    def update(self):
        if self.sliding:
            self.y += 2
            if self.y > 12 * TILE:
                self.y = 12 * TILE

    def draw(self, surface, cam_x, cam_y):
        fx = int(self.x - cam_x) + 9
        fy = int(self.y - cam_y)
        # Flag cloth
        pts = [(fx, fy), (fx - 10, fy + 4), (fx, fy + 8)]
        pygame.draw.polygon(surface, C_LT_GREEN, pts)
        pygame.draw.polygon(surface, C_DARK_GREEN, pts, 1)

# ---------------------------------------------------------------------------
# Camera
# ---------------------------------------------------------------------------
class Camera:
    def __init__(self, level_w):
        self.x = 0.0
        self.y = 0.0
        self.level_w = level_w

    def update(self, target_x):
        desired = target_x - VW // 2 + 8
        self.x += (desired - self.x) * 0.15
        if self.x < 0:
            self.x = 0
        max_x = self.level_w - VW
        if self.x > max_x:
            self.x = max_x

# ---------------------------------------------------------------------------
# HUD
# ---------------------------------------------------------------------------
class HUD:
    def draw(self, surface, score, lives, coins, time_left):
        y = 6
        draw_text(surface, "MARIO", 16, y, C_WHITE, 1)
        draw_text(surface, f"{score:06d}", 16, y + 10, C_WHITE, 1)

        # coin icon
        pygame.draw.rect(surface, C_Q_YELLOW, (88, y + 10, 6, 8))
        pygame.draw.rect(surface, C_Q_ORANGE, (90, y + 12, 2, 4))
        draw_text(surface, f"X{coins:02d}", 96, y + 10, C_WHITE, 1)

        draw_text(surface, "WORLD", 140, y, C_WHITE, 1)
        draw_text(surface, "1-1", 148, y + 10, C_WHITE, 1)

        draw_text(surface, "TIME", 200, y, C_WHITE, 1)
        draw_text(surface, f"{int(time_left):03d}", 204, y + 10, C_WHITE, 1)

        draw_text(surface, f"LIVES:{lives}", 16, y + 22, C_WHITE, 1)

# ---------------------------------------------------------------------------
# Game
# ---------------------------------------------------------------------------
class Game:
    def __init__(self, screen):
        self.screen = screen
        self.offscreen = pygame.Surface((VW, VH))
        self.clock = pygame.time.Clock()
        self.state = 'title'    # title, playing, gameover, victory
        self.title_blink = 0
        self.reset(full=True)

    def reset(self, full=True):
        self.grid, self.spawns = build_level()
        self.level_w = len(self.grid[0]) * TILE
        self.level_h = len(self.grid) * TILE

        # Dynamic blocks
        self.blocks = {}
        for y, row in enumerate(self.grid):
            for x, t in enumerate(row):
                if t in (T_BRICK, T_QCOIN, T_QMUSH):
                    self.blocks[(x, y)] = Block(x, y, t)

        # Player
        px, py = self.spawns['player']
        self.player = Player(px, py)

        # Enemies
        self.enemies = []
        for (ex, ey) in self.spawns['enemies']:
            self.enemies.append(Enemy(ex, ey))

        # Mushrooms
        self.mushrooms = []

        # Effects
        self.coin_pops = []
        self.particles = []

        # Flag
        self.flag = Flag(self.spawns['flag_x'], 4 * TILE)

        # Decorations
        self.clouds = []
        for i in range(18):
            cx = i * 200 + random.randint(0, 80)
            cy = 20 + random.randint(0, 40)
            w = random.choice([1, 2, 3])
            self.clouds.append((cx, cy, w))

        self.hills = []
        for i in range(14):
            hx = i * 260 + random.randint(0, 100)
            big = random.choice([True, False])
            self.hills.append((hx, big))

        self.bushes = []
        for i in range(20):
            bx = i * 180 + random.randint(0, 60)
            w = random.choice([1, 2, 3])
            self.bushes.append((bx, w))

        # HUD / state
        if full:
            self.score = 0
            self.lives = 3
            self.coins = 0
        self.time_left = 400.0
        self.time_accum = 0.0
        self.q_frame = 0
        self.q_timer = 0

        self.camera = Camera(self.level_w)
        self.camera.x = 0

        self.hud = HUD()

    # ----- Spawning helpers -----
    def spawn_mushroom(self, x, y):
        # Mushroom pops out of the block
        m = Mushroom(x + 1, y)
        m.state = 'pop'
        m.pop_timer = 0
        self.mushrooms.append(m)

    def on_coin_collected(self, x, y):
        self.coins += 1
        self.score += 200
        if self.coins >= 100:
            self.coins -= 100
            self.lives += 1
        self.coin_pops.append(CoinPop(x, y))

    # ----- Tile queries -----
    def tile_at(self, tx, ty):
        if tx < 0 or ty < 0 or ty >= len(self.grid):
            return T_EMPTY
        if tx >= len(self.grid[0]):
            return T_EMPTY
        return self.grid[ty][tx]

    def is_solid(self, tx, ty):
        t = self.tile_at(tx, ty)
        if t in SOLID_TILES:
            # If it's a broken brick, no longer solid
            b = self.blocks.get((tx, ty))
            if b and b.broken:
                return False
            return True
        return False

    def tile_rect(self, tx, ty):
        return pygame.Rect(tx * TILE, ty * TILE, TILE, TILE)

    # ----- Physics / collision -----
    def move_entity(self, ent, solids_only=True):
        """Move entity with separate-axis collision against tiles.
        Returns dict with 'hit_x', 'hit_y', 'hit_block' info."""
        info = {'hit_x': False, 'hit_y_up': False, 'hit_y_down': False,
                'hit_block': None}

        # Horizontal
        ent.rect.x += int(round(ent.vx)) if abs(ent.vx) >= 1 else (1 if ent.vx > 0 else -1 if ent.vx < 0 else 0)
        # Use fractional approach for smoother motion
        ent.rect.x -= int(round(ent.vx)) if abs(ent.vx) >= 1 else (1 if ent.vx > 0 else -1 if ent.vx < 0 else 0)
        remaining_x = ent.vx
        while remaining_x != 0:
            step = 1 if remaining_x > 0 else -1
            ent.rect.x += step
            remaining_x -= step
            # Check collisions
            left = ent.rect.left // TILE
            right = (ent.rect.right - 1) // TILE
            top = ent.rect.top // TILE
            bottom = (ent.rect.bottom - 1) // TILE
            collided = False
            for ty in range(top, bottom + 1):
                for tx in range(left, right + 1):
                    if self.is_solid(tx, ty):
                        collided = True
                        if step > 0:
                            ent.rect.right = tx * TILE
                        else:
                            ent.rect.left = (tx + 1) * TILE
                        ent.vx = 0
                        info['hit_x'] = True
                        break
                if collided:
                    break
            if not collided and abs(remaining_x) < 1:
                ent.rect.x += int(round(remaining_x))
                remaining_x = 0

        # Vertical
        remaining_y = ent.vy
        ent.on_ground = False
        while remaining_y != 0:
            step = 1 if remaining_y > 0 else -1
            ent.rect.y += step
            remaining_y -= step
            left = ent.rect.left // TILE
            right = (ent.rect.right - 1) // TILE
            top = ent.rect.top // TILE
            bottom = (ent.rect.bottom - 1) // TILE
            collided = False
            for ty in range(top, bottom + 1):
                for tx in range(left, right + 1):
                    if self.is_solid(tx, ty):
                        collided = True
                        if step > 0:
                            ent.rect.bottom = ty * TILE
                            ent.on_ground = True
                            info['hit_y_down'] = True
                        else:
                            ent.rect.top = (ty + 1) * TILE
                            info['hit_y_up'] = True
                            # Bump block
                            b = self.blocks.get((tx, ty))
                            if b:
                                info['hit_block'] = b
                        ent.vy = 0
                        break
                if collided:
                    break
            if not collided and abs(remaining_y) < 1:
                ent.rect.y += int(round(remaining_y))
                remaining_y = 0
        return info

    # ----- Update -----
    def update(self, dt, keys):
        if self.state == 'title':
            self.title_blink += 1
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    return False
                if e.type == pygame.KEYDOWN:
                    if e.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_w):
                        self.state = 'playing'
                    elif e.key == pygame.K_ESCAPE:
                        return False
            return True

        if self.state == 'gameover' or self.state == 'victory':
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    return False
                if e.type == pygame.KEYDOWN:
                    if e.key in (pygame.K_r, pygame.K_RETURN, pygame.K_SPACE):
                        self.reset(full=True)
                        self.state = 'playing'
                    elif e.key == pygame.K_ESCAPE:
                        self.state = 'title'
            return True

        # ----- Playing state -----
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                return False
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                self.state = 'title'

        p = self.player
        if p.dead:
            p.death_timer += 1
            if p.death_timer < 15:
                pass
            elif p.death_timer < 60:
                p.vy += 0.4
                p.rect.y += int(p.vy)
            else:
                self.lives -= 1
                if self.lives <= 0:
                    self.state = 'gameover'
                else:
                    # Respawn
                    px, py = self.spawns['player']
                    self.player = Player(px, py)
                    self.camera.x = 0
            return True

        if p.win_mode:
            p.win_timer += 1
            # Slide down flag, then walk right
            if p.win_timer < 60:
                # slide to ground
                p.vy = 2
                p.rect.y += int(p.vy)
                if p.rect.bottom >= 13 * TILE:
                    p.rect.bottom = 13 * TILE
                    p.vy = 0
            elif p.win_timer < 180:
                p.vx = 1.5
                p.rect.x += int(p.vx)
                p.walk_timer += 1
                if p.walk_timer > 6:
                    p.walk_timer = 0
                    p.walk_frame = 1 - p.walk_frame
                p.state = 'walk'
            else:
                self.state = 'victory'
                self.score += int(self.time_left) * 10
            self.camera.update(p.rect.centerx)
            self.flag.update()
            return True

        # Timer
        self.time_accum += dt
        if self.time_accum >= 1.0:
            self.time_accum -= 1.0
            self.time_left -= 1
            if self.time_left <= 0:
                self.kill_player()

        # Question block animation
        self.q_timer += 1
        if self.q_timer >= 20:
            self.q_timer = 0
            self.q_frame = 1 - self.q_frame

        # Player input
        left = keys[pygame.K_a]
        right = keys[pygame.K_d]
        jump = keys[pygame.K_w]

        if left and not right:
            p.vx -= PLAYER_ACC
            if p.vx < -PLAYER_MAX:
                p.vx = -PLAYER_MAX
            p.facing = -1
            if p.on_ground:
                p.state = 'walk'
        elif right and not left:
            p.vx += PLAYER_ACC
            if p.vx > PLAYER_MAX:
                p.vx = PLAYER_MAX
            p.facing = 1
            if p.on_ground:
                p.state = 'walk'
        else:
            p.vx *= PLAYER_FRICTION
            if abs(p.vx) < 0.05:
                p.vx = 0
            if p.on_ground:
                p.state = 'stand'

        # Jump
        if jump and p.on_ground and p.jump_held == 0:
            p.vy = PLAYER_JUMP
            p.on_ground = False
            p.jump_held = 1
            SFX['jump'].play()
        if jump and p.jump_held > 0 and p.jump_held < PLAYER_JUMP_HOLD_FRAMES:
            p.vy += PLAYER_JUMP_HOLD
            p.jump_held += 1
        if not jump:
            p.jump_held = 0
            if p.vy < -3:
                p.vy = -3

        # Gravity
        p.vy += GRAVITY
        if p.vy > MAX_FALL:
            p.vy = MAX_FALL

        # Walk animation
        if p.state == 'walk':
            p.walk_timer += 1
            if p.walk_timer > 6:
                p.walk_timer = 0
                p.walk_frame = 1 - p.walk_frame

        # Move player
        info = self.move_entity(p)
        if info['hit_block']:
            info['hit_block'].bump(self)

        # Fall off map
        if p.rect.top > self.level_h + 32:
            self.kill_player()

        # Keep player on left bound
        if p.rect.left < self.camera.x:
            p.rect.left = int(self.camera.x)
            p.vx = 0

        # ----- Enemies -----
        for enemy in list(self.enemies):
            if enemy.squashed:
                enemy.squash_timer += 1
                if enemy.squash_timer > 20:
                    self.enemies.remove(enemy)
                continue

            enemy.vy += GRAVITY
            if enemy.vy > MAX_FALL:
                enemy.vy = MAX_FALL

            # Edge detection: check ground ahead
            if enemy.on_ground:
                ahead_x = enemy.rect.centerx + (8 * (1 if enemy.vx > 0 else -1))
                foot_y = enemy.rect.bottom + 2
                tx = int(ahead_x) // TILE
                ty = int(foot_y) // TILE
                if not self.is_solid(tx, ty):
                    enemy.vx = -enemy.vx

            einfo = self.move_entity(enemy)
            if einfo['hit_x']:
                enemy.vx = -enemy.vx

            # Walk animation
            enemy.walk_timer += 1
            if enemy.walk_timer > 10:
                enemy.walk_timer = 0
                enemy.walk_frame = 1 - enemy.walk_frame

            # Fall off
            if enemy.rect.top > self.level_h + 32:
                self.enemies.remove(enemy)
                continue

            # Player collision
            if p.rect.colliderect(enemy.rect):
                # Determine if player is landing on top
                player_bottom = p.rect.bottom
                enemy_top = enemy.rect.top
                player_falling = p.vy > 0
                # Stomp if falling and player's previous bottom was above enemy top
                if player_falling and player_bottom - p.vy <= enemy_top + 4:
                    # Stomp
                    enemy.squashed = True
                    enemy.squash_timer = 0
                    p.vy = -6.5
                    self.score += 100
                    SFX['stomp'].play()
                else:
                    self.kill_player()

        # ----- Mushrooms -----
        for mush in list(self.mushrooms):
            if mush.state == 'pop':
                mush.pop_timer += 1
                # Rise out of block
                target_y = mush.start_y - TILE
                if mush.rect.y > target_y:
                    mush.rect.y -= 1
                else:
                    mush.state = 'walk'
                continue

            mush.vy += GRAVITY
            if mush.vy > MAX_FALL:
                mush.vy = MAX_FALL

            minfo = self.move_entity(mush)
            if minfo['hit_x']:
                mush.vx = -mush.vx

            if mush.rect.top > self.level_h + 32:
                self.mushrooms.remove(mush)
                continue

            # Player collision
            if p.rect.colliderect(mush.rect):
                player_bottom = p.rect.bottom
                mush_top = mush.rect.top
                player_falling = p.vy > 0
                if player_falling and player_bottom - p.vy <= mush_top + 4:
                    # Land on top -> remove
                    self.mushrooms.remove(mush)
                    p.vy = -5
                    self.score += 1000
                    SFX['powerup'].play()
                else:
                    self.kill_player()

        # ----- Blocks -----
        for b in list(self.blocks.values()):
            b.update()
            if b.broken:
                for part in b.break_parts:
                    part.update()
                b.break_parts = [pt for pt in b.break_parts if pt.life > 0]

        # ----- Coin pops -----
        for cp in list(self.coin_pops):
            cp.update()
            if cp.life <= 0:
                self.coin_pops.remove(cp)

        # ----- Flag -----
        if (not p.win_mode and
                p.rect.colliderect(pygame.Rect(self.flag.x - 2, 4 * TILE,
                                               4, 9 * TILE))):
            p.win_mode = True
            p.win_timer = 0
            p.vx = 0
            p.vy = 0
            self.flag.sliding = True
            self.score += 2000
            SFX['win'].play()

        self.flag.update()
        self.camera.update(p.rect.centerx)
        return True

    def kill_player(self):
        if self.player.dead:
            return
        self.player.dead = True
        self.player.death_timer = 0
        self.player.vy = -7
        self.player.vx = 0
        SFX['death'].play()

    # ----- Rendering -----
    def draw(self):
        self.offscreen.fill(C_SKY)
        cam_x = int(self.camera.x)
        cam_y = 0

        if self.state == 'title':
            self.draw_title()
        elif self.state == 'gameover':
            self.draw_gameover()
        elif self.state == 'victory':
            self.draw_victory()
        else:
            self.draw_world(cam_x, cam_y)

        # Scale up to screen
        scaled = pygame.transform.scale(self.offscreen, (W, H))
        self.screen.blit(scaled, (0, 0))
        pygame.display.flip()

    def draw_world(self, cam_x, cam_y):
        s = self.offscreen

        # Background hills
        for (hx, big) in self.hills:
            hill = make_hill(big)
            hx_screen = hx - int(cam_x * 0.5)
            if hx_screen + hill.get_width() < 0 or hx_screen > VW:
                continue
            s.blit(hill, (hx_screen, 13 * TILE - hill.get_height() + 2))

        # Bushes
        for (bx, w) in self.bushes:
            bush = make_bush(w)
            bx_screen = bx - cam_x
            if bx_screen + bush.get_width() < 0 or bx_screen > VW:
                continue
            s.blit(bush, (bx_screen, 13 * TILE - bush.get_height() + 2))

        # Clouds
        for (cx, cy, w) in self.clouds:
            cloud = make_cloud(w)
            cx_screen = cx - int(cam_x * 0.3)
            if cx_screen + cloud.get_width() < 0 or cx_screen > VW:
                continue
            s.blit(cloud, (cx_screen, cy))

        # Tiles
        start_tx = max(0, cam_x // TILE - 1)
        end_tx = min(len(self.grid[0]), (cam_x + VW) // TILE + 2)
        for ty in range(len(self.grid)):
            for tx in range(start_tx, end_tx):
                t = self.grid[ty][tx]
                if t == T_EMPTY:
                    continue
                # Skip dynamic blocks (drawn separately)
                if t in (T_BRICK, T_QCOIN, T_QMUSH):
                    b = self.blocks.get((tx, ty))
                    if b and not b.broken:
                        continue
                if t == T_USED:
                    # Check if it's a used dynamic block
                    b = self.blocks.get((tx, ty))
                    if b:
                        continue
                sx = tx * TILE - cam_x
                sy = ty * TILE - cam_y
                if t in TILES:
                    s.blit(TILES[t], (int(sx), int(sy)))

        # Dynamic blocks
        for b in self.blocks.values():
            b.draw(s, cam_x, cam_y, self.q_frame)

        # Mushrooms
        for m in self.mushrooms:
            s.blit(MUSHROOM_SPRITE,
                   (int(m.rect.x - cam_x), int(m.rect.y - cam_y)))

        # Enemies
        for e in self.enemies:
            spr = e.get_sprite()
            sx = int(e.rect.x - cam_x) - 1
            sy = int(e.rect.y - cam_y) - 1
            if e.vx > 0 and not e.squashed:
                spr = pygame.transform.flip(spr, True, False)
            s.blit(spr, (sx, sy))

        # Coin pops
        for cp in self.coin_pops:
            cp.draw(s, cam_x, cam_y)

        # Player
        p = self.player
        spr = p.get_sprite()
        px = int(p.rect.x - cam_x) - 1
        py = int(p.rect.y - cam_y) - 1
        if p.facing == -1 and not p.dead:
            spr = pygame.transform.flip(spr, True, False)
        s.blit(spr, (px, py))

        # Flag cloth
        self.flag.draw(s, cam_x, cam_y)

        # HUD
        self.hud.draw(s, self.score, self.lives, self.coins, self.time_left)

    def draw_title(self):
        s = self.offscreen
        # Decorative ground
        for x in range(0, VW, TILE):
            s.blit(TILES[T_GROUND], (x, VH - 2 * TILE))
            s.blit(TILES[T_GROUND], (x, VH - TILE))
        # Hills
        s.blit(make_hill(True), (20, VH - 2 * TILE - make_hill(True).get_height() + 2))
        s.blit(make_hill(False), (170, VH - 2 * TILE - make_hill(False).get_height() + 2))
        # Clouds
        s.blit(make_cloud(2), (30, 30))
        s.blit(make_cloud(3), (160, 50))
        # Bush
        s.blit(make_bush(2), (80, VH - 2 * TILE - make_bush(2).get_height() + 2))

        # Title box
        pygame.draw.rect(s, C_RED, (30, 50, VW - 60, 50))
        pygame.draw.rect(s, C_WHITE, (30, 50, VW - 60, 50), 2)
        draw_text(s, "SUPER", 80, 58, C_WHITE, 2)
        draw_text(s, "PYTHON BROS.", 44, 78, C_YELLOW, 2)

        # Mario sprite
        s.blit(MARIO_SPRITES['stand'], (VW // 2 - 7, 115))

        # Instructions
        draw_text(s, "W JUMP   A LEFT   D RIGHT", 28, 150, C_WHITE, 1)

        if (self.title_blink // 30) % 2 == 0:
            draw_text(s, "PRESS W OR ENTER TO START", 28, 180, C_YELLOW, 1)

        draw_text(s, "2026 RETRO EDITION", 60, 210, C_WHITE, 1)

    def draw_gameover(self):
        s = self.offscreen
        s.fill(C_BLACK)
        draw_text(s, "GAME OVER", 68, 90, C_RED, 2)
        draw_text(s, f"SCORE {self.score:06d}", 72, 130, C_WHITE, 1)
        draw_text(s, "PRESS R TO RETRY", 56, 160, C_YELLOW, 1)
        draw_text(s, "ESC FOR TITLE", 72, 180, C_WHITE, 1)

    def draw_victory(self):
        s = self.offscreen
        s.fill(C_BLACK)
        draw_text(s, "COURSE CLEAR!", 40, 60, C_LT_GREEN, 2)
        draw_text(s, f"SCORE {self.score:06d}", 72, 110, C_WHITE, 1)
        draw_text(s, f"COINS {self.coins:02d}", 84, 130, C_Q_YELLOW, 1)
        draw_text(s, "TIME BONUS", 72, 155, C_WHITE, 1)
        draw_text(s, "PRESS R TO PLAY AGAIN", 40, 185, C_YELLOW, 1)
        draw_text(s, "ESC FOR TITLE", 72, 205, C_WHITE, 1)

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Super Python Bros.")
    # Ensure crisp pixels
    pygame.display.icon(MARIO_SPRITES['stand'])

    game = Game(screen)
    running = True
    while running:
        dt = game.clock.tick(FPS) / 1000.0
        keys = pygame.key.get_pressed()
        running = game.update(dt, keys)
        game.draw()

    pygame.quit()
    sys.exit()

def main():
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Super Python Bros.")
    pygame.display.set_icon(MARIO_SPRITES['stand'])

    game = Game(screen)

    running = True
    while running:
        dt = game.clock.tick(FPS) / 1000.0
        keys = pygame.key.get_pressed()
        running = game.update(dt, keys)
        game.draw()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()  