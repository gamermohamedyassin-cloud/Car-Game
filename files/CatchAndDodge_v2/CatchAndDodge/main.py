import pygame
import random
import sys
import math
import os

# =====================================================
# CATCH & DODGE - PREMIUM EDITION (v2)
# New: animated background, particles, sounds, music,
#      screen shake, combo, floating text, best score
# =====================================================

pygame.init()

try:
    pygame.mixer.init()
    AUDIO_OK = True
except Exception as e:
    print("Audio disabled:", e)
    AUDIO_OK = False

WIDTH, HEIGHT = 900, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Catch & Dodge | Premium Edition")
clock = pygame.time.Clock()

# Fonts
font = pygame.font.SysFont("arial", 25, bold=True)
small_font = pygame.font.SysFont("arial", 19)
title_font = pygame.font.SysFont("arial", 50, bold=True)
big_font = pygame.font.SysFont("arial", 70, bold=True)
button_font = pygame.font.SysFont("arial", 20, bold=True)

# Colors
BG = (14, 18, 32)
PANEL = (25, 32, 52)
PANEL_LIGHT = (36, 46, 70)
WHITE = (245, 247, 255)
GRAY = (160, 170, 190)
BLUE = (70, 140, 255)
CYAN = (60, 220, 220)
YELLOW = (255, 210, 50)
RED = (240, 75, 85)
GREEN = (60, 220, 140)
PURPLE = (160, 100, 255)

PLAYER_W, PLAYER_H = 90, 26
PLAYER_SPEED = 8

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
SCORE_FILE = os.path.join(BASE_DIR, "highscore.txt")


# =====================================================
# LOAD IMAGES
# =====================================================

def load_image(name):
    path = os.path.join(ASSETS_DIR, name)
    if not os.path.exists(path):
        return None
    try:
        img = pygame.image.load(path).convert()
        return pygame.transform.scale(img, (WIDTH, HEIGHT))
    except Exception as e:
        print("Image error:", name, e)
        return None


menu_bg = load_image("menu_bg.png")

# Optional: put your own "game_bg.png" in assets and it will
# scroll as the gameplay background instead of the generated one.
game_bg = load_image("game_bg.png")


# =====================================================
# SOUND
# =====================================================

muted = False
MUSIC_VOLUME = 0.35


def load_sound(name, volume=0.6):
    if not AUDIO_OK:
        return None
    path = os.path.join(ASSETS_DIR, name)
    if not os.path.exists(path):
        return None
    try:
        snd = pygame.mixer.Sound(path)
        snd.set_volume(volume)
        return snd
    except Exception as e:
        print("Sound error:", name, e)
        return None


snd_coin = load_sound("coin.wav", 0.5)
snd_bomb = load_sound("bomb.wav", 0.7)
snd_click = load_sound("click.wav", 0.5)
snd_gameover = load_sound("gameover.wav", 0.7)


def play(snd):
    if snd is not None and not muted:
        snd.play()


def start_music():
    if not AUDIO_OK:
        return
    for name in ("music.wav", "music.ogg", "music.mp3"):
        path = os.path.join(ASSETS_DIR, name)
        if os.path.exists(path):
            try:
                pygame.mixer.music.load(path)
                pygame.mixer.music.set_volume(MUSIC_VOLUME)
                pygame.mixer.music.play(-1)
                return
            except Exception as e:
                print("Music error:", name, e)


def toggle_mute():
    global muted
    muted = not muted
    if AUDIO_OK:
        pygame.mixer.music.set_volume(0 if muted else MUSIC_VOLUME)


start_music()


# =====================================================
# HIGH SCORE
# =====================================================

def load_best():
    try:
        with open(SCORE_FILE) as f:
            return int(f.read().strip())
    except Exception:
        return 0


def save_best(value):
    try:
        with open(SCORE_FILE, "w") as f:
            f.write(str(value))
    except Exception as e:
        print("Could not save score:", e)


best_score = load_best()


# =====================================================
# GENERATED BACKGROUND (sky + nebula + parallax stars)
# =====================================================

def build_sky():
    sky = pygame.Surface((WIDTH, HEIGHT))

    for y in range(HEIGHT):
        t = y / HEIGHT
        color = (int(8 + 22 * t), int(10 + 14 * t), int(28 + 50 * t))
        pygame.draw.line(sky, color, (0, y), (WIDTH, y))

    # Moon
    pygame.draw.circle(sky, (60, 70, 110), (740, 130), 62)
    pygame.draw.circle(sky, (225, 230, 245), (740, 130), 48)
    pygame.draw.circle(sky, (200, 208, 230), (725, 118), 9)
    pygame.draw.circle(sky, (200, 208, 230), (758, 142), 6)
    pygame.draw.circle(sky, (205, 212, 235), (750, 108), 5)

    return sky


def build_nebula():
    neb = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    rnd = random.Random(7)
    colors = [(90, 60, 200), (40, 120, 220), (200, 60, 160), (40, 200, 200)]

    for _ in range(12):
        col = rnd.choice(colors)
        r = rnd.randint(90, 200)
        x = rnd.randint(0, WIDTH)
        y = rnd.randint(r, HEIGHT - r)

        for k in range(8):
            radius = int(r * (1 - k / 8))
            pygame.draw.circle(
                neb, (*col, 3 + k * 3), (x, y), radius
            )

    return neb


sky_surface = build_sky()
nebula_surface = build_nebula()

# Star layers: (count, speed, size, brightness)
STAR_LAYERS = [
    (45, 0.5, 1, 110),
    (28, 1.1, 2, 170),
    (14, 2.0, 2, 235),
]

stars = []
for count, speed, size, bright in STAR_LAYERS:
    for _ in range(count):
        stars.append({
            "x": random.randint(0, WIDTH),
            "y": random.uniform(0, HEIGHT),
            "speed": speed,
            "size": size,
            "bright": bright,
            "phase": random.uniform(0, math.tau),
        })

bg_scroll = 0.0
frame = 0


def update_background(game_speed):
    global bg_scroll

    bg_scroll = (bg_scroll + 0.3 + game_speed * 0.08) % HEIGHT

    for s in stars:
        s["y"] += s["speed"] * (0.6 + game_speed * 0.12)

        if s["y"] > HEIGHT:
            s["y"] = -2
            s["x"] = random.randint(0, WIDTH)


def draw_scrolling(surface, offset):
    y = int(offset)
    screen.blit(surface, (0, y))
    screen.blit(surface, (0, y - HEIGHT))


def draw_game_background():
    if game_bg is not None:
        draw_scrolling(game_bg, bg_scroll)
        return

    screen.blit(sky_surface, (0, 0))
    draw_scrolling(nebula_surface, bg_scroll * 0.5)

    for s in stars:
        twinkle = 0.7 + 0.3 * math.sin(frame * 0.05 + s["phase"])
        b = int(s["bright"] * twinkle)

        pygame.draw.rect(
            screen, (b, b, min(255, b + 20)),
            (int(s["x"]), int(s["y"]), s["size"], s["size"])
        )


# =====================================================
# EFFECTS (particles, floating text, shake)
# =====================================================

particles = []
floaters = []
shake = 0


def burst(x, y, color, count=12, speed=4.0):
    for _ in range(count):
        angle = random.uniform(0, math.tau)
        spd = random.uniform(1, speed)

        particles.append({
            "x": x, "y": y,
            "vx": math.cos(angle) * spd,
            "vy": math.sin(angle) * spd,
            "life": random.randint(20, 40),
            "max": 40,
            "color": color,
            "size": random.randint(2, 5),
        })


def add_floater(text, x, y, color):
    floaters.append({
        "text": text, "x": x, "y": y,
        "life": 45, "color": color,
    })


def update_effects():
    global shake

    for p in particles[:]:
        p["x"] += p["vx"]
        p["y"] += p["vy"]
        p["vy"] += 0.12
        p["life"] -= 1

        if p["life"] <= 0:
            particles.remove(p)

    for f in floaters[:]:
        f["y"] -= 1.2
        f["life"] -= 1

        if f["life"] <= 0:
            floaters.remove(f)

    if shake > 0:
        shake -= 1


def draw_effects():
    for p in particles:
        size = max(1, int(p["size"] * p["life"] / p["max"]))

        pygame.draw.circle(
            screen, p["color"],
            (int(p["x"]), int(p["y"])), size
        )

    for f in floaters:
        image = font.render(f["text"], True, f["color"])
        image.set_alpha(int(255 * f["life"] / 45))
        rect = image.get_rect(center=(int(f["x"]), int(f["y"])))
        screen.blit(image, rect)


# =====================================================
# GAME DATA
# =====================================================

wallet = 0

upgrades = {
    "magnet": 0,
    "speed": 0,
    "shield": 0,
    "life": 0,
    "multiplier": 0,
}

upgrade_info = {
    "magnet": {
        "name": "Coin Magnet",
        "description": "Attract coins from a distance",
        "base_cost": 30,
        "max_level": 5,
        "color": CYAN,
    },
    "speed": {
        "name": "Speed Boost",
        "description": "Move faster",
        "base_cost": 40,
        "max_level": 5,
        "color": BLUE,
    },
    "shield": {
        "name": "Shield",
        "description": "Protect against bombs",
        "base_cost": 50,
        "max_level": 5,
        "color": PURPLE,
    },
    "life": {
        "name": "Extra Life",
        "description": "Start with more lives",
        "base_cost": 60,
        "max_level": 3,
        "color": GREEN,
    },
    "multiplier": {
        "name": "Coin Multiplier",
        "description": "Earn more coins per pickup",
        "base_cost": 75,
        "max_level": 3,
        "color": YELLOW,
    },
}

# =====================================================
# HELPER FUNCTIONS
# =====================================================

def draw_text(text, fnt, color, x, y, center=False):

    image = fnt.render(str(text), True, color)
    rect = image.get_rect()

    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)

    screen.blit(image, rect)
    return rect


def draw_panel(rect, color=PANEL, radius=18, alpha=None):

    if alpha is None:
        pygame.draw.rect(screen, color, rect, border_radius=radius)
        return

    surf = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.rect(
        surf, (*color, alpha),
        surf.get_rect(), border_radius=radius
    )
    screen.blit(surf, rect.topleft)


def draw_button(rect, text, color=BLUE,
                text_color=WHITE, fnt=font):

    hovered = rect.collidepoint(pygame.mouse.get_pos())

    button_color = color

    if hovered:
        button_color = tuple(min(c + 25, 255) for c in color)

    pygame.draw.rect(screen, button_color, rect, border_radius=12)
    pygame.draw.rect(screen, WHITE, rect, 2, border_radius=12)

    draw_text(text, fnt, text_color, rect.centerx, rect.centery, True)


def draw_coin(x, y, radius=16):

    pygame.draw.circle(screen, (180, 130, 20), (x, y), radius)
    pygame.draw.circle(screen, YELLOW, (x, y), radius - 3)
    pygame.draw.circle(screen, (255, 240, 150), (x, y), radius - 7)

    draw_text("$", small_font, (180, 120, 20), x, y, True)


def draw_spinning_coin(x, y, phase, radius=16):

    # Glow
    glow = pygame.Surface((radius * 4, radius * 4), pygame.SRCALPHA)
    pygame.draw.circle(
        glow, (255, 210, 50, 45),
        (radius * 2, radius * 2), radius * 2
    )
    screen.blit(glow, (x - radius * 2, y - radius * 2))

    # Spinning effect: the ellipse width changes with time
    w = max(5, int(radius * 2 * abs(math.cos(phase))))
    outer = pygame.Rect(0, 0, w, radius * 2)
    outer.center = (x, y)
    pygame.draw.ellipse(screen, (180, 130, 20), outer)

    if w > 8:
        inner = pygame.Rect(0, 0, w - 6, radius * 2 - 6)
        inner.center = (x, y)
        pygame.draw.ellipse(screen, YELLOW, inner)

    if w > 20:
        draw_text("$", small_font, (180, 120, 20), x, y, True)


def draw_bomb(rect):

    pygame.draw.circle(screen, RED, rect.center, 15)
    pygame.draw.circle(screen, (180, 30, 40), rect.center, 11)

    # Highlight
    pygame.draw.circle(
        screen, (255, 130, 140),
        (rect.centerx - 5, rect.centery - 5), 3
    )

    pygame.draw.line(
        screen, YELLOW,
        (rect.centerx + 5, rect.centery - 10),
        (rect.centerx + 12, rect.centery - 17),
        4
    )

    # Flickering spark
    spark = 3 + int(2 * abs(math.sin(frame * 0.4 + rect.x)))

    pygame.draw.circle(
        screen, (255, 160, 40),
        (rect.centerx + 13, rect.centery - 18), spark + 2
    )
    pygame.draw.circle(
        screen, YELLOW,
        (rect.centerx + 13, rect.centery - 18), spark
    )


def draw_player(rect, shield_active=False):

    # Glow under the player
    glow = pygame.Surface((rect.width + 60, 70), pygame.SRCALPHA)
    pygame.draw.ellipse(glow, (70, 140, 255, 55), glow.get_rect())
    screen.blit(glow, (rect.x - 30, rect.y - 20))

    pygame.draw.rect(screen, BLUE, rect, border_radius=10)

    pygame.draw.rect(
        screen, CYAN,
        (rect.x + 12, rect.y + 5, rect.width - 24, 7),
        border_radius=4
    )

    pygame.draw.rect(screen, WHITE, rect, 2, border_radius=10)

    if shield_active:
        pulse = int(3 * math.sin(frame * 0.15))
        pygame.draw.circle(
            screen, CYAN, rect.center, 52 + pulse, 3
        )


def get_cost(key):

    level = upgrades[key]
    base = upgrade_info[key]["base_cost"]

    return base * (level + 1)


# -----------------------------------------------------
# UPGRADE ICONS (drawn with shapes, no image files)
# -----------------------------------------------------

def icon_magnet(cx, cy, color):

    pygame.draw.arc(
        screen, color,
        (cx - 18, cy - 18, 36, 36), 0, math.pi, 9
    )
    pygame.draw.rect(screen, color, (cx - 18, cy, 9, 14))
    pygame.draw.rect(screen, color, (cx + 9, cy, 9, 14))
    pygame.draw.rect(screen, WHITE, (cx - 18, cy + 9, 9, 5))
    pygame.draw.rect(screen, WHITE, (cx + 9, cy + 9, 9, 5))

    # Little coin being attracted
    pygame.draw.circle(screen, YELLOW, (cx, cy + 14), 4)


def icon_speed(cx, cy, color):

    bolt = [
        (cx + 4, cy - 19), (cx - 11, cy + 2), (cx - 1, cy + 2),
        (cx - 5, cy + 19), (cx + 11, cy - 4), (cx + 1, cy - 4),
    ]
    pygame.draw.polygon(screen, color, bolt)
    pygame.draw.polygon(screen, WHITE, bolt, 2)


def icon_shield(cx, cy, color):

    outer = [
        (cx - 15, cy - 15), (cx + 15, cy - 15), (cx + 15, cy + 3),
        (cx, cy + 19), (cx - 15, cy + 3),
    ]
    inner = [
        (cx - 9, cy - 9), (cx + 9, cy - 9), (cx + 9, cy + 1),
        (cx, cy + 11), (cx - 9, cy + 1),
    ]
    pygame.draw.polygon(screen, color, outer)
    pygame.draw.polygon(screen, WHITE, outer, 2)
    pygame.draw.polygon(screen, (255, 255, 255), inner, 2)


def icon_life(cx, cy, color):

    pygame.draw.circle(screen, color, (cx - 8, cy - 5), 9)
    pygame.draw.circle(screen, color, (cx + 8, cy - 5), 9)
    pygame.draw.polygon(
        screen, color,
        [(cx - 16, cy - 1), (cx + 16, cy - 1), (cx, cy + 17)]
    )
    pygame.draw.circle(screen, WHITE, (cx - 10, cy - 8), 3)


def icon_multiplier(cx, cy, color):

    draw_coin(cx - 6, cy - 3, 14)
    draw_text("x2", button_font, WHITE, cx + 11, cy + 12, True)


ICON_DRAWERS = {
    "magnet": icon_magnet,
    "speed": icon_speed,
    "shield": icon_shield,
    "life": icon_life,
    "multiplier": icon_multiplier,
}


def draw_upgrade_icon(key, cx, cy):

    color = upgrade_info[key]["color"]

    pygame.draw.circle(screen, (36, 46, 70), (cx, cy), 31)
    pygame.draw.circle(screen, color, (cx, cy), 31, 2)

    ICON_DRAWERS[key](cx, cy, color)


def upgrade_effect(key):

    """Short text that explains what the upgrade does: now -> next."""

    level = upgrades[key]
    maxed = level >= upgrade_info[key]["max_level"]

    if key == "magnet":
        now, nxt = level * 80, (level + 1) * 80
        unit = " px range"
    elif key == "speed":
        now, nxt = PLAYER_SPEED + level, PLAYER_SPEED + level + 1
        unit = " move speed"
    elif key == "shield":
        now, nxt = level, level + 1
        unit = " bomb blocks"
    elif key == "life":
        now, nxt = 3 + level, 4 + level
        unit = " starting lives"
    else:
        now, nxt = 1 + level, 2 + level
        unit = " coins/pickup"

    if maxed:
        return f"Now: {now}{unit} (MAX)"

    return f"Now: {now}  >  Next: {nxt}{unit}"


# =====================================================
# GAME RESET
# =====================================================

def reset_game():

    particles.clear()
    floaters.clear()

    return {
        "player": pygame.Rect(
            WIDTH // 2 - PLAYER_W // 2,
            HEIGHT - 85,
            PLAYER_W,
            PLAYER_H
        ),
        "coins": [],
        "bombs": [],
        "score": 0,
        "lives": 3 + upgrades["life"],
        "speed": 4,
        "timer": 0,
        "shield_remaining": upgrades["shield"],
        "combo": 0,
    }


state = reset_game()
game_mode = "menu"

# =====================================================
# BUTTONS
# =====================================================

play_button = pygame.Rect(295, 345, 310, 65)
shop_button = pygame.Rect(295, 455, 310, 65)
quit_button = pygame.Rect(295, 560, 310, 65)

back_button = pygame.Rect(40, 35, 100, 42)

gameover_menu_button = pygame.Rect(330, 515, 240, 55)

shop_buttons = {}

for i, key in enumerate(upgrade_info):

    shop_buttons[key] = pygame.Rect(
        700, 232 + i * 100, 160, 52
    )

# =====================================================
# SPAWNING
# =====================================================

def spawn():

    x = random.randint(10, WIDTH - 40)
    rect = pygame.Rect(x, -30, 30, 30)

    if random.random() < 0.65:
        state["coins"].append(rect)

    else:
        state["bombs"].append(rect)


# =====================================================
# MAIN MENU
# =====================================================

def draw_menu():

    # Background
    if menu_bg is not None:
        screen.blit(menu_bg, (0, 0))
    else:
        draw_game_background()

        draw_text(
            "CATCH & DODGE", big_font, CYAN,
            WIDTH // 2, 190, True
        )

    # Dark overlay
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 75))
    screen.blit(overlay, (0, 0))

    # Wallet
    draw_panel(pygame.Rect(290, 280, 320, 50), PANEL_LIGHT)

    draw_text(
        f"Wallet: {wallet} Coins",
        font, YELLOW, WIDTH // 2, 305, True
    )

    # Buttons
    draw_button(play_button, "PLAY", GREEN)
    draw_button(shop_button, "SHOP", BLUE)
    draw_button(quit_button, "QUIT", RED)

    draw_text(
        f"Best score: {best_score}    |    M = mute",
        small_font, GRAY, WIDTH // 2, 700, True
    )


# =====================================================
# PREMIUM SHOP
# =====================================================

def draw_shop():

    screen.fill(BG)

    # Header
    draw_button(back_button, "< BACK", PANEL_LIGHT, WHITE, button_font)

    draw_text("UPGRADE SHOP", title_font, CYAN, WIDTH // 2, 85, True)

    draw_text(
        "UPGRADE YOUR GAME EXPERIENCE",
        small_font, GRAY, WIDTH // 2, 130, True
    )

    # Wallet Card
    wallet_rect = pygame.Rect(40, 155, 820, 55)

    draw_panel(wallet_rect, PANEL_LIGHT)

    draw_coin(78, 182, 15)

    draw_text("YOUR WALLET", small_font, GRAY, 110, 163)

    draw_text(f"{wallet} COINS", font, YELLOW, 110, 184)

    # Upgrade Cards
    for i, (key, info) in enumerate(upgrade_info.items()):

        y = 225 + i * 100

        card = pygame.Rect(40, y, 820, 85)

        draw_panel(card, PANEL)

        # Colored accent
        pygame.draw.rect(
            screen, info["color"],
            (40, y + 13, 6, 59), border_radius=3
        )

        level = upgrades[key]
        max_level = info["max_level"]

        draw_upgrade_icon(key, 92, y + 42)

        draw_text(info["name"], font, info["color"], 140, y + 12)

        # Hover the card to see exactly what the upgrade does
        if card.collidepoint(pygame.mouse.get_pos()):
            draw_text(
                upgrade_effect(key), small_font, WHITE, 140, y + 47
            )
        else:
            draw_text(
                info["description"], small_font, GRAY, 140, y + 47
            )

        draw_text(
            f"LEVEL {level}/{max_level}",
            small_font, WHITE, 570, y + 18
        )

        # Progress bar
        bar_rect = pygame.Rect(570, y + 50, 95, 8)

        pygame.draw.rect(
            screen, (55, 65, 85), bar_rect, border_radius=5
        )

        progress = level / max_level

        if progress > 0:

            pygame.draw.rect(
                screen, info["color"],
                (570, y + 50, int(95 * progress), 8),
                border_radius=5
            )

        # Buy Button
        rect = shop_buttons[key]

        if level >= max_level:

            draw_button(rect, "MAX LEVEL", GREEN, WHITE, button_font)

        else:

            cost = get_cost(key)

            if wallet >= cost:
                button_color = info["color"]
            else:
                button_color = (75, 85, 105)

            draw_button(
                rect, f"BUY {cost}",
                button_color, WHITE, button_font
            )

    # Footer
    draw_text(
        "UPGRADE YOUR ABILITIES TO SURVIVE LONGER!",
        small_font, GRAY, WIDTH // 2, 765, True
    )


# =====================================================
# GAME SCREEN
# =====================================================

def draw_game():

    draw_game_background()

    # Score
    draw_panel(pygame.Rect(15, 15, 200, 50), alpha=190)
    draw_text(f"Score: {state['score']}", font, WHITE, 30, 25)

    # Lives
    draw_panel(pygame.Rect(WIDTH - 190, 15, 175, 50), alpha=190)
    draw_text(f"Lives: {state['lives']}", font, RED, WIDTH - 175, 25)

    # Wallet
    draw_panel(pygame.Rect(15, 80, 250, 45), alpha=190)
    draw_text(f"Wallet: {wallet} Coins", small_font, YELLOW, 30, 92)

    # Best score
    draw_panel(pygame.Rect(15, 140, 250, 40), alpha=190)
    draw_text(f"Best: {best_score}", small_font, GRAY, 30, 150)

    # Shield
    if state["shield_remaining"] > 0:

        draw_panel(pygame.Rect(WIDTH - 260, 80, 245, 45), alpha=190)

        draw_text(
            f"Shield: {state['shield_remaining']}",
            small_font, CYAN, WIDTH - 245, 92
        )

    # Combo
    if state["combo"] >= 3:
        draw_text(
            f"COMBO x{state['combo']}",
            font, YELLOW, WIDTH // 2, 40, True
        )

    # Coins
    for coin in state["coins"]:
        phase = frame * 0.12 + coin.x * 0.05
        draw_spinning_coin(coin.centerx, coin.centery, phase)

    # Bombs
    for bomb in state["bombs"]:
        draw_bomb(bomb)

    # Player
    draw_player(state["player"], state["shield_remaining"] > 0)

    draw_effects()

    draw_text(
        "A / D or LEFT / RIGHT   |   M = mute",
        small_font, GRAY, WIDTH // 2, HEIGHT - 25, True
    )


# =====================================================
# GAME OVER
# =====================================================

def draw_game_over():

    draw_game()

    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 175))
    screen.blit(overlay, (0, 0))

    draw_panel(pygame.Rect(160, 255, 580, 350))

    draw_text("GAME OVER", big_font, RED, WIDTH // 2, 335, True)

    draw_text(
        f"Score: {state['score']}   |   Best: {best_score}",
        font, WHITE, WIDTH // 2, 420, True
    )

    draw_text(
        f"Wallet: {wallet} Coins",
        font, YELLOW, WIDTH // 2, 460, True
    )

    draw_button(gameover_menu_button, "RETURN TO MENU", BLUE)

    draw_text(
        "Press R to play again",
        small_font, GRAY, WIDTH // 2, 590, True
    )


# =====================================================
# MAIN LOOP
# =====================================================

while True:

    clock.tick(60)
    frame += 1

    for event in pygame.event.get():

        if event.type == pygame.QUIT:

            pygame.quit()
            sys.exit()

        # Mute toggle (works everywhere)
        if event.type == pygame.KEYDOWN and event.key == pygame.K_m:
            toggle_mute()

        # =============================================
        # MENU
        # =============================================

        if game_mode == "menu":

            if (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
            ):

                if play_button.collidepoint(event.pos):

                    play(snd_click)
                    state = reset_game()
                    game_mode = "game"

                elif shop_button.collidepoint(event.pos):

                    play(snd_click)
                    game_mode = "shop"

                elif quit_button.collidepoint(event.pos):

                    pygame.quit()
                    sys.exit()

        # =============================================
        # SHOP
        # =============================================

        elif game_mode == "shop":

            if (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
            ):

                if back_button.collidepoint(event.pos):

                    play(snd_click)
                    game_mode = "menu"

                else:

                    for key, rect in shop_buttons.items():

                        if rect.collidepoint(event.pos):

                            level = upgrades[key]
                            info = upgrade_info[key]

                            if level < info["max_level"]:

                                cost = get_cost(key)

                                if wallet >= cost:

                                    wallet -= cost
                                    upgrades[key] += 1
                                    play(snd_coin)

        # =============================================
        # GAME
        # =============================================

        elif game_mode == "game":

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:

                    game_mode = "menu"

        # =============================================
        # GAME OVER
        # =============================================

        elif game_mode == "game_over":

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_r:

                    state = reset_game()
                    game_mode = "game"

                elif event.key == pygame.K_ESCAPE:

                    game_mode = "menu"

            if (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
            ):

                if gameover_menu_button.collidepoint(event.pos):

                    play(snd_click)
                    game_mode = "menu"

    # =================================================
    # GAME LOGIC
    # =================================================

    if game_mode == "game":

        keys = pygame.key.get_pressed()

        # Movement
        current_speed = PLAYER_SPEED + upgrades["speed"]

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:

            state["player"].x -= current_speed

        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:

            state["player"].x += current_speed

        state["player"].clamp_ip(screen.get_rect())

        # Spawning
        state["timer"] += 1

        if state["timer"] >= 30:

            state["timer"] = 0
            spawn()

        # Coins
        for coin in state["coins"][:]:

            coin.y += state["speed"]

            # Magnet
            magnet_radius = upgrades["magnet"] * 80

            if magnet_radius > 0:

                distance = math.hypot(
                    coin.centerx - state["player"].centerx,
                    coin.centery - state["player"].centery
                )

                if distance < magnet_radius and distance > 0:

                    dx = state["player"].centerx - coin.centerx
                    dy = state["player"].centery - coin.centery

                    coin.x += int(dx * 0.12)
                    coin.y += int(dy * 0.12)

            # Collect
            if coin.colliderect(state["player"]):

                state["coins"].remove(coin)

                state["combo"] += 1

                earned = 1 + upgrades["multiplier"] + state["combo"] // 10

                state["score"] += earned
                wallet += earned

                state["speed"] = 4 + state["score"] // 10

                play(snd_coin)
                burst(coin.centerx, coin.centery, YELLOW, 12, 4)
                add_floater(
                    f"+{earned}", coin.centerx, coin.centery - 20, YELLOW
                )

            elif coin.y > HEIGHT:

                state["coins"].remove(coin)

        # Bombs
        for bomb in state["bombs"][:]:

            bomb.y += state["speed"]

            if bomb.colliderect(state["player"]):

                state["bombs"].remove(bomb)

                play(snd_bomb)

                if state["shield_remaining"] > 0:

                    state["shield_remaining"] -= 1
                    burst(bomb.centerx, bomb.centery, CYAN, 18, 5)
                    add_floater("BLOCKED", bomb.centerx, bomb.y - 20, CYAN)
                    shake = 8

                else:

                    state["lives"] -= 1
                    state["combo"] = 0
                    burst(bomb.centerx, bomb.centery, RED, 28, 6)
                    burst(bomb.centerx, bomb.centery, (255, 160, 40), 14, 4)
                    add_floater("-1 LIFE", bomb.centerx, bomb.y - 20, RED)
                    shake = 18

                if state["lives"] <= 0:

                    game_mode = "game_over"
                    play(snd_gameover)

                    if state["score"] > best_score:

                        best_score = state["score"]
                        save_best(best_score)

            elif bomb.y > HEIGHT:

                state["bombs"].remove(bomb)

        update_background(state["speed"])
        update_effects()

    elif game_mode == "game_over":

        update_effects()

    else:

        # Menu / shop: keep the background alive
        update_background(2)

    # =================================================
    # DRAW
    # =================================================

    if game_mode == "menu":

        draw_menu()

    elif game_mode == "shop":

        draw_shop()

    elif game_mode == "game":

        draw_game()

    elif game_mode == "game_over":

        draw_game_over()

    # Screen shake
    if shake > 0 and game_mode in ("game", "game_over"):

        snapshot = screen.copy()
        screen.fill(BG)
        screen.blit(
            snapshot,
            (random.randint(-shake // 2, shake // 2),
             random.randint(-shake // 2, shake // 2))
        )

    pygame.display.flip()
