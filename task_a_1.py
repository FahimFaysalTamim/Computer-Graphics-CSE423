from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random

# Window and simulation settings
W, H = 500, 500
rain_speed = 4
rain_dx = 0  # slope control
rain_count = 100
rain = []  # list of raindrops [x, y]
bg_brightness = 0.1  # 0.1 (night) to 1.0 (day)
brightening = 0  # 1 = going day, -1 = going night, 0 = stay

# Initialize rain drops
def init_rain():
    global rain
    rain = []
    for _ in range(rain_count):
        x = random.randint(-250, 250)
        y = random.randint(0, 500)
        rain.append([x, y])

# Draw house using only GL_TRIANGLES
def draw_house():
    # 🟫 Walls - made from 2 triangles
    glColor3f(0.8, 0.4, 0.2)
    glBegin(GL_TRIANGLES)
    glVertex2f(-100, -150)
    glVertex2f(100, -150)
    glVertex2f(100, 0)

    glVertex2f(-100, -150)
    glVertex2f(100, 0)
    glVertex2f(-100, 0)
    glEnd()

    # 🔺 Roof
    glColor3f(0.6, 0.2, 0.1)
    glBegin(GL_TRIANGLES)
    glVertex2f(-110, 0)
    glVertex2f(0, 100)
    glVertex2f(110, 0)
    glEnd()

    # 🚪 Door - 2 triangles
    glColor3f(0.3, 0.2, 0.1)
    glBegin(GL_TRIANGLES)
    glVertex2f(-30, -150)
    glVertex2f(30, -150)
    glVertex2f(30, -60)

    glVertex2f(-30, -150)
    glVertex2f(30, -60)
    glVertex2f(-30, -60)
    glEnd()

# Draw falling rain
def draw_rain():
    glColor3f(0.4, 0.6, 1.0)
    glPointSize(3)
    glBegin(GL_POINTS)
    for x, y in rain:
        glVertex2f(x, y)
    glEnd()

# Animate rain movement and brightness change
def animate():
    global rain
    for i in range(len(rain)):
        rain[i][0] += rain_dx
        rain[i][1] -= rain_speed
        if rain[i][1] < -250:
            rain[i][0] = random.randint(-250, 250)
            rain[i][1] = random.randint(250, 500)

    update_brightness()
    glutPostRedisplay()

# Gradually adjust background brightness
def update_brightness():
    global bg_brightness, brightening
    if brightening == 1 and bg_brightness < 1.0:
        bg_brightness += 0.01
    elif brightening == -1 and bg_brightness > 0.1:
        bg_brightness -= 0.01

# ← → arrow keys to bend rain
def special_keys(key, x, y):
    global rain_dx
    if key == GLUT_KEY_LEFT:
        rain_dx -= 0.2
    elif key == GLUT_KEY_RIGHT:
        rain_dx += 0.2
    glutPostRedisplay()

# 'd' and 'n' to simulate day and night
def keyboard(key, x, y):
    global brightening
    if key == b'n':
        brightening = -1
    elif key == b'd':
        brightening = 1

# Draw everything
def display():
    glClearColor(bg_brightness, bg_brightness, bg_brightness, 1)
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    draw_house()
    draw_rain()

    glutSwapBuffers()

# OpenGL setup
def init():
    glClearColor(0, 0, 0, 0)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(-250, 250, -250, 250)

# GLUT main
glutInit()
glutInitWindowSize(W, H)
glutInitWindowPosition(100, 100)
glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
glutCreateWindow(b"Rainy House - CSE423 Assignment")

init()
init_rain()

glutDisplayFunc(display)
glutIdleFunc(animate)
glutKeyboardFunc(keyboard)
glutSpecialFunc(special_keys)

glutMainLoop()
