import pygame
import sys
import random

pygame.init()

# ----------------------------
# BASIC GAME SETUP
# ----------------------------
WIDTH, HEIGHT = 800, 600
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Space Invaders")

FPS = 60
clock = pygame.time.Clock()

# Colors
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)

# ----------------------------
# LOAD IMAGES
# ----------------------------
PLAYER_IMG = pygame.Surface((50, 30))
PLAYER_IMG.fill(GREEN)

ENEMY_IMG = pygame.Surface((40, 30))
ENEMY_IMG.fill(RED)

BOSS_IMG = pygame.Surface((200, 100))
BOSS_IMG.fill((150, 0, 150))

BULLET_IMG = pygame.Surface((5, 10))
BULLET_IMG.fill(WHITE)

# ----------------------------
# PLAYER CLASS
# ----------------------------
class Player:
    def __init__(self):
        self.x = WIDTH // 2
        self.y = HEIGHT - 70
        self.speed = 5
        self.width = 50
        self.height = 30
        self.lives = 3

    def draw(self, win):
        win.blit(PLAYER_IMG, (self.x, self.y))

    def move(self, keys):
        if keys[pygame.K_LEFT] and self.x > 0:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] and self.x < WIDTH - self.width:
            self.x += self.speed

# ----------------------------
# BULLET CLASS (PLAYER + ENEMY)
# ----------------------------
class Bullet:
    def __init__(self, x, y, speed, is_enemy=False):
        self.x = x
        self.y = y
        self.speed = speed
        self.is_enemy = is_enemy

    def draw(self, win):
        win.blit(BULLET_IMG, (self.x, self.y))

    def move(self):
        self.y += self.speed

# ----------------------------
# ENEMY CLASS
# ----------------------------
class Enemy:
    def __init__(self, x, y, speed=2):
        self.x = x
        self.y = y
        self.speed = speed
        self.health = 1

    def draw(self, win):
        win.blit(ENEMY_IMG, (self.x, self.y))

    def move(self):
        self.x += self.speed
        # Bounce left ↔ right
        if self.x <= 0 or self.x >= WIDTH - 40:
            self.speed *= -1
            self.y += 20

# ----------------------------
# BOSS CLASS (FINAL FIGHT)
# ----------------------------
class Boss:
    def __init__(self):
        self.x = WIDTH//2 - 100
        self.y = 50
        self.health = 20
        self.speed = 3

    def draw(self, win):
        win.blit(BOSS_IMG, (self.x, self.y))

    def move(self):
        self.x += self.speed
        if self.x <= 0 or self.x >= WIDTH - 200:
            self.speed *= -1

# ----------------------------
# MENU SCREEN
# ----------------------------
def menu_screen():
    running = True
    while running:
        WIN.fill((0, 0, 0))
        draw_text("SPACE INVADERS", 60, WIDTH//2, HEIGHT//2 - 50)
        draw_text("Press ENTER to Play", 32, WIDTH//2, HEIGHT//2 + 20)

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                running = False

# ----------------------------
# DRAW TEXT FUNCTION
# ----------------------------
def draw_text(text, size, x, y):
    font = pygame.font.SysFont("Arial", size)
    label = font.render(text, True, WHITE)
    WIN.blit(label, (x - label.get_width()//2, y))

# ----------------------------
# LOSE SCREEN
# ----------------------------
def lose_screen(score):
    while True:
        WIN.fill((0, 0, 0))
        draw_text("YOU LOST!", 60, WIDTH//2, HEIGHT//2 - 50)
        draw_text(f"Score: {score}", 40, WIDTH//2, HEIGHT//2 + 10)
        draw_text("Press R to Restart", 30, WIDTH//2, HEIGHT//2 + 70)
        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                return

# ----------------------------
# WIN SCREEN
# ----------------------------
def win_screen(score):
    while True:
        WIN.fill((0, 0, 0))
        draw_text("YOU WIN!", 60, WIDTH//2, HEIGHT//2 - 50)
        draw_text(f"Score: {score}", 40, WIDTH//2, HEIGHT//2 + 10)
        draw_text("Press R to Play Again", 30, WIDTH//2, HEIGHT//2 + 70)
        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                return

# ----------------------------
# MAIN GAME LOOP
# ----------------------------
def main():
    player = Player()
    bullets = []
    enemies = []
    enemy_bullets = []
    score = 0

    # Create enemy grid
    for row in range(3):
        for col in range(8):
            enemies.append(Enemy(col * 80 + 50, row * 60 + 50))

    boss_fight = False
    boss = Boss()

    running = True
    paused = False

    while running:
        clock.tick(FPS)
        keys = pygame.key.get_pressed()

        # Pause toggle
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:
                    paused = not paused
                if event.key == pygame.K_SPACE:
                    bullets.append(Bullet(player.x + 22, player.y, -7))

        if paused:
            draw_text("PAUSED", 60, WIDTH//2, HEIGHT//2)
            pygame.display.update()
            continue

        # ----------------------------
        # GAME LOGIC
        # ----------------------------
        player.move(keys)

        for bullet in bullets[:]:
            bullet.move()
            if bullet.y < 0:
                bullets.remove(bullet)

        for enemy in enemies[:]:
            enemy.move()

            # Detect player firing on enemy
            for bullet in bullets[:]:
                if enemy.x < bullet.x < enemy.x + 40 and enemy.y < bullet.y < enemy.y + 30:
                    bullets.remove(bullet)
                    enemies.remove(enemy)
                    score += 100

        # RANDOM ENEMY SHOOTING
        if enemies and random.randint(1, 50) == 1:
            shooter = random.choice(enemies)
            enemy_bullets.append(Bullet(shooter.x + 20, shooter.y + 30, 5, True))

        # Move enemy bullets + detect hit
        for b in enemy_bullets[:]:
            b.move()
            if b.y > HEIGHT:
                enemy_bullets.remove(b)
            elif player.x < b.x < player.x + 50 and player.y < b.y < player.y + 30:
                enemy_bullets.remove(b)
                player.lives -= 1
                if player.lives == 0:
                    lose_screen(score)
                    return main()

        # When enemies are gone → start boss fight
        if not enemies and not boss_fight:
            boss_fight = True

        # Boss fight logic
        if boss_fight:
            boss.move()

            for bullet in bullets[:]:
                if boss.x < bullet.x < boss.x + 200 and boss.y < bullet.y < boss.y + 100:
                    bullets.remove(bullet)
                    boss.health -= 1
                    if boss.health <= 0:
                        win_screen(score + 5000)
                        return main()

        # ----------------------------
        # DRAW EVERYTHING
        # ----------------------------
        WIN.fill((0, 0, 0))
        player.draw(WIN)

        for enemy in enemies:
            enemy.draw(WIN)

        for bullet in bullets:
            bullet.draw(WIN)

        for b in enemy_bullets:
            b.draw(WIN)

        if boss_fight:
            boss.draw(WIN)

        draw_text(f"Score: {score}", 30, 70, 20)
        draw_text(f"Lives: {player.lives}", 30, WIDTH - 80, 20)

        pygame.display.update()

# ----------------------------
# RUN GAME
# ----------------------------
menu_screen()
main()

