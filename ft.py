from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import time

# Initial setup
window_width = 800
window_height = 600

catcher_x = 350
catcher_width = 100
catcher_color = [1.0, 1.0, 1.0]  # White

score = 0
game_over = False
paused = False

# Diamond properties
diamond_x = random.randint(100, 700)
diamond_y = 600
diamond_size = 20
diamond_color = [random.uniform(0.4, 1.0) for _ in range(3)]

# Time control
last_time = time.time()
diamond_speed = 150  # initial fall speed

# Zones & Midpoint Line Drawing Algorithm
def findZone(x1, y1, x2, y2):
    dx = x2 - x1
    dy = y2 - y1
    abs_dx = abs(dx)
    abs_dy = abs(dy)

    if abs_dx >= abs_dy:
        if dx >= 0 and dy >= 0:
            return 0
        elif dx < 0 and dy >= 0:
            return 3
        elif dx < 0 and dy < 0:
            return 4
        else:
            return 7
    else:
        if dx >= 0 and dy >= 0:
            return 1
        elif dx < 0 and dy >= 0:
            return 2
        elif dx < 0 and dy < 0:
            return 5
        else:
            return 6

def convertToZone0(x, y, zone):
    if zone == 0:
        return x, y
    elif zone == 1:
        return y, x
    elif zone == 2:
        return y, -x
    elif zone == 3:
        return -x, y
    elif zone == 4:
        return -x, -y
    elif zone == 5:
        return -y, -x
    elif zone == 6:
        return -y, x
    elif zone == 7:
        return x, -y

def convertFromZone0(x, y, zone):
    if zone == 0:
        return x, y
    elif zone == 1:
        return y, x
    elif zone == 2:
        return -y, x
    elif zone == 3:
        return -x, y
    elif zone == 4:
        return -x, -y
    elif zone == 5:
        return -y, -x
    elif zone == 6:
        return y, -x
    elif zone == 7:
        return x, -y

def draw_point(x, y):
    glBegin(GL_POINTS)
    glVertex2i(int(x), int(y))
    glEnd()

def MPL(x1, y1, x2, y2):
    zone = findZone(x1, y1, x2, y2)
    x1_z0, y1_z0 = convertToZone0(x1, y1, zone)
    x2_z0, y2_z0 = convertToZone0(x2, y2, zone)

    dx = x2_z0 - x1_z0
    dy = y2_z0 - y1_z0

    d = 2 * dy - dx
    incE = 2 * dy
    incNE = 2 * (dy - dx)
    x = x1_z0
    y = y1_z0

    while x <= x2_z0:
        real_x, real_y = convertFromZone0(x, y, zone)
        draw_point(real_x, real_y)
        if d > 0:
            y += 1
            d += incNE
        else:
            d += incE
        x += 1

def draw_diamond(x, y, size):
    glColor3f(*diamond_color)
    MPL(x, y + size, x + size, y)
    MPL(x + size, y, x, y - size)
    MPL(x, y - size, x - size, y)
    MPL(x - size, y, x, y + size)

def catcher(catcher_x):
    global catcher_color
    glColor3f(*catcher_color)
    top_y = 30
    bottom_y = 10
    
    width = 100
    top_left = catcher_x
    top_right = catcher_x + width
    bottom_left = catcher_x + 15
    bottom_right = catcher_x + width - 15

    MPL(top_left, top_y, top_right, top_y)          # top edge
    MPL(bottom_left, bottom_y, bottom_right, bottom_y)  # bottom edge
    MPL(top_left, top_y, bottom_left, bottom_y)     # left edge
    MPL(top_right, top_y, bottom_right, bottom_y)   # right edge

def display():
    glClear(GL_COLOR_BUFFER_BIT)
    catcher(catcher_x)
    if not game_over:
        draw_diamond(diamond_x, int(diamond_y), diamond_size)
    draw_buttons()
    glutSwapBuffers()

def draw_buttons():
    button_y_bottom = 550
    button_y_top = 590
    button_width = 20

    restart_x = window_width // 6
    pause_x = window_width // 2
    exit_x = window_width * 5 // 6

    # Restart - left-pointing triangle arrow
    glColor3f(0.0, 1.0, 1.0)
    MPL(restart_x + 10, (button_y_bottom + button_y_top)//2, restart_x - 10, button_y_top)
    MPL(restart_x - 10, button_y_top, restart_x - 10, button_y_bottom)
    MPL(restart_x - 10, button_y_bottom, restart_x + 10, (button_y_bottom + button_y_top)//2)

    # Play/Pause
    glColor3f(1.0, 0.5, 0.0)
    if paused:
        MPL(pause_x - 5, button_y_bottom, pause_x - 5, button_y_top)
        MPL(pause_x + 5, button_y_bottom, pause_x + 5, button_y_top)
    else:
        MPL(pause_x - 7, button_y_bottom, pause_x + 7, (button_y_bottom + button_y_top)//2)
        MPL(pause_x + 7, (button_y_bottom + button_y_top)//2, pause_x - 7, button_y_top)

    # Exit
    glColor3f(1.0, 0.0, 0.0)
    MPL(exit_x - button_width//2, button_y_bottom, exit_x + button_width//2, button_y_top)
    MPL(exit_x + button_width//2, button_y_bottom, exit_x - button_width//2, button_y_top)

def update():
    global diamond_y, last_time, diamond_speed, score
    global diamond_x, diamond_color, game_over

    if game_over or paused:
        last_time = time.time()
        return

    current_time = time.time()
    delta_time = current_time - last_time
    last_time = current_time
    diamond_y -= diamond_speed * delta_time

    if check_collision():
        score += 1
        print(f"Score: {score}")
        reset_diamond()
        diamond_speed += 10  # increase speed after each catch
    elif diamond_y < 0:
        game_over = True
        catcher_color[0], catcher_color[1], catcher_color[2] = 1.0, 0.0, 0.0
        print(f"Game Over!\nFinal Score: {score}")

def check_collision():
    catcher_top = 30
    catcher_bottom = 10
    catcher_left = catcher_x + 10
    catcher_right = catcher_x + 90

    diamond_top = diamond_y + diamond_size
    diamond_bottom = diamond_y - diamond_size
    diamond_left = diamond_x - diamond_size
    diamond_right = diamond_x + diamond_size

    return not (catcher_right < diamond_left or
                catcher_left > diamond_right or
                catcher_top < diamond_bottom or
                catcher_bottom > diamond_top)

def reset_diamond():
    global diamond_x, diamond_y, diamond_color
    diamond_x = random.randint(100, 700)
    diamond_y = 600
    diamond_color = [random.uniform(0.4, 1.0) for _ in range(3)]

def keyPressed(key, x, y):
    global catcher_x
    if game_over or paused:
        return
    step = 20
    if key == GLUT_KEY_LEFT:
        catcher_x = max(catcher_x - step, 0)
    elif key == GLUT_KEY_RIGHT:
        catcher_x = min(catcher_x + step, window_width - catcher_width)

def mousePressed(button, state, x, y):
    global game_over, paused, score, diamond_speed, catcher_color
    if state != GLUT_DOWN:
        return
    y = window_height - y

    button_y_bottom = 550
    button_y_top = 590
    button_width = 20
    restart_x = window_width // 6
    pause_x = window_width // 2
    exit_x = window_width * 5 // 6

    def in_button_area(mx, my, cx):
        return (cx - button_width//2) <= mx <= (cx + button_width//2) and button_y_bottom <= my <= button_y_top

    if in_button_area(x, y, restart_x):
        score = 0
        reset_diamond()
        diamond_speed = 150
        game_over = False
        paused = False
        catcher_color = [1.0, 1.0, 1.0]
        print("Starting Over")
    elif in_button_area(x, y, pause_x):
        paused = not paused
    elif in_button_area(x, y, exit_x):
        print(f"Goodbye\nFinal Score: {score}")
        glutLeaveMainLoop()

def timer(value):
    update()
    glutPostRedisplay()
    glutTimerFunc(10, timer, 0)

def init():
    glClearColor(0.0, 0.0, 0.0, 1.0)
    gluOrtho2D(0, window_width, 0, window_height)

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
    glutInitWindowSize(window_width, window_height)
    glutInitWindowPosition(100, 100)
    glutCreateWindow(b"Catch the Diamonds - CSE 423 Midpoint Line Drawing Game")
    init()
    glutDisplayFunc(display)
    glutSpecialFunc(keyPressed)
    glutMouseFunc(mousePressed)
    glutTimerFunc(0, timer, 0)
    glutMainLoop()

if __name__ == '__main__':
    main()
