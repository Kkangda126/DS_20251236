import pygame
import random

pygame.init()

# ---------------- 기본 설정 ----------------
WIDTH, HEIGHT = 600, 400
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("벽돌깨기")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 28)


# ---------------- 게임 상수 ----------------
ball_size = 12

brick_cols = 10
brick_gap = 6
brick_height = 18
top_margin = 60

SCORE_FOR_SPEED_INCREASE = 5   # 5점(벽돌 5개)마다 공 속도 증가
SPEED_INCREMENT = 0.4


class Paddle(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((90, 14))
        self.image.fill((60, 60, 60))
        self.rect = self.image.get_rect()
        self.rect.midbottom = (WIDTH // 2, HEIGHT - 20)
        self.speed = 6

    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            self.rect.x -= self.speed

        if keys[pygame.K_RIGHT]:
            self.rect.x += self.speed

        self.rect.clamp_ip(screen.get_rect())

class Ball(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((ball_size, ball_size), pygame.SRCALPHA)
        pygame.draw.circle(self.image, (240, 80, 80), (ball_size//2, ball_size//2), ball_size//2)
        self.rect = self.image.get_rect()
        self.reset()

    def reset(self):
        self.rect.center = (WIDTH // 2, HEIGHT // 2)
        # 시작 방향 랜덤
        self.vx = random.choice([-3, -2, 2, 3])
        self.vy = -3

    def speed_up(self, increase):
        # 방향은 유지하면서 속도만 증가
        self.vx += increase * (1 if self.vx > 0 else -1)
        self.vy += increase * (1 if self.vy > 0 else -1)

    def update(self):
        self.rect.x += int(self.vx)
        self.rect.y += int(self.vy)

        # 벽 반사
        if self.rect.left <= 0 or self.rect.right >= WIDTH:
            self.vx *= -1 
        if self.rect.top <= 0:
            self.vy *= -1

class Brick(pygame.sprite.Sprite):
    def __init__(self, x, y, w, h, color):
        super().__init__()
        self.image = pygame.Surface((w, h))
        self.image.fill(color)
        self.rect = self.image.get_rect(topleft=(x, y))

# ---------------- 브릭 생성 ----------------
def create_bricks():
    bricks = pygame.sprite.Group()

    total_gap_weight = (brick_cols - 1) * brick_gap
    brick_weight = (WIDTH - 2*brick_gap - total_gap_weight) // brick_cols

    colors = [(255, 120, 120), (255, 200, 120), (255, 255, 140), (160, 240, 160), (62, 142, 222)]
    for r in range(5):#블럭들의 행 갯수만큼 반복
        for c in range(brick_cols):#블럭의 열 갯수 만큼 반복
            x = brick_gap + c * (brick_weight + brick_gap)
            y = top_margin + r * (brick_height + brick_gap)
            bricks.add(Brick(x, y, brick_weight, brick_height, colors[r % len(colors)]))
            #색상 수 < 행의 수를 대비하여 colors[r]대신 씀

    return bricks

# ---------------- 게임 상태 ----------------
all_sprites = pygame.sprite.Group()
paddle = Paddle()
ball = Ball()
bricks = create_bricks()

all_sprites.add(paddle, ball)
all_sprites.add(bricks)

score = 0
game_over = False
win = False

def reset_game():
    global score, game_over, win, bricks
    score = 0
    game_over = False
    win = False

    paddle.rect.midbottom = (WIDTH // 2, HEIGHT - 20)
    ball.reset()

    # 기존 브릭 제거 후 재생성
    for b in bricks:
        b.kill()
    bricks = create_bricks()
    all_sprites.add(bricks)

# ---------------- 메인 루프 ----------------
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if (game_over or win) and event.key == pygame.K_r:
                reset_game()

    if not game_over and not win:
        all_sprites.update()

        # 패들과 공 충돌
        if pygame.sprite.collide_rect(ball, paddle):
            # 공이 아래로 내려오는 중일 때만 반사(떨림 방지)
            if ball.vy > 0:
                ball.vy *= -1

                # 맞은 위치에 따라 vx 조절 (가운데면 직선, 끝쪽이면 더 비스듬하게)
                
                offset = (ball.rect.centerx - paddle.rect.centerx) / (paddle.rect.width / 2)
                # ➡ 정규화: 패들에 얼마나 벗어났는지 (왼쪽:음수, 가운데: 0, 오른쪽: 양수) / 패들 넓이의 반
                ball.vx = max(-5, min(5, ball.vx + offset * 1.2)) # 속도 변경

                # 공이 패들 안으로 파고들었으면 살짝 위로 빼기
                ball.rect.bottom = paddle.rect.top

        # 브릭 충돌
        hit_bricks = pygame.sprite.spritecollide(ball, bricks, dokill=True)
        if hit_bricks:
            score += len(hit_bricks)

            # 간단 반사: 기본은 y반사
            ball.vy *= -1

            # 5점마다 공 속도 증가
            if score % SCORE_FOR_SPEED_INCREASE == 0:
                ball.speed_up(SPEED_INCREMENT)

        # 아래로 떨어지면 게임 오버
        if ball.rect.top > HEIGHT:
            game_over = True

        # 브릭 다 깨면 승리
        if len(bricks) == 0:
            win = True

    # ------------------ 그리기 ------------------
    screen.fill((170, 200, 255))

    pygame.draw.rect(screen, (80, 170, 80), (0, HEIGHT - 20, WIDTH, 50))

    all_sprites.draw(screen)

    # 점수
    score_text = font.render(f"Score: {score}", True, (0, 0, 0))
    screen.blit(score_text, (10, 10))

    # 안내 문구
    if game_over:
        t = font.render("GAME OVER (Press R to Restart)", True, (255, 0, 0))
        screen.blit(t, ((WIDTH - t.get_width()) // 2, HEIGHT // 2))
    elif win:
        t = font.render("YOU WIN! (Press R to Restart)", True, (0, 120, 0))
        screen.blit(t, ((WIDTH - t.get_width()) // 2, HEIGHT // 2))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
