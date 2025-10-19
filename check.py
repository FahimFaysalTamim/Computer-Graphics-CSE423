from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *

def draw_points(x, y):
    glPointSize(2)  # Smaller point size for line drawing
    glBegin(GL_POINTS)
    glVertex2f(x, y)
    glEnd()

def iterate():
    glViewport(0, 0, 500, 500)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(0.0, 500, 0.0, 500, 0.0, 1.0)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

# Zone detection function
def find_zone(x1, y1, x2, y2):
    dx = x2 - x1
    dy = y2 - y1
    
    if abs(dx) >= abs(dy):  # |slope| <= 1
        if dx > 0 and dy >= 0:      return 0  # Zone 0
        elif dx < 0 and dy >= 0:    return 3  # Zone 3
        elif dx < 0 and dy < 0:     return 4  # Zone 4
        else:                       return 7  # Zone 7
    else:  # |slope| > 1
        if dx >= 0 and dy > 0:      return 1  # Zone 1
        elif dx < 0 and dy > 0:     return 2  # Zone 2
        elif dx < 0 and dy < 0:     return 5  # Zone 5
        else:                       return 6  # Zone 6

# Convert any zone point to Zone 0
def convert_to_zone0(x, y, zone):
    if zone == 0:   return x, y
    elif zone == 1: return y, x
    elif zone == 2: return y, -x
    elif zone == 3: return -x, y
    elif zone == 4: return -x, -y
    elif zone == 5: return -y, -x
    elif zone == 6: return -y, x
    elif zone == 7: return x, -y

# Convert Zone 0 point back to original zone
def convert_from_zone0(x, y, zone):
    if zone == 0:   return x, y
    elif zone == 1: return y, x
    elif zone == 2: return -y, x
    elif zone == 3: return -x, y
    elif zone == 4: return -x, -y
    elif zone == 5: return -y, -x
    elif zone == 6: return y, -x
    elif zone == 7: return x, -y

# Midpoint line drawing algorithm for Zone 0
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

# Main line drawing function using eight-way symmetry
def draw_line(x1, y1, x2, y2):
    # Step 1: Find zone
    zone = find_zone(x1, y1, x2, y2)
    
    # Step 2: Convert endpoints to Zone 0
    x1_z0, y1_z0 = convert_to_zone0(x1, y1, zone)
    x2_z0, y2_z0 = convert_to_zone0(x2, y2, zone)
    
    # Ensure x1 <= x2 for Zone 0 algorithm
    if x1_z0 > x2_z0:
        x1_z0, x2_z0 = x2_z0, x1_z0
        y1_z0, y2_z0 = y2_z0, y1_z0
    
    # Step 3: Apply Zone 0 midpoint algorithm
    zone0_points = midpoint_line_zone0(x1_z0, y1_z0, x2_z0, y2_z0)
    
    # Step 4: Convert all points back to original zone and draw
    for x_z0, y_z0 in zone0_points:
        orig_x, orig_y = convert_from_zone0(x_z0, y_z0, zone)
        draw_points(orig_x, orig_y)

def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    iterate()
    glColor3f(1.0, 1.0, 0.0)  # Yellow color
    
    # Test lines in different zones
    # Zone 0: Gentle slope, left to right
    draw_line(50, 100, 200, 150)
    
    # Zone 1: Steep slope, bottom to top
    glColor3f(1.0, 0.0, 0.0)  # Red color
    draw_line(250, 50, 300, 200)
    
    # Zone 2: Steep slope, bottom to top, going left
    glColor3f(0.0, 1.0, 0.0)  # Green color
    draw_line(400, 50, 350, 200)
    
    # Zone 3: Gentle slope, right to left
    glColor3f(0.0, 0.0, 1.0)  # Blue color
    draw_line(450, 250, 300, 300)
    
    # Zone 4: Gentle slope, right to left, going down
    glColor3f(1.0, 0.0, 1.0)  # Magenta color
    draw_line(450, 400, 300, 350)
    
    # Zone 5: Steep slope, top to bottom, going left
    glColor3f(0.0, 1.0, 1.0)  # Cyan color
    draw_line(200, 450, 150, 300)
    
    # Zone 6: Steep slope, top to bottom, going right
    glColor3f(1.0, 1.0, 1.0)  # White color
    draw_line(50, 450, 100, 300)
    
    # Zone 7: Gentle slope, left to right, going down
    glColor3f(0.5, 0.5, 0.5)  # Gray color
    draw_line(50, 400, 200, 350)
    
    glutSwapBuffers()

# Mouse callback for interactive line drawing
def mouse_click(button, state, x, y):
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        # Convert screen coordinates to OpenGL coordinates
        gl_y = 500 - (y * 500 // 900)  # Flip Y and scale
        gl_x = x * 500 // 900  # Scale X
        print(f"Clicked at: ({gl_x}, {gl_y})")
        
        # You can store points and draw lines between clicks
        # This is left as an exercise for interactive implementation

glutInit()
glutInitDisplayMode(GLUT_RGBA)
glutInitWindowSize(900, 900)
glutInitWindowPosition(0, 0)
wind = glutCreateWindow(b"Midpoint Line Drawing Algorithm")
glutDisplayFunc(showScreen)
glutMouseFunc(mouse_click)  # Enable mouse interaction
glutMainLoop()