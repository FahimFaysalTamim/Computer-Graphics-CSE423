from OpenGL.GL import *
from OpenGL.GLUT import *
import random
import math

# ----------- Global Configuration -----------
WIDTH, HEIGHT = 800, 600
rain_slant = 0.0  # Controlled with arrow keys
sky_blend = 0.5   # 0.0 = night, 1.0 = day
sky_change_rate = 0.02
raindrops = []

# ----------- Raindrop Class -----------
class Drop:
    def __init__(self):
        self.reset()

    def reset(self):
        self.x = random.uniform(-1.0, 1.0)
        self.y = random.uniform(1.0, 1.3)
        self.speed = random.uniform(0.01, 0.03)
        self.len = random.uniform(0.04, 0.08)

    def move(self):
        self.x += rain_slant * 0.001
        self.y -= self.speed
        if self.y < -1.1:
            self.reset()

# ----------- Initialization -----------
def init_raindrops():
    global raindrops
    raindrops = [Drop() for _ in range(150)]

# ----------- Drawing Helpers -----------
def tri(x1, y1, x2, y2, x3, y3):
    glBegin(GL_TRIANGLES)
    glVertex2f(x1, y1)
    glVertex2f(x2, y2)
    glVertex2f(x3, y3)
    glEnd()

def rect(x1, y1, x2, y2):
    tri(x1, y1, x2, y1, x1, y2)
    tri(x2, y1, x2, y2, x1, y2)

def draw_line(x1, y1, x2, y2):
    glBegin(GL_LINES)
    glVertex2f(x1, y1)
    glVertex2f(x2, y2)
    glEnd()

def draw_point(x, y, sz=3.0):
    glPointSize(sz)
    glBegin(GL_POINTS)
    glVertex2f(x, y)
    glEnd()

# ----------- Scene Components -----------
def draw_background():
    sky = [0.0 + sky_blend * 0.5,
           0.0 + sky_blend * 0.6,
           0.2 + sky_blend * 0.6]
    glClearColor(*sky, 1.0)
    glClear(GL_COLOR_BUFFER_BIT)

def draw_ground():
    glColor3f(0.1 + sky_blend * 0.2, 0.5 + sky_blend * 0.4, 0.1)
    rect(-1.0, -1.0, 1.0, -0.2)

def draw_house():
    # 🧱 Wall
    glColor3f(1.0, 1.0, 1.0)
    rect(-0.4, -0.2, 0.4, 0.2)
    # 🔺 Roof
    glColor3f(1.0, 0.0, 1.0)
    tri(-0.45, 0.2, 0.45, 0.2, 0.0, 0.5)
    # 🚪 Door
    glColor3f(0.2, 0.3, 0.8)
    rect(-0.08, -0.2, 0.08, 0.1)
    # 🪟 Windows
    for wx in [-0.28, 0.16]:
        rect(wx, 0.02, wx + 0.1, 0.12)

def draw_trees():
    for tx in [-0.75, 0.7, -0.55, 0.55]:
        # Trunk
        glColor3f(0.4, 0.25, 0.1)
        rect(tx - 0.02, -0.2, tx + 0.02, 0.05)
        # Leaves
        glColor3f(0.1, 0.6, 0.1)
        tri(tx - 0.08, 0.05, tx + 0.08, 0.05, tx, 0.18)

def draw_rain():
    glColor3f(0.7, 0.8, 1.0)
    glLineWidth(1.5)
    glBegin(GL_LINES)
    for drop in raindrops:
        glVertex2f(drop.x, drop.y)
        glVertex2f(drop.x + rain_slant * 0.01, drop.y - drop.len)
    glEnd()

def draw_clouds():
    glColor3f(1.0, 1.0, 1.0)
    tri(-0.85, 0.7, -0.6, 0.7, -0.73, 0.8)
    tri(0.4, 0.8, 0.6, 0.8, 0.5, 0.9)

# ----------- Display + Animation -----------
def display():
    draw_background()
    draw_ground()
    draw_trees()
    draw_house()
    draw_clouds()
    draw_rain()
    glutSwapBuffers()

def timer(value):
    for drop in raindrops:
        drop.move()
    glutPostRedisplay()
    glutTimerFunc(16, timer, 0)  # ~60 FPS

# ----------- Controls -----------
def key_input(key, x, y):
    global sky_blend
    if key == b'd':
        sky_blend = min(1.0, sky_blend + sky_change_rate)
    elif key == b'n':
        sky_blend = max(0.0, sky_blend - sky_change_rate)

def special_input(key, x, y):
    global rain_slant
    if key == GLUT_KEY_LEFT:
        rain_slant -= 0.5
    elif key == GLUT_KEY_RIGHT:
        rain_slant += 0.5

def reshape(w, h):
    glViewport(0, 0, w, h)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(-1.0, 1.0, -1.0, 1.0, -1.0, 1.0)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

# ----------- Main Setup -----------
glutInit()
glutInitWindowSize(WIDTH, HEIGHT)
glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
glutCreateWindow(b"Rainfall House - Custom Animation")

init_raindrops()

glutDisplayFunc(display)
glutReshapeFunc(reshape)
glutKeyboardFunc(key_input)
glutSpecialFunc(special_input)
glutTimerFunc(0, timer, 0)

glutMainLoop()
