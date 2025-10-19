from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import random

# ========================= Game Configuration =========================
class GameConfiguration:
    PROJECTILE_VELOCITY = 3
    HOSTILE_VELOCITY = 20
    HOSTILE_RADIUS = 30
    FIELD_OF_VIEW = 120
    BATTLEFIELD_SIZE = 600
    MAXIMUM_MISSED_SHOTS = 10
    AUTO_FIRE_INTERVAL = 0.5

# ========================= Game State =========================
class GameStateManager:
    def __init__(self):
        self.character_location = [0, 0]
        self.weapon_orientation = 0
        self.projectiles_list = []
        self.hostiles_list = []
        self.observer_position = [0, 500, 500]
        self.observer_rotation = 0
        self.immersive_view_active = False
        self.automatic_mode_enabled = False
        self.enhanced_targeting_active = False
        self.points_accumulated = 0
        self.projectiles_wasted = 0
        self.remaining_health = 5
        self.session_terminated = False
        self.session_start_time = 0
        self.previous_update_time = 0
        self.last_automatic_fire_time = 0

config = GameConfiguration()
game_state = GameStateManager()

# ========================= Rendering =========================
def render_player_character():
    glPushMatrix()
    glTranslatef(game_state.character_location[0], game_state.character_location[1], 0)
    
    if game_state.session_terminated:
        glRotatef(90, 1, 0, 0)

    # Torso
    glPushMatrix()
    glColor3f(0.5, 0.5, 0.5)
    glTranslatef(0, 0, 40)
    glScalef(1.0, 0.8, 1.5)
    glutSolidCube(30)
    glPopMatrix()

    # Head
    glPushMatrix()
    glColor3f(0, 0, 0)  # Black
    glTranslatef(0, 0, 75)
    glutSolidSphere(15, 20, 20)
    glPopMatrix()

    # Left Arm
    glPushMatrix()
    glColor3f(0.71, 0.40, 0.11)  # Light brown
    glTranslatef(-20, 0, 50)
    glRotatef(90, 0, 1, 0)
    gluCylinder(gluNewQuadric(), 4, 4, 25, 10, 10)
    glPopMatrix()

    # Right Arm
    glPushMatrix()
    glColor3f(0.71, 0.40, 0.11)
    glTranslatef(20, 0, 50)
    glRotatef(-90, 0, 1, 0)
    gluCylinder(gluNewQuadric(), 4, 4, 25, 10, 10)
    glPopMatrix()

    # Left Leg
    glPushMatrix()
    glColor3f(0, 0, 1)  # Blue
    glTranslatef(-8, 0, 25)
    glRotatef(-90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), 5, 5, 25, 10, 10)
    glPopMatrix()

    # Right Leg
    glPushMatrix()
    glColor3f(0, 0, 1)
    glTranslatef(8, 0, 25)
    glRotatef(-90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), 5, 5, 25, 10, 10)
    glPopMatrix()

    # Weapon
    glPushMatrix()
    glColor3f(0.55, 0.27, 0.07)  # Brown
    glTranslatef(0, 0, 50)
    glRotatef(game_state.weapon_orientation, 0, 0, 1)
    glTranslatef(25, 0, 0)
    glBegin(GL_TRIANGLES)
    glVertex3f(0, 0, 5)
    glVertex3f(-15, -5, 0)
    glVertex3f(-15, 5, 0)
    glVertex3f(0, 0, -5)
    glVertex3f(-15, 5, 0)
    glVertex3f(-15, -5, 0)
    glVertex3f(0, 0, 5)
    glVertex3f(-15, -5, 0)
    glVertex3f(0, 0, -5)
    glVertex3f(0, 0, 5)
    glVertex3f(0, 0, -5)
    glVertex3f(-15, 5, 0)
    glVertex3f(-15, -5, 0)
    glVertex3f(-15, 5, 0)
    glVertex3f(-15, 0, 5)
    glVertex3f(-15, -5, 0)
    glVertex3f(-15, 0, 5)
    glVertex3f(-15, 0, -5)
    glVertex3f(-15, 5, 0)
    glVertex3f(-15, -5, 0)
    glVertex3f(-15, 0, -5)
    glVertex3f(-15, 5, 0)
    glEnd()
    glPopMatrix()

    glPopMatrix()

    # Projectiles
    for projectile in game_state.projectiles_list:
        glPushMatrix()
        glTranslatef(projectile['x'], projectile['y'], 50)
        glColor3f(1, 1, 0)  # Yellow
        glutSolidCube(6)
        glPopMatrix()

def render_hostile_entities():
    if game_state.session_terminated:
        return
    current_time = glutGet(GLUT_ELAPSED_TIME) / 1000
    for hostile in game_state.hostiles_list:
        scale = 0.8 + 0.2 * math.sin(current_time + hostile['phase'])
        glPushMatrix()
        glTranslatef(hostile['x'], hostile['y'], 0)
        glScalef(scale, scale, scale)
        glColor3f(0, 0.39, 0)  # Dark green
        glutSolidSphere(hostile['size'], 10, 10)
        glPopMatrix()
        # Head
        glPushMatrix()
        glTranslatef(hostile['x'], hostile['y'], hostile['size'] + 20)
        glColor3f(0, 0, 0)
        glutSolidSphere(hostile['size'] * 0.5, 10, 10)
        glPopMatrix()
        # Arms
        glPushMatrix()
        glColor3f(0.71, 0.40, 0.11)
        glTranslatef(hostile['x']-15, hostile['y'], hostile['size']+10)
        glRotatef(90,1,0,0)
        gluCylinder(gluNewQuadric(),3,3,15,10,10)
        glPopMatrix()
        glPushMatrix()
        glColor3f(0.71, 0.40, 0.11)
        glTranslatef(hostile['x']+15, hostile['y'], hostile['size']+10)
        glRotatef(90,1,0,0)
        gluCylinder(gluNewQuadric(),3,3,15,10,10)
        glPopMatrix()
        # Legs
        glPushMatrix()
        glColor3f(0,0,1)
        glTranslatef(hostile['x']-7, hostile['y'],0)
        glRotatef(-90,1,0,0)
        gluCylinder(gluNewQuadric(),4,4,20,10,10)
        glPopMatrix()
        glPushMatrix()
        glColor3f(0,0,1)
        glTranslatef(hostile['x']+7, hostile['y'],0)
        glRotatef(-90,1,0,0)
        gluCylinder(gluNewQuadric(),4,4,20,10,10)
        glPopMatrix()

# ========================= Game Logic =========================
def spawn_new_hostile():
    attempts = 0
    while attempts < 100:
        spawn_x = random.randint(-config.BATTLEFIELD_SIZE, config.BATTLEFIELD_SIZE)
        spawn_y = random.randint(-config.BATTLEFIELD_SIZE, config.BATTLEFIELD_SIZE)
        distance = math.hypot(spawn_x - game_state.character_location[0],
                              spawn_y - game_state.character_location[1])
        if distance > 400:
            break
        attempts += 1
    new_hostile = {'x': spawn_x, 'y': spawn_y, 'size': config.HOSTILE_RADIUS, 'phase': random.uniform(0, math.pi*2)}
    game_state.hostiles_list.append(new_hostile)

def update_hostile_positions(time_delta):
    if game_state.session_terminated:
        return
    for hostile in game_state.hostiles_list:
        dx = game_state.character_location[0] - hostile['x']
        dy = game_state.character_location[1] - hostile['y']
        dist = math.hypot(dx, dy)
        if dist > 40:
            angle = math.atan2(dy, dx)
            hostile['x'] += config.HOSTILE_VELOCITY * time_delta * math.cos(angle)
            hostile['y'] += config.HOSTILE_VELOCITY * time_delta * math.sin(angle)

def process_projectile_collisions():
    collision_pairs = []
    for proj in game_state.projectiles_list:
        for hostile in game_state.hostiles_list:
            if math.hypot(proj['x']-hostile['x'], proj['y']-hostile['y']) < hostile['size']:
                collision_pairs.append((proj, hostile))
                break
    for proj, hostile in collision_pairs:
        game_state.projectiles_list.remove(proj)
        game_state.hostiles_list.remove(hostile)
        spawn_new_hostile()
        game_state.points_accumulated += 1

def check_player_hostile_contact():
    for hostile in game_state.hostiles_list:
        if math.hypot(hostile['x']-game_state.character_location[0],
                      hostile['y']-game_state.character_location[1]) < 50:
            game_state.remaining_health -= 1
            if game_state.remaining_health <=0:
                game_state.remaining_health = 0
                game_state.session_terminated = True
            game_state.hostiles_list.remove(hostile)
            spawn_new_hostile()

# ========================= Rendering Environment =========================
def render_battlefield_floor():
    tile_size = 50
    toggle = True
    for x in range(-config.BATTLEFIELD_SIZE, config.BATTLEFIELD_SIZE, tile_size):
        for y in range(-config.BATTLEFIELD_SIZE, config.BATTLEFIELD_SIZE, tile_size):
            glColor3f(0.5,0,0.5) if toggle else glColor3f(1,1,1)
            glBegin(GL_QUADS)
            glVertex3f(x, y, 0)
            glVertex3f(x+tile_size, y, 0)
            glVertex3f(x+tile_size, y+tile_size, 0)
            glVertex3f(x, y+tile_size, 0)
            glEnd()
            toggle = not toggle
        toggle = not toggle

def construct_boundary_walls():
    # East wall
    glColor3f(0,0,1)
    glBegin(GL_QUADS)
    glVertex3f(config.BATTLEFIELD_SIZE, -config.BATTLEFIELD_SIZE, 0)
    glVertex3f(config.BATTLEFIELD_SIZE, config.BATTLEFIELD_SIZE, 0)
    glVertex3f(config.BATTLEFIELD_SIZE, config.BATTLEFIELD_SIZE, 100)
    glVertex3f(config.BATTLEFIELD_SIZE, -config.BATTLEFIELD_SIZE, 100)
    glEnd()
    # West wall
    glColor3f(0,1,0)
    glBegin(GL_QUADS)
    glVertex3f(-config.BATTLEFIELD_SIZE, -config.BATTLEFIELD_SIZE, 0)
    glVertex3f(-config.BATTLEFIELD_SIZE, config.BATTLEFIELD_SIZE, 0)
    glVertex3f(-config.BATTLEFIELD_SIZE, config.BATTLEFIELD_SIZE, 100)
    glVertex3f(-config.BATTLEFIELD_SIZE, -config.BATTLEFIELD_SIZE, 100)
    glEnd()
    # North wall
    glColor3f(1,1,1)
    glBegin(GL_QUADS)
    glVertex3f(-config.BATTLEFIELD_SIZE, config.BATTLEFIELD_SIZE, 0)
    glVertex3f(config.BATTLEFIELD_SIZE, config.BATTLEFIELD_SIZE, 0)
    glVertex3f(config.BATTLEFIELD_SIZE, config.BATTLEFIELD_SIZE, 100)
    glVertex3f(-config.BATTLEFIELD_SIZE, config.BATTLEFIELD_SIZE, 100)
    glEnd()
    # South wall
    glColor3f(0,1,1)
    glBegin(GL_QUADS)
    glVertex3f(-config.BATTLEFIELD_SIZE, -config.BATTLEFIELD_SIZE, 0)
    glVertex3f(config.BATTLEFIELD_SIZE, -config.BATTLEFIELD_SIZE, 0)
    glVertex3f(config.BATTLEFIELD_SIZE, -config.BATTLEFIELD_SIZE, 100)
    glVertex3f(-config.BATTLEFIELD_SIZE, -config.BATTLEFIELD_SIZE, 100)
    glEnd()

# ========================= Text Overlay =========================
def display_screen_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1,1,1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glRasterPos2f(x,y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

# ========================= Camera =========================
def configure_view_perspective():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(config.FIELD_OF_VIEW,1.25,0.1,1500)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    if game_state.immersive_view_active:
        eye_x, eye_y, eye_z = game_state.character_location[0], game_state.character_location[1], 60
        look_x = eye_x + math.cos(math.radians(game_state.weapon_orientation))
        look_y = eye_y + math.sin(math.radians(game_state.weapon_orientation))
        gluLookAt(eye_x, eye_y, eye_z, look_x, look_y, eye_z,0,0,1)
    else:
        cam_x, cam_y, cam_z = game_state.observer_position
        gluLookAt(cam_x, cam_y, cam_z, game_state.character_location[0], game_state.character_location[1], 0,0,0,1)

# ========================= Game Update =========================
def continuous_game_update():
    current_time = glutGet(GLUT_ELAPSED_TIME)/1000
    time_delta = current_time - game_state.previous_update_time
    game_state.previous_update_time = current_time

    # Update projectiles
    for proj in game_state.projectiles_list:
        angle_rad = math.radians(proj['angle'])
        proj['x'] += config.PROJECTILE_VELOCITY * math.cos(angle_rad)
        proj['y'] += config.PROJECTILE_VELOCITY * math.sin(angle_rad)

    # Remove out-of-bounds
    game_state.projectiles_list = [p for p in game_state.projectiles_list if math.hypot(p['x']-game_state.character_location[0],p['y']-game_state.character_location[1])<=config.BATTLEFIELD_SIZE]

    update_hostile_positions(time_delta)
    check_player_hostile_contact()
    process_projectile_collisions()
    glutPostRedisplay()

# ========================= Input Handling =========================
def handle_keyboard_input(key, x, y):
    step = 10
    if key == b'w':
        rad = math.radians(game_state.weapon_orientation)
        game_state.character_location[0] += step*math.cos(rad)
        game_state.character_location[1] += step*math.sin(rad)
    elif key == b's':
        rad = math.radians(game_state.weapon_orientation)
        game_state.character_location[0] -= step*math.cos(rad)
        game_state.character_location[1] -= step*math.sin(rad)
    elif key == b'a':
        game_state.weapon_orientation = (game_state.weapon_orientation + 5)%360
    elif key == b'd':
        game_state.weapon_orientation = (game_state.weapon_orientation - 5)%360
    elif key == b'f':
        game_state.immersive_view_active = not game_state.immersive_view_active

def handle_mouse_click(button, state, x, y):
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        rad = math.radians(game_state.weapon_orientation)
        spawn_x = game_state.character_location[0] + 30*math.cos(rad)
        spawn_y = game_state.character_location[1] + 30*math.sin(rad)
        game_state.projectiles_list.append({'x':spawn_x,'y':spawn_y,'angle':game_state.weapon_orientation})

# ========================= Render Scene =========================
def render_game_scene():
    glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0,0,1000,800)
    configure_view_perspective()
    render_battlefield_floor()
    construct_boundary_walls()
    render_player_character()
    render_hostile_entities()
    stats = f"Lives: {game_state.remaining_health} Score: {game_state.points_accumulated}"
    display_screen_text(10,700,stats)
    glutSwapBuffers()

# ========================= Initialize Game =========================
def launch_application():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(1000,800)
    glutCreateWindow(b"3D OpenGL Game")
    glEnable(GL_DEPTH_TEST)
    for _ in range(5):
        spawn_new_hostile()
    game_state.session_start_time = glutGet(GLUT_ELAPSED_TIME)/1000
    game_state.previous_update_time = game_state.session_start_time
    glutDisplayFunc(render_game_scene)
    glutKeyboardFunc(handle_keyboard_input)
    glutMouseFunc(handle_mouse_click)
    glutIdleFunc(continuous_game_update)
    glutMainLoop()

if __name__ == "__main__":
    launch_application()
