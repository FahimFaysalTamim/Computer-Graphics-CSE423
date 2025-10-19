from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import time
import math

# -------- Window & Layout --------
WIN_W, WIN_H = 800, 600

# -------- Catcher Properties --------
paddle_x = 350
paddle_width = 100
paddle_col = [1.0, 1.0, 1.0]

# -------- Diamond Properties --------
gem_x = random.randint(100, 700)
gem_y = 600
gem_size = 20
gem_col = [random.uniform(0.4, 1.0) for _ in range(3)]

# -------- Game State --------
score_count = 0
is_game_over = False
is_paused = False
fall_speed = 150
last_update_time = time.time()

# -------- Midpoint Line Drawing --------
def detect_zone(x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    if abs(dx) >= abs(dy):
        if dx >= 0 and dy >= 0: return 0
        if dx < 0 <= dy: return 3
        if dx < 0 and dy < 0: return 4
        return 7
    else:
        if dx >= 0 and dy >= 0: return 1
        if dx < 0 <= dy: return 2
        if dx < 0 and dy < 0: return 5
        return 6

def map_to_zone0(x, y, zone):
    maps = {
        0: (x, y), 1: (y, x), 2: (y, -x), 3: (-x, y),
        4: (-x, -y), 5: (-y, -x), 6: (-y, x), 7: (x, -y)
    }
    return maps[zone]

def map_from_zone0(x, y, zone):
    maps = {
        0: (x, y), 1: (y, x), 2: (-y, x), 3: (-x, y),
        4: (-x, -y), 5: (-y, -x), 6: (y, -x), 7: (x, -y)
    }
    return maps[zone]

def put_pixel(x, y):
    glBegin(GL_POINTS)
    glVertex2i(int(x), int(y))
    glEnd()

def draw_line_mpl(x1, y1, x2, y2):
    zone = detect_zone(x1, y1, x2, y2)
    x1z, y1z = map_to_zone0(x1, y1, zone)
    x2z, y2z = map_to_zone0(x2, y2, zone)

    dx, dy = x2z - x1z, y2z - y1z
    d = 2 * dy - dx
    incrE, incrNE = 2 * dy, 2 * (dy - dx)

    x, y = x1z, y1z
    while x <= x2z:
        px, py = map_from_zone0(x, y, zone)
        put_pixel(px, py)
        if d > 0:
            y += 1
            d += incrNE
        else:
            d += incrE
        x += 1

# -------- Drawing Shapes --------
def draw_gem(cx, cy, size):
    glColor3f(*gem_col)
    draw_line_mpl(cx, cy + size, cx + size, cy)
    draw_line_mpl(cx + size, cy, cx, cy - size)
    draw_line_mpl(cx, cy - size, cx - size, cy)
    draw_line_mpl(cx - size, cy, cx, cy + size)

def draw_paddle(px):
    glColor3f(*paddle_col)
    top_y, bottom_y = 30, 10
    pad_left, pad_right = px, px + paddle_width
    low_left, low_right = px + 15, px + paddle_width - 15
    draw_line_mpl(pad_left, top_y, pad_right, top_y)
    draw_line_mpl(low_left, bottom_y, low_right, bottom_y)
    draw_line_mpl(pad_left, top_y, low_left, bottom_y)
    draw_line_mpl(pad_right, top_y, low_right, bottom_y)

def draw_controls():
    btn_top, btn_bottom = 590, 550
    restart_x = WIN_W // 6
    pause_x = WIN_W // 2
    exit_x = WIN_W * 5 // 6

    center_y = (btn_top + btn_bottom) // 2
    arrow_size = 25
    line_len = 35

    # Restart: LEFT arrow "<--" with arrowhead at LEFT end of line
    glColor3f(0.0, 1.0, 1.0)
    draw_line_mpl(restart_x - line_len//2, center_y, restart_x + line_len//2, center_y)

    # Left arrowhead lines (forming a "<" shape at LEFT end)
    left_x = restart_x - line_len//2
    draw_line_mpl(left_x, center_y, left_x + arrow_size, center_y + arrow_size//2)
    draw_line_mpl(left_x, center_y, left_x + arrow_size, center_y - arrow_size//2)

    # Pause / Play
    glColor3f(1.0, 1.0, 0.0)
    if is_paused:
        # Show play icon
        draw_line_mpl(pause_x - 10, btn_bottom, pause_x + 10, (btn_top + btn_bottom) // 2)
        draw_line_mpl(pause_x + 10, (btn_top + btn_bottom) // 2, pause_x - 10, btn_top)
        draw_line_mpl(pause_x - 10, btn_top, pause_x - 10, btn_bottom)
    else:
        # Show pause icon
        draw_line_mpl(pause_x - 7, btn_bottom, pause_x - 7, btn_top)
        draw_line_mpl(pause_x + 7, btn_bottom, pause_x + 7, btn_top)

    # Exit (X)
    glColor3f(1.0, 0.0, 0.0)
    draw_line_mpl(exit_x - 12, btn_bottom, exit_x + 12, btn_top)
    draw_line_mpl(exit_x - 12, btn_top, exit_x + 12, btn_bottom)

# -------- Game Logic --------
def gem_collision():
    pad_top, pad_bottom = 30, 10
    pad_left, pad_right = paddle_x + 10, paddle_x + 90
    gem_top, gem_bottom = gem_y + gem_size, gem_y - gem_size
    gem_left, gem_right = gem_x - gem_size, gem_x + gem_size
    return not (pad_right < gem_left or pad_left > gem_right or pad_top < gem_bottom or pad_bottom > gem_top)

def reset_gem():
    global gem_x, gem_y, gem_col
    gem_x = random.randint(100, 700)
    gem_y = 600
    gem_col = [random.uniform(0.4, 1.0) for _ in range(3)]

def refresh_game():
    global gem_y, score_count, fall_speed, is_game_over, paddle_col, last_update_time
    if is_game_over or is_paused:
        last_update_time = time.time()
        return

    now = time.time()
    delta = now - last_update_time
    last_update_time = now
    gem_y -= fall_speed * delta

    if gem_collision():
        score_count += 1
        print(f"Score: {score_count}")
        reset_gem()
        fall_speed += 10
    elif gem_y < 0:
        is_game_over = True
        paddle_col = [1.0, 0.0, 0.0]
        print(f"Game Over!\nFinal Score: {score_count}")

# -------- Input Handling --------
def handle_keys(key, x, y):
    global paddle_x
    if is_game_over or is_paused:
        return
    step = 20
    if key == GLUT_KEY_LEFT:
        paddle_x = max(paddle_x - step, 0)
    elif key == GLUT_KEY_RIGHT:
        paddle_x = min(paddle_x + step, WIN_W - paddle_width)

def handle_mouse(btn, state, mx, my):
    global is_game_over, is_paused, score_count, fall_speed, paddle_col
    if state != GLUT_DOWN:
        return
    my = WIN_H - my

    btn_top, btn_bottom = 590, 550
    btn_half_w = 20
    restart_x = WIN_W // 6
    pause_x = WIN_W // 2
    exit_x = WIN_W * 5 // 6

    def inside_btn(cx):
        return (cx - btn_half_w) <= mx <= (cx + btn_half_w) and btn_bottom <= my <= btn_top

    if inside_btn(restart_x):
        score_count = 0
        reset_gem()
        fall_speed = 150
        is_game_over = False
        is_paused = False
        paddle_col = [1.0, 1.0, 1.0]
        print("Starting Over")
    elif inside_btn(pause_x):
        is_paused = not is_paused
    elif inside_btn(exit_x):
        print(f"Goodbye\nFinal Score: {score_count}")
        glutLeaveMainLoop()

# -------- Display & Timer --------
def render():
    glClear(GL_COLOR_BUFFER_BIT)
    draw_paddle(paddle_x)
    if not is_game_over:
        draw_gem(gem_x, int(gem_y), gem_size)
    draw_controls()
    glutSwapBuffers()

def timer_loop(v):
    refresh_game()
    glutPostRedisplay()
    glutTimerFunc(10, timer_loop, 0)

# -------- Init & Main --------
def setup_env():
    glClearColor(0.0, 0.0, 0.0, 1.0)
    gluOrtho2D(0, WIN_W, 0, WIN_H)

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
    glutInitWindowSize(WIN_W, WIN_H)
    glutInitWindowPosition(100, 100)
    glutCreateWindow(b"Catch the Diamonds - Midpoint Line Drawing")
    setup_env()
    glutDisplayFunc(render)
    glutSpecialFunc(handle_keys)
    glutMouseFunc(handle_mouse)
    glutTimerFunc(0, timer_loop, 0)
    glutMainLoop()

if __name__ == "__main__":
    main()
