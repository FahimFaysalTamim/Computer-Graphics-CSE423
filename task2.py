from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import time

W_Width, W_Height = 500, 500

dots = []
velocity = 0.5  # speed of movement
dot_blink = False
freeze = False

box_left, box_right = -200, 200
box_bottom, box_top = -200, 200

class Dot:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.color = [random.random(), random.random(), random.random()]
        # Random direction with velocity
        self.newx = random.choice([-1, 1]) * velocity
        self.newy = random.choice([-1, 1]) * velocity

def convert_coordinate(x, y):
    # Convert screen coordinate to OpenGL coordinate system centered at (0,0)
    a = x - (W_Width / 2)
    b = (W_Height / 2) - y
    return a, b

def specialKeyListener(key, x, y):
    global velocity
    if freeze:
        return

    if key == GLUT_KEY_UP:
        velocity *= 2
    elif key == GLUT_KEY_DOWN:
        velocity /= 2
        if velocity < 0.05:
            velocity = 0.05

    # Update all dots velocities to new velocity with direction preserved
    for dot in dots:
        dot.newx = velocity if dot.newx > 0 else -velocity
        dot.newy = velocity if dot.newy > 0 else -velocity

    glutPostRedisplay()

def mouseListener(button, state, x, y):
    global dot_blink

    if state == GLUT_DOWN:
        c_x, c_y = convert_coordinate(x, y)
        # Only spawn dots inside the box
        if box_left < c_x < box_right and box_bottom < c_y < box_top:
            if button == GLUT_RIGHT_BUTTON:
                dots.append(Dot(c_x, c_y))
            elif button == GLUT_LEFT_BUTTON:
                dot_blink = not dot_blink
    glutPostRedisplay()

def keyboardListener(key, x, y):
    global freeze
    if key == b' ':
        freeze = not freeze
        print("Freeze toggled:", freeze)
    glutPostRedisplay()

def draw_dot():
    global dot_blink
    glPointSize(6)
    glBegin(GL_POINTS)
    current_time = time.time()
    blink_on = True
    if dot_blink:
        # Blink toggle every 0.5 seconds
        blink_on = int(current_time * 2) % 2 == 0

    for dot in dots:
        if not dot_blink or (dot_blink and blink_on):
            glColor3f(dot.color[0], dot.color[1], dot.color[2])
            glVertex2f(dot.x, dot.y)
    glEnd()

def draw_box():
    glColor3f(1, 1, 1)
    glLineWidth(2)
    glBegin(GL_LINE_LOOP)
    glVertex2f(box_left, box_bottom)
    glVertex2f(box_right, box_bottom)
    glVertex2f(box_right, box_top)
    glVertex2f(box_left, box_top)
    glEnd()

def animate():
    if freeze:
        glutPostRedisplay()
        return

    for dot in dots:
        dot.x += dot.newx
        dot.y += dot.newy

        # Bounce off walls
        if dot.x > box_right:
            dot.x = box_right
            dot.newx *= -1
        elif dot.x < box_left:
            dot.x = box_left
            dot.newx *= -1

        if dot.y > box_top:
            dot.y = box_top
            dot.newy *= -1
        elif dot.y < box_bottom:
            dot.y = box_bottom
            dot.newy *= -1

    glutPostRedisplay()

def display():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glClearColor(0, 0, 0, 1)

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    gluLookAt(0, 0, 300, 0, 0, 0, 0, 1, 0)

    draw_box()
    draw_dot()

    glutSwapBuffers()

def init():
    glClearColor(0, 0, 0, 1)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(100, 1, 1.0, 1000.0)

glutInit()
glutInitWindowSize(W_Width, W_Height)
glutInitWindowPosition(100, 100)
glutInitDisplayMode(GLUT_DEPTH | GLUT_DOUBLE | GLUT_RGB)
glutCreateWindow(b"CSE423 Task 2: Building the Amazing Box")

init()
glutDisplayFunc(display)
glutIdleFunc(animate)
glutKeyboardFunc(keyboardListener)
glutSpecialFunc(specialKeyListener)
glutMouseFunc(mouseListener)
glutMainLoop()