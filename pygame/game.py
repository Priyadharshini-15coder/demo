import pygame
import sys
import random

pygame.init()

# Screen
BOARD_SIZE = 700
SIDE_PANEL = 220
WIDTH = BOARD_SIZE + SIDE_PANEL
HEIGHT = BOARD_SIZE

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Business Board Game")

clock = pygame.time.Clock()

# Colors
BG = (245, 247, 250)
BOARD_GREEN = (124, 54, 173)
CARD = (213, 196, 255)
SHADOW = (220, 220, 220)
TEXT = (40, 40, 40)
P1 = (255, 227, 0)
P2 = (59, 183, 111)
P3 = (225, 50, 25)
P4 = (225, 50, 25)

# Fonts
font = pygame.font.SysFont("segoeui", 14)
big = pygame.font.SysFont("segoeui", 24)
dice_font = pygame.font.SysFont("segoeui", 48)

# Board settings
BORDER = 60
BOX = 60

# Game state
player_pos = [0, 0]
player_money = [10000, 10000]
current_player = 0
game_over = False
winner = None

# Dice animation
dice_value = 1
rolling = False
roll_start = 0
ROLL_DURATION = 1000  # ms

START_BONUS = 2000

# Create path
path = []
for i in range(10):
    path.append((BORDER + i * BOX, BORDER))
for i in range(1, 9):
    path.append((BOARD_SIZE - BORDER - BOX, BORDER + i * BOX))
for i in range(9, -1, -1):
    path.append((BORDER + i * BOX, BOARD_SIZE - BORDER - BOX))
for i in range(8, 0, -1):
    path.append((BORDER, BORDER + i * BOX))

# Shop names
shop_names = [
    "Bakery", "Cinema", "Mall", "Hotel", "Bank",
    "Factory", "Airport", "Stadium", "School", "Hospital",
    "Restaurant", "Theatre", "Park", "Museum", "Cafe",
    "Supermarket", "Office", "Club", "Resort", "University",
    "Temple", "Library", "Zoo", "Farm", "Garage",
    "Market", "Studio", "Arena", "Tower", "Plaza"
]

# Boxes with names, prices, and ownership
boxes = [{"type": "START", "name": "START", "price": 0, "owner": None}]
for i in range(1, len(path)):
    boxes.append({
        "type": "SHOP",
        "name": shop_names[i % len(shop_names)],
        "price": random.randint(1000, 5000),
        "owner": None
    })

def draw_text(txt, f, c, x, y):
    screen.blit(f.render(txt, True, c), (x, y))

def draw_board():
    pygame.draw.rect(screen, BOARD_GREEN, (0, 0, BOARD_SIZE, BOARD_SIZE))

    # Center
    pygame.draw.rect(screen, CARD, (230, 230, 240, 240), border_radius=20)
    draw_text("BUSINESS", big, TEXT, 300, 320)

    for i, (x, y) in enumerate(path):
        pygame.draw.rect(screen, SHADOW, (x + 3, y + 3, BOX, BOX), border_radius=12)
        pygame.draw.rect(screen, CARD, (x, y, BOX, BOX), border_radius=12)

        if i == 0:
            draw_text("START", font, TEXT, x + 6, y + 22)
        else:
            name = boxes[i]["name"]
            price = boxes[i]["price"]
            draw_text(name, font, TEXT, x + 4, y + 8)
            draw_text(f"₹{price}", font, TEXT, x + 4, y + 28)

            # Show owner color
            if boxes[i]["owner"] == 0:
                pygame.draw.circle(screen, P1, (x + 50, y + 10), 6)
            elif boxes[i]["owner"] == 1:
                pygame.draw.circle(screen, P2, (x + 50, y + 10), 6)

def draw_players():
    x1, y1 = path[player_pos[0]]
    pygame.draw.circle(screen, P1, (x1 + 18, y1 + 18), 8)

    x2, y2 = path[player_pos[1]]
    pygame.draw.circle(screen, P2, (x2 + 42, y2 + 42), 8)

def draw_side_panel():
    x = BOARD_SIZE
    pygame.draw.rect(screen, (230, 233, 238), (x, 0, SIDE_PANEL, HEIGHT))

    if game_over:
        draw_text("GAME OVER", big, TEXT, x + 40, 100)
        draw_text(f"Winner: Player {winner+1}", big, TEXT, x + 20, 150)
        return

    draw_text("SCORE CARD", big, TEXT, x + 30, 20)

    # Dice box
    pygame.draw.rect(screen, CARD, (x + 50, 70, 120, 120), border_radius=18)
    pygame.draw.rect(screen, SHADOW, (x + 50, 70, 120, 120), 2, border_radius=18)
    draw_text(str(dice_value), dice_font, TEXT, x + 85, 95)

    # Info
    draw_text(f"Turn : Player {current_player + 1}", font, TEXT, x + 20, 220)
    draw_text(f"P1 Money : ₹{player_money[0]}", font,P3, x + 20, 250)
    draw_text(f"P2 Money : ₹{player_money[1]}", font,P4, x + 20, 280)

    draw_text("Press SPACE to roll", font, TEXT, x + 20, 330)

def roll_dice():
    global rolling, roll_start
    rolling = True
    roll_start = pygame.time.get_ticks()

def handle_box(player):
    pos = player_pos[player]
    box = boxes[pos]

    if box["type"] == "SHOP":
        if box["owner"] is None:
            # Buy if affordable
            if player_money[player] >= box["price"]:
                player_money[player] -= box["price"]
                box["owner"] = player
        else:
            # Pay rent if owned by other player
            if box["owner"] != player:
                rent = box["price"] // 2
                player_money[player] -= rent
                player_money[box["owner"]] += rent

def check_game_over():
    global game_over, winner
    if player_money[0] < 0:
        game_over = True
        winner = 1
    elif player_money[1] < 0:
        game_over = True
        winner = 0

# Game loop
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and not rolling and not game_over:
                roll_dice()

    if rolling and not game_over:
        dice_value = random.randint(1, 6)
        if pygame.time.get_ticks() - roll_start >= ROLL_DURATION:
            rolling = False

            old = player_pos[current_player]
            player_pos[current_player] = (old + dice_value) % len(path)

            if old + dice_value >= len(path):
                player_money[current_player] += START_BONUS

            handle_box(current_player)
            check_game_over()

            if not game_over:
                current_player = 1 - current_player

    screen.fill(BG)
    draw_board()
    draw_players()
    draw_side_panel()

    pygame.display.update()
    clock.tick(60)