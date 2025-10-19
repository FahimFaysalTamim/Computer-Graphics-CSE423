from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import random

# === Runtime State ===
player_pos = [0, 0]
player_gun_angle = 0
bullets = []
enemies = []

camera_pos = [0, 500, 500]
camera_angle = 0
first_person_view = False

cheat_mode = False
cheat_vision = False

score = 0
missed_bullets = 0
lives = 5
game_over = False

start_time = 0.0
last_frame_time = 0.0
cheat_fire_delay = 0.5
cheat_last_shot_time = 0.0

# === Tunables ===
bullet_speed = 3
enemy_speed = 20
enemy_size = 30
fovY = 120
GRID_LENGTH = 600
MAX_MISSES = 10

# ---------------- Drawing ----------------
def draw_shapes():
    """Player model"""
    glPushMatrix()
    glTranslatef(player_pos[0], player_pos[1], 0)

    if game_over:
        glRotatef(90, 1, 0, 0)

    # Legs (Blue, per request)
    for side in (-1, 1):
        glPushMatrix()
        glColor3f(0.0, 0.0, 1.0)           # BLUE LEGS
        glTranslatef(side * 15, 0, -20)
        glRotatef(-90, 1, 0, 0)
        gluCylinder(gluNewQuadric(), 5, 5, 40, 10, 10)
        glPopMatrix()

    # Body (kept your greenish color)
    glPushMatrix()
    glColor3f(0.2, 0.9, 0.4)
    glScalef(1.5, 1, 2.5)
    glutSolidCube(40)
    glPopMatrix()

    # Neck
    glPushMatrix()
    glColor3f(0.6, 0.3, 0.1)
    glTranslatef(0, 0, 80)
    glRotatef(-90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), 4, 4, 15, 10, 10)
    glPopMatrix()

    # Head
    glPushMatrix()
    
    glColor3f(0, 0, 0)
    glTranslatef(0, 0, 100)
    glutSolidSphere(20, 20, 20)
    glPopMatrix()

    # Arms rotate around gun angle
    for side in (-1, 1):
        glPushMatrix()
        glColor3f(1.0, 0.8, 0.6)
        glTranslatef(0, 0, 70)
        glRotatef(player_gun_angle, 0, 0, 1)
        glTranslatef(side * 30, 0, 0)
        glRotatef(90, 0, 1, 0)
        gluCylinder(gluNewQuadric(), 4, 4, 40, 10, 10)
        glPopMatrix()

    # Gun
    glPushMatrix()
    glColor3f(0.1, 0.1, 0.1)
    glTranslatef(0, 0, 70)
    glRotatef(player_gun_angle, 0, 0, 1)
    glTranslatef(30, 0, 0)
    glRotatef(90, 0, 1, 0)
    gluCylinder(gluNewQuadric(), 3, 3, 30, 10, 10)
    glPopMatrix()

    glPopMatrix()

    # Bullets
    for b in bullets:
        glPushMatrix()
        glTranslatef(b['x'], b['y'], 70)
        glColor3f(1, 1, 0)
        glutSolidCube(8)
        glPopMatrix()


def draw_enemies():
    """Each enemy = red body + black head"""
    if game_over:
        return

    t = glutGet(GLUT_ELAPSED_TIME) / 1000.0
    for e in enemies:
        s = 0.8 + 0.2 * math.sin(t + e['phase'])

        # Head first (black) sitting above the body
        glPushMatrix()
        glTranslatef(e['x'], e['y'], e['size'] + 20)
        glScalef(s, s, s)
        glColor3f(0, 0, 0)  # black head
        glutSolidSphere(e['size'] * 0.5, 10, 10)
        glPopMatrix()

        # Body (red)
        glPushMatrix()
        glTranslatef(e['x'], e['y'], 0)
        glScalef(s, s, s)
        glColor3f(1, 0, 0)  # red body
        glutSolidSphere(e['size'], 10, 10)
        glPopMatrix()

# -------------- Enemy helpers --------------
def add_enemy():
    """Spawn far enough from player"""
    while True:
        ex = random.randint(-GRID_LENGTH, GRID_LENGTH)
        ey = random.randint(-GRID_LENGTH, GRID_LENGTH)
        if math.hypot(ex - player_pos[0], ey - player_pos[1]) > 400:
            break
    enemies.append({
        'x': ex, 'y': ey,
        'size': enemy_size,
        'phase': random.uniform(0, math.pi * 2)
    })


def move_enemies(dt):
    """Homing motion towards player"""
    if game_over:
        return
    step = enemy_speed * dt
    for e in enemies:
        dx = player_pos[0] - e['x']
        dy = player_pos[1] - e['y']
        dist = math.hypot(dx, dy)
        if dist > 40:
            ang = math.atan2(dy, dx)
            e['x'] += step * math.cos(ang)
            e['y'] += step * math.sin(ang)


def check_collisions():
    """Bullet hits -> score++ and respawn enemy"""
    global bullets, enemies, score
    if game_over:
        return

    hit_pairs = []
    for b in bullets:
        for e in enemies:
            if math.hypot(b['x'] - e['x'], b['y'] - e['y']) < enemy_size:
                hit_pairs.append((b, e))
                break

    for b, e in hit_pairs:
        if b in bullets:
            bullets.remove(b)
        if e in enemies:
            enemies.remove(e)
            add_enemy()
            score += 1


def check_player_collision():
    """Enemy touches player -> lose life"""
    global lives, game_over
    if game_over:
        return
    for e in enemies:
        if math.hypot(e['x'] - player_pos[0], e['y'] - player_pos[1]) < 50:
            lives -= 1
            if lives <= 0:
                lives = 0
                game_over = True
            enemies.remove(e)
            add_enemy()

# --------------- Assist / Cheats ---------------
def is_enemy_in_sight():
    """Check if any enemy is close to aiming ray (perp distance test)"""
    # Aim ray direction
    ang = math.radians(player_gun_angle)
    rx, ry = math.cos(ang), math.sin(ang)

    for e in enemies:
        ex = e['x'] - player_pos[0]
        ey = e['y'] - player_pos[1]
        dot = ex * rx + ey * ry
        if dot > 0:
            # perp distance = area of parallelogram / |dir|
            perp = abs(ex * ry - ey * rx)
            if perp < 30:
                return True
    return False

# ---------------- World pieces ----------------
def draw_grid():
    """Checkerboard Beguni (magenta) & white floor"""
    step = 50
    # Use tile indices to avoid toggle carry-over complexity with negatives
    tiles = range(-GRID_LENGTH, GRID_LENGTH, step)
    for xi, x in enumerate(tiles):
        for yi, y in enumerate(tiles):
            # Alternate by parity of (xi + yi)
            if ((xi + yi) & 1) == 0:
                glColor3f(0.5, 0.0, 0.5)  # Beguni
            else:
                glColor3f(1.0, 1.0, 1.0)  # White
            glBegin(GL_QUADS)
            glVertex3f(x, y, 0)
            glVertex3f(x + step, y, 0)
            glVertex3f(x + step, y + step, 0)
            glVertex3f(x, y + step, 0)
            glEnd()


def draw_walls():
    """Axis-aligned boundary walls with individual colors"""
    h = 100

    # East (x = +GRID_LENGTH) -> Blue
    glColor3f(0, 0, 1)
    glBegin(GL_QUADS)
    glVertex3f(GRID_LENGTH, -GRID_LENGTH, 0)
    glVertex3f(GRID_LENGTH,  GRID_LENGTH, 0)
    glVertex3f(GRID_LENGTH,  GRID_LENGTH, h)
    glVertex3f(GRID_LENGTH, -GRID_LENGTH, h)
    glEnd()

    # West (x = -GRID_LENGTH) -> Green
    glColor3f(0, 1, 0)
    glBegin(GL_QUADS)
    glVertex3f(-GRID_LENGTH, -GRID_LENGTH, 0)
    glVertex3f(-GRID_LENGTH,  GRID_LENGTH, 0)
    glVertex3f(-GRID_LENGTH,  GRID_LENGTH, h)
    glVertex3f(-GRID_LENGTH, -GRID_LENGTH, h)
    glEnd()

    # North (y = +GRID_LENGTH) -> White
    glColor3f(1, 1, 1)
    glBegin(GL_QUADS)
    glVertex3f(-GRID_LENGTH, GRID_LENGTH, 0)
    glVertex3f( GRID_LENGTH, GRID_LENGTH, 0)
    glVertex3f( GRID_LENGTH, GRID_LENGTH, h)
    glVertex3f(-GRID_LENGTH, GRID_LENGTH, h)
    glEnd()

    # South (y = -GRID_LENGTH) -> Cyan (green+blue mix)
    glColor3f(0, 1, 1)
    glBegin(GL_QUADS)
    glVertex3f(-GRID_LENGTH, -GRID_LENGTH, 0)
    glVertex3f( GRID_LENGTH, -GRID_LENGTH, 0)
    glVertex3f( GRID_LENGTH, -GRID_LENGTH, h)
    glVertex3f(-GRID_LENGTH, -GRID_LENGTH, h)
    glEnd()


def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    """2D overlay text"""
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

# ---------------- Camera ----------------
def setupCamera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fovY, 1.25, 0.1, 1500)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    if first_person_view:
        px, py, pz = player_pos[0], player_pos[1], 60
        lookx = px + math.cos(math.radians(player_gun_angle))
        looky = py + math.sin(math.radians(player_gun_angle))
        gluLookAt(px, py, pz, lookx, looky, pz, 0, 0, 1)
    else:
        cx, cy, cz = camera_pos
        gluLookAt(cx, cy, cz, player_pos[0], player_pos[1], 0, 0, 0, 1)

# ---------------- Game Loop ----------------
def idle():
    global bullets, missed_bullets, start_time, last_frame_time, game_over
    if game_over:
        return

    now = glutGet(GLUT_ELAPSED_TIME) / 1000.0
    dt = now - last_frame_time
    last_frame_time = now

    # Advance bullets and cull out-of-range
    nx = []
    for b in bullets:
        ang = math.radians(b['angle'])
        bx = b['x'] + bullet_speed * math.cos(ang)
        by = b['y'] + bullet_speed * math.sin(ang)
        if math.hypot(bx - player_pos[0], by - player_pos[1]) > GRID_LENGTH:
            missed_bullets += 1
            if missed_bullets >= MAX_MISSES:
                game_over = True
        else:
            b['x'], b['y'] = bx, by
            nx.append(b)
    bullets = nx

    # Auto-aim cheat
    global player_gun_angle, cheat_last_shot_time
    if cheat_mode and enemies and not game_over:
        nearest = min(enemies, key=lambda e: math.hypot(e['x'] - player_pos[0], e['y'] - player_pos[1]))
        vx = nearest['x'] - player_pos[0]
        vy = nearest['y'] - player_pos[1]
        want = math.degrees(math.atan2(vy, vx)) % 360
        diff = (want - player_gun_angle + 360) % 360
        if diff > 180:
            player_gun_angle -= min(5, 360 - diff)
        else:
            player_gun_angle += min(5, diff)
        player_gun_angle %= 360

        if abs(diff) < 5 and is_enemy_in_sight():
            if now - cheat_last_shot_time >= cheat_fire_delay:
                mouseListener(GLUT_LEFT_BUTTON, GLUT_DOWN, 0, 0)
                cheat_last_shot_time = now

    if now - start_time > 1:
        move_enemies(dt)
        check_player_collision()

    check_collisions()
    glutPostRedisplay()

# ---------------- Input ----------------
def keyboardListener(key, x, y):
    global player_pos, player_gun_angle, first_person_view, cheat_mode, cheat_vision
    if game_over and key == b'r':
        reset_game()
        return

    step = 10
    if key == b'w':
        r = math.radians(player_gun_angle)
        player_pos[0] += step * math.cos(r)
        player_pos[1] += step * math.sin(r)
    elif key == b's':
        r = math.radians(player_gun_angle)
        player_pos[0] -= step * math.cos(r)
        player_pos[1] -= step * math.sin(r)
    elif key == b'a':
        player_gun_angle = (player_gun_angle + 5) % 360
    elif key == b'd':
        player_gun_angle = (player_gun_angle - 5) % 360
    elif key == b'f':
        first_person_view = not first_person_view
    elif key == b'c':
        cheat_mode = not cheat_mode
    elif key == b'v':
        if cheat_mode and first_person_view:
            cheat_vision = not cheat_vision


def specialKeyListener(key, x, y):
    global camera_pos, camera_angle
    cx, cy, cz = camera_pos
    if key == GLUT_KEY_LEFT:
        camera_angle += 5
    elif key == GLUT_KEY_RIGHT:
        camera_angle -= 5
    elif key == GLUT_KEY_UP:
        cz -= 10
    elif key == GLUT_KEY_DOWN:
        cz += 10
    camera_pos = [
        math.cos(math.radians(camera_angle)) * 500,
        math.sin(math.radians(camera_angle)) * 500,
        cz
    ]


def mouseListener(button, state, x, y):
    if game_over:
        return
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        r = math.radians(player_gun_angle)
        bullets.append({
            'x': player_pos[0] + 30 * math.cos(r),
            'y': player_pos[1] + 30 * math.sin(r),
            'angle': player_gun_angle
        })
    elif button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        global first_person_view
        first_person_view = not first_person_view

# ---------------- Frame ----------------
def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, 1000, 800)

    setupCamera()
    draw_grid()
    draw_walls()
    draw_shapes()
    draw_enemies()

    draw_text(10, 700, f"Lives: {lives}  Score: {score}  Missed: {missed_bullets}")
    if game_over:
        draw_text(360, 400, "GAME OVER - Press R to Restart", GLUT_BITMAP_TIMES_ROMAN_24)

    glutSwapBuffers()

    # ---------------- Boot / Reset ----------------
    def reset_game():
        global player_pos, player_gun_angle, bullets, enemies
        global score, missed_bullets, lives, game_over
        global start_time, last_frame_time, cheat_mode, cheat_vision

        player_pos[:] = [0, 0]
        player_gun_angle = 0
        bullets.clear()
        enemies.clear()
        for _ in range(5):
            add_enemy()

        score = 0
        missed_bullets = 0
        lives = 5
        game_over = False
        cheat_mode = False
        cheat_vision = False

        start_time = glutGet(GLUT_ELAPSED_TIME) / 1000.0
        last_frame_time = start_time


def main():
    global start_time, last_frame_time
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(1000, 800)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"3D OpenGL Game - Bullet Frenzy (Unique Build)")

    glEnable(GL_DEPTH_TEST)

    for _ in range(5):
        add_enemy()

    start_time = glutGet(GLUT_ELAPSED_TIME) / 1000.0
    last_frame_time = start_time

    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)
    glutMainLoop()


if __name__ == "__main__":
    main()
