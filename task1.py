from OpenGL.GL import *
from OpenGL.GLUT import *
import random
import math

#  Task1:
window_width, window_height = 800, 600
rain_drops = []
rain_direction = 0
day_night_factor = 0.0
transition_speed = 0.02
background_color = [0.0, 0.0, 0.2]

# ------------ Rain Drop Class ------------
class RainDrop:
    def __init__(self):
        self.x = random.uniform(-1.0, 1.0)
        self.y = random.uniform(1.0, 1.2)
        self.speed = random.uniform(0.015, 0.035)
        self.length = random.uniform(0.03, 0.08)

    def update(self):
        self.y -= self.speed
        self.x += rain_direction * 0.0005
        if self.y < -1.2:
            self.y = random.uniform(1.0, 1.2)
            self.x = random.uniform(-1.0, 1.0)

# Initialize list of raindrops
def init_rain():
    global rain_drops
    rain_drops = [RainDrop() for _ in range(150)]

# ------------ Drawing Helper Functions ------------
def draw_triangle(x1, y1, x2, y2, x3, y3):
    glBegin(GL_TRIANGLES)
    glVertex2f(x1, y1)
    glVertex2f(x2, y2)
    glVertex2f(x3, y3)
    glEnd()

def draw_line(x1, y1, x2, y2):
    glBegin(GL_LINES)
    glVertex2f(x1, y1)
    glVertex2f(x2, y2)
    glEnd()

def draw_point(x, y, size=2.0):
    glPointSize(size)
    glBegin(GL_POINTS)
    glVertex2f(x, y)
    glEnd()

def draw_filled_rectangle(x1, y1, x2, y2): # Using 2 triangles to make rectangle for house, window & chimney.
    draw_triangle(x1, y1, x2, y1, x1, y2)
    draw_triangle(x2, y1, x2, y2, x1, y2)

def draw_rectangle_outline(x1, y1, x2, y2):
    draw_line(x1, y1, x2, y1)
    draw_line(x2, y1, x2, y2)
    draw_line(x2, y2, x1, y2)
    draw_line(x1, y2, x1, y1)

# ------------ Scene Elements ------------
def draw_ground():
    if day_night_factor > 0.5:
        glColor3f(0.2, 0.7, 0.2)
    else:
        glColor3f(0.1, 0.4, 0.1)
    draw_filled_rectangle(-1.0, -1.0, 1.0, -0.2)

def draw_house():
    brightness = 0.3 + day_night_factor * 0.4
    glColor3f(brightness, brightness * 0.8, brightness * 0.6)
    draw_filled_rectangle(-0.4, -0.2, 0.4, 0.2)
    glColor3f(brightness * 0.8, brightness * 0.4, brightness * 0.4)
    draw_triangle(-0.5, 0.2, 0.5, 0.2, 0.0, 0.5)

    # Door with knob
    glColor3f(0.12, 0.05, 0.02)
    draw_filled_rectangle(-0.1, -0.2, 0.1, 0.1)
    draw_rectangle_outline(-0.1, -0.2, 0.1, 0.1)
    glColor3f(1.0, 1.0, 0.0)
    draw_point(0.085, -0.05, size=5.0)

    # Windows
    glColor3f(0.8, 0.8, 0.7)
    draw_filled_rectangle(-0.3, 0.0, -0.2, 0.1)
    draw_filled_rectangle(0.2, 0.0, 0.3, 0.1)
    glColor3f(0.1, 0.1, 0.1)
    draw_rectangle_outline(-0.3, 0.0, -0.2, 0.1)
    draw_line(-0.25, 0.0, -0.25, 0.1)
    draw_line(-0.3, 0.05, -0.2, 0.05)
    draw_rectangle_outline(0.2, 0.0, 0.3, 0.1)
    draw_line(0.25, 0.0, 0.25, 0.1)
    draw_line(0.2, 0.05, 0.3, 0.05)

    # Chimney
    glColor3f(0.3, 0.2, 0.1)
    draw_filled_rectangle(0.20, 0.35, 0.30, 0.52)
    draw_rectangle_outline(0.20, 0.35, 0.30, 0.52)

def draw_rain():
    glColor3f(0.7, 0.8, 0.9)
    for drop in rain_drops:
        offset = rain_direction * 0.008
        draw_line(drop.x, drop.y, drop.x + offset, drop.y - drop.length)

def draw_sun_moon():
    center_x, center_y = 0.6, 0.6
    if day_night_factor > 0.5:
        glColor3f(1.0, 1.0, 0.2)
        for i in range(8):
            angle = i * math.pi / 4
            x1 = center_x + 0.12 * math.cos(angle)
            y1 = center_y + 0.12 * math.sin(angle)
            x2 = center_x + 0.18 * math.cos(angle)
            y2 = center_y + 0.18 * math.sin(angle)
            draw_line(x1, y1, x2, y2)
        glColor3f(1.0, 0.9, 0.2)
    else:
        glColor3f(0.9, 0.9, 0.7)

    radius = 0.08
    segments = 12
    for i in range(segments):
        angle1 = i * 2 * math.pi / segments
        angle2 = (i + 1) * 2 * math.pi / segments
        x1 = center_x + radius * math.cos(angle1)
        y1 = center_y + radius * math.sin(angle1)
        x2 = center_x + radius * math.cos(angle2)
        y2 = center_y + radius * math.sin(angle2)
        draw_triangle(center_x, center_y, x1, y1, x2, y2)

def draw_clouds():
    if day_night_factor > 0.3:
        glColor3f(1.0, 1.0, 1.0)
        draw_triangle(-0.8, 0.7, -0.6, 0.7, -0.7, 0.8)
        draw_triangle(-0.75, 0.7, -0.65, 0.7, -0.7, 0.75)
        draw_triangle(-0.7, 0.75, -0.6, 0.75, -0.65, 0.8)
        draw_triangle(0.4, 0.8, 0.6, 0.8, 0.5, 0.9)
        draw_triangle(0.45, 0.8, 0.55, 0.8, 0.5, 0.85)

def draw_trees():
    trunk = [0.4, 0.2, 0.1] if day_night_factor > 0.5 else [0.2, 0.1, 0.05]
    leaves = [0.2, 0.6, 0.2] if day_night_factor > 0.5 else [0.1, 0.3, 0.1]

    # Left Tree
    glColor3f(*trunk)
    draw_filled_rectangle(-0.85, -0.2, -0.8, 0.0)
    draw_rectangle_outline(-0.85, -0.2, -0.8, 0.0)
    glColor3f(*leaves)
    draw_triangle(-0.95, 0.0, -0.7, 0.0, -0.825, 0.15)
    draw_triangle(-0.9, 0.1, -0.75, 0.1, -0.825, 0.25)

    # Right Tree
    glColor3f(*trunk)
    draw_filled_rectangle(0.75, -0.2, 0.8, 0.0)
    draw_rectangle_outline(0.75, -0.2, 0.8, 0.0)
    glColor3f(*leaves)
    draw_triangle(0.7, 0.0, 0.85, 0.0, 0.775, 0.15)
    draw_triangle(0.72, 0.1, 0.82, 0.1, 0.775, 0.25)

def display():
    current_bg = [
        background_color[0] * (1 - day_night_factor) + 0.5 * day_night_factor,
        background_color[1] * (1 - day_night_factor) + 0.7 * day_night_factor,
        background_color[2] * (1 - day_night_factor) + 0.9 * day_night_factor
    ]
    glClearColor(*current_bg, 1.0)
    glClear(GL_COLOR_BUFFER_BIT)

    draw_ground()
    draw_trees()
    draw_clouds()
    draw_house()
    draw_rain()
    draw_sun_moon()

    glutSwapBuffers()

def idle():
    for drop in rain_drops:
        drop.update()
    glutPostRedisplay()

def keyboard(key, x, y):
    global day_night_factor
    if key == b'n':
        day_night_factor = max(0.0, day_night_factor - transition_speed * 5)
    elif key == b'd':
        day_night_factor = min(1.0, day_night_factor + transition_speed * 5)

def special_keys(key, x, y):
    global rain_direction
    if key == GLUT_KEY_LEFT:
        rain_direction -= 1.0
    elif key == GLUT_KEY_RIGHT:
        rain_direction += 1.0

def reshape(width, height):
    global window_width, window_height
    window_width, window_height = width, height
    glViewport(0, 0, width, height)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(-1.0, 1.0, -1.0, 1.0, -1.0, 1.0)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

def keyboard_listen(key, x, y):
    keyboard(key, x, y)

def specialKeyListener(key, x, y):
    special_keys(key, x, y)

def animate():
    idle()

# === GLUT Setup ===
glutInit()
glutInitDisplayMode(GLUT_RGBA | GLUT_DOUBLE)
glutInitWindowSize(window_width, window_height)
glutInitWindowPosition(100, 100)
wind = glutCreateWindow(b"Task 1: Building a House in Rainfall")

glEnable(GL_POINT_SMOOTH)
glEnable(GL_LINE_SMOOTH)
init_rain()
glutDisplayFunc(display)
glutReshapeFunc(reshape)
glutKeyboardFunc(keyboard_listen)
glutSpecialFunc(specialKeyListener)
glutIdleFunc(animate)
glutMainLoop()


