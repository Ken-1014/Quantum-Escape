import arcade
import pytiled_parser
import escape.utility.ui_style as UIStyle
from arcade.gui import UIManager, UIAnchorLayout, UIBoxLayout
from escape.utility.player_sprite import PlayerCharacter
from random import randint
from escape.utility.paths import get_resource
from math import sin, cos, pi, isclose

class Level5(arcade.View):
    def __init__(self, level_select_view):
        super().__init__()
        self.manager = UIManager()
        self.level_select_view = level_select_view

        quit = UIStyle.AdjustedFlatButton(text="Quit Level", width=240, style=UIStyle.button_style)

        self.anchor = self.manager.add(UIAnchorLayout())
        self.anchor.add(anchor_x="right", anchor_y="bottom", align_x=-40, align_y=40, child=quit)

        arcade.stop_sound(self.window.music_player)
        self.window.music_player = self.window.level5_music.play(volume=self.window.music_volume, loop=True)
        if not self.window.music_on:
            self.window.music_player.pause()

        @quit.event("on_click")
        def on_click_quit_button(event):
            self.window.show_view(self.level_select_view)

    def UIsetup(self):
        self.inventory_frame = UIStyle.InventoryFrame()
        inventory_box = UIBoxLayout(vertical=True, space_between=20)
        inventory_box.add(self.inventory_frame)
        self.popup_label = UIStyle.make_styled_label(2, "", 600, 160, 20)
        self.popup_label.visible = False
        self.analyzer_frame = UIStyle.AnalyzerFrame()
        self.analyzer_frame.visible = False

        self.anchor.add(anchor_x="left", anchor_y="top", align_x=40, align_y=-40, child=inventory_box)
        self.anchor.add(anchor_x="center", anchor_y="bottom", align_y=40, child=self.popup_label)
        self.anchor.add(anchor_x="center", anchor_y="top", align_y=-40, child=self.analyzer_frame)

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
        self.advanced_analyzer = False
        self.has_box = False
        self.state_angle = pi / 2
        self.entangled_state_angle1 = 0
        self.entangled_state_angle2 = 0
        self.playing = False
        self.going_next_level = False

        map_name = "resources/maps/level5.tmx"
        self.tile_map = arcade.load_tilemap(get_resource(map_name), scaling=1.0)
        self.scene = arcade.Scene.from_tilemap(self.tile_map)
        self.wall_list = arcade.SpriteList(use_spatial_hash=True)
        self.info_sprites = self.scene.get_sprite_list("Info")
        self.box_sprites = self.scene.get_sprite_list("Box")
        self.analyzer_sprites = self.scene.get_sprite_list("Analyzer")
        self.starter_sprites = self.scene.get_sprite_list("Starter")
        self.blocker_sprites = self.scene.get_sprite_list("Blocker")
        self.reset_sprites = self.scene.get_sprite_list("Reset")
        self.shaker_sprites = self.scene.get_sprite_list("Shaker")
        self.gamebox_sprites = self.scene.get_sprite_list("GameBox")
        self.finish_sprites = self.scene.get_sprite_list("Finish")
        self.wall_list.extend(self.scene.get_sprite_list("Walls"))

        self.wall_list.extend(self.info_sprites)
        self.wall_list.extend(self.starter_sprites)
        self.wall_list.extend(self.blocker_sprites)
        self.wall_list.extend(self.box_sprites)
        self.wall_list.extend(self.shaker_sprites)
        self.wall_list.extend(self.reset_sprites)
        self.interactable_sprites.extend(self.info_sprites)
        self.interactable_sprites.extend(self.box_sprites)
        self.interactable_sprites.extend(self.analyzer_sprites)
        self.interactable_sprites.extend(self.starter_sprites)
        self.interactable_sprites.extend(self.shaker_sprites)
        self.interactable_sprites.extend(self.reset_sprites)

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

        shaker_anims = self.scene.get_sprite_list("ShakerAnim")
        self.shaker_idle_anim = next((s for s in shaker_anims if s.properties.get("name") == "Idle"), None).animation
        self.shaker_box_anim = next((s for s in shaker_anims if s.properties.get("name") == "Box"), None).animation
        self.shaker_sbox_anim = next((s for s in shaker_anims if s.properties.get("name") == "SBox"), None).animation

        self.alicequestion_sprites = {}
        self.bobquestion_sprites = {}
        self.aliceanswer_sprites = {}
        self.bobanswer_sprites = {}
        self.scaling = self.tile_map.scaling
        for layer in self.tile_map.tiled_map.layers:
            if isinstance(layer, pytiled_parser.layer.ObjectLayer) and layer.name in ("Text", "AliceQuestion", "BobQuestion", "AliceAnswer", "BobAnswer"):
                for obj in layer.tiled_objects:
                    self.default_text_color = obj.color
                    map_height_px = self.tile_map.height * self.tile_map.tile_height
                    x = obj.coordinates.x * self.scaling
                    y = (map_height_px - obj.coordinates.y) * self.scaling

                    text_ui = UIStyle.make_textobj_label(x, y, obj, self.scaling)
                    self.text_objects.append(text_ui)
                    if layer.name == "AliceQuestion":
                        self.alicequestion_sprites[obj.name[-1]] = text_ui
                    elif layer.name == "BobQuestion":
                        self.bobquestion_sprites[obj.name[-1]] = text_ui
                    elif layer.name == "AliceAnswer":
                        self.aliceanswer_sprites[obj.name[-1]] = text_ui
                    elif layer.name == "BobAnswer":
                        self.bobanswer_sprites[obj.name[-1]] = text_ui

        self.shaker_highlight_rects = []
        self.alice_shake_selection_highlight_rect = None
        self.bob_shake_selection_highlight_rect = None
        for sprite in self.shaker_sprites:
            highlight_rect = arcade.rect.XYWH(sprite.center_x, sprite.center_y, sprite.width, sprite.height)
            shaker_type = sprite.properties.get("type")
            colour = arcade.csscolor.RED if shaker_type == "A1" else (arcade.csscolor.BLUE if shaker_type == "B1" else arcade.csscolor.LIME)
            self.shaker_highlight_rects.append((highlight_rect, colour))
        for sprite in self.scene.get_sprite_list("ShakeSelectionAlice"):
            highlight_rect = arcade.rect.XYWH(sprite.center_x, sprite.center_y, sprite.width, sprite.height)
            colour = arcade.csscolor.GRAY
            self.alice_shake_selection_highlight_rect = [highlight_rect, colour]
            self.shaker_highlight_rects.append(self.alice_shake_selection_highlight_rect)
        for sprite in self.scene.get_sprite_list("ShakeSelectionBob"):
            highlight_rect = arcade.rect.XYWH(sprite.center_x, sprite.center_y, sprite.width, sprite.height)
            colour = arcade.csscolor.GRAY
            self.bob_shake_selection_highlight_rect = [highlight_rect, colour]
            self.shaker_highlight_rects.append(self.bob_shake_selection_highlight_rect)
        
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
        for highlight_rect in self.shaker_highlight_rects:
            arcade.draw_rect_outline(highlight_rect[0], highlight_rect[1], border_width=2)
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
        closest_sprite = None
        for sprite in self.interactable_sprites:
            if dist := arcade.get_distance_between_sprites(self.player_sprite, sprite) < min_dist:
                min_dist = dist
                closest_sprite = sprite

        if closest_sprite in self.info_sprites:
            if self.popup_label.visible:
                self.popup_label.visible = False
                return
            self.window.sound_manager.play("popup", self.window.sfx_volume)
            self.popup_label.text = closest_sprite.properties.get("text", "text not found!")
            self.popup_label.set_font_size(closest_sprite.properties.get("size", 20))
            self.popup_label.visible = True

        elif closest_sprite in self.box_sprites:
            self.window.sound_manager.play("pick_up", self.window.sfx_volume)
            self.interactable_sprites.remove(closest_sprite)
            closest_sprite.remove_from_sprite_lists()
            self.inventory_frame.change_state("sbox", "Magic Box")
            self.has_box = True

        elif closest_sprite in self.analyzer_sprites:
            if self.analyzer_frame.visible:
                self.analyzer_frame.visible = False
                return

            self.window.sound_manager.play("analyze", self.window.sfx_volume)

            if not self.advanced_analyzer:
                left_probability = round((cos(self.state_angle / 2) ** 2) * 100, 1)
                right_probability = round((sin(self.state_angle / 2) ** 2) * 100, 1)
                state = "Defined" if isclose(left_probability, 0) or isclose(right_probability, 0) else "Superposition"

                if self.has_box == False:
                    self.analyzer_frame.label2.text = "Left Probability: N/A  Right Probability: N/A"
                    self.analyzer_frame.label3.text = "Determined State: Box Not Found!"
                else:
                    self.analyzer_frame.label2.text = f"Left Probability: {left_probability}% Right Probability: {right_probability}%"
                    self.analyzer_frame.label3.text = f"Determined State: {state}"
            else:
                same_probability = round((cos(self.entangled_state_angle1 - self.entangled_state_angle2) ** 2) * 100, 1)
                different_probability = round((sin(self.entangled_state_angle1 - self.entangled_state_angle2) ** 2) * 100, 1)
                self.analyzer_frame.label2.text = f"P(Same Side): {same_probability}% P(Different Sides): {different_probability}%"
                self.analyzer_frame.label3.text = f"Determined State: Entangled"

            self.analyzer_frame.visible = True

        elif closest_sprite in self.shaker_sprites:
            if self.has_box == False and not self.advanced_analyzer:
                return

            self.window.sound_manager.play("shake", self.window.sfx_volume)

            if self.has_box:
                new_angle = self.state_angle
                if closest_sprite.properties.get("type") == "A1":
                    new_angle += pi / 4
                elif closest_sprite.properties.get("type") == "B0":
                    new_angle += pi / 8
                elif closest_sprite.properties.get("type") == "B1":
                    new_angle -= pi / 8

                self.has_box = False
                self.inventory_frame.change_state(None, "No Item")
                left_probability = round((cos(self.state_angle / 2) ** 2) * 100, 1)
                right_probability = round((sin(self.state_angle / 2) ** 2) * 100, 1)
                if isclose(left_probability, 0) or isclose(right_probability, 0):
                    closest_sprite.animation = self.shaker_box_anim
                else:
                    closest_sprite.animation = self.shaker_sbox_anim
                closest_sprite.time = 0.0
                closest_sprite.update_animation(0)
                arcade.schedule_once(lambda dt: self.finish_shake(dt, new_angle, closest_sprite), 1)
            else:
                if closest_sprite.properties.get("type") == "A1":
                    self.entangled_state_angle1 += pi / 4
                elif closest_sprite.properties.get("type") == "B0":
                    self.entangled_state_angle2 += pi / 8
                elif closest_sprite.properties.get("type") == "B1":
                    self.entangled_state_angle2 -= pi / 8

        elif closest_sprite in self.starter_sprites:
            if self.playing:
                return
            self.playing = True

            self.window.sound_manager.play("select", self.window.sfx_volume)
            if closest_sprite.properties.get("name")[-1] in ("1", "3"):
                for i in range(len(self.blocker_sprites) - 1, -1, -1):
                    if self.blocker_sprites[i].properties.get("name")[-1] == closest_sprite.properties.get("name")[-1]:
                        self.blocker_sprites[i].remove_from_sprite_lists()

            self.play_round(closest_sprite)

        elif closest_sprite in self.reset_sprites:
            self.window.sound_manager.play("cancel", self.window.sfx_volume)
            self.entangled_state_angle1 = 0
            self.entangled_state_angle2 = 0

    def play_round(self, starter):
        id = starter.properties.get("name")[-1]

        alice_question = ("A", "B")[randint(0, 1)]
        bob_question = ("A", "B")[randint(0, 1)]
        if starter.properties.get("randomanswer"):
            alice_answer = randint(0, 1)
            bob_answer = randint(0, 1)
        elif starter.properties.get("sameanswer"):
            alice_answer = 0
            bob_answer = 0
        elif starter.properties.get("differentanswer"):
            alice_answer = 0
            bob_answer = 1
        elif starter.properties.get("hasbox"):
            won_by_chance = randint(1, 1000) <= 854
            if (alice_question == "B" and bob_question == "B" and won_by_chance) or ((alice_question != "B" or bob_question != "B") and not won_by_chance):
                alice_answer = randint(0, 1)
                bob_answer = int(1 - alice_answer)
            else:
                alice_answer = randint(0, 1)
                bob_answer = alice_answer

        won = (alice_question == "B" and bob_question == "B" and alice_answer != bob_answer) or ((alice_question != "B" or bob_question != "B") and alice_answer == bob_answer)

        alice_questiontext = next((s for i, s in self.alicequestion_sprites.items() if i == id), None)
        bob_questiontext = next((s for i, s in self.bobquestion_sprites.items() if i == id), None)
        alice_answertext = next((s for i, s in self.aliceanswer_sprites.items() if i == id), None)
        bob_answertext = next((s for i, s in self.bobanswer_sprites.items() if i == id), None)
        alice_questiontext.text = alice_question
        bob_questiontext.text = bob_question
        alice_answertext.text = "?"
        bob_answertext.text = "?"
        alice_answertext.color = self.default_text_color
        bob_answertext.color = self.default_text_color

        if not starter.properties.get("hasbox"):
            arcade.schedule_once(lambda dt: self.answer(dt, alice_answertext, bob_answertext, alice_answer, bob_answer), 0.5)
            arcade.schedule_once(lambda dt: self.check_answer(dt, won, alice_answertext, bob_answertext), 1)
        else:
            colour = arcade.csscolor.RED if alice_question == "B" else arcade.csscolor.GRAY
            self.alice_shake_selection_highlight_rect[1] = colour
            colour = arcade.csscolor.LIME if bob_question == "A" else arcade.csscolor.BLUE
            self.bob_shake_selection_highlight_rect[1] = colour
            arcade.schedule_once(lambda dt: self.play_shake(dt), 0.5)
            arcade.schedule_once(lambda dt: self.answer(dt, alice_answertext, bob_answertext, alice_answer, bob_answer), 1.5)
            arcade.schedule_once(lambda dt: self.check_answer(dt, won, alice_answertext, bob_answertext), 2)

    def answer(self, delta_time, alice_answertext, bob_answertext, alice_answer, bob_answer):
        alice_answertext.text = alice_answer
        bob_answertext.text = bob_answer

    def check_answer(self, delta_time, won, alice_answertext, bob_answertext):
        if won:
            self.window.sound_manager.play("success", self.window.sfx_volume)
            alice_answertext.color = arcade.color.GREEN
            bob_answertext.color = arcade.color.GREEN
        else:
            self.window.sound_manager.play("wrong", self.window.sfx_volume)
            alice_answertext.color = arcade.color.RED
            bob_answertext.color = arcade.color.RED
        self.playing = False

    def play_shake(self, delta_time):
        self.window.sound_manager.play("shake", self.window.sfx_volume)

    def finish_shake(self, delta_time, new_angle, shaker_sprite):
        self.state_angle = new_angle
        self.has_box = True
        left_probability = round((cos(self.state_angle / 2) ** 2) * 100, 1)
        right_probability = round((sin(self.state_angle / 2) ** 2) * 100, 1)
        new_state_text = "box" if isclose(left_probability, 0) or isclose(right_probability, 0) else "sbox"
        self.inventory_frame.change_state(new_state_text, "Magic Box")
        shaker_sprite.animation = self.shaker_idle_anim
        shaker_sprite.time = 0.0
        shaker_sprite.update_animation(0)

    def check_analyzer_proximity(self):
        min_dist = 90
        for sprite in self.analyzer_sprites:
            if arcade.get_distance_between_sprites(self.player_sprite, sprite) < min_dist:
                return
        self.analyzer_frame.visible = False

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
                if obj.name[-1] == "4":
                    self.advanced_analyzer = True
                    self.has_box = False
                    self.inventory_frame.change_state(None, "No Item")
                elif obj.name[-1] == "5":
                    self.entangled_state_angle1 = 0
                    self.entangled_state_angle2 = 0

    def complete_level(self):
        self.level_won = True
        self.window.sound_manager.play("level_complete", self.window.sfx_volume)
        completions_data = self.window.data_manager.get("Completions")
        completions_data[4] = True
        self.window.data_manager.set("Completions", completions_data)
        self.player_sprite.change_x = 0
        self.player_sprite.change_y = 0
        win_frame = UIStyle.EndScreen("Level 5: The Unwinnable? Game")
        self.anchor.add(anchor_x="center", anchor_y="center", child=win_frame)
        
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
                if self.popup_label.visible:
                    self.check_info_proximity()
                if sprites := arcade.check_for_collision_with_list(self.player_sprite, self.tile_tpfroms):
                    self.player_sprite.position = self.tiletp_destinations[sprites[0].properties.get("name")]
                    self.window.sound_manager.play("wrong", self.window.sfx_volume)
                if self.analyzer_frame.visible:
                    self.check_analyzer_proximity()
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