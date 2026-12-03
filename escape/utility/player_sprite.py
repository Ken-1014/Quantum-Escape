import arcade
from escape.utility.paths import get_resource

FACE_DOWN = 0
FACE_LEFT = 1
FACE_RIGHT = 2
FACE_UP = 3
class PlayerCharacter(arcade.Sprite):
    def __init__(self, sheet_path, sprite_width, sprite_height, scale = 1.0, frame_duration = 0.15):
        sprite_sheet = arcade.load_spritesheet(get_resource(sheet_path))
        all_textures = sprite_sheet.get_texture_grid(
            size=(sprite_width, sprite_height),
            columns=3,
            count=9
        )
        
        super().__init__(all_textures[0], scale=scale)
        self.walk_textures = {
            FACE_DOWN:  all_textures[0:3],
            FACE_LEFT:  all_textures[3:6],
            FACE_RIGHT: all_textures[3:6],
            FACE_UP:    all_textures[6:9]
        }

        custom_points = [(-30, -48), (30, -48), (30, -10), (-30, -10)]
        self.hit_box = arcade.hitbox.RotatableHitBox(
            custom_points,
            position=self.position,
            angle=self.angle,
            scale=(scale, scale),
        )
        
        self.character_face_direction = FACE_DOWN
        self.current_frame = 0
        self.frame_duration = frame_duration
        self.time_counter = 0.0

    def update_animation(self, delta_time):
        if self.change_x < 0:
            self.character_face_direction = FACE_LEFT
        elif self.change_x > 0:
            self.character_face_direction = FACE_RIGHT
        elif self.change_y < 0:
            self.character_face_direction = FACE_DOWN
        elif self.change_y > 0:
            self.character_face_direction = FACE_UP

        if self.change_x == 0 and self.change_y == 0:
            base_texture = self.walk_textures[self.character_face_direction][1]
            if self.character_face_direction == FACE_RIGHT:
                self.texture = base_texture.flip_left_right()
            else:
                self.texture = base_texture
            return

        self.time_counter += delta_time
        if self.time_counter >= self.frame_duration:
            self.time_counter = 0.0
            
            current_sequence = self.walk_textures[self.character_face_direction]
            self.current_frame = (self.current_frame + 1) % len(current_sequence)
            
            target_texture = current_sequence[self.current_frame]
            
            if self.character_face_direction == FACE_RIGHT:
                self.texture = target_texture.flip_left_right()
            else:
                self.texture = target_texture
