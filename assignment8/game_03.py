# 똥피하고 사과먹기 게임
# 점수가 5점이 될 때 마다 적(똥)의 속도가 증가하는 기능 추가
import pygame
import random             # 사과/방향 랜덤 설정용

pygame.init()

WIDTH, HEIGHT = 600, 400
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("똥피하고 사과먹기")

clock = pygame.time.Clock() 

apple_img = pygame.image.load("apple.png")
apple_img = pygame.transform.scale(apple_img, (40, 40))

poop_img = pygame.image.load("poop.png")
poop_img = pygame.transform.scale(poop_img, (40, 40))


class Player(pygame.sprite.Sprite):
  def __init__(self):
    super().__init__()
    self.image = pygame.image.load("dukbird.png")        
    self.image = pygame.transform.scale(self.image, (50, 50))  
    self.rect = self.image.get_rect()
    self.rect.center = (WIDTH // 2, HEIGHT // 2)
    self.speed = 3

  def update(self): 
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT]:
      self.rect.x -= self.speed
    if keys[pygame.K_RIGHT]:
      self.rect.x += self.speed
    if keys[pygame.K_UP]:
      self.rect.y -= self.speed
    if keys[pygame.K_DOWN]:
      self.rect.y += self.speed

    self.rect.clamp_ip(screen.get_rect())

class Enemy(pygame.sprite.Sprite):
  # 똥의 초기 속도를 클래스 변수로 저장
  INITIAL_SPEED_X = 3
  INITIAL_SPEED_Y = 2

  def __init__(self, x, y):
    super().__init__()

    self.image = poop_img             
    self.rect = self.image.get_rect()
    self.rect.topleft = (x, y)

    self.speed_x = self.INITIAL_SPEED_X                  
    self.speed_y = self.INITIAL_SPEED_Y                  

  def update(self):
    self.rect.x += self.speed_x       
    self.rect.y += self.speed_y
    
    if self.rect.left < 0 or self.rect.right > WIDTH:
      self.speed_x *= -1
    if self.rect.top < 0 or self.rect.bottom > HEIGHT:
      self.speed_y *= -1

all_sprites = pygame.sprite.Group()   
enemy_group = pygame.sprite.Group() 

player = Player()
all_sprites.add(player)

enemy = Enemy(50, 260)                
all_sprites.add(enemy)
enemy_group.add(enemy)

# 여러 개 사과를 관리하기 위한 리스트 (Rect, 속도)
apples = []   # 각 원소: {"rect": Rect, "vx": int, "vy": int},

# 사과 생성 주기 관리용 카운터
apple_spawn_timer = 0
APPLE_SPAWN_INTERVAL = 30   # 프레임마다 체크 (약 0.5초 간격 @60FPS 기준)

#속도 증가 관련 상수 정의
SCORE_FOR_SPEED_INCREASE = 5 # 5점마다 속도 증가
SPEED_INCREMENT = 0.5        # 증가량

score = 0
running = True
game_over = False       

def spawn_apple():
  # 화면 네 가장자리(위/아래/좌/우)에서 사과 하나 생성
  side = random.choice(["left", "right", "top", "bottom"])
  size = 40
  if side == "left":
    x = -size
    y = random.randint(0, HEIGHT - size)
    vx = random.randint(2, 4)      # 오른쪽으로 이동
    vy = random.randint(-2, 2)
  elif side == "right":
    x = WIDTH
    y = random.randint(0, HEIGHT - size)
    vx = -random.randint(2, 4)     # 왼쪽으로 이동
    vy = random.randint(-2, 2)
  elif side == "top":
    x = random.randint(0, WIDTH - size)
    y = -size
    vx = random.randint(-2, 2)
    vy = random.randint(2, 4)      # 아래로 이동
  else:  # "bottom"
    x = random.randint(0, WIDTH - size)
    y = HEIGHT
    vx = random.randint(-2, 2)
    vy = -random.randint(2, 4)     # 위로 이동

  rect = pygame.Rect(x, y, size, size)
  apples.append({"rect": rect, "vx": vx, "vy": vy})   # 리스트에 사과 추가

# 게임 재시작
def reset_game():
  global score, apples, apple_spawn_timer, game_over
  score = 0
  apples.clear()
  apple_spawn_timer = 0
  game_over = False

  # 플레이어 위치 초기화
  player.rect.center = (WIDTH // 2, HEIGHT // 2)

  # 적(똥)의 위치와 속도 초기화
  enemy.rect.topleft = (50, 260)
  enemy.speed_x = Enemy.INITIAL_SPEED_X
  enemy.speed_y = Enemy.INITIAL_SPEED_Y

while running:
  for event in pygame.event.get():
    if event.type == pygame.QUIT:
      running = False

    if event.type == pygame.KEYDOWN:
      # 게임 오버 상태에서 R 키로 재시작
      if game_over and event.key == pygame.K_r:
        reset_game()

  if not game_over:
    all_sprites.update()  

    # 일정 주기마다 새로운 사과 생성
    apple_spawn_timer += 1
    if apple_spawn_timer >= APPLE_SPAWN_INTERVAL:
      apple_spawn_timer = 0
      spawn_apple()

    # 각 사과 이동 & 충돌 처리
    new_apples = []
    for apple in apples:
      rect = apple["rect"]
      vx = apple["vx"]
      vy = apple["vy"]

      rect.x += vx
      rect.y += vy

      # 화면을 완전히 벗어난 사과는 버림
      if rect.right < 0 or rect.left > WIDTH or rect.bottom < 0 or rect.top > HEIGHT:
        continue

      # 플레이어와 사과 충돌 처리
      if player.rect.colliderect(rect):
        score += 1
        print("사과 먹음!")
        
        # 5점의 배수이고 0점이 아닐 때 속도를 증가
        if score % SCORE_FOR_SPEED_INCREASE == 0 and score > 0:
            # 현재 이동 방향 유지하며 속도만 증가
            enemy.speed_x += (SPEED_INCREMENT * (1 if enemy.speed_x > 0 else -1))
            enemy.speed_y += (SPEED_INCREMENT * (1 if enemy.speed_y > 0 else -1))
            print(f"**난이도 상승!** 똥의 새 속도: X={enemy.speed_x:.1f}, Y={enemy.speed_y:.1f}")
        
        # 먹힌 사과는 리스트에 다시 넣지 않음 (사라짐)
        continue

      new_apples.append(apple)

    apples = new_apples

    # 똥 충돌
    hits = pygame.sprite.spritecollide(player, enemy_group, False)
    if hits:
      print("똥에 닿음! 게임 오버")
      game_over = True

  # ------------------ 그리기 ------------------
  screen.fill((170, 200, 255))  
  pygame.draw.rect(screen, (80, 170, 80), (0, HEIGHT - 60, WIDTH, 60))  # 땅

  # 여러 개 사과를 모두 그리기
  for apple in apples:
    screen.blit(apple_img, apple["rect"])

  all_sprites.draw(screen)

  # 점수 텍스트
  font = pygame.font.SysFont(None, 24)
  text = font.render(f"Score: {score}", True, (0, 0, 0))
  screen.blit(text, (10, 10))

  if game_over:
    over_text = font.render("GAME OVER (Press R to Restart)", True, (255, 0, 0))
    over_x = (WIDTH - over_text.get_width()) // 2  # 글씨 정중앙에 배치
    over_y = (HEIGHT - over_text.get_height()) // 2 
    screen.blit(over_text, (over_x, over_y))

  pygame.display.flip()
  clock.tick(60)

pygame.quit()