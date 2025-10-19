from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import random
import numpy as np
import time

# =========================
# Window & View config
# =========================
FULLSCREEN = False                # set True for true fullscreen
WINDOW_W = 1280                  # initial size (we'll "maximize" after create)
WINDOW_H = 720

# -------------------------
# Camera (overhead & FP)
# -------------------------
# original fixed camera was [0,360,520]; we parametrize it now so you can rotate 0..360°
CAMERA_YAW_DEG = 0.0            # 0° means camera sits at (x=0, y=+radius)
CAMERA_RADIUS = 360.0          # horizontal distance from arena center (x,y)
CAMERA_HEIGHT_Z = 520.0          # how high above the board the camera is
CAMERA_YAW_STEP = 5.0            # degrees per tap of [ or ]
CAMERA_ZOOM_STEP = 30.0           # change in radius per tap of - or =
CAMERA_MIN_R = 220.0
CAMERA_MAX_R = 1200.0

# slightly pulled-back camera to suit the bigger arena
# kept for compatibility; not used when overhead rotates
camera_position = [0, 360, 520]
first_person = False
is_game_over = False
cheat_debug_toggle = False        # left in place, but not used to block anything
fovY = 120                        # vertical field-of-view in degrees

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

# =========================
# Enemies
# =========================
enemies = []
MAX_ENEMIES = 8
ENEMY_SPEED = 1.2
ENEMY_SIZE = 22
_last_enemy_spawn = 0.0
ENEMY_MIN_SPAWN_GAP = 1.0

# =========================
# Darkspots (instant KO) & Greenspots (heal-on-enter)
# =========================
DARKSPOT_SIZE = 40
DARKSPOT_Z = 0.5
darkspots = [
    (-220, -220),
    (220, 220),
    (-220, 220),
    (220, -220),
    (0, 0),
]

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

# =========================
# Bullet tuning & hit helper
# =========================
BULLET_SPEED = 3.0          # faster bullets
PLAYER_HIT_RADIUS = 15.0    # circle proximity
ENEMY_HIT_RADIUS = ENEMY_SIZE + 5.0


def _near(ax, ay, bx, by, radius):
    return math.hypot(ax - bx, ay - by) < radius


# =========================
# Cheats (as in your last accepted version)
# =========================
# P1: Reflect Shield (Thorns) — Z key
P1_REFLECT_ACTIVE = False
P1_REFLECT_STARTED = 0.0
P1_REFLECT_DURATION = 5.0
P1_REFLECT_COOLDOWN = 18.0
P1_REFLECT_LAST_END = -9999.0   # last time it ended, for cooldown gate

# P2: Portable Greenzone — M key
P2_ZONE_ACTIVE = False
P2_ZONE_CENTER = [0.0, 0.0]
P2_ZONE_RADIUS = 60.0
P2_ZONE_STARTED = 0.0
P2_ZONE_DURATION = 6.0
P2_ZONE_COOLDOWN = 18.0
P2_ZONE_LAST_END = -9999.0

# P3: Enemy Freeze — '/' key
P3_FREEZE_ACTIVE = False
P3_FREEZE_STARTED = 0.0
P3_FREEZE_DURATION = 4.0
P3_FREEZE_COOLDOWN = 18.0
P3_FREEZE_LAST_END = -9999.0

# =========================
# Arena drawing (unchanged look)
# =========================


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

    glColor3f(0.95, 0.45, 0.20)  # left wall
    glBegin(GL_QUADS)
    glVertex3f(boundary_size, -boundary_size, 0)
    glVertex3f(boundary_size, boundary_size, 0)
    glVertex3f(boundary_size + wall_width, boundary_size, wall_z)
    glVertex3f(boundary_size + wall_width, -boundary_size, wall_z)
    glEnd()

    glColor3f(0.20, 0.55, 0.95)  # right wall
    glBegin(GL_QUADS)
    glVertex3f(-boundary_size - wall_width, -boundary_size, 0)
    glVertex3f(-boundary_size - wall_width, boundary_size, 0)
    glVertex3f(-boundary_size, boundary_size, wall_z)
    glVertex3f(-boundary_size, -boundary_size, wall_z)
    glEnd()

    glColor3f(0.20, 0.80, 0.35)  # bottom wall
    glBegin(GL_QUADS)
    glVertex3f(-boundary_size, -boundary_size, 0)
    glVertex3f(boundary_size, -boundary_size, 0)
    glVertex3f(boundary_size, -boundary_size - wall_width, wall_z)
    glVertex3f(-boundary_size, -boundary_size - wall_width, wall_z)
    glEnd()

    glColor3f(0.70, 0.20, 0.80)  # top wall
    glBegin(GL_QUADS)
    glVertex3f(-boundary_size, boundary_size, 0)
    glVertex3f(boundary_size, boundary_size, 0)
    glVertex3f(boundary_size, boundary_size + wall_width, wall_z)
    glVertex3f(-boundary_size, boundary_size + wall_width, wall_z)
    glEnd()

# =========================
# Status & HUD (3 lines only, as you requested)
# =========================


def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1, 1, 1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    # adapt to window size
    w = glutGet(GLUT_WINDOW_WIDTH)
    h = glutGet(GLUT_WINDOW_HEIGHT)
    gluOrtho2D(0, max(1000, w), 0, max(800, h))
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glRasterPos2f(x, h - y)  # y from top
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


def render_hud():
    def alive_dead(hp, status):
        return "alive" if (status != "lost" and hp > 0) else "dead"
    a_status = alive_dead(player_hp_a, status_a)
    b_status = alive_dead(player_hp_b, status_b)
    c_status = alive_dead(player_hp_c, status_c)

    draw_text(
        12, 26, f"Player-1 | Score: {score_a}  HP: {player_hp_a}  Demerits: {demerit_a}  Status: {a_status}")
    draw_text(
        12, 52, f"Player-2 | Score: {score_b}  HP: {player_hp_b}  Demerits: {demerit_b}  Status: {b_status}")
    draw_text(
        12, 78, f"Player-3 | Score: {score_c}  HP: {player_hp_c}  Demerits: {demerit_c}  Status: {c_status}")


def render_center_status():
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
        draw_text(430, 200, msg)

# =========================
# Players (colors you settled on: P1=Green, P2=Blue, P3=Yellow)
# =========================


def _draw_humanoid(body_rgb):
    # Body
    glPushMatrix()
    glColor3f(*body_rgb)
    glScalef(1.0, 0.5, 2.0)
    glutSolidCube(30)
    glPopMatrix()
    # Head
    glPushMatrix()
    glTranslatef(0, 0, 60)
    glColor3f(0.9, 0.9, 0.9)
    glutSolidSphere(15, 20, 20)
    glPopMatrix()
    # Eyes (white)
    for ex in (-5, 5):
        glPushMatrix()
        glTranslatef(ex, 7, 65)
        glColor3f(1, 1, 1)
        glutSolidSphere(3, 10, 10)
        glPopMatrix()
    # Pupils (black)
    for ex in (-5, 5):
        glPushMatrix()
        glTranslatef(ex, 7, 65)
        glColor3f(0, 0, 0)
        glutSolidSphere(1.5, 10, 10)
        glPopMatrix()
    # Arms
    for ax in (-20, 20):
        glPushMatrix()
        glTranslatef(ax, 0, 45)
        glRotatef(-90, 1, 0, 0)
        glColor3f(*body_rgb)
        gluCylinder(gluNewQuadric(), 5, 5, 30, 10, 10)
        glPopMatrix()
    # Legs
    for lx in (-10, 10):
        glPushMatrix()
        glTranslatef(lx, 0, 0)
        glRotatef(-90, 1, 0, 0)
        glColor3f(*[c*0.7 for c in body_rgb])
        gluCylinder(gluNewQuadric(), 5, 5, 30, 10, 10)
        glPopMatrix()


def draw_player_a():
    glPushMatrix()
    glTranslatef(player_a_location[0], player_a_location[1], 30)
    glRotatef(camera_angle_a, 0, 0, 1)
    glScalef(x_a, y_a, z_a)
    _draw_humanoid((0.10, 0.80, 0.20))   # GREEN
    glPopMatrix()


def draw_player_b():
    glPushMatrix()
    glTranslatef(player_b_location[0], player_b_location[1], 30)
    glRotatef(camera_angle_b, 0, 0, 1)
    glScalef(x_b, y_b, z_b)
    _draw_humanoid((0.20, 0.50, 0.95))   # BLUE
    glPopMatrix()


def draw_player_c():
    glPushMatrix()
    glTranslatef(player_c_location[0], player_c_location[1], 30)
    glRotatef(camera_angle_c, 0, 0, 1)
    glScalef(x_c, y_c, z_c)
    _draw_humanoid((0.95, 0.85, 0.15))   # YELLOW
    glPopMatrix()

# =========================
# Shooting
# =========================


def shoot_by_player_a():
    radians = math.radians(camera_angle_a)
    dx = math.sin(-radians)
    dy = math.cos(-radians)
    d = math.hypot(dx, dy)
    if d:
        bullet_angle_a.append([dx/d, dy/d])
        bullet_location_a.append(
            [player_a_location[0], player_a_location[1], 70])


def shoot_by_player_b():
    radians = math.radians(camera_angle_b)
    dx = math.sin(-radians)
    dy = math.cos(-radians)
    d = math.hypot(dx, dy)
    if d:
        bullet_angle_b.append([dx/d, dy/d])
        bullet_location_b.append(
            [player_b_location[0], player_b_location[1], 70])


def shoot_by_player_c():
    radians = math.radians(camera_angle_c)
    dx = math.sin(-radians)
    dy = math.cos(-radians)
    d = math.hypot(dx, dy)
    if d:
        bullet_angle_c.append([dx/d, dy/d])
        bullet_location_c.append(
            [player_c_location[0], player_c_location[1], 70])

# =========================
# Enemy rendering (red orb + black eye)
# =========================


def render_enemies():
    glPushMatrix()
    for ex, ey, ez in enemies:
        glPushMatrix()
        glTranslatef(ex, ey, ez)
        glColor3f(1.0, 0.2, 0.2)
        glutSolidSphere(ENEMY_SIZE, 16, 16)
        glTranslatef(0, 0, ENEMY_SIZE * 0.8)
        glColor3f(0, 0, 0)
        glutSolidSphere(ENEMY_SIZE * 0.2, 10, 10)
        glPopMatrix()
    glPopMatrix()


def _spawn_enemy_if_needed():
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

# =========================
# Cheats lifecycle helpers
# =========================


def _tick_cheats():
    """Handle durations/cooldowns."""
    global P1_REFLECT_ACTIVE, P1_REFLECT_LAST_END
    global P2_ZONE_ACTIVE, P2_ZONE_LAST_END
    global P3_FREEZE_ACTIVE, P3_FREEZE_LAST_END

    now = time.time()

    # P1 Reflect
    if P1_REFLECT_ACTIVE and (now - P1_REFLECT_STARTED) > P1_REFLECT_DURATION:
        P1_REFLECT_ACTIVE = False
        P1_REFLECT_LAST_END = now

    # P2 Zone
    if P2_ZONE_ACTIVE and (now - P2_ZONE_STARTED) > P2_ZONE_DURATION:
        P2_ZONE_ACTIVE = False
        P2_ZONE_LAST_END = now

    # P3 Freeze
    if P3_FREEZE_ACTIVE and (now - P3_FREEZE_STARTED) > P3_FREEZE_DURATION:
        P3_FREEZE_ACTIVE = False
        P3_FREEZE_LAST_END = now


def _render_portable_greenzone():
    if not P2_ZONE_ACTIVE:
        return
    glPushMatrix()
    glTranslatef(P2_ZONE_CENTER[0], P2_ZONE_CENTER[1], 0.6)
    glColor3f(0.1, 0.95, 0.25)
    glBegin(GL_QUADS)
    s = P2_ZONE_RADIUS
    glVertex3f(-s, -s, 0)
    glVertex3f(s, -s, 0)
    glVertex3f(s,  s, 0)
    glVertex3f(-s,  s, 0)
    glEnd()
    glPopMatrix()

# =========================
# Enemies update (includes cheat hooks)
# =========================


def _update_enemies():
    global player_hp_a, player_hp_b, player_hp_c, score_a

    now = time.time()
    i = len(enemies) - 1
    while i >= 0:
        ex, ey, ez = enemies[i]

        # P3 Enemy Freeze: stop movement
        if not P3_FREEZE_ACTIVE:
            dx, dy = -ex, -ey
            dist = math.hypot(dx, dy)
            if dist > 0.0001:
                ex += (dx / dist) * ENEMY_SPEED
                ey += (dy / dist) * ENEMY_SPEED

            # clamp into arena
            loc = [ex, ey]
            _clamp_to_arena(loc)
            ex, ey = loc[0], loc[1]

        # collisions
        remove_enemy = False

        # --- P1 reflect shield (thorns) ---
        if status_a == "active" and _near(ex, ey, player_a_location[0], player_a_location[1], ENEMY_HIT_RADIUS):
            if P1_REFLECT_ACTIVE:
                # enemy dies; player A unharmed; small reward
                score_a += 2
                print(
                    "P1 Reflect Shield destroyed an enemy! +2 score (score_a =", score_a, ")")
                remove_enemy = True
            else:
                player_hp_a -= 3
                print("Player A hit by ENEMY! HP =", player_hp_a)
                remove_enemy = True

        elif status_b == "active" and _near(ex, ey, player_b_location[0], player_b_location[1], ENEMY_HIT_RADIUS):
            player_hp_b -= 3
            print("Player B hit by ENEMY! HP =", player_hp_b)
            remove_enemy = True

        elif status_c == "active" and _near(ex, ey, player_c_location[0], player_c_location[1], ENEMY_HIT_RADIUS):
            player_hp_c -= 3
            print("Player C hit by ENEMY! HP =", player_hp_c)
            remove_enemy = True

        if remove_enemy or math.hypot(ex, ey) < 5:
            del enemies[i]
        else:
            enemies[i] = [ex, ey, ez]
        i -= 1

# =========================
# Spots
# =========================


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


def _player_on_greenspot(px, py):
    for cx, cy in greenspots:
        if abs(px - cx) <= GREENSPOT_SIZE and abs(py - cy) <= GREENSPOT_SIZE:
            return True
    return False


def _apply_greenspot_heal():
    global player_hp_a, player_hp_b, player_hp_c
    global _green_inside_a, _green_inside_b, _green_inside_c

    # Static spots (enter once = +1)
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

    # Portable Greenzone for Player 2 (heal +1 once per entry)
    if P2_ZONE_ACTIVE:
        if _near(player_b_location[0], player_b_location[1], P2_ZONE_CENTER[0], P2_ZONE_CENTER[1], P2_ZONE_RADIUS):
            # Small continuous heal effect: give +1 per second-like tick (simple gate)
            # To keep parity with your earlier "enter-once" style, we'll just +1 when entering:
            # (reuse _green_inside_b flag for portable zone entry)
            if not _green_inside_b:
                player_hp_b += 1
                print("Player B healed in Portable Greenzone! HP =", player_hp_b)
                _green_inside_b = True
        else:
            _green_inside_b = False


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

# =========================
# Bullets
# =========================


def render_bullet_list(blist):
    for x, y, z in blist:
        glPushMatrix()
        glTranslatef(x, y, z)
        glColor3f(1, 0, 0)
        glutSolidCube(10)
        glPopMatrix()


def render_bullet_a(): render_bullet_list(bullet_location_a)
def render_bullet_b(): render_bullet_list(bullet_location_b)
def render_bullet_c(): render_bullet_list(bullet_location_c)


def _update_bullets_generic(bloc, bang, score_ref, demerit_ref, self_status, hit_targets):
    """hit_targets: list of tuples (px,py,hp_ref, label) for other players"""
    i = len(bloc) - 1
    while i >= 0:
        bloc[i][0] += bang[i][0] * BULLET_SPEED
        bloc[i][1] += bang[i][1] * BULLET_SPEED

        # enemy hits (+3)
        j = len(enemies) - 1
        hit_enemy = False
        while j >= 0:
            ex, ey, _ez = enemies[j]
            if _near(bloc[i][0], bloc[i][1], ex, ey, ENEMY_HIT_RADIUS):
                score_ref[0] += 3
                del enemies[j]
                del bloc[i]
                del bang[i]
                hit_enemy = True
                break
            j -= 1
        if hit_enemy:
            i -= 1
            continue

        # player hits (+1)
        hit_player = False
        for target in hit_targets:
            tpx, tpy, thp_ref, tname = target
            if _near(bloc[i][0], bloc[i][1], tpx, tpy, PLAYER_HIT_RADIUS):
                score_ref[0] += 1
                thp_ref[0] -= 1
                print(f"{tname} hit! HP = {thp_ref[0]}")
                del bloc[i]
                del bang[i]
                hit_player = True
                break
        if hit_player:
            i -= 1
            continue

        # out of bounds -> demerit
        if abs(bloc[i][0]) > boundary_size or abs(bloc[i][1]) > boundary_size:
            if self_status == "active":
                demerit_ref[0] += 1
                # print("Miss! demerit =", demerit_ref[0])  # quieter HUD
            del bloc[i]
            del bang[i]
        i -= 1


def update_bullet_a():
    _update_bullets_generic(
        bullet_location_a, bullet_angle_a,
        [globals().__getitem__("score_a")],
        [globals().__getitem__("demerit_a")],
        status_a,
        [
            (player_b_location[0], player_b_location[1], [
             globals().__getitem__("player_hp_b")], "Player B"),
            (player_c_location[0], player_c_location[1], [
             globals().__getitem__("player_hp_c")], "Player C"),
        ],
    )


def update_bullet_b():
    _update_bullets_generic(
        bullet_location_b, bullet_angle_b,
        [globals().__getitem__("score_b")],
        [globals().__getitem__("demerit_b")],
        status_b,
        [
            (player_a_location[0], player_a_location[1], [
             globals().__getitem__("player_hp_a")], "Player A"),
            (player_c_location[0], player_c_location[1], [
             globals().__getitem__("player_hp_c")], "Player C"),
        ],
    )


def update_bullet_c():
    _update_bullets_generic(
        bullet_location_c, bullet_angle_c,
        [globals().__getitem__("score_c")],
        [globals().__getitem__("demerit_c")],
        status_c,
        [
            (player_b_location[0], player_b_location[1], [
             globals().__getitem__("player_hp_b")], "Player B"),
            (player_a_location[0], player_a_location[1], [
             globals().__getitem__("player_hp_a")], "Player A"),
        ],
    )

# =========================
# Arena clamp
# =========================


def _clamp_to_arena(loc):
    inner = boundary_size - CLAMP_MARGIN
    loc[0] = max(-inner, min(inner, loc[0]))
    loc[1] = max(-inner, min(inner, loc[1]))

# =========================
# Reset
# =========================


def reset_game():
    global camera_position, first_person, is_game_over, fovY
    global rand_var, start_time
    global bullet_shots, missed_target, bullet_timer
    global player_a_location, player_b_location, player_c_location
    global camera_angle_a, camera_angle_b, camera_angle_c
    global player_hp_a, player_hp_b, player_hp_c
    global bullet_location_a, bullet_angle_a, bullet_location_b, bullet_angle_b, bullet_location_c, bullet_angle_c
    global score_a, score_b, score_c, demerit_a, demerit_b, demerit_c
    global x_a, y_a, z_a, x_b, y_b, z_b, x_c, y_c, z_c
    global status_a, status_b, status_c
    global enemies, _last_enemy_spawn
    global CAMERA_YAW_DEG, CAMERA_RADIUS

    camera_position = [0, 360, 520]
    CAMERA_YAW_DEG = 0.0
    CAMERA_RADIUS = 360.0
    first_person = False
    is_game_over = False
    fovY = 120
    start_time = time.time()

    player_a_location = [150, 60]
    player_b_location = [-120, 105]
    player_c_location = [-30, -160]
    camera_angle_a = 0
    camera_angle_b = 0
    camera_angle_c = 0
    player_hp_a = 5
    player_hp_b = 5
    player_hp_c = 5

    bullet_location_a = []
    bullet_angle_a = []
    bullet_location_b = []
    bullet_angle_b = []
    bullet_location_c = []
    bullet_angle_c = []
    bullet_shots = 0
    missed_target = 0
    bullet_timer = 0

    score_a = score_b = score_c = 0
    demerit_a = demerit_b = demerit_c = 0

    x_a = y_a = z_a = 1
    x_b = y_b = z_b = 1
    x_c = y_c = z_c = 1

    status_a = "active"
    status_b = "active"
    status_c = "active"

    enemies.clear()
    _last_enemy_spawn = 0.0

    # also reset cheats
    global P1_REFLECT_ACTIVE, P1_REFLECT_LAST_END
    global P2_ZONE_ACTIVE, P2_ZONE_LAST_END
    global P3_FREEZE_ACTIVE, P3_FREEZE_LAST_END
    P1_REFLECT_ACTIVE = False
    P1_REFLECT_LAST_END = -9999.0
    P2_ZONE_ACTIVE = False
    P2_ZONE_LAST_END = -9999.0
    P3_FREEZE_ACTIVE = False
    P3_FREEZE_LAST_END = -9999.0

# =========================
# Keyboard
# =========================


def keyboardListener(key, x, y):
    global player_a_location, player_b_location, player_c_location
    global camera_angle_a, camera_angle_b, camera_angle_c
    global is_game_over, bullet_shots, missed_target
    global first_person, cheat_debug_toggle
    global P1_REFLECT_ACTIVE, P1_REFLECT_STARTED, P1_REFLECT_LAST_END
    global P2_ZONE_ACTIVE, P2_ZONE_CENTER, P2_ZONE_STARTED, P2_ZONE_LAST_END
    global P3_FREEZE_ACTIVE, P3_FREEZE_STARTED, P3_FREEZE_LAST_END
    global CAMERA_YAW_DEG, CAMERA_RADIUS

    # Reset
    if key == b'r':
        reset_game()
        return

    # Toggle FP view
    if key == b'f':
        first_person = not first_person
        return

    # Debug cheat toggle (not used to block anything, kept to preserve your previous state)
    if key == b't':
        cheat_debug_toggle = not cheat_debug_toggle
        return

    # Cheats
    now = time.time()
    if key == b'z':  # P1 Reflect Shield
        if (not P1_REFLECT_ACTIVE) and (now - P1_REFLECT_LAST_END >= P1_REFLECT_COOLDOWN):
            P1_REFLECT_ACTIVE = True
            P1_REFLECT_STARTED = now
            print("P1 Reflect Shield: ACTIVATED")
        return
    if key == b'm':  # P2 Portable Greenzone
        if (not P2_ZONE_ACTIVE) and (now - P2_ZONE_LAST_END >= P2_ZONE_COOLDOWN):
            P2_ZONE_ACTIVE = True
            P2_ZONE_CENTER = [player_b_location[0], player_b_location[1]]
            P2_ZONE_STARTED = now
            print("P2 Portable Greenzone: ACTIVATED at", P2_ZONE_CENTER)
        return
    if key == b'/':  # P3 Enemy Freeze
        if (not P3_FREEZE_ACTIVE) and (now - P3_FREEZE_LAST_END >= P3_FREEZE_COOLDOWN):
            P3_FREEZE_ACTIVE = True
            P3_FREEZE_STARTED = now
            print("P3 Enemy Freeze: ACTIVATED")
        return

    # Shooting
    if key == b'e':   # P1 shoot
        shoot_by_player_a()
        return
    if key == b' ':   # P2 shoot
        shoot_by_player_b()
        return
    if key == b'+':   # P3 shoot
        shoot_by_player_c()
        return

    # Overhead camera rotation/zoom (only used in overhead view)
    if not first_person:
        if key == b'[':
            CAMERA_YAW_DEG = (CAMERA_YAW_DEG + CAMERA_YAW_STEP) % 360.0
            return
        if key == b']':
            CAMERA_YAW_DEG = (CAMERA_YAW_DEG - CAMERA_YAW_STEP) % 360.0
            return
        if key == b'-':
            CAMERA_RADIUS = min(CAMERA_MAX_R, CAMERA_RADIUS + CAMERA_ZOOM_STEP)
            return
        if key == b'=':
            CAMERA_RADIUS = max(CAMERA_MIN_R, CAMERA_RADIUS - CAMERA_ZOOM_STEP)
            return

    if is_game_over:
        return

    # Movement (relative to each player's heading)
    angle_rad_a = math.radians(camera_angle_a)
    angle_rad_b = math.radians(camera_angle_b)
    angle_rad_c = math.radians(camera_angle_c)

    # P1 move
    if key == b'w':
        player_a_location[0] += MOVE_STEP * math.sin(-angle_rad_a)
        player_a_location[1] += MOVE_STEP * math.cos(-angle_rad_a)
    elif key == b's':
        player_a_location[0] -= MOVE_STEP * math.sin(-angle_rad_a)
        player_a_location[1] -= MOVE_STEP * math.cos(-angle_rad_a)
    # P2 move
    elif key == b'i':
        player_b_location[0] += MOVE_STEP * math.sin(-angle_rad_b)
        player_b_location[1] += MOVE_STEP * math.cos(-angle_rad_b)
    elif key == b'k':
        player_b_location[0] -= MOVE_STEP * math.sin(-angle_rad_b)
        player_b_location[1] -= MOVE_STEP * math.cos(-angle_rad_b)
    # P3 legacy move (G/B)
    elif key == b'g':
        player_c_location[0] += MOVE_STEP * math.sin(-angle_rad_c)
        player_c_location[1] += MOVE_STEP * math.cos(-angle_rad_c)
    elif key == b'b':
        player_c_location[0] -= MOVE_STEP * math.sin(-angle_rad_c)
        player_c_location[1] -= MOVE_STEP * math.cos(-angle_rad_c)

    # Rotations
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


def specialKeyListener(key, x, y):
    global player_c_location, camera_angle_c

    angle_rad_c = math.radians(camera_angle_c)
    if key == GLUT_KEY_UP:
        player_c_location[0] += MOVE_STEP * math.sin(-angle_rad_c)
        player_c_location[1] += MOVE_STEP * math.cos(-angle_rad_c)
    elif key == GLUT_KEY_DOWN:
        player_c_location[0] -= MOVE_STEP * math.sin(-angle_rad_c)
        player_c_location[1] -= MOVE_STEP * math.cos(-angle_rad_c)
    elif key == GLUT_KEY_LEFT:
        camera_angle_c += TURN_STEP
    elif key == GLUT_KEY_RIGHT:
        camera_angle_c -= TURN_STEP

    _clamp_to_arena(player_c_location)


def mouseListener(button, state, x, y):
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN and not is_game_over:
        shoot_by_player_a()

# =========================
# Camera setup (now supports overhead rotation)
# =========================


def setupCamera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fovY, 1.25, 0.1, boundary_size * 6.0)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    if first_person:
        camera_eyeX, camera_eyeY, camera_eyeZ = player_a_location[0], player_a_location[1], 107
        # look forward along A's heading
        rad_angle = math.radians(camera_angle_a)
        lookX = camera_eyeX + math.sin(-rad_angle) * 100
        lookY = camera_eyeY + math.cos(-rad_angle) * 100
        gluLookAt(camera_eyeX, camera_eyeY, camera_eyeZ,
                  lookX, lookY, camera_eyeZ, 0, 0, 1)
    else:
        # compute eye from yaw & radius
        yaw = math.radians(CAMERA_YAW_DEG)
        cx = CAMERA_RADIUS * math.sin(yaw)
        cy = CAMERA_RADIUS * math.cos(yaw)
        cz = CAMERA_HEIGHT_Z
        gluLookAt(cx, cy, cz, 0, 0, 0, 0, 0, 1)

# =========================
# Status checks & game loop helpers
# =========================


def check_status():
    global x_a, y_a, z_a, x_b, y_b, z_b, x_c, y_c, z_c
    global score_a, score_b, score_c
    global demerit_a, demerit_b, demerit_c
    global status_a, status_b, status_c
    global is_game_over

    if status_a == "active" and (player_hp_a <= 0 or demerit_a >= 10):
        x_a = y_a = z_a = 0
        status_a = "lost"
    elif status_b == "active" and (player_hp_b <= 0 or demerit_b >= 10):
        x_b = y_b = z_b = 0
        status_b = "lost"
    elif status_c == "active" and (player_hp_c <= 0 or demerit_c >= 10):
        x_c = y_c = z_c = 0
        status_c = "lost"

    if status_a == "active" and score_a >= 10:
        status_a = "won"
        status_b = status_c = "lost"
        x_b = y_b = z_b = 0
        x_c = y_c = z_c = 0
    elif status_b == "active" and score_b >= 10:
        status_b = "won"
        status_a = status_c = "lost"
        x_a = y_a = z_a = 0
        x_c = y_c = z_c = 0
    elif status_c == "active" and score_c >= 10:
        status_c = "won"
        status_a = status_b = "lost"
        x_a = y_a = z_a = 0
        x_b = y_b = z_b = 0

    if (status_a == "won" or status_b == "won" or status_c == "won") or \
       (status_a == "lost" and status_b == "lost" and status_c == "lost"):
        is_game_over = True


def idle():
    global is_game_over

    # winner threshold
    if score_a >= 10 or score_b >= 10 or score_c >= 10:
        is_game_over = True

    if is_game_over:
        check_status()

    if not is_game_over:
        _tick_cheats()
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

# =========================
# Display
# =========================


def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    # adapt viewport to current window size
    w = glutGet(GLUT_WINDOW_WIDTH)
    h = glutGet(GLUT_WINDOW_HEIGHT)
    glViewport(0, 0, max(1, w), max(1, h))

    setupCamera()
    show_boundary()

    render_darkspots()
    render_greenspots()
    _render_portable_greenzone()

    # players, bullets, enemies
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

# =========================
# Main
# =========================


def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WINDOW_W, WINDOW_H)
    glutInitWindowPosition(100, 60)
    glutCreateWindow(b"Monster Frenzy 3D")

    # Make the window huge-but-windowed (title bar visible)
    if FULLSCREEN:
        glutFullScreen()
    else:
        sw = glutGet(GLUT_SCREEN_WIDTH)
        sh = glutGet(GLUT_SCREEN_HEIGHT)
        glutReshapeWindow(int(sw * 0.92), int(sh * 0.92))
        glutPositionWindow(int(sw * 0.04), int(sh * 0.04))

    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)

    glEnable(GL_DEPTH_TEST)

    glutMainLoop()


if __name__ == "__main__":
    main()
