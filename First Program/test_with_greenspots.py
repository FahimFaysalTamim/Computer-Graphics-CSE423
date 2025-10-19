from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import random
import numpy as np
import time

camera_position = [0, 180, 260]
first_person = False
is_game_over = False
cheat_active = False
special_vision = False
fovY = 120
boundary_size = 300
rand_var = 423
start_time = time.time()

# --- movement/tuning constants ---
MOVE_STEP = 10
TURN_STEP = 15
CLAMP_MARGIN = 20  # keep a little inside the visual wall

bullet_shots = 0

camera_angle_a = 0
camera_angle_b = 0
camera_angle_c = 0
player_a_location = [150, 60]
player_b_location = [-120, 105]
player_c_location = [-30, -160]

player_hp_a = 5
player_hp_b = 5
player_hp_c = 5

bullet_location_a = []
bullet_angle_a = []

bullet_location_b = []
bullet_angle_b = []

bullet_location_c = []
bullet_angle_c = []

missed_target = 0
bullet_timer = 0
special_vision_angle = 0
score_a = 0
score_b = 0
score_c = 0

demerit_a = 0
demerit_b = 0
demerit_c = 0

x_a = 1
y_a = 1
z_a = 1

x_b = 1
y_b = 1
z_b = 1

x_c = 1
y_c = 1
z_c = 1

status_a = "active"
status_b = "active"
status_c = "active"


enemies = []            
MAX_ENEMIES = 8
ENEMY_SPEED = 1.2         
ENEMY_SIZE = 22             
_last_enemy_spawn = 0.0
ENEMY_MIN_SPAWN_GAP = 1.0   


DARKSPOT_SIZE = 40        
DARKSPOT_Z = 0.5          
darkspots = [
    (-220, -220),
    (220, 220),
    (-220, 220),
    (220, -220),
    (0, 0),
]


# ==== Greenspots (healing zones) ====
GREENSPOT_SIZE = 35
GREENSPOT_Z = 0.5
# Choose 3 locations away from darkspots and near mid-quadrants
greenspots = [
    (-150, 0),
    (150, 0),
    (0, 150),
]
# track on-enter to avoid multiple increments per frame
_green_inside_a = False
_green_inside_b = False
_green_inside_c = False





def show_boundary():
    interval = 50
    x = -boundary_size
    while x < boundary_size:
        y = -boundary_size
        while y < boundary_size:
            if (x // interval + y // interval) % 2 == 0:
                glColor3f(0.15, 0.18, 0.22)
            else:
                glColor3f(0.24, 0.35, 0.30)
            glBegin(GL_QUADS)
            glVertex3f(x, y, 0)
            glVertex3f(x + interval, y, 0)
            glVertex3f(x + interval, y + interval, 0)
            glVertex3f(x, y + interval, 0)
            glEnd()
            y += interval
        x += interval

    wall_z = 70
    wall_width = 5

    glColor3f(0.95, 0.45, 0.20)
    glBegin(GL_QUADS)
    glVertex3f(boundary_size, -boundary_size, 0)
    glVertex3f(boundary_size, boundary_size, 0)
    glVertex3f(boundary_size + wall_width, boundary_size, wall_z)
    glVertex3f(boundary_size + wall_width, -boundary_size, wall_z)
    glEnd()

    glColor3f(0.20, 0.55, 0.95)
    glBegin(GL_QUADS)
    glVertex3f(-boundary_size - wall_width, -boundary_size, 0)
    glVertex3f(-boundary_size - wall_width, boundary_size, 0)
    glVertex3f(-boundary_size, boundary_size, wall_z)
    glVertex3f(-boundary_size, -boundary_size, wall_z)
    glEnd()

    glColor3f(0.20, 0.80, 0.35)
    glBegin(GL_QUADS)
    glVertex3f(-boundary_size, -boundary_size, 0)
    glVertex3f(boundary_size, -boundary_size, 0)
    glVertex3f(boundary_size, -boundary_size - wall_width, wall_z)
    glVertex3f(-boundary_size, -boundary_size - wall_width, wall_z)
    glEnd()

    glColor3f(0.70, 0.20, 0.80)
    glBegin(GL_QUADS)
    glVertex3f(-boundary_size, boundary_size, 0)
    glVertex3f(boundary_size, boundary_size, 0)
    glVertex3f(boundary_size, boundary_size + wall_width, wall_z)
    glVertex3f(-boundary_size, boundary_size + wall_width, wall_z)
    glEnd()


def check_status():
    global x_a, y_a, z_a, x_b, y_b, z_b, x_c, y_c, z_c
    global score_a, score_b, score_c
    global demerit_a, demerit_b, demerit_c
    global status_a, status_b, status_c

    if status_a == "active" and (player_hp_a <= 0 or demerit_a >= 10):
        print(f"Player A LOSES!! \nScore: {score_a}")
        x_a = y_a = z_a = 0
        status_a = "lost"

    elif status_b == "active" and (player_hp_b <= 0 or demerit_b >= 10):
        print(f"Player B LOSES!! \nScore: {score_b}")
        x_b = y_b = z_b =  0
        status_b = "lost"

    elif status_c == "active" and (player_hp_c <= 0 or demerit_c >= 10):
        print(f"Player C LOSES!! \nScore: {score_c}")
        x_c = y_c = z_c = 0
        status_c = "lost"

    # Check winning condition
    if status_a == "active" and score_a >= 10:
        print(f"Player A WINS with Score= 10!")
        x_b = y_b = z_b =  0
        x_c = y_c = z_c = 0
        status_a = "won"
        status_b = status_c = "lost"

    elif status_b == "active" and score_b >= 10:
        print(f"Player B WINS with Score= 10!")
        x_a = y_a = z_a = 0
        x_c = y_c = z_c = 0
        status_b = "won"
        status_a = status_c = "lost"

    if status_c == "active" and score_c >= 10:
        print(f"Player C WINS with Score= 10!")
        x_a = y_a = z_a = 0
        x_b = y_b = z_b =  0
        status_c = "won"
        status_a = status_b = "lost"

    return None


def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1,1,1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)



def render_hud():
    """Overlay: per-player score, HP, demerits, and alive/dead status."""
    # derive alive/dead from status + HP
    def alive_dead(hp, status):
        return "alive" if (status != "lost" and hp > 0) else "dead"

    a_status = alive_dead(player_hp_a, status_a)
    b_status = alive_dead(player_hp_b, status_b)
    c_status = alive_dead(player_hp_c, status_c)

    draw_text(10, 760, "== Player Status ==")
    draw_text(10, 730, f"Player A | Score: {score_a}   HP: {player_hp_a}   Demerits: {demerit_a}   Status: {a_status}")
    draw_text(10, 700, f"Player B | Score: {score_b}   HP: {player_hp_b}   Demerits: {demerit_b}   Status: {b_status}")
    draw_text(10, 670, f"Player C | Score: {score_c}   HP: {player_hp_c}   Demerits: {demerit_c}   Status: {c_status}")



def render_center_status():
    """Center text for winner or 'all players dead'."""
    msg = None
    if status_a == "won":
        msg = "Player A Wins!"
    elif status_b == "won":
        msg = "Player B Wins!"
    elif status_c == "won":
        msg = "Player C Wins!"
    elif status_a == "lost" and status_b == "lost" and status_c == "lost":
        msg = "All players dead"
    if msg:
        # Middle of the 1000x800 orthographic canvas
        draw_text(430, 400, msg)


def draw_player_a():
    global player_a_location, camera_angle_a
    glPushMatrix()
    glTranslatef(player_a_location[0], player_a_location[1], 30)
    glRotatef(camera_angle_a, 0, 0, 1)
    glScalef(x_a, y_a, z_a)

    # Body
    glPushMatrix()
    glColor3f(0.5, 0.2, 0.2)
    glScalef(1.0, 0.5, 2.0)
    glutSolidCube(30)
    glPopMatrix()

    # Head
    glPushMatrix()
    glTranslatef(0, 0, 60)
    glColor3f(0.8, 0.5, 0.5)
    glutSolidSphere(15, 20, 20)
    glPopMatrix()

    # Eyes
    glPushMatrix()
    glTranslatef(-5, 7, 65)
    glColor3f(1, 1, 1)
    glutSolidSphere(3, 10, 10)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(5, 7, 65)
    glColor3f(1, 1, 1)
    glutSolidSphere(3, 10, 10)
    glPopMatrix()

    # Pupils
    glPushMatrix()
    glTranslatef(-5, 7, 65)
    glColor3f(0, 0, 0)
    glutSolidSphere(1.5, 10, 10)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(5, 7, 65)
    glColor3f(0, 0, 0)
    glutSolidSphere(1.5, 10, 10)
    glPopMatrix()

    # Arms
    glPushMatrix()
    glTranslatef(-20, 0, 45)
    glRotatef(-90, 1, 0, 0)
    glColor3f(0.5, 0.2, 0.2)
    gluCylinder(gluNewQuadric(), 5, 5, 30, 10, 10)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(20, 0, 45)
    glRotatef(-90, 1, 0, 0)
    glColor3f(0.5, 0.2, 0.2)
    gluCylinder(gluNewQuadric(), 5, 5, 30, 10, 10)
    glPopMatrix()

    # Legs
    glPushMatrix()
    glTranslatef(-10, 0, 0)
    glRotatef(-90, 1, 0, 0)
    glColor3f(0.3, 0.1, 0.1)
    gluCylinder(gluNewQuadric(), 5, 5, 30, 10, 10)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(10, 0, 0)
    glRotatef(-90, 1, 0, 0)
    glColor3f(0.3, 0.1, 0.1)
    gluCylinder(gluNewQuadric(), 5, 5, 30, 10, 10)
    glPopMatrix()

    glPopMatrix()


def draw_player_b():
    global player_b_location, camera_angle_b
    glPushMatrix()
    glTranslatef(player_b_location[0], player_b_location[1], 30)
    glRotatef(camera_angle_b, 0, 0, 1)
    glScalef(x_b, y_b, z_b)

    # Body
    glPushMatrix()
    glColor3f(0.5, 0.2, 0.2)
    glScalef(1.0, 0.5, 2.0)
    glutSolidCube(30)
    glPopMatrix()

    # Head
    glPushMatrix()
    glTranslatef(0, 0, 60)
    glColor3f(0.8, 0.5, 0.5)
    glutSolidSphere(15, 20, 20)
    glPopMatrix()

    # Eyes
    glPushMatrix()
    glTranslatef(-5, 7, 65)
    glColor3f(1, 1, 1)
    glutSolidSphere(3, 10, 10)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(5, 7, 65)
    glColor3f(1, 1, 1)
    glutSolidSphere(3, 10, 10)
    glPopMatrix()

    # Pupils
    glPushMatrix()
    glTranslatef(-5, 7, 65)
    glColor3f(0, 0, 0)
    glutSolidSphere(1.5, 10, 10)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(5, 7, 65)
    glColor3f(0, 0, 0)
    glutSolidSphere(1.5, 10, 10)
    glPopMatrix()

    # Arms
    glPushMatrix()
    glTranslatef(-20, 0, 45)
    glRotatef(-90, 1, 0, 0)
    glColor3f(0.5, 0.2, 0.2)
    gluCylinder(gluNewQuadric(), 5, 5, 30, 10, 10)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(20, 0, 45)
    glRotatef(-90, 1, 0, 0)
    glColor3f(0.5, 0.2, 0.2)
    gluCylinder(gluNewQuadric(), 5, 5, 30, 10, 10)
    glPopMatrix()

    # Legs
    glPushMatrix()
    glTranslatef(-10, 0, 0)
    glRotatef(-90, 1, 0, 0)
    glColor3f(0.3, 0.1, 0.1)
    gluCylinder(gluNewQuadric(), 5, 5, 30, 10, 10)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(10, 0, 0)
    glRotatef(-90, 1, 0, 0)
    glColor3f(0.3, 0.1, 0.1)
    gluCylinder(gluNewQuadric(), 5, 5, 30, 10, 10)
    glPopMatrix()

    glPopMatrix()


def draw_player_c():
    global player_c_location, camera_angle_c
    glPushMatrix()
    glTranslatef(player_c_location[0], player_c_location[1], 30)
    glRotatef(camera_angle_c, 0, 0, 1)
    glScalef(x_c, y_c, z_c)

    # Body
    glPushMatrix()
    glColor3f(0.5, 0.2, 0.2)
    glScalef(1.0, 0.5, 2.0)
    glutSolidCube(30)
    glPopMatrix()

    # Head
    glPushMatrix()
    glTranslatef(0, 0, 60)
    glColor3f(0.8, 0.5, 0.5)
    glutSolidSphere(15, 20, 20)
    glPopMatrix()

    # Eyes
    glPushMatrix()
    glTranslatef(-5, 7, 65)
    glColor3f(1, 1, 1)
    glutSolidSphere(3, 10, 10)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(5, 7, 65)
    glColor3f(1, 1, 1)
    glutSolidSphere(3, 10, 10)
    glPopMatrix()

    # Pupils
    glPushMatrix()
    glTranslatef(-5, 7, 65)
    glColor3f(0, 0, 0)
    glutSolidSphere(1.5, 10, 10)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(5, 7, 65)
    glColor3f(0, 0, 0)
    glutSolidSphere(1.5, 10, 10)
    glPopMatrix()

    # Arms
    glPushMatrix()
    glTranslatef(-20, 0, 45)
    glRotatef(-90, 1, 0, 0)
    glColor3f(0.5, 0.2, 0.2)
    gluCylinder(gluNewQuadric(), 5, 5, 30, 10, 10)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(20, 0, 45)
    glRotatef(-90, 1, 0, 0)
    glColor3f(0.5, 0.2, 0.2)
    gluCylinder(gluNewQuadric(), 5, 5, 30, 10, 10)
    glPopMatrix()

    # Legs
    glPushMatrix()
    glTranslatef(-10, 0, 0)
    glRotatef(-90, 1, 0, 0)
    glColor3f(0.3, 0.1, 0.1)
    gluCylinder(gluNewQuadric(), 5, 5, 30, 10, 10)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(10, 0, 0)
    glRotatef(-90, 1, 0, 0)
    glColor3f(0.3, 0.1, 0.1)
    gluCylinder(gluNewQuadric(), 5, 5, 30, 10, 10)
    glPopMatrix()

    glPopMatrix()


def shoot_by_player_a():
    global bullet_location_a, bullet_angle_a, camera_angle_a
    radians = math.radians(camera_angle_a)
    dx = math.sin(-radians)
    dy = math.cos(-radians)
    distance = math.sqrt(dx**2 + dy**2)
    if distance != 0:
        bullet_angle_a.append([dx / distance, dy / distance])
        bullet_location_a.append([player_a_location[0], player_a_location[1], 70])


def shoot_by_player_b():
    global bullet_location_b, bullet_angle_b, camera_angle_b
    radians = math.radians(camera_angle_b)
    dx = math.sin(-radians)
    dy = math.cos(-radians)
    distance = math.sqrt(dx**2 + dy**2)
    if distance != 0:
        bullet_angle_b.append([dx / distance, dy / distance])
        bullet_location_b.append([player_b_location[0], player_b_location[1], 70])


def shoot_by_player_c():
    global bullet_location_c, bullet_angle_c, camera_angle_c
    radians = math.radians(camera_angle_c)
    dx = math.sin(-radians)
    dy = math.cos(-radians)
    distance = math.sqrt(dx**2 + dy**2)
    if distance != 0:
        bullet_angle_c.append([dx / distance, dy / distance])
        bullet_location_c.append([player_c_location[0], player_c_location[1], 70])



def render_enemies():
    """Draw all active enemies."""
    glPushMatrix()
    for ex, ey, ez in enemies:
        glPushMatrix()
        glTranslatef(ex, ey, ez)
        # body
        glColor3f(0.2, 0.85, 0.9)
        glutSolidSphere(ENEMY_SIZE, 16, 16)
        # a simple 'eye' to face up
        glTranslatef(0, 0, ENEMY_SIZE * 0.8)
        glColor3f(0, 0, 0)
        glutSolidSphere(ENEMY_SIZE * 0.2, 10, 10)
        glPopMatrix()
    glPopMatrix()


def _spawn_enemy_if_needed():
    """Spawn an enemy at a random arena edge at controlled cadence."""
    global _last_enemy_spawn
    now = time.time()
    if len(enemies) >= MAX_ENEMIES:
        return
    # throttle spawns and add some randomness
    if now - _last_enemy_spawn < ENEMY_MIN_SPAWN_GAP:
        return
    if random.random() > 0.25:   # ~25% chance per eligible tick
        return

    inner = boundary_size - CLAMP_MARGIN
    side = random.randint(0, 3)  # 0=left,1=right,2=bottom,3=top
    if side == 0:
        x, y = -inner, random.uniform(-inner, inner)
    elif side == 1:
        x, y = inner, random.uniform(-inner, inner)
    elif side == 2:
        x, y = random.uniform(-inner, inner), -inner
    else:
        x, y = random.uniform(-inner, inner), inner
    enemies.append([x, y, 30])
    _last_enemy_spawn = now


def _update_enemies():
    """Move enemies toward arena center and handle player collisions."""
    global player_hp_a, player_hp_b, player_hp_c

    i = len(enemies) - 1
    while i >= 0:
        ex, ey, ez = enemies[i]
        # direction toward center (0,0)
        dx, dy = -ex, -ey
        dist = math.hypot(dx, dy)
        if dist > 0.0001:
            ex += (dx / dist) * ENEMY_SPEED
            ey += (dy / dist) * ENEMY_SPEED

        # keep inside the inner playable area
        loc = [ex, ey]
        _clamp_to_arena(loc)
        ex, ey = loc[0], loc[1]

        # check collisions with players (proximity, exact equality is rare in floats)
        collided = False
        if status_a == "active" and abs(ex - player_a_location[0]) < 20 and abs(ey - player_a_location[1]) < 20:
            player_hp_a -= 3
            print("Player A hit by ENEMY! HP =", player_hp_a)
            collided = True
        elif status_b == "active" and abs(ex - player_b_location[0]) < 20 and abs(ey - player_b_location[1]) < 20:
            player_hp_b -= 3
            print("Player B hit by ENEMY! HP =", player_hp_b)
            collided = True
        elif status_c == "active" and abs(ex - player_c_location[0]) < 20 and abs(ey - player_c_location[1]) < 20:
            player_hp_c -= 3
            print("Player C hit by ENEMY! HP =", player_hp_c)
            collided = True

        # remove if collided or reached the center
        if collided or dist < 5:
            del enemies[i]
        else:
            enemies[i] = [ex, ey, ez]
        i -= 1



def render_darkspots():
    """Draw dark, square patches on the floor representing lethal zones."""
    glPushMatrix()
    glColor3f(0.05, 0.05, 0.05)
    for dx, dy in darkspots:
        glPushMatrix()
        glTranslatef(dx, dy, DARKSPOT_Z)
        glBegin(GL_QUADS)
        glVertex3f(-DARKSPOT_SIZE, -DARKSPOT_SIZE, 0)
        glVertex3f( DARKSPOT_SIZE, -DARKSPOT_SIZE, 0)
        glVertex3f( DARKSPOT_SIZE,  DARKSPOT_SIZE, 0)
        glVertex3f(-DARKSPOT_SIZE,  DARKSPOT_SIZE, 0)
        glEnd()
        glPopMatrix()
    glPopMatrix()


def render_greenspots():
    # Draw green, square healing patches on the floor.
    glPushMatrix()
    glColor3f(0.05, 0.8, 0.15)
    for gx, gy in greenspots:
        glPushMatrix()
        glTranslatef(gx, gy, GREENSPOT_Z)
        glBegin(GL_QUADS)
        glVertex3f(-GREENSPOT_SIZE, -GREENSPOT_SIZE, 0)
        glVertex3f( GREENSPOT_SIZE, -GREENSPOT_SIZE, 0)
        glVertex3f( GREENSPOT_SIZE,  GREENSPOT_SIZE, 0)
        glVertex3f(-GREENSPOT_SIZE,  GREENSPOT_SIZE, 0)
        glEnd()
        glPopMatrix()
    glPopMatrix()


def _player_on_greenspot(px, py):
    # AABB check: treat each greenspot as a square.
    for cx, cy in greenspots:
        if abs(px - cx) <= GREENSPOT_SIZE and abs(py - cy) <= GREENSPOT_SIZE:
            return True
    return False


def _apply_greenspot_heal():
    # If a player enters a greenspot, +1 HP (only once per entry).
    global player_hp_a, player_hp_b, player_hp_c
    global _green_inside_a, _green_inside_b, _green_inside_c

    # Player A
    on_a = _player_on_greenspot(player_a_location[0], player_a_location[1])
    if status_a == "active" and on_a and not _green_inside_a:
        player_hp_a += 1
        print("Player A healed on GREENSPOT! HP =", player_hp_a)
        _green_inside_a = True
    elif not on_a:
        _green_inside_a = False

    # Player B
    on_b = _player_on_greenspot(player_b_location[0], player_b_location[1])
    if status_b == "active" and on_b and not _green_inside_b:
        player_hp_b += 1
        print("Player B healed on GREENSPOT! HP =", player_hp_b)
        _green_inside_b = True
    elif not on_b:
        _green_inside_b = False

    # Player C
    on_c = _player_on_greenspot(player_c_location[0], player_c_location[1])
    if status_c == "active" and on_c and not _green_inside_c:
        player_hp_c += 1
        print("Player C healed on GREENSPOT! HP =", player_hp_c)
        _green_inside_c = True
    elif not on_c:
        _green_inside_c = False


def _player_on_darkspot(px, py):
    """Axis-aligned check: treat each darkspot as an 80x80 square."""
    for cx, cy in darkspots:
        if abs(px - cx) <= DARKSPOT_SIZE and abs(py - cy) <= DARKSPOT_SIZE:
            return True
    return False


def _apply_darkspot_damage():
    """If any active player stands on a darkspot, set their HP to 0 (instant KO)."""
    global player_hp_a, player_hp_b, player_hp_c
    if status_a == "active" and _player_on_darkspot(player_a_location[0], player_a_location[1]):
        if player_hp_a != 0:
            print("Player A stepped on a DARKSPOT!")
        player_hp_a = 0
    if status_b == "active" and _player_on_darkspot(player_b_location[0], player_b_location[1]):
        if player_hp_b != 0:
            print("Player B stepped on a DARKSPOT!")
        player_hp_b = 0
    if status_c == "active" and _player_on_darkspot(player_c_location[0], player_c_location[1]):
        if player_hp_c != 0:
            print("Player C stepped on a DARKSPOT!")
        player_hp_c = 0


def render_bullet_a():
    i = 0
    while i < len(bullet_location_a):
        bullet = bullet_location_a[i]
        x = bullet[0]
        y = bullet[1]
        z = bullet[2]
        glPushMatrix()
        glTranslatef(x, y, z)
        glColor3f(1, 0, 0)
        glutSolidCube(10)
        glPopMatrix()
        i += 1


def update_bullet_a():
    global bullet_location_a, bullet_angle_a
    global score_a, demerit_a, status_a
    global player_b_location, player_c_location, player_hp_b, player_hp_c
    global boundary_size, enemies, ENEMY_SIZE

    i = len(bullet_location_a) - 1
    while i >= 0:
        # move
        bullet_location_a[i][0] += bullet_angle_a[i][0] * 0.5
        bullet_location_a[i][1] += bullet_angle_a[i][1] * 0.5

        # enemy hit (+3)
        threshold = ENEMY_SIZE + 10
        j = len(enemies) - 1
        hit_enemy = False
        while j >= 0:
            ex, ey, _ez = enemies[j]
            if abs(bullet_location_a[i][0] - ex) < threshold and                abs(bullet_location_a[i][1] - ey) < threshold:
                score_a += 3
                del enemies[j]
                del bullet_location_a[i]
                del bullet_angle_a[i]
                hit_enemy = True
                break
            j -= 1
        if hit_enemy:
            i -= 1
            continue

        # player hits
        if abs(bullet_location_a[i][0] - player_b_location[0]) < 20 and            abs(bullet_location_a[i][1] - player_b_location[1]) < 20:
            score_a += 1
            print("Hit! score_a =", score_a)
            player_hp_b -= 1
            print("Player B hit by Player A! HP =", player_hp_b)
            del bullet_location_a[i]
            del bullet_angle_a[i]

        elif abs(bullet_location_a[i][0] - player_c_location[0]) < 20 and              abs(bullet_location_a[i][1] - player_c_location[1]) < 20:
            score_a += 1
            print("Hit! score_a =", score_a)
            player_hp_c -= 1
            print("Player C hit by Player A! HP =", player_hp_c)
            del bullet_location_a[i]
            del bullet_angle_a[i]

        elif abs(bullet_location_a[i][0]) > boundary_size or              abs(bullet_location_a[i][1]) > boundary_size:
            if status_a == "active":
                demerit_a += 1
                print("Miss! demerit_a =", demerit_a)
            del bullet_location_a[i]
            del bullet_angle_a[i]
        i -= 1
def render_bullet_b():
    i = 0
    while i < len(bullet_location_b):
        bullet = bullet_location_b[i]
        x = bullet[0]
        y = bullet[1]
        z = bullet[2]
        glPushMatrix()
        glTranslatef(x, y, z)
        glColor3f(1, 0, 0)
        glutSolidCube(10)
        glPopMatrix()
        i += 1


def update_bullet_b():
    global bullet_location_b, bullet_angle_b
    global score_b, demerit_b, status_b
    global player_a_location, player_c_location, player_hp_a, player_hp_c
    global boundary_size, enemies, ENEMY_SIZE

    i = len(bullet_location_b) - 1
    while i >= 0:
        bullet_location_b[i][0] += bullet_angle_b[i][0] * 0.5
        bullet_location_b[i][1] += bullet_angle_b[i][1] * 0.5

        # enemy hit (+3)
        threshold = ENEMY_SIZE + 10
        j = len(enemies) - 1
        hit_enemy = False
        while j >= 0:
            ex, ey, _ez = enemies[j]
            if abs(bullet_location_b[i][0] - ex) < threshold and                abs(bullet_location_b[i][1] - ey) < threshold:
                score_b += 3
                del enemies[j]
                del bullet_location_b[i]
                del bullet_angle_b[i]
                hit_enemy = True
                break
            j -= 1
        if hit_enemy:
            i -= 1
            continue

        if abs(bullet_location_b[i][0] - player_a_location[0]) < 20 and            abs(bullet_location_b[i][1] - player_a_location[1]) < 20:
            score_b += 1
            print("Hit! score_b =", score_b)
            player_hp_a -= 1
            print("Player A hit by Player B! HP =", player_hp_a)
            del bullet_location_b[i]
            del bullet_angle_b[i]

        elif abs(bullet_location_b[i][0] - player_c_location[0]) < 20 and              abs(bullet_location_b[i][1] - player_c_location[1]) < 20:
            score_b += 1
            print("Hit! score_b =", score_b)
            player_hp_c -= 1
            print("Player C hit by Player B! HP =", player_hp_c)
            del bullet_location_b[i]
            del bullet_angle_b[i]

        elif abs(bullet_location_b[i][0]) > boundary_size or              abs(bullet_location_b[i][1]) > boundary_size:
            if status_b == "active":
                demerit_b += 1
                print("Miss! demerit_b =", demerit_b)
            del bullet_location_b[i]
            del bullet_angle_b[i]
        i -= 1
def render_bullet_c():
    i = 0
    while i < len(bullet_location_c):
        bullet = bullet_location_c[i]
        x = bullet[0]
        y = bullet[1]
        z = bullet[2]
        glPushMatrix()
        glTranslatef(x, y, z)
        glColor3f(1, 0, 0)
        glutSolidCube(10)
        glPopMatrix()
        i += 1


def update_bullet_c():
    global bullet_location_c, bullet_angle_c
    global score_c, demerit_c, status_c
    global player_a_location, player_b_location, player_hp_a, player_hp_b
    global boundary_size, enemies, ENEMY_SIZE

    i = len(bullet_location_c) - 1
    while i >= 0:
        bullet_location_c[i][0] += bullet_angle_c[i][0] * 0.5
        bullet_location_c[i][1] += bullet_angle_c[i][1] * 0.5

        # enemy hit (+3)
        threshold = ENEMY_SIZE + 10
        j = len(enemies) - 1
        hit_enemy = False
        while j >= 0:
            ex, ey, _ez = enemies[j]
            if abs(bullet_location_c[i][0] - ex) < threshold and                abs(bullet_location_c[i][1] - ey) < threshold:
                score_c += 3
                del enemies[j]
                del bullet_location_c[i]
                del bullet_angle_c[i]
                hit_enemy = True
                break
            j -= 1
        if hit_enemy:
            i -= 1
            continue

        if abs(bullet_location_c[i][0] - player_b_location[0]) < 20 and            abs(bullet_location_c[i][1] - player_b_location[1]) < 20:
            score_c += 1
            print("Hit! score_c =", score_c)
            player_hp_b -= 1
            print("Player B hit by Player C! HP =", player_hp_b)
            del bullet_location_c[i]
            del bullet_angle_c[i]

        elif abs(bullet_location_c[i][0] - player_a_location[0]) < 20 and              abs(bullet_location_c[i][1] - player_a_location[1]) < 20:
            score_c += 1
            print("Hit! score_c =", score_c)
            player_hp_a -= 1
            print("Player A hit by Player C! HP =", player_hp_a)
            del bullet_location_c[i]
            del bullet_angle_c[i]

        elif abs(bullet_location_c[i][0]) > boundary_size or              abs(bullet_location_c[i][1]) > boundary_size:
            if status_c == "active":
                demerit_c += 1
                print("Miss! demerit_c =", demerit_c)
            del bullet_location_c[i]
            del bullet_angle_c[i]
        i -= 1
def _clamp_to_arena(loc):
    """Keep a [x,y] list within the arena walls for fair movement."""
    inner = boundary_size - CLAMP_MARGIN  # e.g., 280 when boundary_size=300
    loc[0] = max(-inner, min(inner, loc[0]))
    loc[1] = max(-inner, min(inner, loc[1]))



def reset_game():
    """Reset all gameplay state to initial values."""
    global camera_position, first_person, is_game_over, cheat_active, special_vision, fovY
    global boundary_size, rand_var, start_time
    global MOVE_STEP, TURN_STEP, CLAMP_MARGIN
    global bullet_shots, missed_target, bullet_timer, special_vision_angle
    global player_a_location, player_b_location, player_c_location
    global camera_angle_a, camera_angle_b, camera_angle_c
    global player_hp_a, player_hp_b, player_hp_c
    global bullet_location_a, bullet_angle_a, bullet_location_b, bullet_angle_b, bullet_location_c, bullet_angle_c
    global score_a, score_b, score_c, demerit_a, demerit_b, demerit_c
    global x_a, y_a, z_a, x_b, y_b, z_b, x_c, y_c, z_c
    global status_a, status_b, status_c
    global enemies, _last_enemy_spawn

    camera_position = [0, 180, 260]
    first_person = False
    is_game_over = False
    cheat_active = False
    special_vision = False
    fovY = 120
    start_time = time.time()

    # starting positions/angles/health
    player_a_location = [150, 60]
    player_b_location = [-120, 105]
    player_c_location = [-30, -160]
    camera_angle_a = 0
    camera_angle_b = 0
    camera_angle_c = 0

    player_hp_a = 5
    player_hp_b = 5
    player_hp_c = 5

    # bullets
    bullet_location_a = []
    bullet_angle_a = []
    bullet_location_b = []
    bullet_angle_b = []
    bullet_location_c = []
    bullet_angle_c = []
    bullet_shots = 0
    missed_target = 0
    bullet_timer = 0
    special_vision_angle = 0

    # scores/demerits
    score_a = score_b = score_c = 0
    demerit_a = demerit_b = demerit_c = 0

    # scales
    x_a = y_a = z_a = 1
    x_b = y_b = z_b = 1
    x_c = y_c = z_c = 1

    # statuses
    status_a = "active"
    status_b = "active"
    status_c = "active"

    # enemies
    enemies.clear()
    _last_enemy_spawn = 0.0


def keyboardListener(key, x, y):
    global player_a_location, player_b_location, player_c_location
    global camera_angle_a, camera_angle_b, camera_angle_c
    global player_hp_a, is_game_over, bullet_shots, missed_target
    global cheat_active, special_vision, endgame_state, special_vision_angle, camera_position, first_person
    if key == b'r':
        reset_game()
        return


    if is_game_over:
        temp_var = player_hp_a * 1
        return

    # angles per player (movement relative to own heading)
    angle_rad_a = math.radians(camera_angle_a)
    angle_rad_b = math.radians(camera_angle_b)
    angle_rad_c = math.radians(camera_angle_c)

    # Player A movement (W/S)
    if key == b'w':
        player_a_location[0] += MOVE_STEP * math.sin(-angle_rad_a)
        player_a_location[1] += MOVE_STEP * math.cos(-angle_rad_a)
    elif key == b's':
        player_a_location[0] -= MOVE_STEP * math.sin(-angle_rad_a)
        player_a_location[1] -= MOVE_STEP * math.cos(-angle_rad_a)

    # Player B movement (I/K)
    elif key == b'i':
        player_b_location[0] += MOVE_STEP * math.sin(-angle_rad_b)
        player_b_location[1] += MOVE_STEP * math.cos(-angle_rad_b)
    elif key == b'k':
        player_b_location[0] -= MOVE_STEP * math.sin(-angle_rad_b)
        player_b_location[1] -= MOVE_STEP * math.cos(-angle_rad_b)

    # Player C movement (G/B)
    elif key == b'g':
        player_c_location[0] += MOVE_STEP * math.sin(-angle_rad_c)
        player_c_location[1] += MOVE_STEP * math.cos(-angle_rad_c)
    elif key == b'b':
        player_c_location[0] -= MOVE_STEP * math.sin(-angle_rad_c)
        player_c_location[1] -= MOVE_STEP * math.cos(-angle_rad_c)

    # Clamp ALL players inside arena
    _clamp_to_arena(player_a_location)
    _clamp_to_arena(player_b_location)
    _clamp_to_arena(player_c_location)

    if not cheat_active:
        # rotate A (A/D)
        if key == b'a':
            camera_angle_a += TURN_STEP
        elif key == b'd':
            camera_angle_a -= TURN_STEP
        # rotate B (J/L)
        elif key == b'l':
            camera_angle_b += TURN_STEP
        elif key == b'j':
            camera_angle_b -= TURN_STEP
        # rotate C (N/V)
        elif key == b'n':
            camera_angle_c += TURN_STEP
        elif key == b'v':
            camera_angle_c -= TURN_STEP
        else:
            temp_angle = camera_angle_a * 1

    if key == b'c':
        pass

    if key == b'v' and cheat_active and first_person:
        pass


def specialKeyListener(key, x, y):
    if key == GLUT_KEY_UP:
        shoot_by_player_b()
    elif key == GLUT_KEY_RIGHT:
        shoot_by_player_c()


def mouseListener(button, state, x, y):
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN and not is_game_over:
        shoot_by_player_a()
        temp_flag = True


def setupCamera():
    global first_person, camera_angle_a, special_vision, cheat_active, special_vision_angle

    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fovY, 1.25, 0.1, 1500)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    temp_eye = [0, 0, 0]

    if first_person:
        camera_eyeX, camera_eyeY, camera_eyeZ = player_a_location[0], player_a_location[1], 107
        temp_eye = [camera_eyeX, camera_eyeY, camera_eyeZ]

        if cheat_active and special_vision:
            angle = special_vision_angle
        else:
            angle = camera_angle_a

        rad_angle = math.radians(angle)
        enemyX = camera_eyeX + math.sin(-rad_angle) * 100
        enemyY = camera_eyeY + math.cos(-rad_angle) * 100
        enemyZ = camera_eyeZ

        if enemyX or enemyY or enemyZ:
            pass

        gluLookAt(camera_eyeX, camera_eyeY, camera_eyeZ, enemyX, enemyY, enemyZ, 0, 0, 1)
    else:
        x, y, z = camera_position
        temp_eye = [x, y, z]
        gluLookAt(x, y, z, 0, 0, 0, 0, 0, 1)


def idle():
    global bullet_location_a, bullet_angle_a, missed_target, bullet_shots, is_game_over, endgame_state
    global camera_angle_a, cheat_active
    global score_a, score_b, score_c

    if score_a == 20 or score_b == 20 or score_c == 20:
        is_game_over = True

    if is_game_over:
        check_status()

    if not is_game_over:
        check_status()
        update_bullet_a()
        update_bullet_b()
        update_bullet_c()

        _spawn_enemy_if_needed()
        _update_enemies()
        _apply_darkspot_damage()
        _apply_greenspot_heal()
        check_status()

    glutPostRedisplay()


def showScreen():
    global x_a, x_b, x_c
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, 625, 500)

    setupCamera()
    show_boundary()

    # lethal darkspots
    render_darkspots()

    # healing greenspots
    render_greenspots()

   

    t = (time.time() - start_time) * 10
    target_radius = (np.sin(t) + 1) * 0.5 * 5 + 30

    draw_player_a()
    draw_player_b()
    draw_player_c()
    render_enemies()
    if x_a != 0:
        render_bullet_a()
    if x_b != 0:
        render_bullet_b()
    if x_c != 0:
        render_bullet_c()

    render_center_status()
    render_hud()

    glutSwapBuffers()


def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(625, 500)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"Monster Frenzy 3D")

    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)

    # Depth testing already present; no extra OpenGL functions added.
    glEnable(GL_DEPTH_TEST)

    glutMainLoop()


if __name__ == "__main__":
    main()