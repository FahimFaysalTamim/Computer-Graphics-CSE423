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
start_time = 0
last_frame_time = 0
cheat_fire_delay = 0.5
cheat_last_shot_time = 0

# === Tunables ===
bullet_speed = 3
enemy_speed = 20
enemy_size = 30
fovY = 120
GRID_LENGTH = 600
MAX_MISSES = 10


# === Drawing ===
def draw_shapes():
    """Draw the player and all bullets."""
    glPushMatrix()
    glTranslatef(player_pos[0], player_pos[1], 0)

    # If dead, tip the model over for a quick visual cue
    if game_over:
        glRotatef(90, 1, 0, 0)

    # --- Legs first (so body sits on top) ---
    for side in (-1, 1):
        glPushMatrix()
        glTranslatef(side * 15, 0, -20)
        glRotatef(-90, 1, 0, 0)
        glColor3f(1.0, 0.8, 0.6)
        gluCylinder(gluNewQuadric(), 5, 5, 40, 10, 10)
        glPopMatrix()

    # --- Torso ---
    glPushMatrix()
    glColor3f(0.2, 0.5, 0.8)
    glScalef(1.5, 1.0, 2.5)
    glutSolidCube(40)
    glPopMatrix()

    # --- Arms + gun orientation follows gun angle ---
    for side in (-1, 1):
        glPushMatrix()
        glTranslatef(0, 0, 70)
        glRotatef(player_gun_angle, 0, 0, 1)
        glTranslatef(side * 30, 0, 0)
        glRotatef(90, 0, 1, 0)
        glColor3f(1.0, 0.8, 0.6)
        gluCylinder(gluNewQuadric(), 4, 4, 40, 10, 10)
        glPopMatrix()

    # --- Neck ---
    glPushMatrix()
    glTranslatef(0, 0, 80)
    glRotatef(-90, 1, 0, 0)
    glColor3f(0.6, 0.3, 0.1)
    gluCylinder(gluNewQuadric(), 4, 4, 15, 10, 10)
    glPopMatrix()

    # --- Head ---
    glPushMatrix()
    glTranslatef(0, 0, 100)
    glColor3f(1.0, 0.8, 0.6)
    glutSolidSphere(20, 20, 20)
    glPopMatrix()

    # --- Gun barrel aligned with arms ---
    glPushMatrix()
    glTranslatef(0, 0, 70)
    glRotatef(player_gun_angle, 0, 0, 1)
    glTranslatef(30, 0, 0)
    glRotatef(90, 0, 1, 0)
    glColor3f(0.1, 0.1, 0.1)
    gluCylinder(gluNewQuadric(), 3, 3, 30, 10, 10)
    glPopMatrix()

    glPopMatrix()

    # --- Bullets ---
    for b in bullets:
        glPushMatrix()
        glTranslatef(b['x'], b['y'], 70)
        glColor3f(1, 1, 0)
        glutSolidCube(8)
        glPopMatrix()


def draw_enemies():
    """Draw enemies with a subtle pulsing scale."""
    if game_over:
        return

    t = glutGet(GLUT_ELAPSED_TIME) / 1000.0
    for e in enemies:
        s = 0.8 + 0.2 * math.sin(t + e['phase'])

        # Body
        glPushMatrix()
        glTranslatef(e['x'], e['y'], 0)
        glScalef(s, s, s)
        glColor3f(1, 0, 0)
        glutSolidSphere(e['size'], 10, 10)
        glPopMatrix()

        # Head (above body)
        glPushMatrix()
        glTranslatef(e['x'], e['y'], e['size'] + 20)
        glColor3f(1, 1, 0)
        glutSolidSphere(e['size'] * 0.5, 10, 10)
        glPopMatrix()


# === Enemy Helpers ===
def add_enemy():
    """Spawn an enemy away from the player."""
    while True:
        ex = random.randint(-GRID_LENGTH, GRID_LENGTH)
        ey = random.randint(-GRID_LENGTH, GRID_LENGTH)
        if math.hypot(ex - player_pos[0], ey - player_pos[1]) > 400:
            enemies.append({
                'x': ex,
                'y': ey,
                'size': enemy_size,
                'phase': random.uniform(0.0, math.tau)
            })
            return


def move_enemies(dt):
    """Move each enemy toward the player with a minimum stop distance."""
    if game_over:
        return
    for e in enemies:
        dx = player_pos[0] - e['x']
        dy = player_pos[1] - e['y']
        d = math.hypot(dx, dy)
        if d > 40:
            ang = math.atan2(dy, dx)
            e['x'] += enemy_speed * dt * math.cos(ang)
            e['y'] += enemy_speed * dt * math.sin(ang)


def check_collisions():
    """Bullet vs enemy collisions and scoring."""
    global score, bullets, enemies
    if game_over:
        return

    hits = []
    for b in bullets:
        for e in enemies:
            if math.hypot(b['x'] - e['x'], b['y'] - e['y']) < enemy_size:
                hits.append((b, e))
                break

    for b, e in hits:
        if b in bullets:
            bullets.remove(b)
        if e in enemies:
            enemies.remove(e)
            add_enemy()
            score += 1


def check_player_collision():
    """Enemy vs player collision and life handling."""
    global lives, game_over
    if game_over:
        return
    for e in enemies[:]:
        if math.hypot(e['x'] - player_pos[0], e['y'] - player_pos[1]) < 50:
            lives -= 1
            enemies.remove(e)
            add_enemy()
            if lives <= 0:
                lives = 0
                game_over = True


# === Aim Assist (Cheat) ===
def is_enemy_in_sight():
    """Check if any enemy lies near the gun's ray."""
    gx = math.cos(math.radians(player_gun_angle))
    gy = math.sin(math.radians(player_gun_angle))

    for e in enemies:
        ex = e['x'] - player_pos[0]
        ey = e['y'] - player_pos[1]
        dot = ex * gx + ey * gy
        if dot > 0:
            projx = gx * dot
            projy = gy * dot
            if math.hypot(ex - projx, ey - projy) < 30:
                return True
    return False


def draw_grid():
    """Simple line grid over the arena floor."""
    glColor3f(0.6, 0.8, 0.8)
    step = 50
    glBegin(GL_LINES)
    # verticals
    for x in range(-GRID_LENGTH, GRID_LENGTH + 1, step):
        glVertex3f(x, -GRID_LENGTH, 0)
        glVertex3f(x,  GRID_LENGTH, 0)
    # horizontals
    for y in range(-GRID_LENGTH, GRID_LENGTH + 1, step):
        glVertex3f(-GRID_LENGTH, y, 0)
        glVertex3f( GRID_LENGTH, y, 0)
    glEnd()


def draw_walls():
    """Boundary walls around the grid."""
    h = 100
    glColor3f(0.5, 0.2, 0.9)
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
    """2D overlay text using an orthographic pass."""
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
    """Projection + view, toggling between 1P and chase camera."""
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fovY, 1.25, 0.1, 1500)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    if first_person_view:
        px, py, pz = player_pos[0], player_pos[1], 60
        tx = px + math.cos(math.radians(player_gun_angle))
        ty = py + math.sin(math.radians(player_gun_angle))
        gluLookAt(px, py, pz, tx, ty, pz, 0, 0, 1)
    else:
        cx, cy, cz = camera_pos
        gluLookAt(cx, cy, cz, player_pos[0], player_pos[1], 0, 0, 0, 1)


# === Game Loop Pieces ===
def idle():
    """Per-frame updates and redraw requests."""
    global bullets, missed_bullets, start_time, last_frame_time, game_over
    if game_over:
        return

    now = glutGet(GLUT_ELAPSED_TIME) / 1000.0
    dt = now - last_frame_time
    last_frame_time = now

    # Bullet integration
    for b in bullets:
        rad = math.radians(b['angle'])
        b['x'] += bullet_speed * math.cos(rad)
        b['y'] += bullet_speed * math.sin(rad)

    # Culling & miss counting
    kept = []
    for b in bullets:
        if math.hypot(b['x'] - player_pos[0], b['y'] - player_pos[1]) > GRID_LENGTH:
            missed_bullets += 1
            if missed_bullets >= MAX_MISSES:
                game_over = True
        else:
            kept.append(b)
    bullets = kept

    # Cheat: soft auto-aim + auto-fire
    global player_gun_angle, cheat_last_shot_time
    if cheat_mode and enemies and not game_over:
        target = min(enemies, key=lambda e: math.hypot(e['x'] - player_pos[0], e['y'] - player_pos[1]))
        dx = target['x'] - player_pos[0]
        dy = target['y'] - player_pos[1]
        want = math.degrees(math.atan2(dy, dx)) % 360

        diff = (want - player_gun_angle + 540) % 360 - 180  # clamp to [-180,180)
        step = 5 if diff >= 0 else -5
        if abs(diff) < 5:
            player_gun_angle = want
        else:
            player_gun_angle = (player_gun_angle + step) % 360

        if abs(diff) < 5 and is_enemy_in_sight():
            if now - cheat_last_shot_time >= cheat_fire_delay:
                mouseListener(GLUT_LEFT_BUTTON, GLUT_DOWN, 0, 0)
                cheat_last_shot_time = now

    # Start enemy motion after a brief delay
    if now - start_time > 1:
        move_enemies(dt)
        check_player_collision()

    check_collisions()
    glutPostRedisplay()


def keyboardListener(key, x, y):
    """W/S to move, A/D to rotate gun, F view toggle, C/V for cheats, R restart."""
    global player_pos, player_gun_angle, first_person_view, cheat_mode, cheat_vision
    if game_over and key == b'r':
        reset_game()
        return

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
    """Arrow keys: orbit camera left/right, zoom up/down."""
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
    r = 500
    camera_pos = [
        math.cos(math.radians(camera_angle)) * r,
        math.sin(math.radians(camera_angle)) * r,
        cz,
    ]


def mouseListener(button, state, x, y):
    """LMB fires, RMB toggles view."""
    if game_over:
        return
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        ang = math.radians(player_gun_angle)
        bullets.append({
            'x': player_pos[0] + 30 * math.cos(ang),
            'y': player_pos[1] + 30 * math.sin(ang),
            'angle': player_gun_angle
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
        draw_text(360, 400, "GAME OVER - Press R to Restart", GLUT_BITMAP_TIMES_ROMAN_24)

    glutSwapBuffers()


# === Boot / Reset ===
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
