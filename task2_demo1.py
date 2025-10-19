from OpenGL.GL import *
from OpenGL.GLUT import *
import random
import time

# Window
win_w, win_h = 600, 600

# Point class
class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.dx = random.choice([-1, 1]) * 0.01
        self.dy = random.choice([-1, 1]) * 0.01
        self.color = [random.random(), random.random(), random.random()]
        self.visible = True  # for blinking

points = []
speed = 1.0
blinking = False
frozen = False
last_blink_time = time.time()

# Spawn point at mouse click (right)
def mouse(button, state, x, y):
    global blinking
    if frozen:
        return

    if button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        # Convert window coords to OpenGL coords
        opengl_x = (x / win_w) * 2 - 1
        opengl_y = -((y / win_h) * 2 - 1)
        points.append(Point(opengl_x, opengl_y))

    elif button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        blinking = not blinking

# Arrow keys to control speed
def special_keys(key, x, y):
    global speed
    if frozen:
        return
    if key == GLUT_KEY_UP:
        speed *= 1.2
    elif key == GLUT_KEY_DOWN:
        speed /= 1.2

# Spacebar to freeze/unfreeze
def keyboard(key, x, y):
    global frozen
    if key == b' ':
        frozen = not frozen

def draw_box():
    glColor3f(1, 1, 1)
    glBegin(GL_LINE_LOOP)
    glVertex2f(-1, -1)
    glVertex2f(1, -1)
    glVertex2f(1, 1)
    glVertex2f(-1, 1)
    glEnd()

def draw_points():
    for p in points:
        if not p.visible:
            continue
        glColor3f(*p.color)
        glPointSize(6)
        glBegin(GL_POINTS)
        glVertex2f(p.x, p.y)
        glEnd()

def update():
    global last_blink_time

    if frozen:
        glutPostRedisplay()
        return

    for p in points:
        # Move
        p.x += p.dx * speed
        p.y += p.dy * speed

        # Bounce off wall
        if p.x > 1 or p.x < -1:
            p.dx *= -1
        if p.y > 1 or p.y < -1:
            p.dy *= -1

    # Blinking logic
    if blinking:
        now = time.time()
        if now - last_blink_time >= 0.5:
            for p in points:
                p.visible = not p.visible
            last_blink_time = now
    else:
        for p in points:
            p.visible = True

    glutPostRedisplay()

def display():
    glClearColor(0, 0, 0, 1)
    glClear(GL_COLOR_BUFFER_BIT)

    draw_box()
    draw_points()

    glutSwapBuffers()

def reshape(w, h):
    global win_w, win_h
    win_w, win_h = w, h
    glViewport(0, 0, w, h)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(-1, 1, -1, 1, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

# GLUT setup
glutInit()
glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
glutInitWindowSize(win_w, win_h)
glutInitWindowPosition(100, 100)
glutCreateWindow(b"Task 2: Amazing Box")

glutDisplayFunc(display)
glutIdleFunc(update)
glutReshapeFunc(reshape)
glutKeyboardFunc(keyboard)
glutMouseFunc(mouse)
glutSpecialFunc(special_keys)

glutMainLoop()
