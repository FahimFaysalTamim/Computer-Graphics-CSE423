from OpenGL.GL import *
from OpenGL.GLUT import *
import random
import math

# Window size
width, height = 800, 600
rain_list = []
slant = 0.0
day_level = 0.5  # 0.0 = night, 1.0 = day
brightness_step = 0.02

# Drop class
class Rain:
    def __init__(self):
        self.reset()

    def reset(self):
        self.x = random.uniform(-1, 1)
        self.y = random.uniform(1.0, 1.2)
        self.speed = random.uniform(0.01, 0.03)
        self.length = random.uniform(0.05, 0.08)

    def update(self):
        self.x += slant * 0.001
        self.y -= self.speed
        if self.y < -1.1:
            self.reset()

# Initialize rain
def setup_rain():
    global rain_list
    rain_list = [Rain() for _ in range(150)]

# Basic shapes
def triangle(x1, y1, x2, y2, x3, y3):
    glBegin(GL_TRIANGLES)
    glVertex2f(x1, y1)
    glVertex2f(x2, y2)
    glVertex2f(x3, y3)
    glEnd()

def rectangle(x1, y1, x2, y2):
    triangle(x1, y1, x2, y1, x1, y2)
    triangle(x2, y1, x2, y2, x1, y2)

def outline(x1, y1, x2, y2):
    glBegin(GL_LINES)
    glVertex2f(x1, y1); glVertex2f(x2, y1)
    glVertex2f(x2, y1); glVertex2f(x2, y2)
    glVertex2f(x2, y2); glVertex2f(x1, y2)
    glVertex2f(x1, y2); glVertex2f(x1, y1)
    glEnd()

def line(x1, y1, x2, y2):
    glBegin(GL_LINES)
    glVertex2f(x1, y1)
    glVertex2f(x2, y2)
    glEnd()

# Draw parts
def draw_grass():
    glColor3f(0.5,0.4,0.1)
    rectangle(-1, -1, 1, -0.2)

def draw_house():
    #  Walls
    glColor3f(1.0, 1.0, 1.0)
    rectangle(-0.4, -0.2, 0.4, 0.2)
    #  Roof
    glColor3f(0.38, 0.25, 0.32)
    triangle(-0.5, 0.2, 0.5, 0.2, 0.0, 0.5)

    #  Door (with knob)
    glColor3f(0.1, 0.2, 0.8)
    rectangle(-0.1, -0.2, 0.1, 0.1)
    glColor3f(1.0, 1.0, 0.0)
    glPointSize(5)
    glBegin(GL_POINTS)
    glVertex2f(0.08, -0.05)
    glEnd()
    glColor3f(0.0, 0.0, 0.0)
    outline(-0.1, -0.2, 0.1, 0.1)

    #  Windows
    for wx in [-0.3, 0.2]:
        glColor3f(0.1, 0.2, 0.8)
        rectangle(wx, 0.0, wx + 0.1, 0.1)
        glColor3f(0.0, 0.0, 0.0)
        outline(wx, 0.0, wx + 0.1, 0.1)
        line(wx + 0.05, 0.0, wx + 0.05, 0.1)
        line(wx, 0.05, wx + 0.1, 0.05)

def draw_tree(x):
    # Trunk
    glColor3f(0.4, 0.25, 0.1)
    rectangle(x - 0.02, -0.2, x + 0.02, 0.05)
    # Leaves
    glColor3f(0.0, 0.5, 0.0)
    triangle(x - 0.08, 0.05, x + 0.08, 0.05, x, 0.2)
    triangle(x - 0.07, 0.1, x + 0.07, 0.1, x, 0.25)

def draw_clouds():
    glColor3f(1.0, 1.0, 1.0)
    triangle(-0.8, 0.7, -0.6, 0.7, -0.7, 0.8)
    triangle(0.4, 0.8, 0.6, 0.8, 0.5, 0.9)

def draw_rain():
    glColor3f(0.7, 0.8, 1.0)
    glBegin(GL_LINES)
    for drop in rain_list:
        glVertex2f(drop.x, drop.y)
        glVertex2f(drop.x + slant * 0.01, drop.y - drop.length)
    glEnd()

# Main render
def render():
    bg = [
        0.0 + 0.5 * day_level,
        0.0 + 0.7 * day_level,
        0.2 + 0.6 * day_level
    ]
    glClearColor(*bg, 1.0)
    glClear(GL_COLOR_BUFFER_BIT)

    draw_grass()
    draw_tree(-0.75)
    draw_tree(0.75)
    draw_tree(-0.5)
    draw_tree(0.5)
    draw_clouds()
    draw_house()
    draw_rain()

    glutSwapBuffers()

def update():
    for drop in rain_list:
        drop.update()
    glutPostRedisplay()

def key_handler(key, x, y):
    global day_level
    if key == b'd':
        day_level = min(1.0, day_level + brightness_step)
    elif key == b'n':
        day_level = max(0.0, day_level - brightness_step)

def arrow_keys(key, x, y):
    global slant
    if key == GLUT_KEY_LEFT:
        slant -= 1
    elif key == GLUT_KEY_RIGHT:
        slant += 1

def reshape(w, h):
    glViewport(0, 0, w, h)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(-1, 1, -1, 1, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

# GLUT Setup
glutInit()
glutInitWindowSize(width, height)
glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
glutCreateWindow(b"Basic Rainy House")

setup_rain()
glutDisplayFunc(render)
glutIdleFunc(update)
glutReshapeFunc(reshape)
glutKeyboardFunc(key_handler)
glutSpecialFunc(arrow_keys)

glutMainLoop()
