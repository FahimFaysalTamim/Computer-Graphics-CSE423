import OpenGL.GL as gl
import OpenGL.GLU as glu
import OpenGL.GLUT as glut
import math
import random
import time

# Game state variables
class GameState:
    def __init__(self):
        self.player_x = 0.0
        self.player_z = 0.0
        self.player_angle = 0.0
        
        # Camera position to match the image
        self.camera_x = 0.0
        self.camera_y = 8.0
        self.camera_z = 12.0
        self.camera_angle_y = 0.0
        self.first_person = False
        
        self.enemies = []
        
        self.life = 5
        self.score = 0
        self.missed_bullets = 0
        self.game_over = False
        
        self.keys = set()
        
        # Initialize enemies at random positions
        for _ in range(5):
            self.spawn_enemy()
    
    def spawn_enemy(self):
        x = random.uniform(-7, 7)
        z = random.uniform(-7, 7)
        while math.sqrt((x - self.player_x)**2 + (z - self.player_z)**2) < 3:
            x = random.uniform(-7, 7)
            z = random.uniform(-7, 7)
        
        enemy = {'x': x, 'z': z}
        if len(self.enemies) < 5:
            self.enemies.append(enemy)
        else:
            self.enemies[random.randint(0, 4)] = enemy

game_state = GameState()

def draw_cube(size=0.5):
    gl.glBegin(gl.GL_QUADS)
    gl.glVertex3f(-size, -size, size)
    gl.glVertex3f(size, -size, size)
    gl.glVertex3f(size, size, size)
    gl.glVertex3f(-size, size, size)
    gl.glVertex3f(-size, -size, -size)
    gl.glVertex3f(-size, size, -size)
    gl.glVertex3f(size, size, -size)
    gl.glVertex3f(size, -size, -size)
    gl.glVertex3f(-size, size, -size)
    gl.glVertex3f(-size, size, size)
    gl.glVertex3f(size, size, size)
    gl.glVertex3f(size, size, -size)
    gl.glVertex3f(-size, -size, -size)
    gl.glVertex3f(size, -size, -size)
    gl.glVertex3f(size, -size, size)
    gl.glVertex3f(-size, -size, size)
    gl.glVertex3f(size, -size, -size)
    gl.glVertex3f(size, size, -size)
    gl.glVertex3f(size, size, size)
    gl.glVertex3f(size, -size, size)
    gl.glVertex3f(-size, -size, -size)
    gl.glVertex3f(-size, -size, size)
    gl.glVertex3f(-size, size, size)
    gl.glVertex3f(-size, size, -size)
    gl.glEnd()

def draw_sphere(radius=0.5, slices=16, stacks=16):
    for i in range(stacks):
        lat0 = math.pi * (-0.5 + float(i) / stacks)
        z0 = math.sin(lat0)
        zr0 = math.cos(lat0)
        
        lat1 = math.pi * (-0.5 + float(i + 1) / stacks)
        z1 = math.sin(lat1)
        zr1 = math.cos(lat1)
        
        gl.glBegin(gl.GL_QUAD_STRIP)
        for j in range(slices + 1):
            lng = 2 * math.pi * float(j) / slices
            x = math.cos(lng)
            y = math.sin(lng)
            
            gl.glVertex3f(x * zr0 * radius, y * zr0 * radius, z0 * radius)
            gl.glVertex3f(x * zr1 * radius, y * zr1 * radius, z1 * radius)
        gl.glEnd()

def draw_player():
    gl.glPushMatrix()
    gl.glColor3f(0.8, 0.6, 0.4)
    draw_sphere(0.4)
    gl.glPopMatrix()

def draw_enemy():
    gl.glPushMatrix()
    gl.glColor3f(1.0, 0.2, 0.2)
    draw_sphere(0.35)
    gl.glPopMatrix()

def draw_checkerboard_grid():
    grid_size = 8
    square_size = 2.0
    for i in range(-grid_size, grid_size):
        for j in range(-grid_size, grid_size):
            gl.glPushMatrix()
            gl.glTranslatef(i * square_size + square_size/2, 0, j * square_size + square_size/2)
            if (i + j) % 2 == 0:
                gl.glColor3f(1.0, 1.0, 1.0)
            else:
                gl.glColor3f(0.6, 0.4, 0.8)
            gl.glBegin(gl.GL_QUADS)
            gl.glVertex3f(-square_size/2, 0, -square_size/2)
            gl.glVertex3f(square_size/2, 0, -square_size/2)
            gl.glVertex3f(square_size/2, 0, square_size/2)
            gl.glVertex3f(-square_size/2, 0, square_size/2)
            gl.glEnd()
            gl.glPopMatrix()

def draw_boundaries():
    wall_height = 1.0
    wall_thickness = 0.2
    grid_edge = 16.0
    gl.glPushMatrix()
    gl.glTranslatef(0, wall_height/2, grid_edge)
    gl.glColor3f(0.0, 0.0, 1.0)
    gl.glScalef(grid_edge * 2, wall_height, wall_thickness)
    draw_cube()
    gl.glPopMatrix()
    gl.glPushMatrix()
    gl.glTranslatef(0, wall_height/2, -grid_edge)
    gl.glColor3f(0.0, 0.0, 1.0)
    gl.glScalef(grid_edge * 2, wall_height, wall_thickness)
    draw_cube()
    gl.glPopMatrix()
    gl.glPushMatrix()
    gl.glTranslatef(-grid_edge, wall_height/2, 0)
    gl.glColor3f(0.0, 1.0, 0.0)
    gl.glScalef(wall_thickness, wall_height, grid_edge * 2)
    draw_cube()
    gl.glPopMatrix()
    gl.glPushMatrix()
    gl.glTranslatef(grid_edge, wall_height/2, 0)
    gl.glColor3f(0.0, 1.0, 0.0)
    gl.glScalef(wall_thickness, wall_height, grid_edge * 2)
    draw_cube()
    gl.glPopMatrix()

def draw_text(x, y, text):
    gl.glMatrixMode(gl.GL_PROJECTION)
    gl.glPushMatrix()
    gl.glLoadIdentity()
    gl.glOrtho(0, 800, 0, 600, -1, 1)
    gl.glMatrixMode(gl.GL_MODELVIEW)
    gl.glPushMatrix()
    gl.glLoadIdentity()
    gl.glDisable(gl.GL_LIGHTING)
    gl.glColor3f(1.0, 1.0, 1.0)
    gl.glRasterPos2f(x, y)
    for char in text:
        glut.glutBitmapCharacter(glut.GLUT_BITMAP_HELVETICA_18, ord(char))
    gl.glEnable(gl.GL_LIGHTING)
    gl.glPopMatrix()
    gl.glMatrixMode(gl.GL_PROJECTION)
    gl.glPopMatrix()
    gl.glMatrixMode(gl.GL_MODELVIEW)

def display_game_info():
    draw_text(10, 570, f"Player Life Remaining: {game_state.life}")
    draw_text(10, 550, f"Game Score: {game_state.score}")
    draw_text(10, 530, f"Player Bullet Missed: {game_state.missed_bullets}")
    if game_state.game_over:
        draw_text(10, 510, "GAME OVER - Press R to restart")

def update_enemies():
    for enemy in game_state.enemies:
        dx = game_state.player_x - enemy['x']
        dz = game_state.player_z - enemy['z']
        distance = math.sqrt(dx*dx + dz*dz)
        if distance > 0.1:
            speed = 0.02
            enemy['x'] += (dx / distance) * speed
            enemy['z'] += (dz / distance) * speed

def check_collisions():
    for enemy in game_state.enemies:
        dx = enemy['x'] - game_state.player_x
        dz = enemy['z'] - game_state.player_z
        distance = math.sqrt(dx*dx + dz*dz)
        if distance < 1.2:
            game_state.life -= 1
            game_state.spawn_enemy()

def update_game():
    if game_state.game_over:
        return
    speed = 0.15
    if 'w' in game_state.keys:
        angle = math.radians(game_state.player_angle)
        new_x = game_state.player_x + math.sin(angle) * speed
        new_z = game_state.player_z + math.cos(angle) * speed
        if abs(new_x) < 14 and abs(new_z) < 14:
            game_state.player_x = new_x
            game_state.player_z = new_z
    if 's' in game_state.keys:
        angle = math.radians(game_state.player_angle)
        new_x = game_state.player_x - math.sin(angle) * speed
        new_z = game_state.player_z - math.cos(angle) * speed
        if abs(new_x) < 14 and abs(new_z) < 14:
            game_state.player_x = new_x
            game_state.player_z = new_z
    if 'a' in game_state.keys:
        game_state.player_angle += 3
    if 'd' in game_state.keys:
        game_state.player_angle -= 3
    update_enemies()
    check_collisions()
    if game_state.life <= 0 or game_state.missed_bullets >= 10:
        game_state.game_over = True

def display():
    gl.glClear(gl.GL_COLOR_BUFFER_BIT | gl.GL_DEPTH_BUFFER_BIT)
    gl.glLoadIdentity()
    if game_state.first_person:
        eye_x = game_state.player_x
        eye_y = 1.5
        eye_z = game_state.player_z
        angle = math.radians(game_state.player_angle)
        center_x = eye_x + math.sin(angle)
        center_y = eye_y
        center_z = eye_z + math.cos(angle)
        glu.gluLookAt(eye_x, eye_y, eye_z, center_x, center_y, center_z, 0, 1, 0)
    else:
        cam_angle_rad = math.radians(game_state.camera_angle_y)
        cam_x = game_state.camera_x + game_state.camera_z * math.sin(cam_angle_rad)
        cam_z = game_state.camera_z * math.cos(cam_angle_rad)
        glu.gluLookAt(cam_x, game_state.camera_y, cam_z, 0, 0, 0, 0, 1, 0)
    draw_checkerboard_grid()
    draw_boundaries()
    gl.glPushMatrix()
    gl.glTranslatef(game_state.player_x, 0.5, game_state.player_z)
    gl.glRotatef(game_state.player_angle, 0, 1, 0)
    draw_player()
    gl.glPopMatrix()
    for enemy in game_state.enemies:
        gl.glPushMatrix()
        gl.glTranslatef(enemy['x'], 0.5, enemy['z'])
        draw_enemy()
        gl.glPopMatrix()
    display_game_info()
    glut.glutSwapBuffers()

def keyboard(key, x, y):
    key = key.decode('utf-8').lower()
    game_state.keys.add(key)
    if key == 'r' and game_state.game_over:
        game_state.__init__()

def keyboard_up(key, x, y):
    key = key.decode('utf-8').lower()
    game_state.keys.discard(key)

def special_keys(key, x, y):
    if key == glut.GLUT_KEY_UP:
        game_state.camera_y += 1
    elif key == glut.GLUT_KEY_DOWN:
        game_state.camera_y -= 1
    elif key == glut.GLUT_KEY_LEFT:
        game_state.camera_angle_y += 10
    elif key == glut.GLUT_KEY_RIGHT:
        game_state.camera_angle_y -= 10

def mouse(button, state, x, y):
    if state == glut.GLUT_DOWN and button == glut.GLUT_RIGHT_BUTTON:
        game_state.first_person = not game_state.first_person

def timer(value):
    update_game()
    glut.glutPostRedisplay()
    glut.glutTimerFunc(16, timer, 0)

def reshape(width, height):
    if height == 0:
        height = 1
    gl.glViewport(0, 0, width, height)
    gl.glMatrixMode(gl.GL_PROJECTION)
    gl.glLoadIdentity()
    glu.gluPerspective(45.0, width/height, 0.1, 100.0)
    gl.glMatrixMode(gl.GL_MODELVIEW)

def init_opengl():
    gl.glEnable(gl.GL_DEPTH_TEST)
    gl.glDepthFunc(gl.GL_LESS)
    gl.glClearColor(0.0, 0.0, 0.0, 1.0)

def main():
    glut.glutInit()
    glut.glutInitDisplayMode(glut.GLUT_DOUBLE | glut.GLUT_RGB | glut.GLUT_DEPTH)
    glut.glutInitWindowSize(800, 600)
    glut.glutInitWindowPosition(100, 100)
    glut.glutCreateWindow(b"Bullet Frenzy 3D")
    init_opengl()
    glut.glutDisplayFunc(display)
    glut.glutReshapeFunc(reshape)
    glut.glutKeyboardFunc(keyboard)
    glut.glutKeyboardUpFunc(keyboard_up)
    glut.glutSpecialFunc(special_keys)
    glut.glutMouseFunc(mouse)
    glut.glutTimerFunc(0, timer, 0)
    glut.glutMainLoop()

if __name__ == "__main__":
    main()