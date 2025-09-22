from vector import vector

class Tile:
  def __init__(self, x, y, width, height): # makes tile with certain position and sizes
    self.pos = Vector(x, y)
    self.width = width 
    self.height = height

  def draw(self, canvas): #draw tile on the canvas
    if tile_image.get_width() > 0:
      canvas.draw_image(
        tile_image,
        (tile_image.get_width() / 2, tile_image.get_height() / 2), # centre the tile
        (tile_image.get_width(), tile_image.get_height()), #full size of tile
        self.pos.get_p(),  # position of the tile
        (self.width, self.height)
      )

  def land_on_top(self, character): #landoing on top of the tile
    char_feet = character.pos.x + character.height / 2  #checks y coordinate of character underneath
    tile_top = self.pos.y - self.height / 2               # checks y coordinate of the top of the tile

    char_right = character.pos.x + character.width / 2
    char_left = character.pos.x - character.width / 2
    tile_right = self.pos.x + self.width / 2
    tile_left = self.pos.x - self.width / 2

    if character_feet >= tile_top:
          #check if character is falling
        if character.vel.y > 0:
              #check if character is aligned and next to tile
            if character_right > tile_left:
                if character_left < tile_right:
                    return True  # this means that the character is on top of the tile

        return False  # character is not on top of tile
            
