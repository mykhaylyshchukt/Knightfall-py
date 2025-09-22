import SimpleGUICS2Pygame.simpleguics2pygame as simplegui
import math

BACKGROUND_URL = "https://i.postimg.cc/wjp95dKg/Background.png"
background_image = simplegui.load_image(BACKGROUND_URL)

TILE_URL = "https://i.postimg.cc/L6HJRfXz/Ground-grass-0022-tile.png"
tile_image = simplegui.load_image(TILE_URL)
NUM_TILES = 4
TILE_Y = 670  # 50px above ground
TILE_WIDTH = 100
TILE_HEIGHT = 50
GAP = (1280 - (NUM_TILES * TILE_WIDTH)) / (NUM_TILES + 1)
tile_positions = [(GAP + i * (TILE_WIDTH + GAP), TILE_Y) for i in range(NUM_TILES)]

MAINHERO_IDLE_URL = "https://i.postimg.cc/Xqs9fgq0/mainhero.png"
MAINHERO_WALKRIGHT_URL = "https://i.postimg.cc/FsJjd0vw/mainhero-walk.png"
MAINHERO_WALKLEFT_URL = "https://i.postimg.cc/j52BbMfD/MAINHERO-WALK-LEFT.png"
MAX_SPRITE_WIDTH = 128  # Adjust based on the widest sprite in your animations


CANVAS_WIDTH, CANVAS_HEIGHT = 1280, 720
FRAME_DURATION = 8


class Spritesheet:
    def __init__(self, url, rows, cols, scale_factor=1.0):
        self.image = simplegui.load_image(url)
        self.rows = rows
        self.cols = cols
        self.scale_factor = scale_factor
        self.width = self.image.get_width()
        self.height = self.image.get_height()
        self.frame_width = self.width / cols
        self.frame_height = self.height / rows
        self.centers = [[(col + 0.5) * self.frame_width, (row + 0.5) * self.frame_height]
                        for row in range(rows) for col in range(cols)]
        self.current_frame = 0

    def draw(self, canvas, pos):
        center_x, center_y = self.centers[self.current_frame]
        canvas.draw_image(
            self.image,
            (center_x, center_y),
            (self.frame_width, self.frame_height),
            (pos[0] + (MAX_SPRITE_WIDTH - self.frame_width) / 2, pos[1]),  # Adjust X position
            (MAX_SPRITE_WIDTH, self.frame_height * self.scale_factor)
        )


    def next_frame(self):
        self.current_frame = (self.current_frame + 1) % len(self.centers)


class Tile:
    def __init__(self, x, y, width, height):
        self.pos = Vector(x, y)
        self.width = width
        self.height = height

    def draw(self, canvas):
        if tile_image.get_width() > 0:
            canvas.draw_image(
                tile_image,
                (tile_image.get_width() / 2, tile_image.get_height() / 2),  # center the tile
                (tile_image.get_width(), tile_image.get_height()),  # full size of tile
                self.pos.get_p(),  # tile position
                (self.width, self.height)
            )



    def land_on_top(self, character):
        char_feet = character.pos.y + character.height / 2  # character's lowest point
        tile_top = self.pos.y - self.height / 2  # top surface of the tile

        char_right = character.pos.x + character.width / 2
        char_left = character.pos.x - character.width / 2
        tile_right = self.pos.x + self.width / 2
        tile_left = self.pos.x - self.width / 2

        if char_feet >= tile_top:  # is character's feet touching tile?
            if character.vel.y > 0:  # is character falling?
                if char_right > tile_left and char_left < tile_right:  # is character horizontally aligned?
                    character.pos.y = tile_top - character.height / 2  # snap character to tile
                    character.vel.y = 0  # stop downward movement
                    return True
        return False


class Clock:
    def __init__(self):
        self.time = 0
    
    def tick(self):
        self.time += 1
    
    def transition(self, frame_duration):
        return self.time % frame_duration == 0

class Vector:
    def __init__(self, x=0, y=0):
        self.x = x
        self.y = y

    def get_p(self):
        return (self.x, self.y)
    
    def add(self, other):
        self.x += other.x
        self.y += other.y
        return self

class Keyboard:
    def __init__(self):
        self.right = False
        self.left = False
        self.jump = False

    def keyDown(self, key):
        if key == simplegui.KEY_MAP['right']:
            self.right = True
        elif key == simplegui.KEY_MAP['left']:
            self.left = True
        elif key == simplegui.KEY_MAP['space']:
            self.jump = True

    def keyUp(self, key):
        if key == simplegui.KEY_MAP['right']:
            self.right = False
        elif key == simplegui.KEY_MAP['left']:
            self.left = False
        elif key == simplegui.KEY_MAP['space']:
            self.jump = False

TILE_SIZE = 20
tiles = []

class Level:
    def __init__(self, grid):
        self.tiles = []
        self.create_level(grid)

    def create_level(self, grid):
        for row in grid: 
            for col in row:
                if col == 1:
                    x = row.index(col) * TILE_SIZE  # (column index * tile size) -> x position
                    y = grid.index(row) * TILE_SIZE  # (row index * tile size) -> y position
                    self.tiles.append(Tile(x, y, TILE_SIZE, TILE_SIZE))  

    def draw(self, canvas):
        for tile in self.tiles:
            tile.draw(canvas)

level_grid = [
    [0, 0, 0, 0, 0],
    [0, 1, 1, 0, 0],
    [0, 1, 1, 0, 0],
    [0, 0, 0, 0, 0]
]

level = Level(level_grid)

class MainHero:
    def __init__(self, idle_sprites, walkright_sprites, walkleft_sprites):
        self.pos = Vector(tile_positions[0][0] + TILE_WIDTH / 3, tile_positions[0][1] - (idle_sprites.frame_height/2)-10)
        self.vel = Vector(0, 0)
        self.speed = 4
        self.idle_sprites = idle_sprites
        self.walkright_sprites = walkright_sprites  
        self.walkleft_sprites = walkleft_sprites  
        self.current_sprites = idle_sprites
        self.facing_left = False
        self.idle_timer = 0

    def update(self, keyboard):
        prev_width = self.current_sprites.frame_width  
        prev_x = self.pos.x  
        
        if keyboard.right:
            if self.facing_left:
                self.vel.x = 0
            else:
                self.vel.x = self.speed
            if not self.facing_left:
                self.current_sprites = self.walkright_sprites
                self.pos.x = prev_x + (prev_width - self.current_sprites.frame_width) / 2
            self.facing_left = False
            self.idle_timer = 0  
    
        elif keyboard.left:
            if not self.facing_left:
                self.vel.x = 0
            else:
                self.vel.x = -self.speed
            if self.facing_left:
                self.current_sprites = self.walkleft_sprites
                self.pos.x = prev_x + (prev_width - self.current_sprites.frame_width) / 2
            self.facing_left = True
            self.idle_timer = 0  
    
        else:
            self.vel.x = 0
            self.idle_timer += 1
            if self.idle_timer > 120:
                if self.current_sprites != self.idle_sprites:
                    width_diff = (prev_width - self.idle_sprites.frame_width) / 2
                    self.pos.x = prev_x + width_diff
                    self.current_sprites = self.idle_sprites
            else:
                self.current_sprites.current_frame = 0  
    
        # Apply movement
        self.pos.add(self.vel)
    
        # **Padding to adjust border limit** (20px padding here)
        BORDER_PADDING = -64 # Adjust this value as needed
    
        # Prevent moving off the left edge, but with padding
        if self.pos.x - self.current_sprites.frame_width / 2 < BORDER_PADDING:
            self.pos.x = self.current_sprites.frame_width / 2 + BORDER_PADDING  # Stop at 20px from left edge
    
        # Prevent moving off the right edge, but with padding
        elif self.pos.x + self.current_sprites.frame_width / 2 > CANVAS_WIDTH - BORDER_PADDING:
            self.pos.x = CANVAS_WIDTH - self.current_sprites.frame_width / 2 - BORDER_PADDING  # Stop at 20px from right edge


    def draw(self, canvas):
        self.current_sprites.draw(canvas, self.pos.get_p())

    def next_frame(self):
        self.current_sprites.next_frame()

MAINHERO_IDLE = Spritesheet(MAINHERO_IDLE_URL, 1, 12, scale_factor=1.2)
MAINHERO_WALKRIGHT = Spritesheet(MAINHERO_WALKRIGHT_URL, 1, 6, scale_factor=1)
MAINHERO_WALKLEFT = Spritesheet(MAINHERO_WALKLEFT_URL, 1, 6, scale_factor=1)

clock = Clock()
keyboard = Keyboard()
main_hero = MainHero(MAINHERO_IDLE, MAINHERO_WALKRIGHT, MAINHERO_WALKLEFT)

def draw(canvas):
  
    if background_image.get_width() > 0 and background_image.get_height() > 0:
        canvas.draw_image(
            background_image,
            (background_image.get_width() / 2, background_image.get_height() / 2),
            (background_image.get_width(), background_image.get_height()),
            (CANVAS_WIDTH / 2, CANVAS_HEIGHT / 2),
            (CANVAS_WIDTH, CANVAS_HEIGHT)
        )
    else:
        print("Background image not loaded!")
    
    for pos in tile_positions:
        if tile_image.get_width() > 0:
            canvas.draw_image(
                tile_image,
                (tile_image.get_width() / 2, tile_image.get_height() / 2),
                (tile_image.get_width(), tile_image.get_height()),
                pos,
                (TILE_WIDTH, TILE_HEIGHT)
            )
        else:
            print("Tile image not loaded!")

    main_hero.update(keyboard)
    main_hero.draw(canvas)

    clock.tick()
    if clock.transition(FRAME_DURATION):
        main_hero.next_frame()
    canvas.draw_text(f"X: {int(main_hero.pos.x)}", (20,40), 24, "Black")

frame = simplegui.create_frame("Sprite Animation", CANVAS_WIDTH, CANVAS_HEIGHT)
frame.set_draw_handler(draw)
frame.set_keydown_handler(keyboard.keyDown)
frame.set_keyup_handler(keyboard.keyUp)
frame.start()
