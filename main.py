import SimpleGUICS2Pygame.simpleguics2pygame as simplegui
import math
import config # Import configuration constants
scene = 1

class Clock:
    def __init__(self):
        self.time = 0
    def tick(self):
        self.time += 1
    def transition(self, frame_duration):
        return self.time % frame_duration == 0

class Keyboard:
    def __init__(self):
        self.left = False
        self.right = False
        self.jump = False
        self.show_collisions = False
        self.attack = False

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

class Tile:
    def __init__(self, url, x, y, width, height):
        self.pos = Vector(x, y)
        self.width = width
        self.height = height
        self.image = simplegui.load_image(url)
        self.url=url

    def draw(self, canvas):
        canvas.draw_image(
            self.image,
            (self.image.get_width()/2, self.image.get_height()/2),
            (self.image.get_width(), self.image.get_height()),
            self.pos.get_p(),
            (self.width, self.height)
        )

    def draw_collision_box(self, canvas):
        half_w = self.width / 2
        half_h = self.height / 2
        points = [
            (self.pos.x - half_w, self.pos.y - half_h),
            (self.pos.x + half_w, self.pos.y - half_h),
            (self.pos.x + half_w, self.pos.y + half_h),
            (self.pos.x - half_w, self.pos.y + half_h)
        ]
        canvas.draw_polyline(points + [points[0]], 2, "Red")

    def land_on_top(self, character):
        tile_top = self.pos.y - self.height/2
        char_feet = character.pos.y + character.hitbox_height/2

        if abs(char_feet - tile_top) < 5 and character.vel.y > 0:
            char_left = character.pos.x - character.hitbox_width/2
            char_right = character.pos.x + character.hitbox_width/2
            tile_left = self.pos.x - self.width/2
            tile_right = self.pos.x + self.width/2

            if char_right > tile_left and char_left < tile_right:
                character.pos.y = tile_top - character.hitbox_height/2
                character.vel.y = 0
                character.on_ground = True
                return True
        return False

class Spritesheet:
    def __init__(self, url, rows, cols, scale_factor=1.0, frame_duration=5):
        self.image = simplegui.load_image(url)
        self.rows = rows
        self.cols = cols
        self.scale_factor = scale_factor
        self.frame_duration = frame_duration
        self.frame_width = self.image.get_width() / cols
        self.frame_height = self.image.get_height() / rows
        self.centers = [
            (col * self.frame_width + self.frame_width/2,
             row * self.frame_height + self.frame_height/2)
            for row in range(rows) for col in range(cols)
        ]
        self.current_frame = 0
        self.animation_timer = 0

    def draw(self, canvas, pos):
        center_x, center_y = self.centers[self.current_frame]
        draw_width = self.frame_width * self.scale_factor
        draw_height = self.frame_height * self.scale_factor
        
        canvas.draw_image(
            self.image,
            (center_x, center_y),
            (self.frame_width, self.frame_height),
            (pos[0] + config.HERO_CONFIG['sprite_offset_x'],
             pos[1] + config.HERO_CONFIG['sprite_offset_y']),
            (draw_width, draw_height)
        )

    def next_frame(self, clock):
        self.animation_timer += 1
        if self.animation_timer >= self.frame_duration:
            self.current_frame = (self.current_frame + 1) % len(self.centers)
            self.animation_timer = 0

class Enemy:
    def __init__(self, x, y):
        data = config.ENEMY_CONFIG['lizard']
        self.pos = Vector(x, y)
        self.start_x = x  # Store initial position for patrolling
        self.width = data['width']
        self.height = data['height']
        self.speed = data['speed']
        self.direction = 1
        self.walk_animation = Spritesheet(
            data['url'], 
            data['rows'], 
            data['cols'],  
            1.0, 
            5
        )
        self.patrol_range = data['patrol_range']
        self.alive = True

    def update(self):
        if self.alive:
          
            if abs(self.pos.x - self.start_x) > self.patrol_range:
                self.direction *= -1
            self.pos.x += self.speed * self.direction

    def draw(self, canvas, clock):
        if self.alive:
            self.walk_animation.draw(canvas, self.pos.get_p())
            self.walk_animation.next_frame(clock)

    def checkCollision(self, hero):
        if not self.alive:
            return False
            
        return (self.pos.x - self.width/2 < hero.pos.x + hero.hitbox_width/2 and
                self.pos.x + self.width/2 > hero.pos.x - hero.hitbox_width/2 and
                self.pos.y - self.height/2 < hero.pos.y + hero.hitbox_height/2 and
                self.pos.y + self.height/2 > hero.pos.y - hero.hitbox_height/2)

    def check_attack(self, hero):
        if self.checkCollision(hero) and hero.is_attacking:
            self.alive = False

class lifeIcon:
    def __init__(self, x, y):
        self.image = simplegui.load_image(config.LIFE_ICON_URL)
        self.pos = Vector(x, y)
        
    def draw(self, canvas):
        canvas.draw_image(
            self.image, 
            (self.image.get_width()/2, self.image.get_height()/2),
            (self.image.get_width(), self.image.get_height()),
            self.pos.get_p(), 
            (40, 40)
        )

class MainHero:
    def __init__(self, tiles):
        self.tiles = tiles
        self.scene = scene
        self.pos = Vector()
        self.vel = Vector()
        self.on_ground = False
        self.facing_left = False
        self.is_jumping = False
        self.is_attacking = False
        
        self.idle = Spritesheet(config.MAINHERO_IDLE_URL, 1, 12, 1.2, 4.5)
        self.walkright = Spritesheet(config.MAINHERO_WALKRIGHT_URL, 1, 6, 1, config.HERO_CONFIG['animation_speed']//2)
        self.walkleft = Spritesheet(config.MAINHERO_WALKLEFT_URL, 1, 6, 1, config.HERO_CONFIG['animation_speed']//2)
        self.jump_right = Spritesheet(config.MAINHERO_JUMP_RIGHT_URL, 1, 12, 1.2, 5)
        self.jump_left = Spritesheet(config.MAINHERO_JUMP_LEFT_URL, 1, 12, 1.2, 5)
        self.attack_right = Spritesheet(config.MAINHERO_ATTACK_RIGHT, 1, 5, 1, 1)
        self.current_sprites = self.idle
        self.hitbox_width = config.HERO_CONFIG['max_sprite_width'] * config.HERO_CONFIG['hitbox_scale_x']
        self.hitbox_height = self.idle.frame_height * self.idle.scale_factor * config.HERO_CONFIG['hitbox_scale_y']
        
        self.reset_position()

    def reset_position(self):
        if self.tiles:
            first_tile = self.tiles[0]
            self.pos.x = first_tile.pos.x
            self.pos.y = first_tile.pos.y - first_tile.height/2 - self.hitbox_height/2
            self.vel = Vector(0, 0)

    def draw_collision_box(self, canvas):
        half_w = self.hitbox_width / 2
        half_h = self.hitbox_height / 2
        points = [
            (self.pos.x - half_w, self.pos.y - half_h),
            (self.pos.x + half_w, self.pos.y - half_h),
            (self.pos.x + half_w, self.pos.y + half_h),
            (self.pos.x - half_w, self.pos.y + half_h)
        ]
        canvas.draw_polyline(points + [points[0]], 2, "Green")

    def update(self, keyboard):
        if not self.on_ground:
            self.vel.y += config.HERO_CONFIG['gravity']
    
        if keyboard.attack:
            self.vel.x = 0
            self.is_attacking = True
            self.current_sprites = self.attack_right
            self.attack_right.current_frame = 0
    
        if not self.is_attacking:
            if keyboard.left:
                self.vel.x = -config.HERO_CONFIG['speed']
                self.facing_left = True
            elif keyboard.right:
                self.vel.x = config.HERO_CONFIG['speed']
                self.facing_left = False
            else:
                self.vel.x = 0
    
        if self.vel.x == 0:
            self.facing_left = False
            config.HERO_CONFIG["sprite_offset_x"] = 20
        elif self.facing_left:
            config.HERO_CONFIG["sprite_offset_x"] = -20
        else:
            config.HERO_CONFIG["sprite_offset_x"] = 20
                
        if self.is_attacking:
            self.facing_left = False
            if self.current_sprites.current_frame == len(self.current_sprites.centers) - 1:
                self.is_attacking = False
                self.vel.x = 0
        else:
            if self.is_jumping:
                self.current_sprites = self.jump_left if self.facing_left else self.jump_right
            elif self.vel.x != 0:
                self.current_sprites = self.walkleft if self.facing_left else self.walkright
            else:
                self.current_sprites = self.idle
    
        if keyboard.jump and self.on_ground:
            self.vel.y = config.HERO_CONFIG['jump_power']
            self.on_ground = False
            self.is_jumping = True
            if not self.facing_left:
                self.jump_right.current_frame = 0
            else:
                self.jump_left.current_frame = 0
    
        self.pos.add(self.vel)
    
        if self.is_jumping and self.on_ground:
            self.is_jumping = False
    
        self.on_ground = False
        for tile in self.tiles:
            if tile.land_on_top(self):
                self.on_ground = True
                break
        
        for enemy in game.enemies:
            enemy.check_attack(self)

        if game.lives <= 0:
            self.reset_position()
            game.lives = 3
        if self.pos.y > config.CANVAS_HEIGHT:
            self.reset_position()
            
    def draw(self, canvas, clock):
        self.current_sprites.draw(canvas, self.pos.get_p())
        self.current_sprites.next_frame(clock)
        if keyboard.show_collisions:
            self.draw_collision_box(canvas)

class Game:
    def __init__(self):
        self.background_images = {key: simplegui.load_image(url) for key, url in config.backgrounds.items()}
        self.scene = 1
        self.level = 1
        self.lives = 3
        self.life_icons = [lifeIcon(20 + i * 50, 20) for i in range(3)]
        self.reset_level()

    def reset_level(self):
        self.tiles = self.init_tiles()
        self.hero = MainHero(self.tiles)
        self.clock = Clock()
        self.enemies = []
    
        for tile in self.tiles:
           if tile.url == config.TILE_ROCKY_URL:
               self.enemies.append(Enemy(
                   tile.pos.x,
                   tile.pos.y - tile.height/2 -12 
               ))
               break

    def init_tiles(self):
        tiles = []
        if self.level in config.TILE_DATA and self.scene in config.TILE_DATA[self.level]:
            for tile_info in config.TILE_DATA[self.level][self.scene]:
                url, x, y, width, height = tile_info
                tiles.append(Tile(url, x, y, width, height))
        return tiles
    
    def change_scene(self):
        if self.hero.pos.x > config.CANVAS_WIDTH - 50:
            self.scene += 1
            if self.scene == 4:
                self.scene = 1
                self.change_level()
            self.reset_level()
    
    def change_level(self):
        self.level += 1
        print("Level changed to:", self.level)
        self.scene = 1
        self.reset_level()
    
    def update(self):
        self.hero.update(keyboard)
        self.change_scene()
        
        # Enemy updates
        for enemy in self.enemies:
            enemy.update()
            if enemy.checkCollision(self.hero):
                self.lives -= 1
                if self.lives <= 0:
                    self.hero.reset_position()
                    self.lives = 3
                

    def draw(self, canvas):
        # Draw background
        background_image = self.background_images[self.level]
        canvas.draw_image(
            background_image,
            (background_image.get_width()/2, background_image.get_height()/2),
            (background_image.get_width(), background_image.get_height()),
            (config.CANVAS_WIDTH/2, config.CANVAS_HEIGHT/2),
            (config.CANVAS_WIDTH, config.CANVAS_HEIGHT)
        )
        
        # Draw tiles
        for tile in self.tiles:
            tile.draw(canvas)
            if keyboard.show_collisions:
                tile.draw_collision_box(canvas)
        
        # Draw enemies
        for enemy in self.enemies:
            enemy.draw(canvas, self.clock)
            
        # Draw life icons
        for i in range(math.ceil(self.lives)):
            self.life_icons[i].draw(canvas)
            
        # Draw hero
        self.hero.draw(canvas, self.clock)
        self.clock.tick()


game = Game()
keyboard = Keyboard()

def draw(canvas):
    game.update()
    game.draw(canvas)

def key_down(key):
    if key == simplegui.KEY_MAP['left']: keyboard.left = True
    elif key == simplegui.KEY_MAP['right']: keyboard.right = True
    elif key == simplegui.KEY_MAP['space']: keyboard.jump = True
    elif key == simplegui.KEY_MAP['c']: keyboard.show_collisions = not keyboard.show_collisions
    elif key == simplegui.KEY_MAP['x']: keyboard.attack = True

def key_up(key):
    if key == simplegui.KEY_MAP['left']: keyboard.left = False
    elif key == simplegui.KEY_MAP['right']: keyboard.right = False
    elif key == simplegui.KEY_MAP['space']: keyboard.jump = False
    elif key == simplegui.KEY_MAP['x']: keyboard.attack = False

frame = simplegui.create_frame("Platformer", config.CANVAS_WIDTH, config.CANVAS_HEIGHT)
frame.set_draw_handler(draw)
frame.set_keydown_handler(key_down)
frame.set_keyup_handler(key_up)
frame.start()