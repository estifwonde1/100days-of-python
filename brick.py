import sys
import pygame

pygame.init()

# Screen & timing
WIDTH, HEIGHT = 800, 600
FPS = 60
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Brick Breaker")
clock = pygame.time.Clock()
font = pygame.font.SysFont("arial", 24)
big_font = pygame.font.SysFont("arial", 42, bold=True)

# Colors
BG_COLOR = (18, 18, 30)
PADDLE_COLOR = (230, 230, 240)
BALL_COLOR = (255, 200, 60)
TEXT_COLOR = (240, 240, 240)
ROW_COLORS = [
    (235, 64, 52),
    (245, 130, 32),
    (245, 200, 30),
    (60, 190, 90),
    (65, 145, 245),
]

# Paddle settings
PADDLE_W, PADDLE_H = 120, 14
PADDLE_SPEED = 8

# Ball settings
BALL_SIZE = 16
INIT_VX, INIT_VY = 4, -5

# Brick grid settings
ROWS, COLS = 5, 10
BRICK_GAP_X, BRICK_GAP_Y = 6, 8
BRICK_TOP_OFFSET = 70
BRICK_W = (WIDTH - BRICK_GAP_X * (COLS + 1)) // COLS
BRICK_H = 22


def create_bricks():
    bricks = []
    for row in range(ROWS):
        color = ROW_COLORS[row % len(ROW_COLORS)]
        for col in range(COLS):
            x = BRICK_GAP_X + col * (BRICK_W + BRICK_GAP_X)
            y = BRICK_TOP_OFFSET + row * (BRICK_H + BRICK_GAP_Y)
            bricks.append({"rect": pygame.Rect(x, y, BRICK_W, BRICK_H), "color": color})
    return bricks


def reset_ball(paddle):
    ball = pygame.Rect(
        paddle.centerx - BALL_SIZE // 2,
        paddle.top - BALL_SIZE - 2,
        BALL_SIZE,
        BALL_SIZE,
    )
    return ball, INIT_VX, INIT_VY


def reset_game():
    paddle = pygame.Rect(
        (WIDTH - PADDLE_W) // 2,
        HEIGHT - 40,
        PADDLE_W,
        PADDLE_H,
    )
    ball, vx, vy = reset_ball(paddle)
    bricks = create_bricks()
    return paddle, ball, vx, vy, bricks, 0, 3, "PLAYING"


def main():
    paddle, ball, vx, vy, bricks, score, lives, state = reset_game()

    while True:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                if state in ("GAME_OVER", "WIN"):
                    paddle, ball, vx, vy, bricks, score, lives, state = reset_game()

        keys = pygame.key.get_pressed()
        if state == "PLAYING":
            if keys[pygame.K_LEFT]:
                paddle.x -= PADDLE_SPEED
            if keys[pygame.K_RIGHT]:
                paddle.x += PADDLE_SPEED
            paddle.clamp_ip(pygame.Rect(0, 0, WIDTH, HEIGHT))

            # Move ball
            ball.x += vx
            if ball.left <= 0:
                ball.left = 0
                vx = abs(vx)
            elif ball.right >= WIDTH:
                ball.right = WIDTH
                vx = -abs(vx)

            ball.y += vy
            if ball.top <= 0:
                ball.top = 0
                vy = abs(vy)

            # Paddle collision
            if ball.colliderect(paddle) and vy > 0:
                ball.bottom = paddle.top
                vy = -abs(vy)
                offset = (ball.centerx - paddle.centerx) / (PADDLE_W / 2)
                vx = int(round(offset * 6))
                if vx == 0:
                    vx = 3 if ball.centerx >= paddle.centerx else -3

            # Brick collisions
            for brick in bricks[:]:
                if ball.colliderect(brick["rect"]):
                    bricks.remove(brick)
                    score += 10
                    vy = -vy
                    break

            # Bottom out
            if ball.top > HEIGHT:
                lives -= 1
                if lives <= 0:
                    state = "GAME_OVER"
                else:
                    ball, vx, vy = reset_ball(paddle)

            # Win check
            if not bricks:
                state = "WIN"

        # Draw scene
        screen.fill(BG_COLOR)

        for brick in bricks:
            pygame.draw.rect(screen, brick["color"], brick["rect"], border_radius=4)

        pygame.draw.rect(screen, PADDLE_COLOR, paddle, border_radius=4)
        pygame.draw.ellipse(screen, BALL_COLOR, ball)

        hud = font.render(f"Score: {score}   Lives: {lives}", True, TEXT_COLOR)
        screen.blit(hud, (16, 16))

        if state == "GAME_OVER":
            msg = big_font.render("GAME OVER", True, TEXT_COLOR)
            sub = font.render("Press SPACE to restart", True, TEXT_COLOR)
            screen.blit(msg, msg.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20)))
            screen.blit(sub, sub.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 25)))
        elif state == "WIN":
            msg = big_font.render("YOU WIN!", True, TEXT_COLOR)
            sub = font.render("Press SPACE to play again", True, TEXT_COLOR)
            screen.blit(msg, msg.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20)))
            screen.blit(sub, sub.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 25)))

        pygame.display.flip()


if __name__ == "__main__":
    main()
