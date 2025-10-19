from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *

import time, random
from math import sin, cos, radians, atan2, degrees
import math

# ==============================
#  CSE423 Lab 03 – Bullet Frenzy
#  Updated with features from second code
# ==============================

# ---- Window / camera ----
WINDOW_W, WINDOW_H = 1000, 800
ASPECT = WINDOW_W / float(WINDOW_H)  # 1.25
fovY = 120
cam_yaw = 35.0
cam_elev = 350.0
cam_dist = 900.0
cam_first_person = False

# Camera variables
first_person_view = False
camera_pos = [0, 500, 500]
camera_angle = 0
player_gun_angle = 0.0

# ---- World/grid ----
GRID_LENGTH = 600
TILE = 100

# ---- Game state ----
random.seed(423)
player_pos = [0.0, 0.0]   # x, y on floor (changed from x,z to match 2nd code)
player_angle = 0.0        # 0 faces +X (changed to match gun angle system)
player_life = 5
lives = 5  # alias for compatibility

# ---- Bullet tweaks ----
BULLET_SIZE = 8.0           # smaller like 2nd code
BULLET_SPEED = 420.0
bullet_speed = 3            # alias for 2nd code compatibility
BULLET_TTL = 4.0
bullets = []

ENEMY_COUNT = 5
ENEMY_BASE_R = 30.0         # changed to match 2nd code enemy_size
enemy_size = 30
ENEMY_SPEED = 90.0
enemy_speed = 20            # alias for 2nd code
enemies = []

score = 0
bullets_missed = 0
missed_bullets = 0          # alias for compatibility
is_game_over = False
game_over = False           # alias for compatibility
MAX_MISSES = 10

# Cheat mode
cheat_mode = False
cheat_vision = False
last_fire_time = 0.0
FIRE_COOLDOWN = 0.18
CHEAT_ROT_SPEED = 90.0
cheat_fire_delay = 0.5
cheat_last_shot_time = 0

# Timing
quadric = None
prev_time = time.time()
start_time = 0
last_frame_time = 0

# ---------------------------------
# Utils
# ---------------------------------
def clamp(v, lo, hi): return max(lo, min(hi, v))
def dist2(x1, z1, x2, z2): return (x2 - x1)**2 + (z2 - z1)**2

# ---------------------------------
# HUD text
# ---------------------------------
def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1,1,1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix(); glLoadIdentity(); gluOrtho2D(0, WINDOW_W, 0, WINDOW_H)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix(); glLoadIdentity()
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    glPopMatrix()
    glMatrixMode(GL_PROJECTION); glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

# ---------------------------------
# Models (keeping original colors but structure from 2nd code)
# ---------------------------------
def draw_cuboid(w, h, d):
    glPushMatrix(); glScalef(w, h, d); glutSolidCube(1.0); glPopMatrix()

def draw_shapes():
    """Player drawing function - matches reference images exactly"""
    glPushMatrix()
    glTranslatef(player_pos[0], player_pos[1], 0)
    if game_over:
        glRotatef(90, 1, 0, 0)

    # Head - positioned at the top
    glPushMatrix()
    glTranslatef(0, 0, 55)  # head position at top
    glColor3f(0.0, 0.0, 0.0)  # black head to match reference
    glutSolidSphere(15, 16, 12)  # head sphere
    glPopMatrix()

    # Main body - central sphere (green shirt/torso)
    glPushMatrix()
    glTranslatef(0, 0, 25)  # torso position
    glColor3f(0.3, 0.6, 0.3)  # green body/shirt
    glutSolidSphere(20, 16, 12)  # main torso sphere
    glPopMatrix()

    # Arms - positioned at shoulder level, extending outward horizontally
    glColor3f(0.95, 0.8, 0.6)  # skin color for arms
    
    # Left arm
    glPushMatrix()
    glTranslatef(0, 0, 25)  # shoulder height (same as torso)
    glRotatef(player_gun_angle, 0, 0, 1)  # rotate with gun direction
    glTranslatef(-35, 0, 0)  # left arm position (further out)
    glRotatef(90, 0, 1, 0)  # horizontal arm orientation
    gluCylinder(gluNewQuadric(), 3, 3, 30, 8, 8)  # left arm cylinder
    glPopMatrix()
    
    # Right arm  
    glPushMatrix()
    glTranslatef(0, 0, 25)  # shoulder height (same as torso)
    glRotatef(player_gun_angle, 0, 0, 1)  # rotate with gun direction
    glTranslatef(35, 0, 0)  # right arm position (further out)
    glRotatef(90, 0, 1, 0)  # horizontal arm orientation
    gluCylinder(gluNewQuadric(), 3, 3, 30, 8, 8)  # right arm cylinder
    glPopMatrix()

    # Legs - positioned below body, extending downward from torso bottom
    glColor3f(0.2, 0.2, 0.8)  # blue pants/legs
    
    # Left leg
    glPushMatrix()
    glTranslatef(-8, 0, 5)  # left leg position (start from lower torso)
    glRotatef(-90, 1, 0, 0)  # vertical downward orientation
    gluCylinder(gluNewQuadric(), 4, 4, 35, 8, 8)  # left leg cylinder (longer)
    glPopMatrix()
    
    # Right leg
    glPushMatrix()
    glTranslatef(8, 0, 5)  # right leg position (start from lower torso)
    glRotatef(-90, 1, 0, 0)  # vertical downward orientation  
    gluCylinder(gluNewQuadric(), 4, 4, 35, 8, 8)  # right leg cylinder (longer)
    glPopMatrix()

    # Gun - held in front, pointing in player direction
    glPushMatrix()
    glColor3f(0.1, 0.1, 0.1)  # black gun
    glTranslatef(0, 0, 25)  # gun at torso level
    glRotatef(player_gun_angle, 0, 0, 1)  # rotate with player direction
    glTranslatef(40, 0, 0)  # position gun in front of player (further out)
    glRotatef(90, 0, 1, 0)  # horizontal gun orientation
    gluCylinder(gluNewQuadric(), 2.5, 2.5, 25, 8, 8)  # gun barrel (slightly thicker and longer)
    glPopMatrix()

    glPopMatrix()

    # Draw bullets
    for bullet in bullets:
        glPushMatrix()
        glTranslatef(bullet['x'], bullet['y'], 25)  # bullet height matches gun/torso
        glColor3f(1.0, 0.0, 0.0)  # red bullets
        glutSolidCube(BULLET_SIZE)
        glPopMatrix()

def draw_enemies():
    """Enemy drawing from 2nd code with original colors"""
    if game_over:
        return

    t = glutGet(GLUT_ELAPSED_TIME) / 1000
    for e in enemies:
        scale = 0.8 + 0.2 * math.sin(t + e['phase'])
        
        # Enemy body (keeping original red color)
        glPushMatrix()
        glTranslatef(e['x'], e['y'], 0)
        glScalef(scale, scale, scale)
        glColor3f(0.9, 0.1, 0.1)  # original red
        glutSolidSphere(e['size'], 16, 12)
        glPopMatrix()
        
        # Enemy head (keeping original black color)
        glPushMatrix()
        glTranslatef(e['x'], e['y'], e['size'] + 10)  
        glColor3f(0.05, 0.05, 0.05)  # original black
        glutSolidSphere(e['size'] * 0.45, 16, 12)
        glPopMatrix()

def draw_player(dead=False):
    """Wrapper for compatibility"""
    draw_shapes()

def draw_bullet(x, y, z):
    """Wrapper for compatibility"""
    glColor3f(1.0, 0.0, 0.0)
    glPushMatrix()
    glTranslatef(x, y, z)
    glutSolidCube(BULLET_SIZE)
    glPopMatrix()

# ---------------------------------
# Grid & boundaries (from 2nd code style with original colors)
# ---------------------------------
def draw_grid():
    # Draw checkered floor tiles (violet and white)
    step = 50
    
    # Draw floor tiles
    glBegin(GL_QUADS)
    for x in range(-GRID_LENGTH, GRID_LENGTH, step):
        for y in range(-GRID_LENGTH, GRID_LENGTH, step):
            # Determine tile color based on position
            tile_x = (x + GRID_LENGTH) // step
            tile_y = (y + GRID_LENGTH) // step
            
            if (tile_x + tile_y) % 2 == 0:
                glColor3f(0.8, 0.4, 1.0)  # Violet
            else:
                glColor3f(1.0, 1.0, 1.0)  # White
            
            # Draw floor tile
            glVertex3f(x, y, 0)
            glVertex3f(x + step, y, 0)
            glVertex3f(x + step, y + step, 0)
            glVertex3f(x, y + step, 0)
    glEnd()
    
    # Optional: Draw grid lines on top for better visibility
    glColor3f(0.3, 0.3, 0.3)  # Dark gray grid lines
    glBegin(GL_LINES)
    # Vertical lines
    for i in range(-GRID_LENGTH, GRID_LENGTH+1, step):
        glVertex3f(i, -GRID_LENGTH, 0.1)  # Slightly above floor
        glVertex3f(i, GRID_LENGTH, 0.1)
    # Horizontal lines
    for i in range(-GRID_LENGTH, GRID_LENGTH+1, step):
        glVertex3f(-GRID_LENGTH, i, 0.1)
        glVertex3f(GRID_LENGTH, i, 0.1)
    glEnd()

def draw_walls():
    h = 100
    
    # Define walls with their colors
    walls = [
        # South wall (y = -GRID_LENGTH) - White
        {
            'coords': (-GRID_LENGTH, -GRID_LENGTH, GRID_LENGTH, -GRID_LENGTH),
            'color': (1.0, 1.0, 1.0),  # White
            'name': 'South'
        },
        # North wall (y = GRID_LENGTH) - Green
        {
            'coords': (-GRID_LENGTH, GRID_LENGTH, GRID_LENGTH, GRID_LENGTH),
            'color': (0.0, 1.0, 0.0),  # Green
            'name': 'North'
        },
        # West wall (x = -GRID_LENGTH) - Red
        {
            'coords': (-GRID_LENGTH, -GRID_LENGTH, -GRID_LENGTH, GRID_LENGTH),
            'color': (1.0, 0.0, 0.0),  # Red
            'name': 'West'
        },
        # East wall (x = GRID_LENGTH) - Blue
        {
            'coords': (GRID_LENGTH, -GRID_LENGTH, GRID_LENGTH, GRID_LENGTH),
            'color': (0.0, 0.0, 1.0),  # Blue
            'name': 'East'
        }
    ]
    
    glBegin(GL_QUADS)
    for wall in walls:
        x1, y1, x2, y2 = wall['coords']
        r, g, b = wall['color']
        
        # Set wall color
        glColor3f(r, g, b)
        
        # Draw wall quad
        glVertex3f(x1, y1, 0)    # Bottom left
        glVertex3f(x2, y2, 0)    # Bottom right
        glVertex3f(x2, y2, h)    # Top right
        glVertex3f(x1, y1, h)    # Top left
    glEnd()

def draw_grid_and_bounds():
    """Compatibility wrapper"""
    draw_grid()
    draw_walls()

# ---------------------------------
# Enemy Functions (from 2nd code)
# ---------------------------------
def spawn_enemy():
    while True:
        enemy_x = random.randint(-GRID_LENGTH, GRID_LENGTH)
        enemy_y = random.randint(-GRID_LENGTH, GRID_LENGTH)
        if math.hypot(enemy_x - player_pos[0], enemy_y - player_pos[1]) > 400:
            break
    return {'x': enemy_x, 'y': enemy_y, 'size': enemy_size, 'phase': random.uniform(0, math.pi * 2), 'pos': [enemy_x, enemy_y], 'base_r': enemy_size}

def add_enemy():
    enemies.append(spawn_enemy())

def ensure_enemies():
    while len(enemies) < ENEMY_COUNT:
        add_enemy()

def move_enemies(dt):
    if game_over:
        return
    for enemy in enemies:
        dx = player_pos[0] - enemy['x']
        dy = player_pos[1] - enemy['y']
        dist = math.hypot(dx, dy)
        if dist > 40:
            angle = math.atan2(dy, dx)
            enemy['x'] += enemy_speed * dt * math.cos(angle)
            enemy['y'] += enemy_speed * dt * math.sin(angle)

            # --- MODIFICATION START ---
            # Clamp enemy position to stay within the grid
            margin = enemy['size'] # Use enemy size as margin
            enemy['x'] = clamp(enemy['x'], -GRID_LENGTH + margin, GRID_LENGTH - margin)
            enemy['y'] = clamp(enemy['y'], -GRID_LENGTH + margin, GRID_LENGTH - margin)
            # --- MODIFICATION END ---

            enemy['pos'][0] = enemy['x']
            enemy['pos'][1] = enemy['y']


def check_player_collision():
    global lives, game_over, player_life
    if game_over:
        return
    for enemy in enemies:
        if math.hypot(enemy['x'] - player_pos[0], enemy['y'] - player_pos[1]) < 50:
            lives -= 1
            player_life = lives
            if lives <= 0:
                lives = 0
                game_over = True
                is_game_over = True
            enemies.remove(enemy)
            add_enemy()

# ---------------------------------
# Cheat Mode (from 2nd code)
# ---------------------------------
def is_enemy_in_sight():
    rad = math.radians(player_gun_angle)
    dx = math.cos(rad)
    dy = math.sin(rad)

    for enemy in enemies:
        ex = enemy['x'] - player_pos[0]
        ey = enemy['y'] - player_pos[1]
        dot = ex * dx + ey * dy
        if dot > 0:
            proj_x = dx * dot
            proj_y = dy * dot
            dist = math.hypot(ex - proj_x, ey - proj_y)
            if dist < 30:
                return True
    return False

def los_target(max_angle_diff=8.0):
    """Compatibility function"""
    if is_enemy_in_sight():
        return enemies[0] if enemies else None
    return None

# ---------------------------------
# Bullets (merged functionality)
# ---------------------------------
def fire_bullet():
    """From 2nd code style"""
    global last_fire_time
    now = time.time()
    if now - last_fire_time < FIRE_COOLDOWN: 
        return
    last_fire_time = now
    
    rad = math.radians(player_gun_angle)
    bullets.append({
        'x': player_pos[0] + 30 * math.cos(rad), 
        'y': player_pos[1] + 30 * math.sin(rad), 
        'angle': player_gun_angle,
        'pos': [player_pos[0] + 30 * math.cos(rad), 40.0, player_pos[1] + 30 * math.sin(rad)],
        'dir': [math.cos(rad), math.sin(rad)],
        'ttl': BULLET_TTL,
        'speed': BULLET_SPEED,
        'homing': False,
        'target': None
    })

def fire_targeted_bullet(target_enemy):
    """Compatibility function"""
    fire_bullet()

def check_collisions():
    global bullets, enemies, score
    if game_over:
        return
    to_remove = []
    for bullet in bullets:
        for enemy in enemies:
            if math.hypot(bullet['x'] - enemy['x'], bullet['y'] - enemy['y']) < enemy_size:
                to_remove.append((bullet, enemy))
                break
    for bullet, enemy in to_remove:
        bullets.remove(bullet)
        enemies.remove(enemy)
        add_enemy()
        score += 1

def update_bullets(dt):
    """Merged bullet update"""
    global bullets, bullets_missed, missed_bullets, score, game_over
    
    # Move bullets
    for b in bullets:
        if 'angle' in b:
            rad = math.radians(b['angle'])
            b['x'] += bullet_speed * math.cos(rad)
            b['y'] += bullet_speed * math.sin(rad)
        
        b['ttl'] = b.get('ttl', BULLET_TTL) - dt

    # Remove out of bounds bullets
    active_bullets = []
    for b in bullets:
        dist = math.hypot(b['x'] - player_pos[0], b['y'] - player_pos[1])
        if dist > GRID_LENGTH or b.get('ttl', 0) <= 0:
            bullets_missed += 1
            missed_bullets += 1
            if missed_bullets >= MAX_MISSES:
                game_over = True
        else:
            active_bullets.append(b)
    bullets = active_bullets

# ---------------------------------
# Camera (from 2nd code)
# ---------------------------------
def setupCamera():
    global player_gun_angle
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fovY, ASPECT, 0.1, 5000)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    
    # Sync player_gun_angle with player_angle
    player_gun_angle = player_angle if not cheat_mode else player_gun_angle
    
    if first_person_view:
        # Position camera slightly in front of and above the head to avoid clipping
        head_offset = 25  # Distance in front of head
        camera_x = player_pos[0] + head_offset * math.cos(math.radians(player_gun_angle))
        camera_y = player_pos[1] + head_offset * math.sin(math.radians(player_gun_angle))
        camera_z = 65  # Slightly above head level to get better view
        
        # Look further ahead in the same direction
        look_distance = 100
        look_x = camera_x + look_distance * math.cos(math.radians(player_gun_angle))
        look_y = camera_y + look_distance * math.sin(math.radians(player_gun_angle))
        look_z = camera_z - 10  # Look slightly downward to see the ground/enemies
        
        gluLookAt(camera_x, camera_y, camera_z,  # Camera position (in front of head)
                  look_x, look_y, look_z,        # Look at point
                  0, 0, 1)                       # Up vector
    else:
        # Third person view - keep original behavior
        x, y, z = camera_pos
        gluLookAt(x, y, z, player_pos[0], player_pos[1], 0, 0, 0, 1)
# ---------------------------------
# Input (merged from both)
# ---------------------------------
def keyboardListener(key, x, y):
    global player_angle, player_gun_angle, cheat_mode, cheat_vision, game_over, is_game_over, first_person_view
    if game_over and key in (b'r', b'R'):
        reset_game(); return
        
    step = 10
    margin = 40 # Margin from the wall to prevent clipping

    if key in (b'w', b'W'):
        rad = math.radians(player_gun_angle)
        player_pos[0] += step * math.cos(rad)
        player_pos[1] += step * math.sin(rad)
    elif key in (b's', b'S'):
        rad = math.radians(player_gun_angle)
        player_pos[0] -= step * math.cos(rad)
        player_pos[1] -= step * math.sin(rad)
    elif key in (b'a', b'A'):
        player_gun_angle = (player_gun_angle + 5) % 360
        player_angle = player_gun_angle
    elif key in (b'd', b'D'):
        player_gun_angle = (player_gun_angle - 5) % 360
        player_angle = player_gun_angle
    elif key in (b'f', b'F'):
        first_person_view = not first_person_view
    elif key in (b'c', b'C'):
        cheat_mode = not cheat_mode
    elif key in (b'v', b'V'):
        if cheat_mode and first_person_view:
            cheat_vision = not cheat_vision
    elif key in (b'r', b'R'):
        reset_game()

    # --- MODIFICATION START ---
    # Clamp player position to stay within the grid after any movement
    player_pos[0] = clamp(player_pos[0], -GRID_LENGTH + margin, GRID_LENGTH - margin)
    player_pos[1] = clamp(player_pos[1], -GRID_LENGTH + margin, GRID_LENGTH - margin)
    # --- MODIFICATION END ---


def step_forward(sign):
    """Compatibility function"""
    rad = radians(player_gun_angle)
    nx = player_pos[0] + math.cos(rad) * 12 * sign
    ny = player_pos[1] + math.sin(rad) * 12 * sign
    m = 40
    player_pos[0] = clamp(nx, -GRID_LENGTH + m, GRID_LENGTH - m)
    player_pos[1] = clamp(ny, -GRID_LENGTH + m, GRID_LENGTH - m)

def specialKeyListener(key, x, y):
    global camera_pos, camera_angle, cam_elev, cam_yaw
    cx, cy, cz = camera_pos
    if key == GLUT_KEY_LEFT:
        camera_angle += 5
        cam_yaw = (cam_yaw - 3) % 360
    elif key == GLUT_KEY_RIGHT:
        camera_angle -= 5
        cam_yaw = (cam_yaw + 3) % 360
    elif key == GLUT_KEY_UP:
        cz -= 10
        cam_elev = clamp(cam_elev + 15, 120, 900)
    elif key == GLUT_KEY_DOWN:
        cz += 10
        cam_elev = clamp(cam_elev - 15, 120, 900)
    camera_pos = [math.cos(math.radians(camera_angle)) * 500, math.sin(math.radians(camera_angle)) * 500, cz]

def mouseListener(button, state, x, y):
    global cam_first_person, first_person_view
    if game_over:
        return
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        if not cheat_mode:
            fire_bullet()
    elif button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        first_person_view = not first_person_view
        cam_first_person = not cam_first_person

# ---------------------------------
# Game Logic (from 2nd code)
# ---------------------------------
def idle():
    global prev_time, player_angle, player_gun_angle, game_over, is_game_over
    global start_time, last_frame_time, cheat_last_shot_time
    
    if game_over:
        glutPostRedisplay()
        return
        
    current_time = glutGet(GLUT_ELAPSED_TIME) / 1000
    dt = current_time - last_frame_time if last_frame_time > 0 else 0.016
    last_frame_time = current_time
    
    # Cheat mode logic (from 2nd code)
    if cheat_mode and not game_over and enemies:
        closest_enemy = min(enemies, key=lambda e: math.hypot(e['x'] - player_pos[0], e['y'] - player_pos[1]))
        dx = closest_enemy['x'] - player_pos[0]
        dy = closest_enemy['y'] - player_pos[1]
        target_angle = math.degrees(math.atan2(dy, dx)) % 360

        # Smoothly rotate gun toward enemy
        angle_diff = (target_angle - player_gun_angle + 360) % 360
        if angle_diff > 180:
            player_gun_angle -= min(5, 360 - angle_diff)
        else:
            player_gun_angle += min(5, angle_diff)
        player_gun_angle %= 360

        # If aligned within 5 degrees and enemy in sight, shoot
        if abs(angle_diff) < 5 and is_enemy_in_sight():
            if current_time - cheat_last_shot_time >= cheat_fire_delay:
                fire_bullet()
                cheat_last_shot_time = current_time

    update_bullets(dt)
    if current_time - start_time > 1:
        move_enemies(dt)
        check_player_collision()
    check_collisions()
    
    is_game_over = game_over
    glutPostRedisplay()

# ---------------------------------
# Display
# ---------------------------------
def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, WINDOW_W, WINDOW_H)
    setupCamera()
    draw_grid_and_bounds()
    draw_shapes()
    draw_enemies()
    
    draw_text(10, WINDOW_H-30, f"Lives: {lives}  Score: {score}  Missed: {missed_bullets}")
    draw_text(10, WINDOW_H-55, f"Camera Mode: {'First Person' if first_person_view else 'Third Person'} (Press F to toggle)")
    if cheat_mode:
        draw_text(10, WINDOW_H-80, "CHEAT MODE ACTIVE (Press C to toggle)")
    if cheat_vision and cheat_mode and first_person_view:
        draw_text(10, WINDOW_H-105, "CHEAT VISION ACTIVE (Press V to toggle)")
    if game_over:
        draw_text(WINDOW_W/2 - 80, WINDOW_H/2 + 10, "GAME OVER")
        draw_text(WINDOW_W/2 - 220, WINDOW_H/2 - 20, "Press R to Restart")
    glutSwapBuffers()

# ---------------------------------
# Reset / main
# ---------------------------------
def reset_game():
    global player_pos, player_angle, player_gun_angle, player_life, lives
    global bullets, enemies, score, bullets_missed, missed_bullets
    global game_over, is_game_over, cheat_mode, cheat_vision
    global start_time, last_frame_time
    
    player_pos = [0.0, 0.0]
    player_angle = 0.0
    player_gun_angle = 0.0
    player_life = 5
    lives = 5
    bullets = []
    enemies.clear()
    for _ in range(ENEMY_COUNT):
        add_enemy()
    score = 0
    bullets_missed = 0
    missed_bullets = 0
    game_over = False
    is_game_over = False
    cheat_mode = False
    cheat_vision = False
    start_time = glutGet(GLUT_ELAPSED_TIME) / 1000
    last_frame_time = start_time

def main():
    global quadric, start_time, last_frame_time
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WINDOW_W, WINDOW_H)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"Bullet Frenzy - CSE423 (Updated)")

    glEnable(GL_DEPTH_TEST)
    glClearColor(0.0, 0.0, 0.0, 1.0)
    glDisable(GL_LIGHTING)

    quadric = gluNewQuadric()
    gluQuadricDrawStyle(quadric, GLU_FILL)
    gluQuadricNormals(quadric, GLU_NONE)
    gluQuadricTexture(quadric, GL_FALSE)

    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)

    # Initialize enemies
    for _ in range(ENEMY_COUNT):
        add_enemy()
    start_time = glutGet(GLUT_ELAPSED_TIME) / 1000
    last_frame_time = start_time
    
    reset_game()
    glutMainLoop()

if __name__ == "__main__":
    main()