import pygame
import random

# --- 초기 설정 ---
pygame.init()
WIDTH, HEIGHT = 300, 600
BLOCK_SIZE = 30
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("SKALA Tetris")
clock = pygame.time.Clock()

# --- 색상 및 블록 모양 ---
COLORS = [(0,0,0), (0,255,255), (255,255,0), (128,0,128), (255,165,0), (0,0,255), (0,255,0), (255,0,0)]
SHAPES = [
    [[1, 1, 1, 1]],               # I
    [[1, 1], [1, 1]],             # O
    [[0, 1, 0], [1, 1, 1]],       # T
    [[1, 0, 0], [1, 1, 1]],       # L
    [[0, 0, 1], [1, 1, 1]],       # J
    [[0, 1, 1], [1, 1, 0]],       # S
    [[1, 1, 0], [0, 1, 1]]        # Z
]

# --- 게임 상태 변수 ---
grid = [[0 for _ in range(WIDTH // BLOCK_SIZE)] for _ in range(HEIGHT // BLOCK_SIZE)]
current_piece = None
piece_x, piece_y = 0, 0

def new_piece():
    global current_piece, piece_x, piece_y
    shape_idx = random.randint(1, 7)
    # 선택된 모양을 현재 조각으로 설정
    current_piece = [[shape_idx if cell else 0 for cell in row] for row in SHAPES[shape_idx - 1]]
    piece_x = (WIDTH // BLOCK_SIZE) // 2 - len(current_piece[0]) // 2
    piece_y = 0

def check_collision(dx, dy, shape):
    for y, row in enumerate(shape):
        for x, cell in enumerate(row):
            if cell:
                new_x, new_y = piece_x + x + dx, piece_y + y + dy
                if new_x < 0 or new_x >= WIDTH // BLOCK_SIZE or new_y >= HEIGHT // BLOCK_SIZE:
                    return True
                if new_y >= 0 and grid[new_y][new_x]:
                    return True
    return False

def lock_piece():
    global grid  # 🚨 문제가 되었던 부분을 함수 맨 위로 올렸습니다!
    for y, row in enumerate(current_piece):
        for x, cell in enumerate(row):
            if cell:
                grid[piece_y + y][piece_x + x] = cell
    
    # 줄 삭제 로직
    new_grid = [row for row in grid if any(cell == 0 for cell in row)]
    lines_cleared = (HEIGHT // BLOCK_SIZE) - len(new_grid)
    grid = [[0] * (WIDTH // BLOCK_SIZE) for _ in range(lines_cleared)] + new_grid
    new_piece()

def rotate_piece():
    return [[current_piece[y][x] for y in range(len(current_piece))] for x in range(len(current_piece[0]) - 1, -1, -1)]

# --- 메인 루프 ---
new_piece()
fall_time = 0
running = True

while running:
    screen.fill(COLORS[0])
    fall_time += clock.get_rawtime()
    clock.tick()

    # 자동 낙하
    if fall_time > 500:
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

    # 그리드 그리기 (쌓인 블록)
    for y, row in enumerate(grid):
        for x, cell in enumerate(row):
            if cell:
                pygame.draw.rect(screen, COLORS[cell], (x * BLOCK_SIZE, y * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))
                pygame.draw.rect(screen, (50, 50, 50), (x * BLOCK_SIZE, y * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE), 1)

    # 현재 움직이는 블록 그리기
    for y, row in enumerate(current_piece):
        for x, cell in enumerate(row):
            if cell:
                pygame.draw.rect(screen, COLORS[cell], ((piece_x + x) * BLOCK_SIZE, (piece_y + y) * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))
                pygame.draw.rect(screen, (50, 50, 50), ((piece_x + x) * BLOCK_SIZE, (piece_y + y) * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE), 1)

    pygame.display.flip()

pygame.quit()