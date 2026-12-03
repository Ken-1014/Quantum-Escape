import arcade
import pytiled_parser
import escape.utility.ui_style as UIStyle
from arcade.gui import UIManager, UIAnchorLayout
from escape.utility.player_sprite import PlayerCharacter
from random import randint
from escape.utility.paths import get_resource
from escape.levels.level4 import Level4

class Level3(arcade.View):
    def __init__(self, level_select_view):
        super().__init__()
        self.manager = UIManager()
        self.level_select_view = level_select_view

        quit = UIStyle.AdjustedFlatButton(text="Quit Level", width=240, style=UIStyle.button_style)

        self.anchor = self.manager.add(UIAnchorLayout())
        self.anchor.add(anchor_x="right", anchor_y="bottom", align_x=-40, align_y=40, child=quit)

        arcade.stop_sound(self.window.music_player)
        self.window.music_player = self.window.level3_music.play(volume=self.window.music_volume, loop=True)
        if not self.window.music_on:
            self.window.music_player.pause()

        @quit.event("on_click")
        def on_click_quit_button(event):
            self.window.show_view(self.level_select_view)

    def UIsetup(self):
        self.popup_label = UIStyle.make_styled_label(2, "", 600, 160, 20)
        self.popup_label.visible = False
        self.analyzer_frame = UIStyle.DoubleAnalyzerFrame()
        self.analyzer_frame.visible = False
        self.entangledanalyzer_frame = UIStyle.EntangledAnalyzerFrame()
        self.entangledanalyzer_frame.visible = False
        self.measure_frame = UIStyle.MeasureFrame()
        self.measure_frame.visible = False

        self.anchor.add(anchor_x="center", anchor_y="bottom", align_y=40, child=self.popup_label)
        self.anchor.add(anchor_x="center", anchor_y="top", align_y=-40, child=self.analyzer_frame)
        self.anchor.add(anchor_x="center", anchor_y="top", align_y=-40, child=self.entangledanalyzer_frame)
        self.anchor.add(anchor_x="center", anchor_y="top", align_y=-40, child=self.measure_frame)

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
        self.text_objects = []
        self.bobbox_state = 0
        self.alicebox_state = 0
        self.bob_measurement = 0
        self.alice_measurement = 0
        self.entangled = False
        self.measuring = False
        self.going_next_level = False

        map_name = "resources/maps/level3.tmx"
        self.tile_map = arcade.load_tilemap(get_resource(map_name), scaling=1.0)
        self.scene = arcade.Scene.from_tilemap(self.tile_map)
        self.wall_list = arcade.SpriteList(use_spatial_hash=True)
        self.info_sprites = self.scene.get_sprite_list("Info")
        self.bobbox_sprites = self.scene.get_sprite_list("BobBox")
        self.alicebox_sprites = self.scene.get_sprite_list("AliceBox")
        self.bobmeasure_sprites = self.scene.get_sprite_list("MeasureBob")
        self.alicemeasure_sprites = self.scene.get_sprite_list("MeasureAlice")
        self.analyzer_sprites = self.scene.get_sprite_list("Analyzer")
        self.generator_sprites = self.scene.get_sprite_list("Generator")
        self.blocker_sprites = self.scene.get_sprite_list("Blocker")
        self.finish_sprites = self.scene.get_sprite_list("Finish")
        self.wall_list.extend(self.scene.get_sprite_list("Walls"))
        self.wall_list.extend(self.scene.get_sprite_list("WallsTransparent"))

        self.wall_list.extend(self.info_sprites)
        self.wall_list.extend(self.generator_sprites)
        self.wall_list.extend(self.bobbox_sprites)
        self.wall_list.extend(self.alicebox_sprites)
        self.wall_list.extend(self.blocker_sprites)
        self.interactable_sprites.extend(self.info_sprites)
        self.interactable_sprites.extend(self.analyzer_sprites)
        self.interactable_sprites.extend(self.generator_sprites)

        self.player_sprite = PlayerCharacter(sheet_path="resources/images/char_spritesheet.png", sprite_width=96, sprite_height=96, scale=0.9, frame_duration=0.12)
        self.scene.add_sprite("Player", self.player_sprite)
        spawn_object = self.tile_map.object_lists.get("Spawn")
        start_x = spawn_object[0].shape[0]
        start_y = spawn_object[0].shape[1]
        self.player_sprite.center_x = start_x
        self.player_sprite.center_y = start_y

        door_tptos = self.tile_map.object_lists.get("DoorTPTo")
        self.door_tpfroms = self.tile_map.object_lists.get("DoorTPFrom")
        self.tp_destinations = {}
        for obj in door_tptos:
            self.tp_destinations[obj.name] = obj.shape

        self.tile_tpfroms = self.scene.get_sprite_list("TileTPFrom")
        tile_tptos = self.tile_map.object_lists.get("TileTPTo")
        self.tiletp_destinations = {}
        for obj in tile_tptos:
            self.tiletp_destinations[obj.name] = obj.shape

        box_anims = self.scene.get_sprite_list("BoxAnim")
        self.defined_anim = next((s for s in box_anims if s.properties.get("name") == "Defined"), None).animation
        self.superposition_anim = next((s for s in box_anims if s.properties.get("name") == "Superposition"), None).animation
        self.entangled_anim = next((s for s in box_anims if s.properties.get("name") == "Entangled"), None).animation

        scaling = self.tile_map.scaling
        for layer in self.tile_map.tiled_map.layers:
            if isinstance(layer, pytiled_parser.layer.ObjectLayer) and layer.name == "Text":
                for obj in layer.tiled_objects:
                    map_height_px = self.tile_map.height * self.tile_map.tile_height
                    x = obj.coordinates.x * scaling
                    y = (map_height_px - obj.coordinates.y) * scaling

                    text_ui = UIStyle.make_textobj_label(x, y, obj, scaling)
                    self.text_objects.append(text_ui)
        
        self.physics_engine = arcade.PhysicsEngineSimple(self.player_sprite, walls=self.wall_list)

    def on_hide_view(self):
        self.manager.disable()
        if not self.going_next_level:
            arcade.stop_sound(self.window.music_player)
            self.window.music_player = self.window.menu_music.play(volume=self.window.music_volume, loop=True)
            if not self.window.music_on:
                self.window.music_player.pause()

    def on_show_view(self):
        self.manager.enable()

    def on_draw(self):
        self.clear()
        self.window.player.draw(0, 0, 1280, 720)
        self.camera_sprites.use()
        self.scene.draw()
        for text_obj in self.text_objects:
            text_obj.draw()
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

        min_dist = 80
        generator_min_dist = 150
        closest_sprite = None
        for sprite in self.interactable_sprites:
            if dist := arcade.get_distance_between_sprites(self.player_sprite, sprite) < min_dist:
                min_dist = dist
                closest_sprite = sprite
            elif sprite in self.generator_sprites and arcade.get_distance_between_sprites(self.player_sprite, sprite) < generator_min_dist:
                closest_sprite = sprite
                break

        if closest_sprite in self.info_sprites:
            if self.popup_label.visible:
                self.popup_label.visible = False
                return
            self.window.sound_manager.play("popup", self.window.sfx_volume)
            self.popup_label.text = closest_sprite.properties.get("text", "text not found!")
            self.popup_label.set_font_size(closest_sprite.properties.get("size", 20))
            self.popup_label.visible = True

        elif closest_sprite in self.analyzer_sprites:
            if self.entangled:
                if self.analyzer_frame.visible:
                    self.entangledanalyzer_frame.visible = False
                    return

                self.window.sound_manager.play("analyze", self.window.sfx_volume)
                self.entangledanalyzer_frame.visible = True
            else:
                if self.analyzer_frame.visible:
                    self.analyzer_frame.visible = False
                    return

                self.window.sound_manager.play("analyze", self.window.sfx_volume)
                left_probabilities = ("100%", "0%", "50%", "50%")
                right_probabilities = ("0%", "100%", "50%", "50%")
                white_probabilities = ("50%", "50%", "100%", "0%")
                black_probabilities = ("50%", "50%", "0%", "100%")

                self.analyzer_frame.label2.text = f"Alice | P(Left): {left_probabilities[self.alicebox_state]:<4} P(Right): {right_probabilities[self.alicebox_state]:<4} P(White): {white_probabilities[self.alicebox_state]:<4} P(Black): {black_probabilities[self.alicebox_state]}"
                self.analyzer_frame.label3.text = f"Bob   | P(Left): {left_probabilities[self.bobbox_state]:<4} P(Right): {right_probabilities[self.bobbox_state]:<4} P(White): {white_probabilities[self.bobbox_state]:<4} P(Black): {black_probabilities[self.bobbox_state]}"
                self.analyzer_frame.visible = True

        elif closest_sprite in self.generator_sprites:
            if self.entangled:
                return

            self.entangled = True
            self.window.sound_manager.play("generator", self.window.sfx_volume)
            for sprite in self.alicebox_sprites:
                sprite.animation = self.entangled_anim
            for sprite in self.bobbox_sprites:
                sprite.animation = self.entangled_anim

            if closest_sprite.properties.get("name")[-1] == "1":
                for i in range(len(self.blocker_sprites) - 1, -1, -1):
                    if self.blocker_sprites[i].properties.get("name")[-1] == "1":
                        self.blocker_sprites[i].remove_from_sprite_lists()

    def check_analyzer_proximity(self):
        min_dist = 90
        for sprite in self.analyzer_sprites:
            if arcade.get_distance_between_sprites(self.player_sprite, sprite) < min_dist:
                return
        self.analyzer_frame.visible = False
        self.entangledanalyzer_frame.visible = False

    def check_info_proximity(self):
        min_dist = 80
        for sprite in self.info_sprites:
            if arcade.get_distance_between_sprites(self.player_sprite, sprite) < min_dist:
                return
        self.popup_label.visible = False

    def check_door_tp_proximity(self):
        min_dist = 10
        for obj in self.door_tpfroms:
            if arcade.math.get_distance(self.player_sprite.center_x, self.player_sprite.center_y, obj.shape[0], obj.shape[1]) < min_dist:
                self.player_sprite.position = self.tp_destinations[obj.name]
                if obj.name[-1] == "3":
                    self.entangled = True
                    for sprite in self.alicebox_sprites:
                        sprite.animation = self.entangled_anim
                    for sprite in self.bobbox_sprites:
                        sprite.animation = self.entangled_anim
                return

    def take_measurement(self, basis, box, name):
            if self.measuring:
                return
            self.measuring = True

            if self.entangled:
                if basis == "LR":
                    result = randint(0, 1)
                    side = "left" if result == 0 else "right"
                    self.measure_frame.label2.text = f"Ball is found to be on the {side} side!"
                elif basis == "WB":
                    result = randint(2, 3)
                    color = "white" if result == 2 else "black"
                    self.measure_frame.label2.text = f"Ball is found to be {color}!"

                self.alicebox_state = result
                self.bobbox_state = result
            else:
                if basis == "LR":
                    if box == "Alice":
                        result = self.alicebox_state if self.alicebox_state < 2 else randint(0, 1)
                        self.alicebox_state = result
                    elif box == "Bob": 
                        result = self.bobbox_state if self.bobbox_state < 2 else randint(0, 1)
                        self.bobbox_state = result
                    side = "left" if result == 0 else "right"
                    self.measure_frame.label2.text = f"Ball is found to be on the {side} side!"
                elif basis == "WB":
                    if box == "Alice":
                        result = randint(2, 3) if self.alicebox_state < 2 else self.alicebox_state
                        self.alicebox_state = result
                    elif box == "Bob": 
                        result = randint(2, 3) if self.bobbox_state < 2 else self.bobbox_state
                        self.bobbox_state = result
                    color = "white" if result == 2 else "black"
                    self.measure_frame.label2.text = f"Ball is found to be {color}!"

            if self.entangled or box == "Alice":
                for sprite in self.alicebox_sprites:
                    sprite.animation = self.defined_anim if basis == "LR" else self.superposition_anim
            if self.entangled or box == "Bob":
                for sprite in self.bobbox_sprites:
                    sprite.animation = self.defined_anim if basis == "LR" else self.superposition_anim

            if name[-1] == "2":
                for i in range(len(self.blocker_sprites) - 1, -1, -1):
                    if self.blocker_sprites[i].properties.get("name")[-1] == "2":
                        self.blocker_sprites[i].remove_from_sprite_lists()

            self.entangled = False
            self.measure_frame.visible = True
            self.window.sound_manager.play("measure", self.window.sfx_volume)
    
            arcade.schedule_once(lambda dt: self.finish_measurement(dt), 1)

    def finish_measurement(self, delta_time):
        self.measure_frame.visible = False
        self.measuring = False

    def complete_level(self):
        self.level_won = True
        self.window.sound_manager.play("level_complete", self.window.sfx_volume)
        completions_data = self.window.data_manager.get("Completions")
        completions_data[2] = True
        self.window.data_manager.set("Completions", completions_data)
        self.player_sprite.change_x = 0
        self.player_sprite.change_y = 0
        win_frame = UIStyle.WinFrame("Level 3: Separated, Yet Connected")
        self.anchor.add(anchor_x="center", anchor_y="center", child=win_frame)

        @win_frame.button1.event("on_click")
        def on_click_next_level_button(event):
            self.going_next_level = True
            level4_view = Level4(self.level_select_view)
            self.window.show_view(level4_view)
            level4_view.setup()
        
        @win_frame.button2.event("on_click")
        def on_click_go_back_button(event):
            self.window.show_view(self.level_select_view)
        
    def on_fixed_update(self, delta_time):
        if not self.level_won:
            self.update_player_speed()
            self.physics_engine.update()
    
    def on_update(self, delta_time):
            self.window.player.update(delta_time)

            if not self.level_won:
                self.scene.update_animation(delta_time)
                self.check_interactions()
                self.check_door_tp_proximity()
                if self.analyzer_frame.visible or self.entangledanalyzer_frame.visible:
                    self.check_analyzer_proximity()
                if self.popup_label.visible:
                    self.check_info_proximity()
                if sprites := arcade.check_for_collision_with_list(self.player_sprite, self.tile_tpfroms):
                    self.player_sprite.position = self.tiletp_destinations[sprites[0].properties.get("name")]
                    self.window.sound_manager.play("wrong", self.window.sfx_volume)
                if sprites := arcade.check_for_collision_with_list(self.player_sprite, self.bobmeasure_sprites):
                    self.take_measurement(sprites[0].properties.get("basis"), "Bob", sprites[0].properties.get("name"))
                if sprites := arcade.check_for_collision_with_list(self.player_sprite, self.alicemeasure_sprites):
                    self.take_measurement(sprites[0].properties.get("basis"), "Alice", sprites[0].properties.get("name"))
                if arcade.check_for_collision_with_list(self.player_sprite, self.finish_sprites):
                    self.complete_level()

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
        elif key == arcade.key.E or key == arcade.key.SPACE:
            self.popup_label.visible = False
            self.analyzer_frame.visible = False
            self.interacting = True

    def scroll_to_player(self):
        position = (self.player_sprite.center_x, self.player_sprite.center_y)
        self.camera_sprites.position = arcade.math.lerp_2d(self.camera_sprites.position, position, self.camera_speed)