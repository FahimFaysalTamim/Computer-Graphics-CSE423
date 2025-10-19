from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import random

# ========== Game Configuration and State Management ==========

class GameConfiguration:

    # Movement and physics constants
    PROJECTILE_VELOCITY = 3
    HOSTILE_VELOCITY = 20 
    HOSTILE_RADIUS = 30
    FIELD_OF_VIEW = 120
    BATTLEFIELD_SIZE = 600
    MAXIMUM_MISSED_SHOTS = 10
    
    # Timing constants
    AUTO_FIRE_INTERVAL = 0.5

class GameStateManager:
    def __init__(self):
        # Player properties
        self.character_location = [0, 0]  
        self.weapon_orientation = 0
        
        # Game objects
        self.projectiles_list = []
        self.hostiles_list = []
        
        # Camera system
        self.observer_position = [0, 500, 500]
        self.observer_rotation = 0
        self.immersive_view_active = False
        
        # Special modes
        self.automatic_mode_enabled = False
        self.enhanced_targeting_active = False
        
        # Game statistics
        self.points_accumulated = 0
        self.projectiles_wasted = 0
        self.remaining_health = 5
        self.session_terminated = False
        
        # Time tracking
        self.session_start_time = 0  
        self.previous_update_time = 0  
        self.last_automatic_fire_time = 0  

# Initialize global game state
config = GameConfiguration()
game_state = GameStateManager()

# ========== 3D Object Rendering System ==========
def render_player_character():
    """Render the main player character with all body components matching the reference image"""
    glPushMatrix()
    glTranslatef(game_state.character_location[0], game_state.character_location[1], 0)
    
    # Apply death animation if game ended
    if game_state.session_terminated:
        glRotatef(90, 1, 0, 0)

    # Main torso rendering (rectangular cuboid)
    glPushMatrix()
    glColor3f(0.5, 0.5, 0.5)  # Gray torso like in reference
    glTranslatef(0, 0, 40)  # Raise torso above ground
    glScalef(1.0, 0.8, 1.5)  # Make it more rectangular
    glutSolidCube(30)
    glPopMatrix()

    # Head component (sphere)
    glPushMatrix()
    glColor3f(0, 0, 0)  # Light gray head
    glTranslatef(0, 0, 75)  # Position on top of torso
    glutSolidSphere(15, 20, 20)
    glPopMatrix()

    # Left arm (cylinder)
    glPushMatrix()
    glColor3f(0.6, 0.6, 0.6)  # Medium gray arms
    glTranslatef(-20, 0, 50)  # Left side
    glRotatef(90, 0, 1, 0)  # Rotate to extend horizontally
    gluCylinder(gluNewQuadric(), 4, 4, 25, 10, 10)
    glPopMatrix()

    # Right arm (cylinder)
    glPushMatrix()
    glColor3f(0.7, 0.8, 0.8)  # Medium gray arms
    glTranslatef(20, 0, 50)   # Right side
    glRotatef(-90, 0, 1, 0)   # Rotate to extend horizontally
    gluCylinder(gluNewQuadric(), 4, 4, 25, 10, 10)
    glPopMatrix()

    # Left leg (cylinder)
    glPushMatrix()
    glColor3f(0, 0, 1)  # Darker gray legs
    glTranslatef(-8, 0, 25)   # Left leg position
    glRotatef(-90, 1, 0, 0)   # Rotate to extend downward
    gluCylinder(gluNewQuadric(), 5, 5, 25, 10, 10)
    glPopMatrix()
    
    # Right leg (cylinder)
    glPushMatrix()
    glColor3f(0, 0, 1)  # Darker gray legs
    glTranslatef(8, 0, 25)    # Right leg position
    glRotatef(-90, 1, 0, 0)   # Rotate to extend downward
    gluCylinder(gluNewQuadric(), 5, 5, 25, 10, 10)
    glPopMatrix()
        
    # Weapon system rendering (triangular gun pointing forward)
    glPushMatrix()
    glColor3f(0.2, 0.2, 0.2)  # Dark gray weapon
    glTranslatef(0, 0, 50)    # Position at torso level
    glRotatef(game_state.weapon_orientation, 0, 0, 1)  # Apply weapon rotation
    glTranslatef(25, 0, 0)    # Move to front of character
    
    # Create triangular weapon shape
    glBegin(GL_TRIANGLES)
    # Top face
    glVertex3f(0, 0, 5)      # Tip
    glVertex3f(-15, -5, 0)   # Base left
    glVertex3f(-15, 5, 0)    # Base right
    
    # Bottom face
    glVertex3f(0, 0, -5)     # Tip
    glVertex3f(-15, 5, 0)    # Base right
    glVertex3f(-15, -5, 0)   # Base left
    
    # Left side
    glVertex3f(0, 0, 5)      # Top tip
    glVertex3f(-15, -5, 0)   # Base left
    glVertex3f(0, 0, -5)     # Bottom tip
    
    # Right side
    glVertex3f(0, 0, 5)      # Top tip
    glVertex3f(0, 0, -5)     # Bottom tip
    glVertex3f(-15, 5, 0)    # Base right
    
    # Back face
    glVertex3f(-15, -5, 0)   # Base left
    glVertex3f(-15, 5, 0)    # Base right
    glVertex3f(-15, 0, 5)    # Base top
    
    glVertex3f(-15, -5, 0)   # Base left
    glVertex3f(-15, 0, 5)    # Base top
    glVertex3f(-15, 0, -5)   # Base bottom
    
    glVertex3f(-15, 5, 0)    # Base right
    glVertex3f(-15, 0, -5)   # Base bottom
    glVertex3f(-15, 0, 5)    # Base top
    
    glVertex3f(-15, -5, 0)   # Base left
    glVertex3f(-15, 0, -5)   # Base bottom
    glVertex3f(-15, 5, 0)    # Base right
    glEnd()
    
    glPopMatrix()
    glPopMatrix()

    # Render all active projectiles
    for projectile in game_state.projectiles_list:
        glPushMatrix()
        glTranslatef(projectile['x'], projectile['y'], 50)  # Match weapon height
        glColor3f(1, 1, 0)  # Yellow projectiles
        glutSolidCube(6)
        glPopMatrix()

def render_hostile_entities():
    """Render all enemy entities with pulsating animation"""
    if game_state.session_terminated:
        return

    current_time = glutGet(GLUT_ELAPSED_TIME) / 1000
    
    for hostile in game_state.hostiles_list:
        # Calculate pulsating scale effect
        animation_scale = 0.8 + 0.2 * math.sin(current_time + hostile['phase'])
        
        # Main hostile body
        glPushMatrix()
        glTranslatef(hostile['x'], hostile['y'], 0)
        glScalef(animation_scale, animation_scale, animation_scale)
        glColor3f(1, 0, 0)  # Red body
        glutSolidSphere(hostile['size'], 10, 10)
        glPopMatrix()

        # Hostile head component
        glPushMatrix()
        glTranslatef(hostile['x'], hostile['y'], hostile['size'] + 20)
        glColor3f(0, 0, 0)  # Black head
        glutSolidSphere(hostile['size'] * 0.5, 10, 10)
        glPopMatrix()

# ========== Enemy Management System ==========
def spawn_new_hostile():
    """Generate a new hostile entity at safe distance from player"""
    attempts = 0
    while attempts < 100:  # Prevent infinite loop
        spawn_x = random.randint(-config.BATTLEFIELD_SIZE, config.BATTLEFIELD_SIZE)
        spawn_y = random.randint(-config.BATTLEFIELD_SIZE, config.BATTLEFIELD_SIZE)
        
        distance_from_player = math.hypot(
            spawn_x - game_state.character_location[0], 
            spawn_y - game_state.character_location[1]
        )
        
        if distance_from_player > 400:
            break
        attempts += 1
    
    new_hostile = {
        'x': spawn_x, 
        'y': spawn_y, 
        'size': config.HOSTILE_RADIUS, 
        'phase': random.uniform(0, math.pi * 2)
    }
    game_state.hostiles_list.append(new_hostile)

def update_hostile_positions(time_delta):
    """Update positions of all hostile entities toward player"""
    if game_state.session_terminated:
        return
        
    for hostile in game_state.hostiles_list:
        # Calculate direction vector to player
        direction_x = game_state.character_location[0] - hostile['x']
        direction_y = game_state.character_location[1] - hostile['y']
        distance_to_player = math.hypot(direction_x, direction_y)
        
        if distance_to_player > 40:
            movement_angle = math.atan2(direction_y, direction_x)
            hostile['x'] += config.HOSTILE_VELOCITY * time_delta * math.cos(movement_angle)
            hostile['y'] += config.HOSTILE_VELOCITY * time_delta * math.sin(movement_angle)

# ========== Collision Detection System ==========
def process_projectile_collisions():
    """Handle collisions between projectiles and hostile entities"""
    global game_state
    
    if game_state.session_terminated:
        return
        
    collision_pairs = []
    
    for projectile in game_state.projectiles_list:
        for hostile in game_state.hostiles_list:
            collision_distance = math.hypot(
                projectile['x'] - hostile['x'], 
                projectile['y'] - hostile['y']
            )
            if collision_distance < hostile['size']:
                collision_pairs.append((projectile, hostile))
                break
    
    # Process all detected collisions
    for projectile, hostile in collision_pairs:
        game_state.projectiles_list.remove(projectile)
        game_state.hostiles_list.remove(hostile)
        spawn_new_hostile()
        game_state.points_accumulated += 1

def check_player_hostile_contact():
    """Detect if any hostile entity contacted the player"""
    global game_state
    
    if game_state.session_terminated:
        return
        
    for hostile in game_state.hostiles_list:
        contact_distance = math.hypot(
            hostile['x'] - game_state.character_location[0], 
            hostile['y'] - game_state.character_location[1]
        )
        if contact_distance < 50:
            game_state.remaining_health -= 1
            if game_state.remaining_health <= 0:
                game_state.remaining_health = 0
                game_state.session_terminated = True
            game_state.hostiles_list.remove(hostile)
            spawn_new_hostile()

# ========== Automated Targeting System ==========
def detect_hostile_in_crosshairs():
    """Determine if any hostile is within weapon's line of sight"""
    weapon_radians = math.radians(game_state.weapon_orientation)
    aim_direction_x = math.cos(weapon_radians)
    aim_direction_y = math.sin(weapon_radians)

    for hostile in game_state.hostiles_list:
        relative_x = hostile['x'] - game_state.character_location[0]
        relative_y = hostile['y'] - game_state.character_location[1]
        
        dot_product = relative_x * aim_direction_x + relative_y * aim_direction_y
        if dot_product > 0:
            projected_x = aim_direction_x * dot_product
            projected_y = aim_direction_y * dot_product
            perpendicular_distance = math.hypot(relative_x - projected_x, relative_y - projected_y)
            if perpendicular_distance < 30:
                return True
    return False

# ========== Environment Rendering ==========
def render_battlefield_floor():
    """Create checkered floor pattern"""
    tile_size = 50
    color_toggle = True
    
    for x_coord in range(-config.BATTLEFIELD_SIZE, config.BATTLEFIELD_SIZE, tile_size):
        for y_coord in range(-config.BATTLEFIELD_SIZE, config.BATTLEFIELD_SIZE, tile_size):
            if color_toggle:
                glColor3f(0.5, 0, 0.5)  # Magenta tiles
            else:
                glColor3f(1, 1, 1)  # White tiles
                
            glBegin(GL_QUADS)
            glVertex3f(x_coord, y_coord, 0)
            glVertex3f(x_coord + tile_size, y_coord, 0)
            glVertex3f(x_coord + tile_size, y_coord + tile_size, 0)
            glVertex3f(x_coord, y_coord + tile_size, 0)
            glEnd()
            
            color_toggle = not color_toggle
        color_toggle = not color_toggle

def construct_boundary_walls():
    """Build colored walls around battlefield perimeter"""
    
    # Eastern boundary (Blue wall)
    glColor3f(0, 0, 1)
    glBegin(GL_QUADS)
    glVertex3f(config.BATTLEFIELD_SIZE, -config.BATTLEFIELD_SIZE, 0)
    glVertex3f(config.BATTLEFIELD_SIZE, config.BATTLEFIELD_SIZE, 0)
    glVertex3f(config.BATTLEFIELD_SIZE, config.BATTLEFIELD_SIZE, 100)
    glVertex3f(config.BATTLEFIELD_SIZE, -config.BATTLEFIELD_SIZE, 100)
    glEnd()

    # Western boundary (Green wall)
    glColor3f(0, 1, 0)
    glBegin(GL_QUADS)
    glVertex3f(-config.BATTLEFIELD_SIZE, -config.BATTLEFIELD_SIZE, 0)
    glVertex3f(-config.BATTLEFIELD_SIZE, config.BATTLEFIELD_SIZE, 0)
    glVertex3f(-config.BATTLEFIELD_SIZE, config.BATTLEFIELD_SIZE, 100)
    glVertex3f(-config.BATTLEFIELD_SIZE, -config.BATTLEFIELD_SIZE, 100)
    glEnd()

    # Northern boundary (White wall)
    glColor3f(1, 1, 1)
    glBegin(GL_QUADS)
    glVertex3f(-config.BATTLEFIELD_SIZE, config.BATTLEFIELD_SIZE, 0)
    glVertex3f(config.BATTLEFIELD_SIZE, config.BATTLEFIELD_SIZE, 0)
    glVertex3f(config.BATTLEFIELD_SIZE, config.BATTLEFIELD_SIZE, 100)
    glVertex3f(-config.BATTLEFIELD_SIZE, config.BATTLEFIELD_SIZE, 100)
    glEnd()

    # Southern boundary (Cyan wall)
    glColor3f(0, 1, 1)
    glBegin(GL_QUADS)
    glVertex3f(-config.BATTLEFIELD_SIZE, -config.BATTLEFIELD_SIZE, 0)
    glVertex3f(config.BATTLEFIELD_SIZE, -config.BATTLEFIELD_SIZE, 0)
    glVertex3f(config.BATTLEFIELD_SIZE, -config.BATTLEFIELD_SIZE, 100)
    glVertex3f(-config.BATTLEFIELD_SIZE, -config.BATTLEFIELD_SIZE, 100)
    glEnd()

# ========== User Interface System ==========
def display_screen_text(x_pos, y_pos, message, font_style=GLUT_BITMAP_HELVETICA_18):
    """Render text overlay on screen"""
    glColor3f(1, 1, 1)  # White text
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glRasterPos2f(x_pos, y_pos)
    for character in message:
        glutBitmapCharacter(font_style, ord(character))
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

# ========== Camera Control System ==========
def configure_view_perspective():
    """Set up camera perspective based on current view mode"""
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(config.FIELD_OF_VIEW, 1.25, 0.1, 1500)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    
    if game_state.immersive_view_active:
        # First-person perspective
        eye_x, eye_y, eye_z = game_state.character_location[0], game_state.character_location[1], 60
        look_x = eye_x + math.cos(math.radians(game_state.weapon_orientation))
        look_y = eye_y + math.sin(math.radians(game_state.weapon_orientation))
        gluLookAt(eye_x, eye_y, eye_z, look_x, look_y, eye_z, 0, 0, 1)
    else:
        # Third-person perspective
        cam_x, cam_y, cam_z = game_state.observer_position
        gluLookAt(cam_x, cam_y, cam_z, 
                 game_state.character_location[0], game_state.character_location[1], 0, 
                 0, 0, 1)

# ========== Game Logic Update System ==========
def continuous_game_update():
    """Main game loop update function"""
    global game_state
    
    if game_state.session_terminated:
        return
        
    current_timestamp = glutGet(GLUT_ELAPSED_TIME) / 1000
    time_elapsed = current_timestamp - game_state.previous_update_time
    game_state.previous_update_time = current_timestamp

    # Update projectile trajectories
    for projectile in game_state.projectiles_list:
        trajectory_radians = math.radians(projectile['angle'])
        projectile['x'] += config.PROJECTILE_VELOCITY * math.cos(trajectory_radians)
        projectile['y'] += config.PROJECTILE_VELOCITY * math.sin(trajectory_radians)

    # Remove out-of-bounds projectiles
    active_projectiles = []
    for projectile in game_state.projectiles_list:
        distance_from_origin = math.hypot(
            projectile['x'] - game_state.character_location[0], 
            projectile['y'] - game_state.character_location[1]
        )
        if distance_from_origin > config.BATTLEFIELD_SIZE:
            game_state.projectiles_wasted += 1
            if game_state.projectiles_wasted >= config.MAXIMUM_MISSED_SHOTS:
                game_state.session_terminated = True
        else:
            active_projectiles.append(projectile)
    game_state.projectiles_list = active_projectiles

    # Handle automatic targeting mode
    if game_state.automatic_mode_enabled and not game_state.session_terminated and game_state.hostiles_list:
        # Find nearest hostile for targeting
        nearest_hostile = min(game_state.hostiles_list, 
                            key=lambda enemy: math.hypot(
                                enemy['x'] - game_state.character_location[0], 
                                enemy['y'] - game_state.character_location[1]
                            ))
        
        # Calculate required rotation to target
        target_x = nearest_hostile['x'] - game_state.character_location[0]
        target_y = nearest_hostile['y'] - game_state.character_location[1]
        target_angle_degrees = math.degrees(math.atan2(target_y, target_x)) % 360
        
        rotation_difference = (target_angle_degrees - game_state.weapon_orientation + 360) % 360
        if rotation_difference > 180:
            game_state.weapon_orientation -= min(5, 360 - rotation_difference)
        else:
            game_state.weapon_orientation += min(5, rotation_difference)
        game_state.weapon_orientation %= 360
        
        # Auto-fire when target acquired
        if abs(rotation_difference) < 5 and detect_hostile_in_crosshairs():
            if current_timestamp - game_state.last_automatic_fire_time >= config.AUTO_FIRE_INTERVAL:
                handle_mouse_click(GLUT_LEFT_BUTTON, GLUT_DOWN, 0, 0)
                game_state.last_automatic_fire_time = current_timestamp

    # Update game entities after initial delay
    if current_timestamp - game_state.session_start_time > 1:
        update_hostile_positions(time_elapsed)
        check_player_hostile_contact()
    
    process_projectile_collisions()
    glutPostRedisplay()

# ========== Input Handling System ==========
def handle_keyboard_input(key, x, y):
    """Process keyboard input for player control"""
    global game_state
    
    if game_state.session_terminated and key == b'r':
        initialize_new_session()
        return
    
    movement_step = 10
    
    if key == b'w':  # Move forward
        movement_radians = math.radians(game_state.weapon_orientation)
        game_state.character_location[0] += movement_step * math.cos(movement_radians)
        game_state.character_location[1] += movement_step * math.sin(movement_radians)
    elif key == b's':  # Move backward
        movement_radians = math.radians(game_state.weapon_orientation)
        game_state.character_location[0] -= movement_step * math.cos(movement_radians)
        game_state.character_location[1] -= movement_step * math.sin(movement_radians)
    elif key == b'a':  # Rotate left
        game_state.weapon_orientation = (game_state.weapon_orientation + 5) % 360
    elif key == b'd':  # Rotate right
        game_state.weapon_orientation = (game_state.weapon_orientation - 5) % 360
    elif key == b'f':  # Toggle view mode
        game_state.immersive_view_active = not game_state.immersive_view_active
    elif key == b'c':  # Toggle automatic mode
        game_state.automatic_mode_enabled = not game_state.automatic_mode_enabled
    elif key == b'v':  # Toggle enhanced targeting
        if game_state.automatic_mode_enabled and game_state.immersive_view_active:
            game_state.enhanced_targeting_active = not game_state.enhanced_targeting_active

def handle_special_keys(key, x, y):
    """Process special key input for camera control"""
    global game_state
    
    cam_x, cam_y, cam_z = game_state.observer_position
    if key == GLUT_KEY_LEFT:
        game_state.observer_rotation += 5
    elif key == GLUT_KEY_RIGHT:
        game_state.observer_rotation -= 5
    elif key == GLUT_KEY_UP:
        cam_z -= 10
    elif key == GLUT_KEY_DOWN:
        cam_z += 10
    
    # Update camera position based on rotation
    rotation_radians = math.radians(game_state.observer_rotation)
    game_state.observer_position = [
        math.cos(rotation_radians) * 500, 
        math.sin(rotation_radians) * 500, 
        cam_z
    ]

def handle_mouse_click(button, state, x, y):
    """Process mouse input for shooting and view toggle"""
    global game_state
    
    if game_state.session_terminated:
        return
        
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        # Fire projectile
        firing_radians = math.radians(game_state.weapon_orientation)
        spawn_x = game_state.character_location[0] + 30 * math.cos(firing_radians)
        spawn_y = game_state.character_location[1] + 30 * math.sin(firing_radians)
        
        new_projectile = {
            'x': spawn_x, 
            'y': spawn_y, 
            'angle': game_state.weapon_orientation
        }
        game_state.projectiles_list.append(new_projectile)
        
    elif button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        # Toggle view perspective
        game_state.immersive_view_active = not game_state.immersive_view_active

# ========== Main Rendering Function ==========
def render_game_scene():
    """Main rendering function for the entire game scene"""
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, 1000, 800)
    
    configure_view_perspective()
    render_battlefield_floor()
    construct_boundary_walls()
    render_player_character()
    render_hostile_entities()
    
    # Display game statistics
    stats_text = f"Lives: {game_state.remaining_health}  Score: {game_state.points_accumulated}  Missed: {game_state.projectiles_wasted}"
    display_screen_text(10, 700, stats_text)
    
    if game_state.session_terminated:
        display_screen_text(400, 400, "GAME OVER - Press R to Restart", GLUT_BITMAP_TIMES_ROMAN_24)
    
    glutSwapBuffers()

# ========== Game Initialization System ==========
def initialize_new_session():
    """Reset all game state for a new session"""
    global game_state
    
    game_state.character_location = [0, 0]
    game_state.weapon_orientation = 0
    game_state.projectiles_list.clear()
    game_state.hostiles_list.clear()
    
    # Spawn initial hostile entities
    for _ in range(5):
        spawn_new_hostile()
    
    game_state.points_accumulated = 0
    game_state.projectiles_wasted = 0
    game_state.remaining_health = 5
    game_state.session_terminated = False
    game_state.automatic_mode_enabled = False
    game_state.enhanced_targeting_active = False
    
    game_state.session_start_time = glutGet(GLUT_ELAPSED_TIME) / 1000
    game_state.previous_update_time = game_state.session_start_time

# ========== Application Entry Point ==========
def launch_application():
    """Initialize OpenGL and start the game application"""
    global game_state
    
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(1000, 800)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"3D OpenGL Game - Bullet Frenzy")
    
    glEnable(GL_DEPTH_TEST)
    
    # Initialize game state
    for _ in range(5):
        spawn_new_hostile()
    
    game_state.session_start_time = glutGet(GLUT_ELAPSED_TIME) / 1000
    game_state.previous_update_time = game_state.session_start_time
    
    # Register callback functions
    glutDisplayFunc(render_game_scene)
    glutKeyboardFunc(handle_keyboard_input)
    glutSpecialFunc(handle_special_keys)
    glutMouseFunc(handle_mouse_click)
    glutIdleFunc(continuous_game_update)
    
    glutMainLoop()

if __name__ == "__main__":
    launch_application()