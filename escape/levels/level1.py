import arcade
from math import dist as getDist
import data.ui_style as UIStyle
from arcade.gui import UIManager, UIAnchorLayout, UIBoxLayout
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

    def UIsetup(self):
        self.inventory_frame = UIStyle.InventoryFrame()
        #self.inventory_frame.change_state(None, "No Item")
        inventory_box = UIBoxLayout(vertical=True, space_between=20)
        inventory_box.add(self.inventory_frame)
        self.popup_label = UIStyle.make_styled_label(1, "", 600, 160, 20, 0, -20)
        self.popup_label.visible = False
        #32 -20
        self.anchor.add(anchor_x="left", anchor_y="top", align_x=40, align_y=-40, child=inventory_box)
        self.anchor.add(anchor_x="center", anchor_y="bottom", align_y=40, child=self.popup_label)

    def setup(self):
        self.UIsetup()
        self.camera_sprites = arcade.Camera2D()
        self.camera_gui = arcade.Camera2D()
        self.level_won = False
        self.left_pressed = False
        self.right_pressed = False
        self.up_pressed = False
        self.down_pressed = False
        self.interacting = False
        self.player_speed = 5
        self.camera_speed = 0.5
        self.camera_sprites.zoom = 0.8
        self.interactable_sprites = []

        map_name = "resources/maps/level1.tmx"
        self.tile_map = arcade.load_tilemap(map_name, scaling=1.0)
        self.scene = arcade.Scene.from_tilemap(self.tile_map)
        self.wall_list = arcade.SpriteList(use_spatial_hash=True)
        self.info_sprites = self.scene.get_sprite_list("Info")
        self.wall_list.extend(self.scene.get_sprite_list("Walls"))
        self.wall_list.extend(self.info_sprites)
        self.interactable_sprites.extend(self.info_sprites)
        self.player_sprite = PlayerCharacter(sheet_path="resources/images/char_spritesheet.png", sprite_width=96, sprite_height=96, scale=0.9, frame_duration=0.12)
        self.scene.add_sprite("Player", self.player_sprite)
        spawn_object = self.tile_map.object_lists.get("Spawn")
        start_x = spawn_object[0].shape[0]
        start_y = spawn_object[0].shape[1]
        self.player_sprite.center_x = start_x
        self.player_sprite.center_y = start_y
        
        self.physics_engine = arcade.PhysicsEngineSimple(self.player_sprite, walls=self.wall_list)

    def on_hide_view(self):
        self.manager.disable()

    def on_show_view(self):
        self.manager.enable()

    def on_draw(self):
        self.clear()
        self.window.player.draw(0, 0, 1280, 720)
        self.camera_sprites.use()
        self.scene.draw()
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

    def check_interactions(self):
        if not self.interacting:
            return
        self.interacting = False

        min_dist = 70
        closest_sprite = None
        for sprite in self.interactable_sprites:
            if dist := arcade.get_distance_between_sprites(self.player_sprite, sprite) < min_dist:
                min_dist = dist
                closest_sprite = sprite

        if closest_sprite in self.info_sprites:
            self.popup_label.text = closest_sprite.properties.get("text", "text not found!")
            self.popup_label._padding_bottom = closest_sprite.properties.get("pb", 0)
            self.popup_label._padding_top = closest_sprite.properties.get("pt", 0)
            self.popup_label.visible = True

    def on_fixed_update(self, delta_time):
        self.update_player_speed()
        self.physics_engine.update()
    
    def on_update(self, delta_time):
            self.window.player.update(delta_time)

            if not self.level_won:
                self.scene.update_animation(delta_time)
                self.check_interactions()

            #if arcade.check_for_collision_with_list(self.player_sprite, self.win_list):
                #self.level_won = True
                #self.player_sprite.change_x = 0
                #self.player_sprite.change_y = 0

            self.scroll_to_player()

    def on_key_press(self, key, modifiers):
        if key == arcade.key.W:
            self.up_pressed = True
        elif key == arcade.key.S:
            self.down_pressed = True
        elif key == arcade.key.A:
            self.left_pressed = True
        elif key == arcade.key.D:
            self.right_pressed = True

    def on_key_release(self, key, modifiers):
        if key == arcade.key.W:
            self.up_pressed = False
        elif key == arcade.key.S:
            self.down_pressed = False
        elif key == arcade.key.A:
            self.left_pressed = False
        elif key == arcade.key.D:
            self.right_pressed = False
        elif key == arcade.key.E:
            self.interacting = True
        elif key == arcade.key.SPACE:
            self.popup_label.visible = False

    def scroll_to_player(self):
        position = (self.player_sprite.center_x, self.player_sprite.center_y)
        self.camera_sprites.position = arcade.math.lerp_2d(self.camera_sprites.position, position, self.camera_speed)