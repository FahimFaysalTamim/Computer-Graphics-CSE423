from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import random

# === Game State ===
player_pos = [0, 0]
player_gun_angle = 0
bullets = []            # each bullet: {'x','y','ux','uy'}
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
start_time = 0
last_frame_time = 0
cheat_fire_delay = 0.5
cheat_last_shot_time = 0

# === Constants ===
bullet_speed = 3
enemy_speed = 20
enemy_size = 30
fovY = 120
GRID_LENGTH = 600
MAX_MISSES = 10
TILE_SIZE = 50  # size of each floor block

# === Drawing ===
def draw_shapes():
    glPushMatrix()
    glTranslatef(player_pos[0], player_pos[1], 0)
    if game_over:
        glRotatef(90, 1, 0, 0)

    # Body
    glPushMatrix()
    glColor3f(0.2, 0.5, 0.8)
    glScalef(1.5, 1, 2.5)
    glutSolidCube(40)
    glPopMatrix()

    # Head
    glPushMatrix()
    glColor3f(1.0, 0.8, 0.6)
    glTranslatef(0, 0, 100)
    glutSolidSphere(20, 20, 20)
    glPopMatrix()

    # Neck
    glPushMatrix()
    glColor3f(0.6, 0.3, 0.1)
    glTranslatef(0, 0, 80)
    glRotatef(-90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), 4, 4, 15, 10, 10)
    glPopMatrix()

    # Arms
    for d in (-1, 1):
        glPushMatrix()
        glColor3f(1.0, 0.8, 0.6)
        glTranslatef(0, 0, 70)
        glRotatef(player_gun_angle, 0, 0, 1)
        glTranslatef(d * 30, 0, 0)
        glRotatef(90, 0, 1, 0)
        gluCylinder(gluNewQuadric(), 4, 4, 40, 10, 10)
        glPopMatrix()

    # Legs (same color as your latest)
    for d in (-1, 1):
        glPushMatrix()
        glColor3f(1.0, 0.8, 0.6)
        glTranslatef(d * 15, 0, -20)
        glRotatef(-90, 1, 0, 0)
        gluCylinder(gluNewQuadric(), 5, 5, 40, 10, 10)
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
    if game_over:
        return

    t = glutGet(GLUT_ELAPSED_TIME) / 1000.0
    for e in enemies:
        # slightly different scaling expression (still time-based)
        wobble = 0.1 * math.sin(2 * (t + e['phase'])) + 0.9
        glPushMatrix()
        glTranslatef(e['x'], e['y'], 0)
        glScalef(wobble, wobble, wobble)
        glColor3f(1, 0, 0)  # body red
        glutSolidSphere(e['size'], 10, 10)
        glPopMatrix()

        glPushMatrix()
        glTranslatef(e['x'], e['y'], e['size'] + 20)
        glColor3f(1, 1, 0)  # head yellow (as in your latest)
        glutSolidSphere(e['size'] * 0.5, 10, 10)
        glPopMatrix()

# === Enemy Functions ===
def add_enemy():
    # keep structure but change randomization style a bit
    while True:
        enemy_x = random.randrange(-GRID_LENGTH, GRID_LENGTH + 1)
        enemy_y = random.randrange(-GRID_LENGTH, GRID_LENGTH + 1)
        dx = enemy_x - player_pos[0]
        dy = enemy_y - player_pos[1]
        if dx * dx + dy * dy > 400 * 400:
            break
    enemies.append({
        'x': enemy_x,
        'y': enemy_y,
        'size': enemy_size,
        'phase': random.random() * math.tau
    })

def move_enemies(dt):
    if game_over:
        return
    s = enemy_speed * dt
    for e in enemies:
        vx = player_pos[0] - e['x']
        vy = player_pos[1] - e['y']
        d2 = vx * vx + vy * vy
        if d2 > 40 * 40:
            # normalized step without atan2
            invd = 1.0 / math.sqrt(d2)
            e['x'] += s * vx * invd
            e['y'] += s * vy * invd

def check_collisions():
    global bullets, enemies, score
    if game_over:
        return

    hit_pairs = []
    radius2 = enemy_size * enemy_size
    for b in bullets:
        for e in enemies:
            dx = b['x'] - e['x']
            dy = b['y'] - e['y']
            if dx * dx + dy * dy < radius2:
                hit_pairs.append((b, e))
                break

    # remove outside the loop to avoid index churn
    for b, e in hit_pairs:
        if b in bullets:
            bullets.remove(b)
        if e in enemies:
            enemies.remove(e)
            add_enemy()
            score += 1

def check_player_collision():
    global lives, game_over
    if game_over:
        return
    threshold2 = 50 * 50
    for e in list(enemies):
        dx = e['x'] - player_pos[0]
        dy = e['y'] - player_pos[1]
        if dx * dx + dy * dy < threshold2:
            lives -= 1
            if lives <= 0:
                lives = 0
                game_over = True
            enemies.remove(e)
            add_enemy()

# === Cheat Mode ===
def is_enemy_in_sight():
    # Use cross product distance to ray instead of projection distance
    ang = math.radians(player_gun_angle)
    rx = math.cos(ang)
    ry = math.sin(ang)
    # precompute ray length (unit) -> 1
    for e in enemies:
        ex = e['x'] - player_pos[0]
        ey = e['y'] - player_pos[1]
        forward = ex * rx + ey * ry
        if forward <= 0:
            continue
        # perpendicular distance from point to ray
        perp = abs(ex * ry - ey * rx)
        if perp < 30:
            return True
    return False

# === Floor ===
def draw_grid():
    step = TILE_SIZE
    # parity via integer tile indices to avoid float checks
    for x in range(-GRID_LENGTH, GRID_LENGTH, step):
        tx = (x // step) & 1
        for y in range(-GRID_LENGTH, GRID_LENGTH, step):
            ty = (y // step) & 1
            if (tx ^ ty) == 0:
                glColor3f(0.6, 0, 0.8)  # magenta
            else:
                glColor3f(1, 1, 1)      # white
            glBegin(GL_QUADS)
            glVertex3f(x,         y,         0)
            glVertex3f(x + step,  y,         0)
            glVertex3f(x + step,  y + step,  0)
            glVertex3f(x,         y + step,  0)
            glEnd()

def draw_walls():
    # unchanged colors from your latest (single purple ring)
    glColor3f(0.5, 0.2, 0.9)
    h = 100
    glBegin(GL_QUADS)
    # South
    glVertex3f(-GRID_LENGTH, -GRID_LENGTH, 0)
    glVertex3f( GRID_LENGTH, -GRID_LENGTH, 0)
    glVertex3f( GRID_LENGTH, -GRID_LENGTH, h)
    glVertex3f(-GRID_LENGTH, -GRID_LENGTH, h)
    # North
    glVertex3f(-GRID_LENGTH,  GRID_LENGTH, 0)
    glVertex3f( GRID_LENGTH,  GRID_LENGTH, 0)
    glVertex3f( GRID_LENGTH,  GRID_LENGTH, h)
    glVertex3f(-GRID_LENGTH,  GRID_LENGTH, h)
    # West
    glVertex3f(-GRID_LENGTH, -GRID_LENGTH, 0)
    glVertex3f(-GRID_LENGTH,  GRID_LENGTH, 0)
    glVertex3f(-GRID_LENGTH,  GRID_LENGTH, h)
    glVertex3f(-GRID_LENGTH, -GRID_LENGTH, h)
    # East
    glVertex3f( GRID_LENGTH, -GRID_LENGTH, 0)
    glVertex3f( GRID_LENGTH,  GRID_LENGTH, 0)
    glVertex3f( GRID_LENGTH,  GRID_LENGTH, h)
    glVertex3f( GRID_LENGTH, -GRID_LENGTH, h)
    glEnd()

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

# === Camera ===
def setupCamera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fovY, 1.25, 0.1, 1500)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    if first_person_view:
        px, py = player_pos
        pz = 60
        ang = math.radians(player_gun_angle)
        gluLookAt(
            px, py, pz,
            px + math.cos(ang), py + math.sin(ang), pz,
            0, 0, 1
        )
    else:
        cx, cy, cz = camera_pos
        gluLookAt(cx, cy, cz, player_pos[0], player_pos[1], 0, 0, 0, 1)

# === Game Logic ===
def idle():
    global bullets, missed_bullets, start_time, last_frame_time, game_over
    if game_over:
        return

    now = glutGet(GLUT_ELAPSED_TIME) / 1000.0
    dt = now - last_frame_time
    last_frame_time = now

    # Move bullets using cached unit direction
    if bullets:
        step = bullet_speed
        for b in bullets:
            b['x'] += step * b['ux']
            b['y'] += step * b['uy']

    # Cull bullets & count misses
    kept = []
    maxr2 = GRID_LENGTH * GRID_LENGTH
    for b in bullets:
        dx = b['x'] - player_pos[0]
        dy = b['y'] - player_pos[1]
        if dx * dx + dy * dy > maxr2:
            missed_bullets_inc = 1
            # update global missed_bullets safely
            # (no new functions; just write directly)
            global missed_bullets
            missed_bullets += missed_bullets_inc
            if missed_bullets >= MAX_MISSES:
                game_over = True
        else:
            kept.append(b)
    bullets = kept

    # Cheat aim/auto-fire
    global player_gun_angle, cheat_last_shot_time
    if cheat_mode and not game_over and enemies:
        # point to nearest by squared distance
        nearest = min(enemies, key=lambda e: (e['x'] - player_pos[0])**2 + (e['y'] - player_pos[1])**2)
        vx = nearest['x'] - player_pos[0]
        vy = nearest['y'] - player_pos[1]
        target = (math.degrees(math.atan2(vy, vx)) + 360) % 360

        # shortest angular move
        diff = (target - player_gun_angle + 540) % 360 - 180
        step_ang = 5 if abs(diff) >= 5 else abs(diff)
        player_gun_angle = (player_gun_angle + step_ang * (1 if diff > 0 else -1)) % 360

        if abs(diff) < 5 and is_enemy_in_sight():
            if now - cheat_last_shot_time >= cheat_fire_delay:
                mouseListener(GLUT_LEFT_BUTTON, GLUT_DOWN, 0, 0)
                cheat_last_shot_time = now

    if now - start_time > 1:
        move_enemies(dt)
        check_player_collision()

    check_collisions()
    glutPostRedisplay()

def keyboardListener(key, x, y):
    global player_pos, player_gun_angle, first_person_view, cheat_mode, cheat_vision
    if game_over and key == b'r':
        reset_game()
    stride = 10
    if key == b'w':
        a = math.radians(player_gun_angle)
        player_pos[0] += stride * math.cos(a)
        player_pos[1] += stride * math.sin(a)
    elif key == b's':
        a = math.radians(player_gun_angle)
        player_pos[0] -= stride * math.cos(a)
        player_pos[1] -= stride * math.sin(a)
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
    radius = 500
    rad = math.radians(camera_angle)
    camera_pos = [math.cos(rad) * radius, math.sin(rad) * radius, cz]

def mouseListener(button, state, x, y):
    if game_over:
        return
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        ang = math.radians(player_gun_angle)
        ux, uy = math.cos(ang), math.sin(ang)
        # cache direction so updates don’t recompute trig
        bullets.append({
            'x': player_pos[0] + 30 * ux,
            'y': player_pos[1] + 30 * uy,
            'ux': ux,
            'uy': uy,
        })
    elif button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        global first_person_view
        first_person_view = not first_person_view

# === Display ===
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
        draw_text(400, 400, "GAME OVER - Press R to Restart", GLUT_BITMAP_TIMES_ROMAN_24)
    glutSwapBuffers()

# === Main Setup ===
def reset_game():
    global player_pos, player_gun_angle, bullets, enemies
    global score, missed_bullets, lives, game_over
    global start_time, last_frame_time, cheat_mode, cheat_vision

    player_pos = [0, 0]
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
    glutCreateWindow(b"3D OpenGL Game - Bullet Frenzy")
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
