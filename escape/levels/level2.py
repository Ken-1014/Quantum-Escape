import arcade
import pytiled_parser
import escape.utility.ui_style as UIStyle
from arcade.gui import UIManager, UIAnchorLayout, UIBoxLayout
from escape.utility.player_sprite import PlayerCharacter
from random import randint
from escape.utility.paths import get_resource
from escape.levels.level3 import Level3

class Level2(arcade.View):
    def __init__(self, level_select_view):
        super().__init__()
        self.manager = UIManager()
        self.level_select_view = level_select_view

        quit = UIStyle.AdjustedFlatButton(text="Quit Level", width=240, style=UIStyle.button_style)

        self.anchor = self.manager.add(UIAnchorLayout())
        self.anchor.add(anchor_x="right", anchor_y="bottom", align_x=-40, align_y=40, child=quit)

        arcade.stop_sound(self.window.music_player)
        self.window.music_player = self.window.level2_music.play(volume=self.window.music_volume, loop=True)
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
        self.assessor_label = UIStyle.make_styled_label(1, "", 650, 80, 16, 0, -20)
        self.assessor_label.visible = False
        self.analyzer_frame = UIStyle.AnalyzerFrame()
        self.analyzer_frame.visible = False
        self.measure_frame = UIStyle.MeasureFrame()
        self.measure_frame.visible = False

        self.anchor.add(anchor_x="left", anchor_y="top", align_x=40, align_y=-40, child=inventory_box)
        self.anchor.add(anchor_x="center", anchor_y="bottom", align_y=40, child=self.popup_label)
        self.anchor.add(anchor_x="center", anchor_y="top", align_y=-40, child=self.assessor_label)
        self.anchor.add(anchor_x="center", anchor_y="top", align_y=-40, child=self.analyzer_frame)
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
        self.measuring = False
        self.player_speed = 5
        self.camera_speed = 0.5
        self.camera_sprites.zoom = 0.8
        self.interactable_sprites = []
        self.text_objects = []
        self.box_state = None
        self.going_next_level = False
        self.wall1_activated = False
        self.wall2_activated = False
        self.wall3_activated = False
        self.wall4_activated = False

        map_name = get_resource("resources/maps/level2.tmx")
        self.tile_map = arcade.load_tilemap(map_name, scaling=1.0)
        self.scene = arcade.Scene.from_tilemap(self.tile_map)
        self.wall_list = arcade.SpriteList(use_spatial_hash=True)
        self.info_sprites = self.scene.get_sprite_list("Info")
        self.box_sprites = self.scene.get_sprite_list("Box")
        self.assessor_sprites = self.scene.get_sprite_list("Assessor")
        self.analyzer_sprites = self.scene.get_sprite_list("Analyzer")
        self.measure_sprites = self.scene.get_sprite_list("Measure")
        self.measureC_sprites = self.scene.get_sprite_list("MeasureC")
        self.specialmeasure_sprites = self.scene.get_sprite_list("SpecialMeasure")
        self.door_sprites = self.scene.get_sprite_list("Door")
        self.blocker_sprites = self.scene.get_sprite_list("Blocker")
        self.shaker_sprites = self.scene.get_sprite_list("Shaker")
        self.finish_sprites = self.scene.get_sprite_list("Finish")
        self.measureonce_sprites = self.scene.get_sprite_list("MeasureOnce")
        self.newwall1_sprites = self.scene.get_sprite_list("NewWall1")
        self.newwall2_sprites = self.scene.get_sprite_list("NewWall2")
        self.newwall3_sprites = self.scene.get_sprite_list("NewWall3")
        self.newwall4_sprites = self.scene.get_sprite_list("NewWall4")
        for wall in self.newwall1_sprites:
            wall.center_y -= 10000
        for wall in self.newwall2_sprites:
            wall.center_y -= 10000
        for wall in self.newwall3_sprites:
            wall.center_y -= 10000
        for wall in self.newwall4_sprites:
            wall.center_y -= 10000
        self.newwall1_sprites.visible = False
        self.newwall2_sprites.visible = False
        self.newwall3_sprites.visible = False
        self.newwall4_sprites.visible = False
        self.wallactivator1_sprites = self.scene.get_sprite_list("WallActivator1")
        self.wallactivator2_sprites = self.scene.get_sprite_list("WallActivator2")
        self.wallactivator3_sprites = self.scene.get_sprite_list("WallActivator3")
        self.wallactivator4_sprites = self.scene.get_sprite_list("WallActivator4")
        self.resetter1_sprites = self.scene.get_sprite_list("Resetter1")
        self.resetter2_sprites = self.scene.get_sprite_list("Resetter2")
        self.wall_list.extend(self.scene.get_sprite_list("Walls"))

        self.wall_list.extend(self.info_sprites)
        self.wall_list.extend(self.box_sprites)
        self.wall_list.extend(self.assessor_sprites)
        self.wall_list.extend(self.door_sprites)
        self.wall_list.extend(self.blocker_sprites)
        self.wall_list.extend(self.shaker_sprites)
        self.wall_list.extend(self.resetter1_sprites)
        self.wall_list.extend(self.resetter2_sprites)
        self.wall_list.extend(self.newwall1_sprites)
        self.wall_list.extend(self.newwall2_sprites)
        self.wall_list.extend(self.newwall3_sprites)
        self.wall_list.extend(self.newwall4_sprites)
        self.interactable_sprites.extend(self.info_sprites)
        self.interactable_sprites.extend(self.box_sprites)
        self.interactable_sprites.extend(self.assessor_sprites)
        self.interactable_sprites.extend(self.analyzer_sprites)
        self.interactable_sprites.extend(self.shaker_sprites)
        self.interactable_sprites.extend(self.resetter1_sprites)
        self.interactable_sprites.extend(self.resetter2_sprites)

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

        shaker_anims = self.scene.get_sprite_list("ShakerAnim")
        self.shaker_idle_anim = next((s for s in shaker_anims if s.properties.get("name") == "Idle"), None).animation
        self.shaker_box_anim = next((s for s in shaker_anims if s.properties.get("name") == "Box"), None).animation
        self.shaker_sbox_anim = next((s for s in shaker_anims if s.properties.get("name") == "SBox"), None).animation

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
            self.box_state = closest_sprite.properties.get("initial")
            self.inventory_frame.change_state("box" if self.box_state in (0, 1) else "sbox", "Magic Box")

        elif closest_sprite in self.analyzer_sprites:
            if self.analyzer_frame.visible:
                self.analyzer_frame.visible = False
                return
            
            self.window.sound_manager.play("analyze", self.window.sfx_volume)
            left_probabilities = ("100%", "0%", "50%", "50%")
            right_probabilities = ("0%", "100%", "50%", "50%")
            white_probabilities = ("50%", "50%", "100%", "0%")
            black_probabilities = ("50%", "50%", "0%", "100%")
            states = ("Defined", "Defined", "Superposition", "Superposition")

            if self.box_state == None:
                self.analyzer_frame.label2.text = "P(Left): N/A  P(Right): N/A  P(White): N/A  P(Black): N/A"
                self.analyzer_frame.label3.text = "Determined State: Box Not Found!"
            else:
                self.analyzer_frame.label2.text = f"P(Left): {left_probabilities[self.box_state]:<4} P(Right): {right_probabilities[self.box_state]:<4} P(White): {white_probabilities[self.box_state]:<4} P(Black): {black_probabilities[self.box_state]}"
                self.analyzer_frame.label3.text = f"Determined State: {states[self.box_state]}"
            self.analyzer_frame.visible = True

        elif closest_sprite in self.assessor_sprites:
            if closest_sprite.properties.get("specific"):
                if self.box_state != closest_sprite.properties.get("accept"):
                    return
            else:
                if self.box_state != closest_sprite.properties.get("accept") and self.box_state != closest_sprite.properties.get("accept") + 1:
                    return
            self.window.sound_manager.play("success", self.window.sfx_volume)
            if closest_sprite.properties.get("name")[-1] == "4":
                self.resetter1_sprites.clear()
            if closest_sprite.properties.get("name")[-1] == "5":
                self.resetter2_sprites.clear()
            if closest_sprite.properties.get("delete"):
                self.inventory_frame.change_state(None, "No Item")
                self.box_state = None
            index = closest_sprite.properties.get("name")[-1]
            if closest_sprite.properties.get("door"):
                for door_sprite in self.door_sprites:
                    if door_sprite.properties.get("name")[-1] == index:
                        door_sprite.remove_from_sprite_lists()
                        return
            else:
                for i in range(len(self.blocker_sprites) - 1, -1, -1):
                    if self.blocker_sprites[i].properties.get("name")[-1] == index:
                        self.blocker_sprites[i].remove_from_sprite_lists()

        elif closest_sprite in self.shaker_sprites:
            if self.box_state == None:
                return

            self.window.sound_manager.play("shake", self.window.sfx_volume)
            new_state = (2, 3, 0, 1)[self.box_state]
            self.box_state = None
            self.inventory_frame.change_state(None, "No Item")
            if new_state >= 2:
                closest_sprite.animation = self.shaker_box_anim
            else:
                closest_sprite.animation = self.shaker_sbox_anim
            closest_sprite.time = 0.0
            closest_sprite.update_animation(0)
            arcade.schedule_once(lambda dt: self.finish_shake(dt, new_state, closest_sprite), 1)

        elif closest_sprite in self.resetter1_sprites:
            resetTP_object = self.tile_map.object_lists.get("ResetTP1")
            self.player_sprite.center_x = resetTP_object[0].shape[0]
            self.player_sprite.center_y = resetTP_object[0].shape[1]
            self.box_state = 2
            self.inventory_frame.change_state("sbox", "Magic Box")
            self.deactivate_walls(1)
            self.window.sound_manager.play("cancel", self.window.sfx_volume)

        elif closest_sprite in self.resetter2_sprites:
            resetTP_object = self.tile_map.object_lists.get("ResetTP2")
            self.player_sprite.center_x = resetTP_object[0].shape[0]
            self.player_sprite.center_y = resetTP_object[0].shape[1]
            self.box_state = 0
            self.inventory_frame.change_state("box", "Magic Box")
            for sprite in self.measureonce_sprites:
                if sprite.center_y < 0:
                    sprite.center_y += 10000
            for sprite in self.shaker_sprites:
                if sprite.properties.get("name")[-1] in ("3", "4") and sprite.center_y < 0:
                    sprite.center_y += 10000
            self.deactivate_walls(2)
            self.deactivate_walls(3)
            self.deactivate_walls(4)
            self.window.sound_manager.play("cancel", self.window.sfx_volume)

    def finish_shake(self, delta_time, new_state, shaker_sprite):
        self.box_state = new_state
        new_state_text = "sbox" if new_state >= 2 else "box"
        self.inventory_frame.change_state(new_state_text, "Magic Box")
        shaker_sprite.animation = self.shaker_idle_anim
        shaker_sprite.time = 0.0
        shaker_sprite.update_animation(0)
        if shaker_sprite.properties.get("name")[-1] in ("3, 4"):
            shaker_sprite.center_y -= 10000

    def check_assessor_proximity(self):
        min_dist = 80
        assessor_sprite = None
        for sprite in self.assessor_sprites:
            if arcade.get_distance_between_sprites(self.player_sprite, sprite) < min_dist:
                assessor_sprite = sprite
                break
        if assessor_sprite == None:
            if self.assessor_label.visible:
                self.assessor_label.visible = False
        elif not self.assessor_label.visible:
            if assessor_sprite.properties.get("specific"):
                accepted_state = ("Left", "Right", "White", "Black")[assessor_sprite.properties.get("accept")]
                self.assessor_label.text = f"Accepting Magic Box with P({accepted_state}) = 100% only!"
            else:
                accepted_state = "Defined" if assessor_sprite.properties.get("accept") in (0, 1) else "Superposition"
                self.assessor_label.text = f"Accepting Magic Box in {accepted_state} State only!"
            self.assessor_label.visible = True

    def check_info_proximity(self):
        min_dist = 80
        for sprite in self.info_sprites:
            if arcade.get_distance_between_sprites(self.player_sprite, sprite) < min_dist:
                return
        self.popup_label.visible = False

    def check_analyzer_proximity(self):
        min_dist = 90
        for sprite in self.analyzer_sprites:
            if arcade.get_distance_between_sprites(self.player_sprite, sprite) < min_dist:
                return
        self.analyzer_frame.visible = False

    def check_door_tp_proximity(self):
        min_dist = 10
        for obj in self.door_tpfroms:
            if arcade.math.get_distance(self.player_sprite.center_x, self.player_sprite.center_y, obj.shape[0], obj.shape[1]) < min_dist:
                self.player_sprite.position = self.tp_destinations[obj.name]

    def take_measurement(self, sprites, type, delete_self):
        if self.box_state == None or self.measuring:
            return
        self.measuring = True
        if type == 1:
            result = self.box_state if self.box_state < 2 else randint(0, 1)
            side = "left" if result == 0 else "right"
            self.measure_frame.label2.text = f"Ball is found to be on the {side} side!"
            self.inventory_frame.change_state("box", "Magic Box")
        else:
            result = randint(2, 3) if self.box_state < 2 else self.box_state
            color = "white" if result == 2 else "black"
            self.measure_frame.label2.text = f"Ball is found to be {color}!"
            self.inventory_frame.change_state("sbox", "Magic Box")
        self.box_state = result
        self.measure_frame.visible = True
        self.window.sound_manager.play("measure", self.window.sfx_volume)
        if sprites[0] in self.specialmeasure_sprites:
            if result == sprites[0].properties.get("accept"):
                index = sprites[0].properties.get("name")[-1]
                for door_sprite in self.door_sprites:
                    if door_sprite.properties.get("name")[-1] == index:
                        door_sprite.remove_from_sprite_lists()
                        break

        if delete_self:
            sprites[0].center_y -= 10000

        arcade.schedule_once(lambda dt: self.finish_measurement(dt), 1)

    def finish_measurement(self, delta_time):
        self.measure_frame.visible = False
        self.measuring = False

    def deactivate_walls(self, wall_id):
        if wall_id == 1:
            self.wall1_activated = False
            self.newwall1_sprites.visible = False
            for wall in self.newwall1_sprites:
                wall.center_y -= 10000
        elif wall_id == 2:
            self.wall2_activated = False
            self.newwall2_sprites.visible = False
            for wall in self.newwall2_sprites:
                wall.center_y -= 10000
        elif wall_id == 3:
            self.wall3_activated = False
            self.newwall3_sprites.visible = False
            for wall in self.newwall3_sprites:
                if wall.center_y > 0:
                    wall.center_y -= 10000
        elif wall_id == 4:
            self.wall4_activated = False
            self.newwall4_sprites.visible = False
            for wall in self.newwall4_sprites:
                if wall.center_y > 0:
                    wall.center_y -= 10000

    def activate_walls(self, wall_id):
        if wall_id == 1:
            self.wall1_activated = True
            self.newwall1_sprites.visible = True
            for wall in self.newwall1_sprites:
                wall.center_y += 10000
        elif wall_id == 2:
            self.wall2_activated = True
            self.newwall2_sprites.visible = True
            for wall in self.newwall2_sprites:
                wall.center_y += 10000
        elif wall_id == 3:
            self.wall3_activated = True
            self.newwall3_sprites.visible = True
            for wall in self.newwall3_sprites:
                wall.center_y += 10000
        elif wall_id == 4:
            self.wall4_activated = True
            self.newwall4_sprites.visible = True
            for wall in self.newwall4_sprites:
                wall.center_y += 10000

    def complete_level(self):
        self.level_won = True
        self.window.sound_manager.play("level_complete", self.window.sfx_volume)
        completions_data = self.window.data_manager.get("Completions")
        completions_data[1] = True
        self.window.data_manager.set("Completions", completions_data)
        self.player_sprite.change_x = 0
        self.player_sprite.change_y = 0
        win_frame = UIStyle.WinFrame("Level 2: Taking a Look Inside")
        self.anchor.add(anchor_x="center", anchor_y="center", child=win_frame)

        @win_frame.button1.event("on_click")
        def on_click_next_level_button(event):
            self.going_next_level = True
            level3_view = Level3(self.level_select_view)
            self.window.show_view(level3_view)
            level3_view.setup()
        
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
                self.check_assessor_proximity()
                self.check_door_tp_proximity()
                if self.analyzer_frame.visible:
                    self.check_analyzer_proximity()
                if self.popup_label.visible:
                    self.check_info_proximity()
                if sprites := arcade.check_for_collision_with_lists(self.player_sprite, [self.measure_sprites, self.specialmeasure_sprites]):
                    self.take_measurement(sprites, 1, False)
                if sprites := arcade.check_for_collision_with_list(self.player_sprite, self.measureonce_sprites):
                    self.take_measurement(sprites, 1, True)
                if sprites := arcade.check_for_collision_with_list(self.player_sprite, self.measureC_sprites):
                    self.take_measurement(sprites, 2, False)
                if not self.wall1_activated and arcade.check_for_collision_with_list(self.player_sprite, self.wallactivator1_sprites):
                    self.activate_walls(1)
                if not self.wall2_activated and arcade.check_for_collision_with_list(self.player_sprite, self.wallactivator2_sprites):
                    self.activate_walls(2)
                if not self.wall3_activated and arcade.check_for_collision_with_list(self.player_sprite, self.wallactivator3_sprites):
                    self.activate_walls(3)
                if not self.wall4_activated and arcade.check_for_collision_with_list(self.player_sprite, self.wallactivator4_sprites):
                    self.activate_walls(4)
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