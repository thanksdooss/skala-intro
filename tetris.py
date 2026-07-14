import pygame
import random

# --- 초기 설정 ---
pygame.init()
GRID_WIDTH, HEIGHT = 300, 600
WINDOW_WIDTH = 500  # UI 공간을 조금 더 넓힘
BLOCK_SIZE = 30
screen = pygame.display.set_mode((WINDOW_WIDTH, HEIGHT))
pygame.display.set_caption("SKALA Tetris - Ultimate Edition")
clock = pygame.time.Clock()

# 다양한 크기의 폰트 준비
font_large = pygame.font.Font(None, 60)
font_medium = pygame.font.Font(None, 36)
font_small = pygame.font.Font(None, 24)

# --- 색상 디자인 테마 ---
BG_COLOR = (20, 20, 30)         # 게임 배경색 (다크 네이비)
UI_BG_COLOR = (30, 30, 45)      # 우측 UI 배경색
GRID_COLOR = (40, 40, 55)       # 눈금선 색상
TEXT_COLOR = (255, 255, 255)    # 기본 텍스트 색상
HIGHLIGHT_COLOR = (255, 215, 0) # 강조 색상 (골드)

COLORS = [
    (0,0,0), 
    (0, 255, 255),  # I
    (255, 255, 0),  # O
    (128, 0, 128),  # T
    (255, 165, 0),  # L
    (0, 0, 255),    # J
    (0, 255, 0),    # S
    (255, 0, 0)     # Z
]
SHAPES = [
    [[1, 1, 1, 1]],
    [[1, 1], [1, 1]],
    [[0, 1, 0], [1, 1, 1]],
    [[1, 0, 0], [1, 1, 1]],
    [[0, 0, 1], [1, 1, 1]],
    [[0, 1, 1], [1, 1, 0]],
    [[1, 1, 0], [0, 1, 1]]
]

# --- 게임 초기화 함수 ---
def init_game():
    global grid, current_piece, next_piece, piece_x, piece_y, score, level, fall_speed, game_over
    grid = [[0 for _ in range(GRID_WIDTH // BLOCK_SIZE)] for _ in range(HEIGHT // BLOCK_SIZE)]
    current_piece = None
    next_piece = None
    piece_x, piece_y = 0, 0
    score = 0
    level = 1
    fall_speed = 500 # 초기 블록 떨어지는 속도 (ms)
    game_over = False
    new_piece()

def new_piece():
    global current_piece, next_piece, piece_x, piece_y, game_over
    if next_piece is None:
        shape_idx = random.randint(1, 7)
        next_piece = [[shape_idx if cell else 0 for cell in row] for row in SHAPES[shape_idx - 1]]
        
    current_piece = next_piece
    shape_idx = random.randint(1, 7)
    next_piece = [[shape_idx if cell else 0 for cell in row] for row in SHAPES[shape_idx - 1]]
    
    piece_x = (GRID_WIDTH // BLOCK_SIZE) // 2 - len(current_piece[0]) // 2
    piece_y = 0

    # 💥 새 블록이 나오자마자 부딪히면 게임 오버!
    if check_collision(0, 0, current_piece):
        game_over = True

def check_collision(dx, dy, shape):
    for y, row in enumerate(shape):
        for x, cell in enumerate(row):
            if cell:
                new_x, new_y = piece_x + x + dx, piece_y + y + dy
                if new_x < 0 or new_x >= GRID_WIDTH // BLOCK_SIZE or new_y >= HEIGHT // BLOCK_SIZE:
                    return True
                if new_y >= 0 and grid[new_y][new_x]:
                    return True
    return False

def lock_piece():
    global grid, score, level, fall_speed
    for y, row in enumerate(current_piece):
        for x, cell in enumerate(row):
            if cell:
                grid[piece_y + y][piece_x + x] = cell
    
    # 줄 삭제 로직
    new_grid = [row for row in grid if any(cell == 0 for cell in row)]
    lines_cleared = (HEIGHT // BLOCK_SIZE) - len(new_grid)
    grid = [[0] * (GRID_WIDTH // BLOCK_SIZE) for _ in range(lines_cleared)] + new_grid
    
    # 🚀 점수 및 레벨업 시스템
    if lines_cleared > 0:
        score += lines_cleared * 100
        # 500점마다 레벨 1 증가, 속도 50ms씩 빨라짐 (최고 속도 100ms 제한)
        level = (score // 500) + 1
        fall_speed = max(100, 500 - (level - 1) * 50)
        
    new_piece()

def rotate_piece():
    return [[current_piece[y][x] for y in range(len(current_piece))] for x in range(len(current_piece[0]) - 1, -1, -1)]

# --- 메인 루프 ---
init_game()
fall_time = 0
running = True

while running:
    # 🎨 배경색 채우기
    screen.fill(BG_COLOR)
    
    fall_time += clock.get_rawtime()
    clock.tick()

    # 자동 낙하 (게임 오버가 아닐 때만 작동)
    if not game_over:
        if fall_time > fall_speed:
            if not check_collision(0, 1, current_piece):
                piece_y += 1
            else:
                lock_piece()
            fall_time = 0

    # 키보드 이벤트 처리
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if game_over:
                # 🔄 R키를 누르면 게임 재시작
                if event.key == pygame.K_r: 
                    init_game()
            else:
                if event.key == pygame.K_LEFT and not check_collision(-1, 0, current_piece):
                    piece_x -= 1
                if event.key == pygame.K_RIGHT and not check_collision(1, 0, current_piece):
                    piece_x += 1
                if event.key == pygame.K_DOWN and not check_collision(0, 1, current_piece):
                    piece_y += 1
                if event.key == pygame.K_UP:
                    rotated = rotate_piece()
                    if not check_collision(0, 0, rotated):
                        current_piece = rotated
                # 🚀 하드 드롭 (스페이스바)
                if event.key == pygame.K_SPACE: 
                    while not check_collision(0, 1, current_piece):
                        piece_y += 1
                    lock_piece()
                    fall_time = 0

    # --- 화면 그리기 ---
    
    # 1. 배경 눈금선 그리기 (블록 맞추기 쉽게)
    for x in range(0, GRID_WIDTH, BLOCK_SIZE):
        pygame.draw.line(screen, GRID_COLOR, (x, 0), (x, HEIGHT))
    for y in range(0, HEIGHT, BLOCK_SIZE):
        pygame.draw.line(screen, GRID_COLOR, (0, y), (GRID_WIDTH, y))

    # 2. 쌓인 블록 그리기
    for y, row in enumerate(grid):
        for x, cell in enumerate(row):
            if cell:
                pygame.draw.rect(screen, COLORS[cell], (x * BLOCK_SIZE, y * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))
                pygame.draw.rect(screen, (255, 255, 255), (x * BLOCK_SIZE, y * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE), 1)

    # 3. 현재 움직이는 블록 그리기
    if not game_over:
        for y, row in enumerate(current_piece):
            for x, cell in enumerate(row):
                if cell:
                    pygame.draw.rect(screen, COLORS[cell], ((piece_x + x) * BLOCK_SIZE, (piece_y + y) * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))
                    pygame.draw.rect(screen, (255, 255, 255), ((piece_x + x) * BLOCK_SIZE, (piece_y + y) * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE), 1)

    # --- 4. UI 영역 그리기 ---
    pygame.draw.rect(screen, UI_BG_COLOR, (GRID_WIDTH, 0, WINDOW_WIDTH - GRID_WIDTH, HEIGHT))
    pygame.draw.line(screen, HIGHLIGHT_COLOR, (GRID_WIDTH, 0), (GRID_WIDTH, HEIGHT), 3)
    
    # NEXT 창
    text_next = font_medium.render('NEXT', True, TEXT_COLOR)
    screen.blit(text_next, (GRID_WIDTH + 65, 30))
    for y, row in enumerate(next_piece):
        for x, cell in enumerate(row):
            if cell:
                preview_x = GRID_WIDTH + 45 + x * BLOCK_SIZE
                preview_y = 80 + y * BLOCK_SIZE
                pygame.draw.rect(screen, COLORS[cell], (preview_x, preview_y, BLOCK_SIZE, BLOCK_SIZE))
                pygame.draw.rect(screen, (255, 255, 255), (preview_x, preview_y, BLOCK_SIZE, BLOCK_SIZE), 1)

    # LEVEL 창
    text_level_title = font_medium.render('LEVEL', True, TEXT_COLOR)
    screen.blit(text_level_title, (GRID_WIDTH + 60, 250))
    text_level_value = font_large.render(str(level), True, HIGHLIGHT_COLOR)
    screen.blit(text_level_value, (GRID_WIDTH + 85, 290))

    # SCORE 창
    text_score_title = font_medium.render('SCORE', True, TEXT_COLOR)
    screen.blit(text_score_title, (GRID_WIDTH + 60, 400))
    text_score_value = font_large.render(str(score), True, HIGHLIGHT_COLOR)
    screen.blit(text_score_value, (GRID_WIDTH + 85, 440))

    # 스페이스바 설명창
    text_help = font_small.render('SPACE : Hard Drop', True, (150, 150, 150))
    screen.blit(text_help, (GRID_WIDTH + 25, 550))

    # --- 5. 게임 오버 팝업 화면 ---
    if game_over:
        overlay = pygame.Surface((WINDOW_WIDTH, HEIGHT))
        overlay.set_alpha(200) # 반투명하게 만듦
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))
        
        text_go = font_large.render('GAME OVER', True, (255, 50, 50))
        text_restart = font_medium.render('Press R to Restart', True, TEXT_COLOR)
        
        screen.blit(text_go, (WINDOW_WIDTH // 2 - text_go.get_width() // 2, HEIGHT // 2 - 50))
        screen.blit(text_restart, (WINDOW_WIDTH // 2 - text_restart.get_width() // 2, HEIGHT // 2 + 20))

    pygame.display.flip()

pygame.quit()