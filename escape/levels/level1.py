import arcade
import data.ui_style as UIStyle
from arcade.gui import UIManager, UIAnchorLayout
from data.player_sprite import PlayerCharacter

class Level1(arcade.View):
    def __init__(self, level_select_view):
        super().__init__()
        self.manager = UIManager()
        self.level_select_view = level_select_view

        quit = UIStyle.AdjustedFlatButton(text="Quit Level", width=240, style=UIStyle.button_style)

        self.anchor = self.manager.add(UIAnchorLayout())
        self.anchor.add(anchor_x="right", anchor_y="bottom", align_x=-40, align_y=40, child=quit)

        @quit.event("on_click")
        def on_click_quit_button(event):
            self.window.show_view(self.level_select_view)

    def setup(self):
        self.player_list = arcade.SpriteList()
        self.wall_list = arcade.SpriteList()
        self.win_list = arcade.SpriteList()
        self.camera_sprites = arcade.Camera2D()
        self.camera_gui = arcade.Camera2D()
        self.level_won = False
        self.left_pressed = False
        self.right_pressed = False
        self.up_pressed = False
        self.down_pressed = False
        self.player_speed = 5
        self.camera_speed = 0.5

        self.player_sprite = PlayerCharacter(sheet_path="resources/images/char_spritesheet.png", sprite_width=96, sprite_height=96, scale=0.75, frame_duration=0.12)
        self.player_sprite.center_x = 1280 // 2
        self.player_sprite.center_y = 720 // 2
        self.player_list.append(self.player_sprite)

        win_sprite = arcade.SpriteSolidColor(width=30, height=30, color=arcade.color.GREEN)
        win_sprite.center_x = 1280 // 2 + 150
        win_sprite.center_y = 720 // 2 + 100
        self.win_list.append(win_sprite)

        box_left = 1280 // 2 - 300
        box_right = 1280 // 2 + 300
        box_bottom = 720 // 2 - 200
        box_top = 720 // 2 + 250
        tile_size = 20

        for x in range(box_left, box_right + tile_size, tile_size):
            wall_bottom = arcade.SpriteSolidColor(width=tile_size, height=tile_size, color=arcade.color.GRAY)
            wall_bottom.center_x = x
            wall_bottom.center_y = box_bottom
            self.wall_list.append(wall_bottom)
            
            wall_top = arcade.SpriteSolidColor(width=tile_size, height=tile_size, color=arcade.color.GRAY)
            wall_top.center_x = x
            wall_top.center_y = box_top
            self.wall_list.append(wall_top)

        for y in range(box_bottom + tile_size, box_top, tile_size):
            wall_left = arcade.SpriteSolidColor(width=tile_size, height=tile_size, color=arcade.color.GRAY)
            wall_left.center_x = box_left
            wall_left.center_y = y
            self.wall_list.append(wall_left)
            
            wall_right = arcade.SpriteSolidColor(width=tile_size, height=tile_size, color=arcade.color.GRAY)
            wall_right.center_x = box_right
            wall_right.center_y = y
            self.wall_list.append(wall_right)

        self.physics_engine = arcade.PhysicsEngineSimple(self.player_sprite, self.wall_list)

    def on_hide_view(self):
        self.manager.disable()

    def on_show_view(self):
        self.manager.enable()

    def on_draw(self):
        self.clear()
        self.window.player.draw(0, 0, 1280, 720)
        self.camera_sprites.use()
        self.wall_list.draw()
        self.win_list.draw()
        self.player_list.draw()
        self.camera_gui.use()
        self.manager.draw()
        self.window.manager.draw()

    def update_player_speed(self):
        self.player_sprite.change_x = 0
        self.player_sprite.change_y = 0

        if self.up_pressed and not self.down_pressed:
            self.player_sprite.change_y = self.player_speed
        elif self.down_pressed and not self.up_pressed:
            self.player_sprite.change_y = -self.player_speed
        if self.left_pressed and not self.right_pressed:
            self.player_sprite.change_x = -self.player_speed
        elif self.right_pressed and not self.left_pressed:
            self.player_sprite.change_x = self.player_speed

    def on_update(self, delta_time):
            self.window.player.update(delta_time)

            if not self.level_won:
                self.physics_engine.update()
                self.player_list.update_animation(delta_time)

            if arcade.check_for_collision_with_list(self.player_sprite, self.win_list):
                self.level_won = True
                self.player_sprite.change_x = 0
                self.player_sprite.change_y = 0

            self.scroll_to_player()

    def on_key_press(self, key, modifiers):
        if key == arcade.key.W:
            self.up_pressed = True
            self.update_player_speed()
        elif key == arcade.key.S:
            self.down_pressed = True
            self.update_player_speed()
        elif key == arcade.key.A:
            self.left_pressed = True
            self.update_player_speed()
        elif key == arcade.key.D:
            self.right_pressed = True
            self.update_player_speed()

    def on_key_release(self, key, modifiers):
        if key == arcade.key.W:
            self.up_pressed = False
            self.update_player_speed()
        elif key == arcade.key.S:
            self.down_pressed = False
            self.update_player_speed()
        elif key == arcade.key.A:
            self.left_pressed = False
            self.update_player_speed()
        elif key == arcade.key.D:
            self.right_pressed = False
            self.update_player_speed()

    def scroll_to_player(self):
        position = (self.player_sprite.center_x, self.player_sprite.center_y)
        self.camera_sprites.position = arcade.math.lerp_2d(self.camera_sprites.position, position, self.camera_speed)