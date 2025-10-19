from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import random
import numpy as np
import time

# ========= window size / fullscreen control =========
WINDOW_W = 1600
WINDOW_H = 900
FULLSCREEN = True
window_aspect = WINDOW_W / float(WINDOW_H)
# ====================================================

# slightly pulled-back camera to suit the bigger arena
camera_position = [0, 360, 520]  # pairs well with boundary_size=600
first_person = False
is_game_over = False
cheat_active = False
fovY = 120

# bigger arena by default (set to 300 if you want original size)
boundary_size = 600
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
greenspots = [
    (-150, 0),
    (150, 0),
    (0, 150),
]
_green_inside_a = False
_green_inside_b = False
_green_inside_c = False

# tunables + helper for improved feel & collisions
BULLET_SPEED = 3.0          # faster bullets
PLAYER_HIT_RADIUS = 15.0    # tighter than AABB
ENEMY_HIT_RADIUS = ENEMY_SIZE + 5.0


def _near(ax, ay, bx, by, radius):
    """Circle-based proximity check (less forgiving than AABB)."""
    return math.hypot(ax - bx, ay - by) < radius


def show_boundary():
    # ORIGINAL square arena rendering (checkerboard + colored walls)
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
    global is_game_over

    if status_a == "active" and (player_hp_a <= 0 or demerit_a >= 10):
        print(f"Player A LOSES!! \nScore: {score_a}")
        x_a = y_a = z_a = 0
        status_a = "lost"

    elif status_b == "active" and (player_hp_b <= 0 or demerit_b >= 10):
        print(f"Player B LOSES!! \nScore: {score_b}")
        x_b = y_b = z_b = 0
        status_b = "lost"

    elif status_c == "active" and (player_hp_c <= 0 or demerit_c >= 10):
        print(f"Player C LOSES!! \nScore: {score_c}")
        x_c = y_c = z_c = 0
        status_c = "lost"

    # Check winning condition (win at 10)
    if status_a == "active" and score_a >= 10:
        print(f"Player A WINS with Score= 10!")
        x_b = y_b = z_b = 0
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
        x_b = y_b = z_b = 0
        status_c = "won"
        status_a = status_b = "lost"

    # stop game once we have a winner or everyone lost
    if (status_a == "won" or status_b == "won" or status_c == "won") or \
       (status_a == "lost" and status_b == "lost" and status_c == "lost"):
        is_game_over = True

    return None


def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1, 1, 1)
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
    """Top-left HUD: only show the three player lines."""
    def alive_dead(hp, status):
        return "alive" if (status != "lost" and hp > 0) else "dead"

    draw_text(
        10, 760,
        f"Player-1 | Score: {score_a}  HP: {player_hp_a}  Demerits: {demerit_a}  Status: {alive_dead(player_hp_a, status_a)}"
    )
    draw_text(
        10, 730,
        f"Player-2 | Score: {score_b}  HP: {player_hp_b}  Demerits: {demerit_b}  Status: {alive_dead(player_hp_b, status_b)}"
    )
    draw_text(
        10, 700,
        f"Player-3 | Score: {score_c}  HP: {player_hp_c}  Demerits: {demerit_c}  Status: {alive_dead(player_hp_c, status_c)}"
    )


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
        draw_text(430, 400, msg)

# -------- Player models with distinct colors ----------
# A=Red, B=Blue, C=Yellow


def draw_player_a():
    global player_a_location, camera_angle_a
    glPushMatrix()
    glTranslatef(player_a_location[0], player_a_location[1], 30)
    glRotatef(camera_angle_a, 0, 0, 1)
    glScalef(x_a, y_a, z_a)

    # Body (red)
    glPushMatrix()
    glColor3f(0.9, 0.15, 0.15)
    glScalef(1.0, 0.5, 2.0)
    glutSolidCube(30)
    glPopMatrix()

    # Head (skin)
    glPushMatrix()
    glTranslatef(0, 0, 60)
    glColor3f(0.8, 0.5, 0.5)
    glutSolidSphere(15, 20, 20)
    glPopMatrix()

    # Eyes (white)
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

    # Pupils (black)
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

    # Arms (red)
    glPushMatrix()
    glTranslatef(-20, 0, 45)
    glRotatef(-90, 1, 0, 0)
    glColor3f(0.9, 0.15, 0.15)
    gluCylinder(gluNewQuadric(), 5, 5, 30, 10, 10)
    glPopMatrix()
    glPushMatrix()
    glTranslatef(20, 0, 45)
    glRotatef(-90, 1, 0, 0)
    glColor3f(0.9, 0.15, 0.15)
    gluCylinder(gluNewQuadric(), 5, 5, 30, 10, 10)
    glPopMatrix()

    # Legs (darker red)
    glPushMatrix()
    glTranslatef(-10, 0, 0)
    glRotatef(-90, 1, 0, 0)
    glColor3f(0.6, 0.1, 0.1)
    gluCylinder(gluNewQuadric(), 5, 5, 30, 10, 10)
    glPopMatrix()
    glPushMatrix()
    glTranslatef(10, 0, 0)
    glRotatef(-90, 1, 0, 0)
    glColor3f(0.6, 0.1, 0.1)
    gluCylinder(gluNewQuadric(), 5, 5, 30, 10, 10)
    glPopMatrix()

    glPopMatrix()


def draw_player_b():
    global player_b_location, camera_angle_b
    glPushMatrix()
    glTranslatef(player_b_location[0], player_b_location[1], 30)
    glRotatef(camera_angle_b, 0, 0, 1)
    glScalef(x_b, y_b, z_b)

    # Body (blue)
    glPushMatrix()
    glColor3f(0.2, 0.35, 0.95)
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

    # Arms (blue)
    glPushMatrix()
    glTranslatef(-20, 0, 45)
    glRotatef(-90, 1, 0, 0)
    glColor3f(0.2, 0.35, 0.95)
    gluCylinder(gluNewQuadric(), 5, 5, 30, 10, 10)
    glPopMatrix()
    glPushMatrix()
    glTranslatef(20, 0, 45)
    glRotatef(-90, 1, 0, 0)
    glColor3f(0.2, 0.35, 0.95)
    gluCylinder(gluNewQuadric(), 5, 5, 30, 10, 10)
    glPopMatrix()

    # Legs (darker blue)
    glPushMatrix()
    glTranslatef(-10, 0, 0)
    glRotatef(-90, 1, 0, 0)
    glColor3f(0.1, 0.2, 0.55)
    gluCylinder(gluNewQuadric(), 5, 5, 30, 10, 10)
    glPopMatrix()
    glPushMatrix()
    glTranslatef(10, 0, 0)
    glRotatef(-90, 1, 0, 0)
    glColor3f(0.1, 0.2, 0.55)
    gluCylinder(gluNewQuadric(), 5, 5, 30, 10, 10)
    glPopMatrix()

    glPopMatrix()


def draw_player_c():
    global player_c_location, camera_angle_c
    glPushMatrix()
    glTranslatef(player_c_location[0], player_c_location[1], 30)
    glRotatef(camera_angle_c, 0, 0, 1)
    glScalef(x_c, y_c, z_c)

    # Body (yellow)
    glPushMatrix()
    glColor3f(0.95, 0.85, 0.15)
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

    # Arms (yellow)
    glPushMatrix()
    glTranslatef(-20, 0, 45)
    glRotatef(-90, 1, 0, 0)
    glColor3f(0.95, 0.85, 0.15)
    gluCylinder(gluNewQuadric(), 5, 5, 30, 10, 10)
    glPopMatrix()
    glPushMatrix()
    glTranslatef(20, 0, 45)
    glRotatef(-90, 1, 0, 0)
    glColor3f(0.95, 0.85, 0.15)
    gluCylinder(gluNewQuadric(), 5, 5, 30, 10, 10)
    glPopMatrix()

    # Legs (darker yellow/olive)
    glPushMatrix()
    glTranslatef(-10, 0, 0)
    glRotatef(-90, 1, 0, 0)
    glColor3f(0.55, 0.5, 0.1)
    gluCylinder(gluNewQuadric(), 5, 5, 30, 10, 10)
    glPopMatrix()
    glPushMatrix()
    glTranslatef(10, 0, 0)
    glRotatef(-90, 1, 0, 0)
    glColor3f(0.55, 0.5, 0.1)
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
        bullet_location_a.append(
            [player_a_location[0], player_a_location[1], 70])


def shoot_by_player_b():
    global bullet_location_b, bullet_angle_b, camera_angle_b
    radians = math.radians(camera_angle_b)
    dx = math.sin(-radians)
    dy = math.cos(-radians)
    distance = math.sqrt(dx**2 + dy**2)
    if distance != 0:
        bullet_angle_b.append([dx / distance, dy / distance])
        bullet_location_b.append(
            [player_b_location[0], player_b_location[1], 70])


def shoot_by_player_c():
    global bullet_location_c, bullet_angle_c, camera_angle_c
    radians = math.radians(camera_angle_c)
    dx = math.sin(-radians)
    dy = math.cos(-radians)
    distance = math.sqrt(dx**2 + dy**2)
    if distance != 0:
        bullet_angle_c.append([dx / distance, dy / distance])
        bullet_location_c.append(
            [player_c_location[0], player_c_location[1], 70])

# --- enemy look (red body + black eye) ---


def draw_enemy(e):
    x, y = e["pos"]
    glPushMatrix()
    glTranslatef(x, y, 18.0)

    glColor3f(1.0, 0.2, 0.2)
    gluSphere(gluNewQuadric(), ENEMY_SIZE, 14, 14)

    glTranslatef(0, 0, 0.9 * ENEMY_SIZE)
    glColor3f(0.0, 0.0, 0.0)
    gluSphere(gluNewQuadric(), 0.55 * ENEMY_SIZE, 12, 12)

    glPopMatrix()


def render_enemies():
    glPushMatrix()
    for ex, ey, ez in enemies:
        draw_enemy({"pos": (ex, ey)})
    glPopMatrix()


def _spawn_enemy_if_needed():
    """Spawn an enemy at a random arena edge at controlled cadence."""
    global _last_enemy_spawn
    now = time.time()
    if len(enemies) >= MAX_ENEMIES:
        return
    if now - _last_enemy_spawn < ENEMY_MIN_SPAWN_GAP:
        return
    if random.random() > 0.25:
        return

    inner = boundary_size - CLAMP_MARGIN
    side = random.randint(0, 3)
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


# --------- Player 1 Reflect Shield (Thorns) ----------
# Duration 5s, Cooldown 18s, Key: Z
P1_SHIELD_DURATION = 5.0
P1_SHIELD_COOLDOWN = 18.0
p1_shield_until = 0.0
p1_shield_ready_at = 0.0


def _update_enemies():
    """Move enemies toward arena center and handle player collisions."""
    global player_hp_a, player_hp_b, player_hp_c, score_a

    # If frozen by Player 3 cheat, skip movement and collision entirely
    if time.time() < enemy_freeze_until:
        return

    i = len(enemies) - 1
    while i >= 0:
        ex, ey, ez = enemies[i]
        dx, dy = -ex, -ey
        dist = math.hypot(dx, dy)
        if dist > 0.0001:
            ex += (dx / dist) * ENEMY_SPEED
            ey += (dy / dist) * ENEMY_SPEED

        loc = [ex, ey]
        _clamp_to_arena(loc)
        ex, ey = loc[0], loc[1]

        collided = False
        # --- P1 Reflect Shield behavior ---
        if status_a == "active" and _near(ex, ey, player_a_location[0], player_a_location[1], ENEMY_HIT_RADIUS):
            if time.time() < p1_shield_until:
                score_a += 2
                print("P1 Reflect Shield destroyed an enemy! +2 score (score_a =", score_a, ")")
                collided = True
            else:
                player_hp_a -= 3
                print("Player A hit by ENEMY! HP =", player_hp_a)
                collided = True

        elif status_b == "active" and _near(ex, ey, player_b_location[0], player_b_location[1], ENEMY_HIT_RADIUS):
            player_hp_b -= 3
            print("Player B hit by ENEMY! HP =", player_hp_b)
            collided = True

        elif status_c == "active" and _near(ex, ey, player_c_location[0], player_c_location[1], ENEMY_HIT_RADIUS):
            player_hp_c -= 3
            print("Player C hit by ENEMY! HP =", player_hp_c)
            collided = True

        if collided or dist < 5:
            del enemies[i]
        else:
            enemies[i] = [ex, ey, ez]
        i -= 1


def render_darkspots():
    glPushMatrix()
    glColor3f(0.05, 0.05, 0.05)
    for dx, dy in darkspots:
        glPushMatrix()
        glTranslatef(dx, dy, DARKSPOT_Z)
        glBegin(GL_QUADS)
        glVertex3f(-DARKSPOT_SIZE, -DARKSPOT_SIZE, 0)
        glVertex3f(DARKSPOT_SIZE, -DARKSPOT_SIZE, 0)
        glVertex3f(DARKSPOT_SIZE,  DARKSPOT_SIZE, 0)
        glVertex3f(-DARKSPOT_SIZE,  DARKSPOT_SIZE, 0)
        glEnd()
        glPopMatrix()
    glPopMatrix()


def render_greenspots():
    glPushMatrix()
    glColor3f(0.05, 0.8, 0.15)
    for gx, gy in greenspots:
        glPushMatrix()
        glTranslatef(gx, gy, GREENSPOT_Z)
        glBegin(GL_QUADS)
        glVertex3f(-GREENSPOT_SIZE, -GREENSPOT_SIZE, 0)
        glVertex3f(GREENSPOT_SIZE, -GREENSPOT_SIZE, 0)
        glVertex3f(GREENSPOT_SIZE,  GREENSPOT_SIZE, 0)
        glVertex3f(-GREENSPOT_SIZE,  GREENSPOT_SIZE, 0)
        glEnd()
        glPopMatrix()
    glPopMatrix()

# --------- Player 2 Portable Greenzone (cheat) ----------


def render_portable_greenzone():
    if p2_green_active and time.time() < p2_green_expires_at:
        gx, gy = p2_green_pos
        glPushMatrix()
        glColor3f(0.05, 0.9, 0.25)
        glTranslatef(gx, gy, GREENSPOT_Z)
        glBegin(GL_QUADS)
        glVertex3f(-GREENSPOT_SIZE, -GREENSPOT_SIZE, 0)
        glVertex3f(GREENSPOT_SIZE, -GREENSPOT_SIZE, 0)
        glVertex3f(GREENSPOT_SIZE,  GREENSPOT_SIZE, 0)
        glVertex3f(-GREENSPOT_SIZE,  GREENSPOT_SIZE, 0)
        glEnd()
        glPopMatrix()


def _player_on_greenspot(px, py):
    for cx, cy in greenspots:
        if abs(px - cx) <= GREENSPOT_SIZE and abs(py - cy) <= GREENSPOT_SIZE:
            return True
    if p2_green_active and time.time() < p2_green_expires_at:
        gx, gy = p2_green_pos
        if abs(px - gx) <= GREENSPOT_SIZE and abs(py - gy) <= GREENSPOT_SIZE:
            return True
    return False


def _apply_greenspot_heal():
    global player_hp_a, player_hp_b, player_hp_c
    global _green_inside_a, _green_inside_b, _green_inside_c

    on_a = _player_on_greenspot(player_a_location[0], player_a_location[1])
    if status_a == "active" and on_a and not _green_inside_a:
        player_hp_a += 1
        print("Player A healed on GREENSPOT! HP =", player_hp_a)
        _green_inside_a = True
    elif not on_a:
        _green_inside_a = False

    on_b = _player_on_greenspot(player_b_location[0], player_b_location[1])
    if status_b == "active" and on_b and not _green_inside_b:
        player_hp_b += 1
        print("Player B healed on GREENSPOT! HP =", player_hp_b)
        _green_inside_b = True
    elif not on_b:
        _green_inside_b = False

    on_c = _player_on_greenspot(player_c_location[0], player_c_location[1])
    if status_c == "active" and on_c and not _green_inside_c:
        player_hp_c += 1
        print("Player C healed on GREENSPOT! HP =", player_hp_c)
        _green_inside_c = True
    elif not on_c:
        _green_inside_c = False


def _player_on_darkspot(px, py):
    for cx, cy in darkspots:
        if abs(px - cx) <= DARKSPOT_SIZE and abs(py - cy) <= DARKSPOT_SIZE:
            return True
    return False


def _apply_darkspot_damage():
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
        bullet_location_a[i][0] += bullet_angle_a[i][0] * BULLET_SPEED
        bullet_location_a[i][1] += bullet_angle_a[i][1] * BULLET_SPEED

        j = len(enemies) - 1
        hit_enemy = False
        while j >= 0:
            ex, ey, _ez = enemies[j]
            if _near(bullet_location_a[i][0], bullet_location_a[i][1], ex, ey, ENEMY_HIT_RADIUS):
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

        if _near(bullet_location_a[i][0], bullet_location_a[i][1], player_b_location[0], player_b_location[1], PLAYER_HIT_RADIUS):
            score_a += 1
            print("Hit! score_a =", score_a)
            player_hp_b -= 1
            print("Player B hit by Player A! HP =", player_hp_b)
            del bullet_location_a[i]
            del bullet_angle_a[i]

        elif _near(bullet_location_a[i][0], bullet_location_a[i][1], player_c_location[0], player_c_location[1], PLAYER_HIT_RADIUS):
            score_a += 1
            print("Hit! score_a =", score_a)
            player_hp_c -= 1
            print("Player C hit by Player A! HP =", player_hp_c)
            del bullet_location_a[i]
            del bullet_angle_a[i]

        elif abs(bullet_location_a[i][0]) > boundary_size or abs(bullet_location_a[i][1]) > boundary_size:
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
        bullet_location_b[i][0] += bullet_angle_b[i][0] * BULLET_SPEED
        bullet_location_b[i][1] += bullet_angle_b[i][1] * BULLET_SPEED

        j = len(enemies) - 1
        hit_enemy = False
        while j >= 0:
            ex, ey, _ez = enemies[j]
            if _near(bullet_location_b[i][0], bullet_location_b[i][1], ex, ey, ENEMY_HIT_RADIUS):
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

        if _near(bullet_location_b[i][0], bullet_location_b[i][1], player_a_location[0], player_a_location[1], PLAYER_HIT_RADIUS):
            score_b += 1
            print("Hit! score_b =", score_b)
            player_hp_a -= 1
            print("Player A hit by Player B! HP =", player_hp_a)
            del bullet_location_b[i]
            del bullet_angle_b[i]

        elif _near(bullet_location_b[i][0], bullet_location_b[i][1], player_c_location[0], player_c_location[1], PLAYER_HIT_RADIUS):
            score_b += 1
            print("Hit! score_b =", score_b)
            player_hp_c -= 1
            print("Player C hit by Player B! HP =", player_hp_c)
            del bullet_location_b[i]
            del bullet_angle_b[i]

        elif abs(bullet_location_b[i][0]) > boundary_size or abs(bullet_location_b[i][1]) > boundary_size:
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
        bullet_location_c[i][0] += bullet_angle_c[i][0] * BULLET_SPEED
        bullet_location_c[i][1] += bullet_angle_c[i][1] * BULLET_SPEED

        j = len(enemies) - 1
        hit_enemy = False
        while j >= 0:
            ex, ey, _ez = enemies[j]
            if _near(bullet_location_c[i][0], bullet_location_c[i][1], ex, ey, ENEMY_HIT_RADIUS):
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

        if _near(bullet_location_c[i][0], bullet_location_c[i][1], player_b_location[0], player_b_location[1], PLAYER_HIT_RADIUS):
            score_c += 1
            print("Hit! score_c =", score_c)
            player_hp_b -= 1
            print("Player B hit by Player C! HP =", player_hp_b)
            del bullet_location_c[i]
            del bullet_angle_c[i]

        elif _near(bullet_location_c[i][0], bullet_location_c[i][1], player_a_location[0], player_a_location[1], PLAYER_HIT_RADIUS):
            score_c += 1
            print("Hit! score_c =", score_c)
            player_hp_a -= 1
            print("Player A hit by Player C! HP =", player_hp_a)
            del bullet_location_c[i]
            del bullet_angle_c[i]

        elif abs(bullet_location_c[i][0]) > boundary_size or abs(bullet_location_c[i][1]) > boundary_size:
            if status_c == "active":
                demerit_c += 1
                print("Miss! demerit_c =", demerit_c)
            del bullet_location_c[i]
            del bullet_angle_c[i]
        i -= 1


def _clamp_to_arena(loc):
    """Keep a [x,y] list within the arena walls for fair movement."""
    inner = boundary_size - CLAMP_MARGIN
    loc[0] = max(-inner, min(inner, loc[0]))
    loc[1] = max(-inner, min(inner, loc[1]))


def reset_game():
    """Reset all gameplay state to initial values."""
    global camera_position, first_person, is_game_over, cheat_active, fovY
    global boundary_size, rand_var, start_time
    global MOVE_STEP, TURN_STEP, CLAMP_MARGIN
    global bullet_shots, missed_target, bullet_timer
    global player_a_location, player_b_location, player_c_location
    global camera_angle_a, camera_angle_b, camera_angle_c
    global player_hp_a, player_hp_b, player_hp_c
    global bullet_location_a, bullet_angle_a, bullet_location_b, bullet_angle_b, bullet_location_c, bullet_angle_c
    global score_a, score_b, score_c, demerit_a, demerit_b, demerit_c
    global x_a, y_a, z_a, x_b, y_b, z_b, x_c, y_c, z_c
    global status_a, status_b, status_c
    global enemies, _last_enemy_spawn
    # cheats state
    global p2_green_active, p2_green_pos, p2_green_expires_at, p2_green_ready_at
    global enemy_freeze_until, p3_freeze_ready_at
    global p1_shield_until, p1_shield_ready_at

    camera_position = [0, 360, 520]
    first_person = False
    is_game_over = False
    cheat_active = False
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

    # cheats: reset
    p2_green_active = False
    p2_green_pos = [0.0, 0.0]
    p2_green_expires_at = 0.0
    p2_green_ready_at = 0.0
    enemy_freeze_until = 0.0
    p3_freeze_ready_at = 0.0

    p1_shield_until = 0.0
    p1_shield_ready_at = 0.0


# -------- Cheats configuration (constants) ----------
# (P1 Reflect Shield configured above)
P2_GREEN_DURATION = 6.0        # seconds the portable greenzone lasts
P2_GREEN_COOLDOWN = 10.0       # seconds before P2 can deploy again
P3_FREEZE_DURATION = 4.0       # seconds enemies are frozen
P3_FREEZE_COOLDOWN = 10.0      # seconds before freeze can be used again

# cheats state vars (initialized in reset_game too for safety)
p2_green_active = False
p2_green_pos = [0.0, 0.0]
p2_green_expires_at = 0.0
p2_green_ready_at = 0.0

enemy_freeze_until = 0.0
p3_freeze_ready_at = 0.0


def keyboardListener(key, x, y):
    global player_a_location, player_b_location, player_c_location
    global camera_angle_a, camera_angle_b, camera_angle_c
    global player_hp_a, is_game_over, bullet_shots, missed_target
    global cheat_active, endgame_state, camera_position, first_person
    global p2_green_active, p2_green_pos, p2_green_expires_at, p2_green_ready_at
    global enemy_freeze_until, p3_freeze_ready_at
    global p1_shield_until, p1_shield_ready_at

    # Reset
    if key == b'r':
        reset_game()
        return

    # View / debug toggles
    if key == b'f':  # First-person toggle (Player A)
        first_person = not first_person
        return
    if key == b't':  # Global cheat toggle (kept from your code)
        cheat_active = not cheat_active
        return

    # === SHOOT KEYS ===
    if key == b'e':      # Player 1 shoots with 'E'
        shoot_by_player_a()
        return
    if key == b' ':      # Player 2 shoots with Space
        shoot_by_player_b()
        return
    if key == b'+':      # Player 3 shoots with '+'
        shoot_by_player_c()
        return
    # ===================

    # === CHEAT KEYS ===
    # P1: Reflect Shield (Z)
    if key in (b'z', b'Z'):
        now = time.time()
        if now >= p1_shield_ready_at:
            p1_shield_until = now + P1_SHIELD_DURATION
            p1_shield_ready_at = now + P1_SHIELD_COOLDOWN
            print(f"P1 Reflect Shield ACTIVATED ({P1_SHIELD_DURATION}s)")
        else:
            print(f"P1 Shield cooldown: {int(p1_shield_ready_at - now)}s remaining")
        return

    # P2: Portable Greenzone (M)
    if key in (b'm', b'M'):
        now = time.time()
        if now >= p2_green_ready_at:
            p2_green_active = True
            p2_green_pos = [player_b_location[0], player_b_location[1]]
            p2_green_expires_at = now + P2_GREEN_DURATION
            p2_green_ready_at = now + P2_GREEN_COOLDOWN
            print(f"P2 Portable Greenzone DEPLOYED at {p2_green_pos} (for {P2_GREEN_DURATION}s)")
        else:
            print(f"P2 Greenzone cooldown: {int(p2_green_ready_at - now)}s remaining")
        return

    # P3: Enemy Freeze (/)
    if key == b'/':
        now = time.time()
        if now >= p3_freeze_ready_at:
            enemy_freeze_until = now + P3_FREEZE_DURATION
            p3_freeze_ready_at = now + P3_FREEZE_COOLDOWN
            print(f"P3 Enemy Freeze ACTIVATED ({P3_FREEZE_DURATION}s)")
        else:
            print(f"P3 Freeze cooldown: {int(p3_freeze_ready_at - now)}s remaining")
        return
    # ===================

    if is_game_over:
        temp_var = player_hp_a * 1
        return

    # Movement relative to each player's own heading
    angle_rad_a = math.radians(camera_angle_a)
    angle_rad_b = math.radians(camera_angle_b)
    angle_rad_c = math.radians(camera_angle_c)

    # Player 1 movement (W/S move forward/back; A/D rotate)
    if key == b'w':
        player_a_location[0] += MOVE_STEP * math.sin(-angle_rad_a)
        player_a_location[1] += MOVE_STEP * math.cos(-angle_rad_a)
    elif key == b's':
        player_a_location[0] -= MOVE_STEP * math.sin(-angle_rad_a)
        player_a_location[1] -= MOVE_STEP * math.cos(-angle_rad_a)

    # Player 2 movement (I/K move; J/L rotate)
    elif key == b'i':
        player_b_location[0] += MOVE_STEP * math.sin(-angle_rad_b)
        player_b_location[1] += MOVE_STEP * math.cos(-angle_rad_b)
    elif key == b'k':
        player_b_location[0] -= MOVE_STEP * math.sin(-angle_rad_b)
        player_b_location[1] -= MOVE_STEP * math.cos(-angle_rad_b)

    # Player 3 legacy movement (G/B move; N/V rotate)
    elif key == b'g':
        player_c_location[0] += MOVE_STEP * math.sin(-angle_rad_c)
        player_c_location[1] += MOVE_STEP * math.cos(-angle_rad_c)
    elif key == b'b':
        player_c_location[0] -= MOVE_STEP * math.sin(-angle_rad_c)
        player_c_location[1] -= MOVE_STEP * math.cos(-angle_rad_c)

    # Rotations (blocked when cheat_active)
    if not cheat_active:
        if key == b'a':
            camera_angle_a += TURN_STEP
        elif key == b'd':
            camera_angle_a -= TURN_STEP
        elif key == b'l':
            camera_angle_b += TURN_STEP
        elif key == b'j':
            camera_angle_b -= TURN_STEP
        elif key == b'n':
            camera_angle_c += TURN_STEP
        elif key == b'v':
            camera_angle_c -= TURN_STEP

    _clamp_to_arena(player_a_location)
    _clamp_to_arena(player_b_location)
    _clamp_to_arena(player_c_location)

    if key == b'c':
        pass
    if key == b'v' and cheat_active and first_person:
        pass


def specialKeyListener(key, x, y):
    global player_c_location, camera_angle_c, cheat_active

    angle_rad_c = math.radians(camera_angle_c)

    if key == GLUT_KEY_UP:
        player_c_location[0] += MOVE_STEP * math.sin(-angle_rad_c)
        player_c_location[1] += MOVE_STEP * math.cos(-angle_rad_c)
    elif key == GLUT_KEY_DOWN:
        player_c_location[0] -= MOVE_STEP * math.sin(-angle_rad_c)
        player_c_location[1] -= MOVE_STEP * math.cos(-angle_rad_c)
    elif key == GLUT_KEY_LEFT and not cheat_active:
        camera_angle_c += TURN_STEP
    elif key == GLUT_KEY_RIGHT and not cheat_active:
        camera_angle_c -= TURN_STEP

    _clamp_to_arena(player_c_location)


def mouseListener(button, state, x, y):
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN and not is_game_over:
        shoot_by_player_a()
        temp_flag = True


# ========= reshape so big windows render correctly =========
def reshape(w, h):
    global WINDOW_W, WINDOW_H, window_aspect
    if h == 0:
        h = 1
    WINDOW_W, WINDOW_H = int(w), int(h)
    window_aspect = WINDOW_W / float(WINDOW_H)
    glViewport(0, 0, WINDOW_W, WINDOW_H)
# ==========================================================


def setupCamera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fovY, window_aspect, 0.1, boundary_size * 6.0)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    if first_person:
        camera_eyeX, camera_eyeY, camera_eyeZ = player_a_location[0], player_a_location[1], 107
        angle = camera_angle_a
        rad_angle = math.radians(angle)
        lookX = camera_eyeX + math.sin(-rad_angle) * 100
        lookY = camera_eyeY + math.cos(-rad_angle) * 100
        lookZ = camera_eyeZ
        gluLookAt(camera_eyeX, camera_eyeY, camera_eyeZ,
                  lookX, lookY, lookZ, 0, 0, 1)
    else:
        x, y, z = camera_position
        gluLookAt(x, y, z, 0, 0, 0, 0, 0, 1)


def idle():
    global bullet_location_a, bullet_angle_a, missed_target, bullet_shots, is_game_over, endgame_state
    global camera_angle_a, cheat_active
    global score_a, score_b, score_c
    global p2_green_active, p2_green_expires_at

    if score_a >= 10 or score_b >= 10 or score_c >= 10:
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
        _apply_greenspots_heal = _apply_greenspot_heal
        _apply_greenspot_heal()
        check_status()

        if p2_green_active and time.time() >= p2_green_expires_at:
            p2_green_active = False

    glutPostRedisplay()


def showScreen():
    global x_a, x_b, x_c
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, int(WINDOW_W), int(WINDOW_H))

    setupCamera()
    show_boundary()

    render_darkspots()
    render_greenspots()
    render_portable_greenzone()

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
    glutInitWindowSize(int(WINDOW_W), int(WINDOW_H))
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"Monster Frenzy 3D")

    if FULLSCREEN:
        glutFullScreen()

    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)
    glutReshapeFunc(reshape)

    glEnable(GL_DEPTH_TEST)

    glutMainLoop()


if __name__ == "__main__":
    main()
