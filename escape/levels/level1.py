import arcade
import data.ui_style as UIStyle
from arcade.gui import UIManager, UIAnchorLayout

class Level1(arcade.View):
    def __init__(self, level_select_view):
        super().__init__()
        self.manager = UIManager()
        self.level_select_view = level_select_view

        quit = UIStyle.AdjustedFlatButton(text="Quit Level", width=320, style=UIStyle.button_style)

        self.anchor = self.manager.add(UIAnchorLayout())
        self.anchor.add(anchor_x="center_x", anchor_y="bottom", align_y=40, child=quit)

        @quit.event("on_click")
        def on_click_quit_button(event):
            self.window.show_view(self.level_select_view)

        self.player_list = None
        self.wall_list = None
        self.win_list = None
        self.player_sprite = None
        self.physics_engine = None
        self.level_won = False

    def setup(self):
        self.player_list = arcade.SpriteList()
        self.wall_list = arcade.SpriteList()
        self.win_list = arcade.SpriteList()
        self.level_won = False

        self.player_sprite = arcade.SpriteCircle(radius=15, color=arcade.color.BLUE)
        self.player_sprite.center_x = 1280 // 2
        self.player_sprite.center_y = 720 // 2
        self.player_list.append(self.player_sprite)

        win_sprite = arcade.SpriteSolidColor(width=30, height=30, color=arcade.color.GREEN)
        win_sprite.center_x = 1280 // 2 + 150
        win_sprite.center_y = 720 // 2 + 100
        self.win_list.append(win_sprite)

        box_left = 1280 // 2 - 250
        box_right = 1280 // 2 + 250
        box_bottom = 720 // 2 - 200
        box_top = 720 // 2 + 200
        tile_size = 20

        for x in range(box_left, box_right + tile_size, tile_size):
            wall_bottom = arcade.SpriteSolidColor(width=tile_size, height=tile_size, color=arcade.color.BROWN)
            wall_bottom.center_x = x
            wall_bottom.center_y = box_bottom
            self.wall_list.append(wall_bottom)
            
            wall_top = arcade.SpriteSolidColor(width=tile_size, height=tile_size, color=arcade.color.BROWN)
            wall_top.center_x = x
            wall_top.center_y = box_top
            self.wall_list.append(wall_top)

        for y in range(box_bottom + tile_size, box_top, tile_size):
            wall_left = arcade.SpriteSolidColor(width=tile_size, height=tile_size, color=arcade.color.BROWN)
            wall_left.center_x = box_left
            wall_left.center_y = y
            self.wall_list.append(wall_left)
            
            wall_right = arcade.SpriteSolidColor(width=tile_size, height=tile_size, color=arcade.color.BROWN)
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
        self.manager.draw()
        self.window.manager.draw()
        self.wall_list.draw()
        self.win_list.draw()
        self.player_list.draw()

    def on_update(self, delta_time):
            self.window.player.update(delta_time)

            if not self.level_won:
                self.physics_engine.update()

            if arcade.check_for_collision_with_list(self.player_sprite, self.win_list):
                self.level_won = True
                self.player_sprite.change_x = 0
                self.player_sprite.change_y = 0

    def on_key_press(self, key, modifiers):
        if key == arcade.key.W:
            self.player_sprite.change_y = 5
        elif key == arcade.key.S:
            self.player_sprite.change_y = -5
        elif key == arcade.key.A:
            self.player_sprite.change_x = -5
        elif key == arcade.key.D:
            self.player_sprite.change_x = 5

    def on_key_release(self, key, modifiers):
        if key in (arcade.key.W, arcade.key.S):
            self.player_sprite.change_y = 0
        elif key in (arcade.key.A, arcade.key.D):
            self.player_sprite.change_x = 0

