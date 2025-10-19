from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random

# Window and environment setup
W, H = 500, 500
rain_speed = 4
rain_dx = 0           # horizontal slope of raindrops
rain_count = 100
rain = []             # List of raindrops [x, y]
bg_brightness = 0.1   # Background brightness (0.1 = night, 1.0 = day)
brightening = 0       # 1 = getting brighter, -1 = getting darker

# Initialize raindrop positions
def init_rain():
    global rain
    rain = []
    for _ in range(rain_count):
        x = random.randint(-250, 250)
        y = random.randint(0, 500)
        rain.append([x, y])

# Draw house using GL_TRIANGLES only
def draw_house():
    # Walls (2 triangles)
    glColor3f(0.8, 0.4, 0.2)
    glBegin(GL_TRIANGLES)
    glVertex2f(-100, -150)
    glVertex2f(100, -150)
    glVertex2f(100, 0)

    glVertex2f(-100, -150)
    glVertex2f(100, 0)
    glVertex2f(-100, 0)
    glEnd()

    # Roof (triangle)
    glColor3f(0.6, 0.2, 0.1)
    glBegin(GL_TRIANGLES)
    glVertex2f(-110, 0)
    glVertex2f(0, 100)
    glVertex2f(110, 0)
    glEnd()

    # Door (2 triangles)
    glColor3f(0.3, 0.2, 0.1)
    glBegin(GL_TRIANGLES)
    glVertex2f(-30, -150)
    glVertex2f(30, -150)
    glVertex2f(30, -60)

    glVertex2f(-30, -150)
    glVertex2f(30, -60)
    glVertex2f(-30, -60)
    glEnd()

    # Left Window (2 triangles)
    glColor3f(0.1, 0.3, 0.7)  # blue glass
    glBegin(GL_TRIANGLES)
    glVertex2f(-80, -60)
    glVertex2f(-40, -60)
    glVertex2f(-40, -30)

    glVertex2f(-80, -60)
    glVertex2f(-40, -30)
    glVertex2f(-80, -30)
    glEnd()

    # Right Window (2 triangles)
    glColor3f(0.1, 0.3, 0.7)
    glBegin(GL_TRIANGLES)
    glVertex2f(40, -60)
    glVertex2f(80, -60)
    glVertex2f(80, -30)

    glVertex2f(40, -60)
    glVertex2f(80, -30)
    glVertex2f(40, -30)
    glEnd()

# Draw a single tree at (x_pos, y_pos)
def draw_tree(x_pos, y_pos):
    # Tree trunk (brown rectangle made of 2 triangles)
    trunk_width = 15
    trunk_height = 30
    glColor3f(0.4, 0.2, 0.0)
    glBegin(GL_TRIANGLES)
    glVertex2f(x_pos - trunk_width/2, y_pos)
    glVertex2f(x_pos + trunk_width/2, y_pos)
    glVertex2f(x_pos + trunk_width/2, y_pos + trunk_height)

    glVertex2f(x_pos - trunk_width/2, y_pos)
    glVertex2f(x_pos + trunk_width/2, y_pos + trunk_height)
    glVertex2f(x_pos - trunk_width/2, y_pos + trunk_height)
    glEnd()

    # Tree foliage (green triangle)
    foliage_height = 50
    foliage_width = 50
    glColor3f(0.0, 0.6, 0.0)
    glBegin(GL_TRIANGLES)
    glVertex2f(x_pos, y_pos + trunk_height + foliage_height)
    glVertex2f(x_pos - foliage_width/2, y_pos + trunk_height)
    glVertex2f(x_pos + foliage_width/2, y_pos + trunk_height)
    glEnd()

# Draw grass field at the bottom (full width)
def draw_grass():
    glColor3f(0.2, 0.8, 0.2)
    glBegin(GL_TRIANGLES)
    glVertex2f(-250, -250)
    glVertex2f(250, -250)
    glVertex2f(250, -150)

    glVertex2f(-250, -250)
    glVertex2f(250, -150)
    glVertex2f(-250, -150)
    glEnd()

# Draw vertical rain lines using GL_LINES
def draw_rain():
    glColor3f(0.4, 0.6, 1.0)
    glLineWidth(1)
    glBegin(GL_LINES)
    for x, y in rain:
        glVertex2f(x, y)
        glVertex2f(x, y - 10)  # vertical line
    glEnd()

# Animation loop: update rain and background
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

# Smooth background brightness change
def update_brightness():
    global bg_brightness, brightening
    if brightening == 1 and bg_brightness < 1.0:
        bg_brightness += 0.01
    elif brightening == -1 and bg_brightness > 0.1:
        bg_brightness -= 0.01

# Handle special keys (← and →)
def special_keys(key, x, y):
    global rain_dx
    if key == GLUT_KEY_LEFT:
        rain_dx -= 0.2
    elif key == GLUT_KEY_RIGHT:
        rain_dx += 0.2
    glutPostRedisplay()

# Handle normal keyboard input ('d' and 'n')
def keyboard(key, x, y):
    global brightening
    if key == b'n':  # Night
        brightening = -1
    elif key == b'd':  # Day
        brightening = 1

# Main display function
def display():
    glClearColor(bg_brightness, bg_brightness, bg_brightness, 1)
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    draw_grass()  # grass ground

    # Draw trees behind the house
    draw_tree(-150, -150)
    draw_tree(150, -150)
    draw_tree(0, -130)

    draw_house()  # house with door and windows

    draw_rain()   # rain falling

    glutSwapBuffers()

# OpenGL initialization
def init():
    glClearColor(0, 0, 0, 0)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(-250, 250, -250, 250)

# Start the program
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
