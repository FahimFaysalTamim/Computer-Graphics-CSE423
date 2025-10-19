from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
import math
import random
import time

# Game state variables
class GameState:
    def __init__(self):
        self.player_x = 0.0
        self.player_z = 0.0
        self.player_angle = 0.0
        self.player_lying = False
        
        # Camera position to match the image
        self.camera_x = 0.0
        self.camera_y = 8.0
        self.camera_z = 12.0
        self.camera_angle_y = 0.0
        self.first_person = False
        
        self.bullets = []
        self.enemies = []
        self.enemy_scale_time = 0.0
        
        self.life = 5
        self.score = 0
        self.missed_bullets = 0
        self.game_over = False
        
        self.cheat_mode = False
        self.auto_follow = False
        self.cheat_angle = 0.0
        
        self.keys = set()
        
        # Initialize enemies at random positions
        for _ in range(5):
            self.spawn_enemy()
    
    def spawn_enemy(self):
        # Spawn at random position on the grid
        x = random.uniform(-7, 7)
        z = random.uniform(-7, 7)
        # Make sure not too close to player
        while math.sqrt((x - self.player_x)**2 + (z - self.player_z)**2) < 3:
            x = random.uniform(-7, 7)
            z = random.uniform(-7, 7)
        
        enemy = {'x': x, 'z': z}
        
        if len(self.enemies) < 5:
            self.enemies.append(enemy)
        else:
            # Replace a random enemy
            self.enemies[random.randint(0, 4)] = enemy

game_state = GameState()

def draw_cube(size=0.5):
    """Draw a cube"""
    glBegin(GL_QUADS)
    
    # Front face
    glVertex3f(-size, -size, size)
    glVertex3f(size, -size, size)
    glVertex3f(size, size, size)
    glVertex3f(-size, size, size)
    
    # Back face
    glVertex3f(-size, -size, -size)
    glVertex3f(-size, size, -size)
    glVertex3f(size, size, -size)
    glVertex3f(size, -size, -size)
    
    # Top face
    glVertex3f(-size, size, -size)
    glVertex3f(-size, size, size)
    glVertex3f(size, size, size)
    glVertex3f(size, size, -size)
    
    # Bottom face
    glVertex3f(-size, -size, -size)
    glVertex3f(size, -size, -size)
    glVertex3f(size, -size, size)
    glVertex3f(-size, -size, size)
    
    # Right face
    glVertex3f(size, -size, -size)
    glVertex3f(size, size, -size)
    glVertex3f(size, size, size)
    glVertex3f(size, -size, size)
    
    # Left face
    glVertex3f(-size, -size, -size)
    glVertex3f(-size, -size, size)
    glVertex3f(-size, size, size)
    glVertex3f(-size, size, -size)
    
    glEnd()

def draw_cylinder(radius=0.5, height=1.0, slices=16):
    """Draw a cylinder"""
    # Draw the sides
    glBegin(GL_QUAD_STRIP)
    for i in range(slices + 1):
        angle = 2.0 * math.pi * i / slices
        x = radius * math.cos(angle)
        z = radius * math.sin(angle)
        glVertex3f(x, 0, z)
        glVertex3f(x, height, z)
    glEnd()
    
    # Draw top cap
    glBegin(GL_TRIANGLE_FAN)
    glVertex3f(0, height, 0)
    for i in range(slices + 1):
        angle = 2.0 * math.pi * i / slices
        x = radius * math.cos(angle)
        z = radius * math.sin(angle)
        glVertex3f(x, height, z)
    glEnd()
    
    # Draw bottom cap
    glBegin(GL_TRIANGLE_FAN)
    glVertex3f(0, 0, 0)
    for i in range(slices + 1):
        angle = 2.0 * math.pi * i / slices
        x = radius * math.cos(angle)
        z = radius * math.sin(angle)
        glVertex3f(x, 0, z)
    glEnd()

def draw_sphere(radius=0.5, slices=16, stacks=16):
    """Draw a sphere"""
    for i in range(stacks):
        lat0 = math.pi * (-0.5 + float(i) / stacks)
        z0 = math.sin(lat0)
        zr0 = math.cos(lat0)
        
        lat1 = math.pi * (-0.5 + float(i + 1) / stacks)
        z1 = math.sin(lat1)
        zr1 = math.cos(lat1)
        
        glBegin(GL_QUAD_STRIP)
        for j in range(slices + 1):
            lng = 2 * math.pi * float(j) / slices
            x = math.cos(lng)
            y = math.sin(lng)
            
            glVertex3f(x * zr0 * radius, y * zr0 * radius, z0 * radius)
            glVertex3f(x * zr1 * radius, y * zr1 * radius, z1 * radius)
        glEnd()

def draw_player():
    """Draw the player with gun (sphere + cylinders + cuboids)"""
    glPushMatrix()
    
    if game_state.player_lying:
        glRotatef(90, 1, 0, 0)  # Lie down when game over
    
    # Body (sphere)
    glColor3f(0.8, 0.6, 0.4)  # Skin color
    draw_sphere(0.4)
    
    # Gun barrel (cylinder)
    glPushMatrix()
    glTranslatef(0, 0, 0.4)
    glRotatef(90, 1, 0, 0)
    glColor3f(0.2, 0.2, 0.2)  # Dark gray
    draw_cylinder(0.08, 1.2)
    glPopMatrix()
    
    # Gun handle (cuboid)
    glPushMatrix()
    glTranslatef(0, -0.25, 0.3)
    glColor3f(0.3, 0.3, 0.3)  # Gray
    glScalef(0.15, 0.6, 0.2)
    draw_cube()
    glPopMatrix()
    
    # Gun stock (another cylinder)
    glPushMatrix()
    glTranslatef(0, -0.1, -0.2)
    glRotatef(45, 1, 0, 0)
    glColor3f(0.4, 0.2, 0.1)  # Brown
    draw_cylinder(0.06, 0.8)
    glPopMatrix()
    
    glPopMatrix()

def draw_enemy():
    """Draw an enemy (two spheres with pulsing effect)"""
    scale = 1.0 + 0.2 * math.sin(game_state.enemy_scale_time * 4)  # Pulsing effect
    
    glPushMatrix()
    glScalef(scale, scale, scale)
    
    # Main body (larger sphere)
    glColor3f(1.0, 0.2, 0.2)  # Red
    draw_sphere(0.35)
    
    # Head (smaller sphere on top)
    glPushMatrix()
    glTranslatef(0, 0.5, 0)
    glColor3f(0.9, 0.1, 0.1)  # Darker red
    draw_sphere(0.2)
    glPopMatrix()
    
    glPopMatrix()

def draw_checkerboard_grid():
    """Draw the checkerboard grid floor exactly like in the image"""
    grid_size = 8  # 8x8 grid
    square_size = 2.0  # Each square is 2x2 units
    
    # Draw the checkerboard pattern
    for i in range(-grid_size, grid_size):
        for j in range(-grid_size, grid_size):
            glPushMatrix()
            glTranslatef(i * square_size + square_size/2, 0, j * square_size + square_size/2)
            
            # Alternate colors based on position
            if (i + j) % 2 == 0:
                glColor3f(1.0, 1.0, 1.0)  # White
            else:
                glColor3f(0.6, 0.4, 0.8)  # Purple
            
            # Draw square
            glBegin(GL_QUADS)
            glVertex3f(-square_size/2, 0, -square_size/2)
            glVertex3f(square_size/2, 0, -square_size/2)
            glVertex3f(square_size/2, 0, square_size/2)
            glVertex3f(-square_size/2, 0, square_size/2)
            glEnd()
            
            glPopMatrix()

def draw_boundaries():
    """Draw the colored boundary walls exactly like in the image"""
    wall_height = 1.0
    wall_thickness = 0.2
    grid_edge = 16.0  # Grid extends from -16 to +16
    
    # Front wall (towards camera) - Blue
    glPushMatrix()
    glTranslatef(0, wall_height/2, grid_edge)
    glColor3f(0.0, 0.0, 1.0)  # Blue
    glScalef(grid_edge * 2, wall_height, wall_thickness)
    draw_cube()
    glPopMatrix()
    
    # Back wall - Blue
    glPushMatrix()
    glTranslatef(0, wall_height/2, -grid_edge)
    glColor3f(0.0, 0.0, 1.0)  # Blue
    glScalef(grid_edge * 2, wall_height, wall_thickness)
    draw_cube()
    glPopMatrix()
    
    # Left wall - Green
    glPushMatrix()
    glTranslatef(-grid_edge, wall_height/2, 0)
    glColor3f(0.0, 1.0, 0.0)  # Green
    glScalef(wall_thickness, wall_height, grid_edge * 2)
    draw_cube()
    glPopMatrix()
    
    # Right wall - Green
    glPushMatrix()
    glTranslatef(grid_edge, wall_height/2, 0)
    glColor3f(0.0, 1.0, 0.0)  # Green
    glScalef(wall_thickness, wall_height, grid_edge * 2)
    draw_cube()
    glPopMatrix()

def draw_bullet(bullet):
    """Draw a bullet (small cube)"""
    glPushMatrix()
    glTranslatef(bullet['x'], bullet['y'], bullet['z'])
    glColor3f(1.0, 1.0, 0.0)  # Yellow
    glScalef(0.1, 0.1, 0.1)
    draw_cube()
    glPopMatrix()

def draw_text(x, y, text):
    """Draw text on screen (simplified - using OpenGL raster position)"""
    # This is a placeholder - in a real implementation you'd need bitmap fonts
    # For now, we'll just print to console
    pass

def display_game_info():
    """Display game information"""
    # Print to console since drawing text in OpenGL is complex
    print(f"\rPlayer Life Remaining: {game_state.life} | Game Score: {game_state.score} | Player Bullet Missed: {game_state.missed_bullets}", end="")
    if game_state.game_over:
        print(" | GAME OVER - Press R to restart", end="")

def update_bullets():
    """Update bullet positions"""
    for bullet in game_state.bullets[:]:
        bullet['x'] += bullet['dx'] * 0.3
        bullet['z'] += bullet['dz'] * 0.3
        bullet['distance'] += 0.3
        
        # Remove bullets that are too far or hit boundaries
        if (bullet['distance'] > 25 or 
            abs(bullet['x']) > 15 or abs(bullet['z']) > 15):
            game_state.bullets.remove(bullet)
            game_state.missed_bullets += 1

def update_enemies():
    """Update enemy positions - they move towards the player"""
    for enemy in game_state.enemies:
        dx = game_state.player_x - enemy['x']
        dz = game_state.player_z - enemy['z']
        distance = math.sqrt(dx*dx + dz*dz)
        
        if distance > 0.1:  # Avoid division by zero
            speed = 0.02
            enemy['x'] += (dx / distance) * speed
            enemy['z'] += (dz / distance) * speed

def check_collisions():
    """Check collisions between bullets and enemies, and enemies and player"""
    # Bullet-enemy collisions
    for bullet in game_state.bullets[:]:
        for i, enemy in enumerate(game_state.enemies):
            dx = bullet['x'] - enemy['x']
            dz = bullet['z'] - enemy['z']
            distance = math.sqrt(dx*dx + dz*dz)
            
            if distance < 0.8:  # Hit!
                game_state.bullets.remove(bullet)
                game_state.score += 1
                game_state.spawn_enemy()  # Respawn enemy
                break
    
    # Enemy-player collisions
    for enemy in game_state.enemies:
        dx = enemy['x'] - game_state.player_x
        dz = enemy['z'] - game_state.player_z
        distance = math.sqrt(dx*dx + dz*dz)
        
        if distance < 1.2:  # Player hit!
            game_state.life -= 1
            game_state.spawn_enemy()  # Respawn enemy

def fire_bullet():
    """Fire a bullet from the player's gun"""
    if game_state.game_over:
        return
        
    angle = math.radians(game_state.player_angle)
    bullet = {
        'x': game_state.player_x,
        'y': 0.5,
        'z': game_state.player_z,
        'dx': math.sin(angle),
        'dz': math.cos(angle),
        'distance': 0
    }
    game_state.bullets.append(bullet)

def check_enemy_in_line_of_sight():
    """Check if any enemy is in line of sight for cheat mode"""
    angle = math.radians(game_state.cheat_angle)
    gun_dx = math.sin(angle)
    gun_dz = math.cos(angle)
    
    for enemy in game_state.enemies:
        enemy_dx = enemy['x'] - game_state.player_x
        enemy_dz = enemy['z'] - game_state.player_z
        
        enemy_dist = math.sqrt(enemy_dx*enemy_dx + enemy_dz*enemy_dz)
        if enemy_dist > 0:
            enemy_dx /= enemy_dist
            enemy_dz /= enemy_dist
            
            dot_product = gun_dx * enemy_dx + gun_dz * enemy_dz
            if dot_product > 0.8:  # Enemy in line of sight
                return True
    return False

def update_game():
    """Update game state"""
    if game_state.game_over:
        return
    
    current_time = time.time()
    game_state.enemy_scale_time = current_time
    
    # Handle movement
    speed = 0.15
    if 'w' in game_state.keys:  # Forward
        angle = math.radians(game_state.player_angle)
        new_x = game_state.player_x + math.sin(angle) * speed
        new_z = game_state.player_z + math.cos(angle) * speed
        if abs(new_x) < 14 and abs(new_z) < 14:  # Stay within bounds
            game_state.player_x = new_x
            game_state.player_z = new_z
    
    if 's' in game_state.keys:  # Backward
        angle = math.radians(game_state.player_angle)
        new_x = game_state.player_x - math.sin(angle) * speed
        new_z = game_state.player_z - math.cos(angle) * speed
        if abs(new_x) < 14 and abs(new_z) < 14:  # Stay within bounds
            game_state.player_x = new_x
            game_state.player_z = new_z
    
    if 'a' in game_state.keys and not game_state.cheat_mode:  # Rotate left
        game_state.player_angle += 3
    
    if 'd' in game_state.keys and not game_state.cheat_mode:  # Rotate right
        game_state.player_angle -= 3
    
    # Cheat mode - continuously rotate and auto-fire
    if game_state.cheat_mode:
        game_state.cheat_angle += 4  # Continuously rotate
        if game_state.auto_follow:
            game_state.player_angle = game_state.cheat_angle
        
        # Auto fire when enemy in sight
        if check_enemy_in_line_of_sight():
            fire_bullet()
    
    update_bullets()
    update_enemies()
    check_collisions()
    
    # Check game over conditions
    if game_state.life <= 0 or game_state.missed_bullets >= 10:
        game_state.game_over = True
        game_state.player_lying = True

def display():
    """Main display function"""
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    
    # Set camera position to match the image perspective
    if game_state.first_person:
        # First person view
        eye_x = game_state.player_x
        eye_y = 1.5
        eye_z = game_state.player_z
        
        angle = math.radians(game_state.player_angle)
        center_x = eye_x + math.sin(angle)
        center_y = eye_y
        center_z = eye_z + math.cos(angle)
        
        gluLookAt(eye_x, eye_y, eye_z,
                  center_x, center_y, center_z,
                  0, 1, 0)
    else:
        # Third person view - positioned to match the image
        cam_angle_rad = math.radians(game_state.camera_angle_y)
        cam_x = game_state.camera_x + game_state.camera_z * math.sin(cam_angle_rad)
        cam_z = game_state.camera_z * math.cos(cam_angle_rad)
        
        gluLookAt(cam_x, game_state.camera_y, cam_z,
                  0, 0, 0,
                  0, 1, 0)
    
    # Draw game elements
    draw_checkerboard_grid()
    draw_boundaries()
    
    # Draw player
    glPushMatrix()
    glTranslatef(game_state.player_x, 0.5, game_state.player_z)
    glRotatef(game_state.player_angle, 0, 1, 0)
    draw_player()
    glPopMatrix()
    
    # Draw enemies
    for enemy in game_state.enemies:
        glPushMatrix()
        glTranslatef(enemy['x'], 0.5, enemy['z'])
        draw_enemy()
        glPopMatrix()
    
    # Draw bullets
    for bullet in game_state.bullets:
        draw_bullet(bullet)
    
    # Display game info
    display_game_info()
    
    glutSwapBuffers()

def keyboard(key, x, y):
    """Handle keyboard input"""
    key = key.decode('utf-8').lower()
    game_state.keys.add(key)
    
    if key == 'c':  # Toggle cheat mode
        game_state.cheat_mode = not game_state.cheat_mode
        if game_state.cheat_mode:
            game_state.cheat_angle = game_state.player_angle
        print(f"\nCheat mode: {'ON' if game_state.cheat_mode else 'OFF'}")
    
    elif key == 'v':  # Toggle auto follow (only works in cheat mode)
        if game_state.cheat_mode:
            game_state.auto_follow = not game_state.auto_follow
            print(f"\nAuto follow: {'ON' if game_state.auto_follow else 'OFF'}")
    
    elif key == 'r':  # Restart game
        if game_state.game_over:
            game_state.__init__()
            print("\nGame restarted!")

def keyboard_up(key, x, y):
    """Handle keyboard release"""
    key = key.decode('utf-8').lower()
    game_state.keys.discard(key)

def special_keys(key, x, y):
    """Handle special keys (arrow keys)"""
    if key == GLUT_KEY_UP:
        game_state.camera_y += 1
    elif key == GLUT_KEY_DOWN:
        game_state.camera_y -= 1
    elif key == GLUT_KEY_LEFT:
        game_state.camera_angle_y += 10
    elif key == GLUT_KEY_RIGHT:
        game_state.camera_angle_y -= 10

def mouse(button, state, x, y):
    """Handle mouse input"""
    if state == GLUT_DOWN:
        if button == GLUT_LEFT_BUTTON:
            fire_bullet()
        elif button == GLUT_RIGHT_BUTTON:
            game_state.first_person = not game_state.first_person
            print(f"\nCamera mode: {'First Person' if game_state.first_person else 'Third Person'}")

def timer(value):
    """Timer function for continuous updates"""
    update_game()
    glutPostRedisplay()
    glutTimerFunc(16, timer, 0)  # ~60 FPS

def reshape(width, height):
    """Handle window reshape"""
    if height == 0:
        height = 1
    glViewport(0, 0, width, height)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(45.0, width/height, 0.1, 100.0)
    glMatrixMode(GL_MODELVIEW)

def init_opengl():
    """Initialize OpenGL settings"""
    glEnable(GL_DEPTH_TEST)
    glDepthFunc(GL_LESS)
    
    # Enable lighting
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    
    # Set light properties
    light_pos = [10.0, 10.0, 10.0, 1.0]
    light_ambient = [0.2, 0.2, 0.2, 1.0]
    light_diffuse = [0.8, 0.8, 0.8, 1.0]
    light_specular = [1.0, 1.0, 1.0, 1.0]
    
    glLightfv(GL_LIGHT0, GL_POSITION, light_pos)
    glLightfv(GL_LIGHT0, GL_AMBIENT, light_ambient)
    glLightfv(GL_LIGHT0, GL_DIFFUSE, light_diffuse)
    glLightfv(GL_LIGHT0, GL_SPECULAR, light_specular)
    
    # Enable material properties
    glEnable(GL_COLOR_MATERIAL)
    glColorMaterial(GL_FRONT, GL_AMBIENT_AND_DIFFUSE)
    
    glClearColor(0.0, 0.0, 0.0, 1.0)  # Black background

def main():
    """Main function"""
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(800, 600)
    glutInitWindowPosition(100, 100)
    glutCreateWindow(b"Bullet Frenzy 3D - CSE 423 Assignment")
    
    init_opengl()
    
    glutDisplayFunc(display)
    glutReshapeFunc(reshape)
    glutKeyboardFunc(keyboard)
    glutKeyboardUpFunc(keyboard_up)
    glutSpecialFunc(special_keys)
    glutMouseFunc(mouse)
    glutTimerFunc(0, timer, 0)
    
    print("=== BULLET FRENZY 3D GAME ===")
    print("Player Life Remaining: 5")
    print("Game Score: 0") 
    print("Player Bullet Missed: 0")
    print("\nControls:")
    print("W/S - Move forward/backward")
    print("A/D - Rotate gun left/right")
    print("Arrow Keys - Camera control")
    print("Left Click - Fire bullet")
    print("Right Click - Toggle first/third person")
    print("C - Toggle cheat mode")
    print("V - Toggle auto follow (cheat mode only)")
    print("R - Restart game (when game over)")
    print("=============================")
    
    glutMainLoop()

if __name__ == "__main__":
    main()