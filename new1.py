from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import time
import math

# Game state variables
game_state = "playing"  # "playing", "paused", "game_over"
score = 0
catcher_x = 400  # Center of screen horizontally
catcher_width = 80
diamond_x = 200
diamond_y = 450
diamond_size = 20
diamond_speed = 2.0
diamond_color = [1.0, 1.0, 0.0]  # Yellow initially
last_speed_increase = time.time()

# Screen dimensions
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

def draw_points(x, y):
    glPointSize(2)
    glBegin(GL_POINTS)
    glVertex2f(x, y)
    glEnd()

def iterate():
    glViewport(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(0.0, SCREEN_WIDTH, 0.0, SCREEN_HEIGHT, 0.0, 1.0)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

# Midpoint line drawing functions (from previous implementation)
def find_zone(x1, y1, x2, y2):
    dx = x2 - x1
    dy = y2 - y1
    
    if abs(dx) >= abs(dy):
        if dx > 0 and dy >= 0:      return 0
        elif dx < 0 and dy >= 0:    return 3
        elif dx < 0 and dy < 0:     return 4
        else:                       return 7
    else:
        if dx >= 0 and dy > 0:      return 1
        elif dx < 0 and dy > 0:     return 2
        elif dx < 0 and dy < 0:     return 5
        else:                       return 6

def convert_to_zone0(x, y, zone):
    if zone == 0:   return x, y
    elif zone == 1: return y, x
    elif zone == 2: return y, -x
    elif zone == 3: return -x, y
    elif zone == 4: return -x, -y
    elif zone == 5: return -y, -x
    elif zone == 6: return -y, x
    elif zone == 7: return x, -y

def convert_from_zone0(x, y, zone):
    if zone == 0:   return x, y
    elif zone == 1: return y, x
    elif zone == 2: return -y, x
    elif zone == 3: return -x, y
    elif zone == 4: return -x, -y
    elif zone == 5: return -y, -x
    elif zone == 6: return y, -x
    elif zone == 7: return x, -y

def midpoint_line_zone0(x1, y1, x2, y2):
    points = []
    dx = x2 - x1
    dy = y2 - y1
    d = 2 * dy - dx
    incE = 2 * dy
    incNE = 2 * (dy - dx)
    
    x, y = x1, y1
    
    while x <= x2:
        points.append((x, y))
        
        if d > 0:
            d += incNE
            y += 1
        else:
            d += incE
        x += 1
    
    return points

def draw_line(x1, y1, x2, y2):
    zone = find_zone(x1, y1, x2, y2)
    x1_z0, y1_z0 = convert_to_zone0(x1, y1, zone)
    x2_z0, y2_z0 = convert_to_zone0(x2, y2, zone)
    
    if x1_z0 > x2_z0:
        x1_z0, x2_z0 = x2_z0, x1_z0
        y1_z0, y2_z0 = y2_z0, y1_z0
    
    zone0_points = midpoint_line_zone0(x1_z0, y1_z0, x2_z0, y2_z0)
    
    for x_z0, y_z0 in zone0_points:
        orig_x, orig_y = convert_from_zone0(x_z0, y_z0, zone)
        draw_points(orig_x, orig_y)

# Game object drawing functions
def draw_diamond(x, y, size, color):
    glColor3f(color[0], color[1], color[2])
    # Diamond shape: 4 lines forming a diamond
    draw_line(x, y + size, x + size, y)      # Top-right
    draw_line(x + size, y, x, y - size)      # Right-bottom
    draw_line(x, y - size, x - size, y)      # Bottom-left
    draw_line(x - size, y, x, y + size)      # Left-top

def draw_catcher(x, y, width, is_game_over=False):
    if is_game_over:
        glColor3f(1.0, 0.0, 0.0)  # Red when game over
    else:
        glColor3f(1.0, 1.0, 1.0)  # White normally
    
    # Catcher shape: trapezoid (4 lines)
    half_width = width // 2
    height = 20
    bottom_width = width + 20
    
    # Top line
    draw_line(x - half_width, y + height, x + half_width, y + height)
    # Bottom line
    draw_line(x - bottom_width//2, y, x + bottom_width//2, y)
    # Left side
    draw_line(x - half_width, y + height, x - bottom_width//2, y)
    # Right side
    draw_line(x + half_width, y + height, x + bottom_width//2, y)

def draw_left_arrow(x, y, size):
    glColor3f(0.0, 0.8, 0.8)  # Bright teal
    # Left arrow: < shape
    draw_line(x + size, y + size//2, x, y)
    draw_line(x, y, x + size, y - size//2)
    draw_line(x + size, y + size//2, x + size, y - size//2)

def draw_pause_icon(x, y, size):
    glColor3f(1.0, 0.6, 0.0)  # Amber
    # Two parallel lines for pause
    line_width = size // 6
    draw_line(x - size//4, y + size//2, x - size//4, y - size//2)
    draw_line(x + size//4, y + size//2, x + size//4, y - size//2)
    # Make lines thicker by drawing multiple parallel lines
    for i in range(1, line_width):
        draw_line(x - size//4 + i, y + size//2, x - size//4 + i, y - size//2)
        draw_line(x + size//4 + i, y + size//2, x + size//4 + i, y - size//2)

def draw_play_icon(x, y, size):
    glColor3f(1.0, 0.6, 0.0)  # Amber
    # Triangle for play
    draw_line(x - size//2, y + size//2, x + size//2, y)
    draw_line(x + size//2, y, x - size//2, y - size//2)
    draw_line(x - size//2, y - size//2, x - size//2, y + size//2)

def draw_cross(x, y, size):
    glColor3f(1.0, 0.0, 0.0)  # Red
    # X shape
    draw_line(x - size//2, y + size//2, x + size//2, y - size//2)
    draw_line(x - size//2, y - size//2, x + size//2, y + size//2)

# Game logic functions
def spawn_new_diamond():
    global diamond_x, diamond_y, diamond_color
    diamond_x = random.randint(50, SCREEN_WIDTH - 50)
    diamond_y = SCREEN_HEIGHT - 50
    # Random bright colors
    colors = [
        [1.0, 1.0, 0.0],    # Yellow
        [0.0, 1.0, 1.0],    # Cyan
        [1.0, 0.0, 1.0],    # Magenta
        [1.0, 0.5, 0.0],    # Orange
        [0.5, 1.0, 0.0],    # Lime
        [1.0, 0.0, 0.5],    # Pink
        [0.0, 0.5, 1.0],    # Light blue
    ]
    diamond_color = random.choice(colors)

def check_collision():
    global diamond_x, diamond_y, catcher_x, catcher_width
    catcher_left = catcher_x - (catcher_width + 20) // 2
    catcher_right = catcher_x + (catcher_width + 20) // 2
    catcher_top = 40  # Catcher height
    
    # Check if diamond is at catcher level and within catcher bounds
    if (diamond_y - diamond_size <= catcher_top and 
        diamond_x >= catcher_left and 
        diamond_x <= catcher_right):
        return True
    return False

def update_game():
    global diamond_y, diamond_speed, score, game_state, last_speed_increase
    
    if game_state == "playing":
        # Move diamond down
        diamond_y -= diamond_speed
        
        # Check collision
        if check_collision():
            score += 1
            print(f"Score: {score}")
            spawn_new_diamond()
        
        # Check if diamond missed
        elif diamond_y < 0:
            game_state = "game_over"
            print(f"Game Over! Final Score: {score}")
        
        # Increase speed gradually
        current_time = time.time()
        if current_time - last_speed_increase > 5:  # Every 5 seconds
            diamond_speed += 0.3
            last_speed_increase = current_time

def restart_game():
    global score, diamond_speed, game_state, catcher_x, last_speed_increase
    score = 0
    diamond_speed = 2.0
    game_state = "playing"
    catcher_x = SCREEN_WIDTH // 2
    last_speed_increase = time.time()
    spawn_new_diamond()
    print("Starting Over")

def mouse_click(button, state, x, y):
    global game_state
    
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        # Convert screen coordinates
        gl_y = SCREEN_HEIGHT - y
        
        # Check button clicks
        # Left arrow button (restart)
        if 50 <= x <= 100 and SCREEN_HEIGHT - 80 <= gl_y <= SCREEN_HEIGHT - 30:
            restart_game()
        
        # Pause/Play button
        elif SCREEN_WIDTH//2 - 25 <= x <= SCREEN_WIDTH//2 + 25 and SCREEN_HEIGHT - 80 <= gl_y <= SCREEN_HEIGHT - 30:
            if game_state == "playing":
                game_state = "paused"
            elif game_state == "paused":
                game_state = "playing"
        
        # Exit button
        elif SCREEN_WIDTH - 100 <= x <= SCREEN_WIDTH - 50 and SCREEN_HEIGHT - 80 <= gl_y <= SCREEN_HEIGHT - 30:
            print(f"Goodbye! Final Score: {score}")
            glutLeaveMainLoop()

def keyboard_input(key, x, y):
    global catcher_x, game_state
    
    if game_state == "playing":
        if key == GLUT_KEY_LEFT:
            catcher_x = max(catcher_width//2 + 10, catcher_x - 15)
        elif key == GLUT_KEY_RIGHT:
            catcher_x = min(SCREEN_WIDTH - catcher_width//2 - 10, catcher_x + 15)

def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    iterate()
    
    # Draw game area border
    glColor3f(0.3, 0.3, 0.3)
    draw_line(10, 10, SCREEN_WIDTH-10, 10)
    draw_line(10, 10, 10, SCREEN_HEIGHT-100)
    draw_line(SCREEN_WIDTH-10, 10, SCREEN_WIDTH-10, SCREEN_HEIGHT-100)
    draw_line(10, SCREEN_HEIGHT-100, SCREEN_WIDTH-10, SCREEN_HEIGHT-100)
    
    # Draw buttons
    draw_left_arrow(75, SCREEN_HEIGHT - 55, 30)
    
    if game_state == "paused":
        draw_play_icon(SCREEN_WIDTH//2, SCREEN_HEIGHT - 55, 30)
    else:
        draw_pause_icon(SCREEN_WIDTH//2, SCREEN_HEIGHT - 55, 30)
    
    draw_cross(SCREEN_WIDTH - 75, SCREEN_HEIGHT - 55, 30)
    
    # Draw game objects only if not game over
    if game_state != "game_over":
        draw_diamond(diamond_x, diamond_y, diamond_size, diamond_color)
    
    # Draw catcher
    draw_catcher(catcher_x, 20, catcher_width, game_state == "game_over")
    
    glutSwapBuffers()

def timer(value):
    if game_state == "playing":
        update_game()
    glutPostRedisplay()
    glutTimerFunc(16, timer, 0)  # ~60 FPS

# Initialize game
glutInit()
glutInitDisplayMode(GLUT_RGBA | GLUT_DOUBLE)
glutInitWindowSize(SCREEN_WIDTH, SCREEN_HEIGHT)
glutInitWindowPosition(100, 100)
wind = glutCreateWindow(b"Catch the Diamonds!")

# Set up callbacks
glutDisplayFunc(showScreen)
glutMouseFunc(mouse_click)
glutSpecialFunc(keyboard_input)
glutTimerFunc(16, timer, 0)

# Initialize game state
spawn_new_diamond()
glClearColor(0.0, 0.0, 0.0, 1.0)  # Black background

glutMainLoop()