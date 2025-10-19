from OpenGL.GL import *
from OpenGL.GLUT import *
import random
import time
import math

# Window size
win_w, win_h = 600, 600

# Global state
points = []
speed = 1.0
blinking = False
frozen = False
last_blink_time = time.time()

# Ball class
class Ball:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.dx = random.choice([-1, 1]) * 0.01
        self.dy = random.choice([-1, 1]) * 0.01
        self.color = [random.random(), random.random(), random.random()]
        self.visible = True

    def move(self):
        self.x += self.dx * speed
        self.y += self.dy * speed

        if self.x >= 0.98 or self.x <= -0.98:
            self.dx *= -1
        if self.y >= 0.98 or self.y <= -0.98:
            self.dy *= -1

def draw_circle(x, y, r=0.017, segments=20):
    glBegin(GL_TRIANGLE_FAN)
    glVertex2f(x, y)
    for i in range(segments + 1):
        angle = 2 * math.pi * i / segments
        glVertex2f(x + r * math.cos(angle), y + r * math.sin(angle))
    glEnd()

def draw_box():
    glColor3f(1, 1, 1)
    glBegin(GL_LINE_LOOP)
    glVertex2f(-1, -1)
    glVertex2f(1, -1)
    glVertex2f(1, 1)
    glVertex2f(-1, 1)
    glEnd()

def draw_balls():
    for p in points:
        if p.visible:
            glColor3f(*p.color)
            draw_circle(p.x, p.y)

# Mouse input: left = toggle blink, right = add ball
def mouse(button, state, x, y):
    global blinking
    if frozen or state != GLUT_DOWN:
        return

    gl_x = (x / win_w) * 2 - 1
    gl_y = -((y / win_h) * 2 - 1)

    if button == GLUT_RIGHT_BUTTON:
        points.append(Ball(gl_x, gl_y))
    elif button == GLUT_LEFT_BUTTON:
        blinking = not blinking

# Arrow keys: up/down speed
def special_keys(key, x, y):
    global speed
    if frozen:
        return
    if key == GLUT_KEY_UP:
        speed *= 1.2
    elif key == GLUT_KEY_DOWN:
        speed /= 1.2

# Spacebar freezes all motion
def keyboard(key, x, y):
    global frozen
    if key == b' ':
        frozen = not frozen

# Display function
def display():
    glClearColor(0, 0, 0, 1)
    glClear(GL_COLOR_BUFFER_BIT)

    draw_box()
    draw_balls()

    glutSwapBuffers()

# Reshape function
def reshape(w, h):
    global win_w, win_h
    win_w, win_h = w, h
    glViewport(0, 0, w, h)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(-1, 1, -1, 1, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

# Idle function for continuous updates
def idle():
    global last_blink_time

    if not frozen:
        for p in points:
            p.move()

        if blinking:
            current_time = time.time()
            if current_time - last_blink_time >= 0.5:
                for p in points:
                    p.visible = not p.visible
                last_blink_time = current_time
        else:
            for p in points:
                p.visible = True

    glutPostRedisplay()


glutInit()
glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
glutInitWindowSize(win_w, win_h)
glutInitWindowPosition(100, 100)
glutCreateWindow(b"Amazing Bouncing Box Without glutTimerFunc")

glutDisplayFunc(display)
glutReshapeFunc(reshape)
glutMouseFunc(mouse)
glutKeyboardFunc(keyboard)
glutSpecialFunc(special_keys)
glutIdleFunc(idle)  

glutMainLoop()
