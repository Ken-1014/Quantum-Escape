import arcade
import pytiled_parser
import escape.utility.ui_style as UIStyle
from arcade.gui import UIManager, UIAnchorLayout
from escape.utility.player_sprite import PlayerCharacter
from random import randint
from escape.utility.paths import get_resource
from escape.levels.level5 import Level5

class Level4(arcade.View):
    def __init__(self, level_select_view):
        super().__init__()
        self.manager = UIManager()
        self.level_select_view = level_select_view

        quit = UIStyle.AdjustedFlatButton(text="Quit Level", width=240, style=UIStyle.button_style)

        self.anchor = self.manager.add(UIAnchorLayout())
        self.anchor.add(anchor_x="right", anchor_y="bottom", align_x=-40, align_y=40, child=quit)

        arcade.stop_sound(self.window.music_player)
        self.window.music_player = self.window.level4_music.play(volume=self.window.music_volume, loop=True)
        if not self.window.music_on:
            self.window.music_player.pause()

        @quit.event("on_click")
        def on_click_quit_button(event):
            self.window.show_view(self.level_select_view)

    def UIsetup(self):
        self.popup_label = UIStyle.make_styled_label(2, "", 600, 160, 20)
        self.popup_label.visible = False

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
        self.text_objects = []
        self.alice_measuretype = None
        self.bob_measuretype = None
        self.eve_measuretype = None
        self.alice_text = None
        self.bob_text = None
        self.eve_text = None
        self.currentsend = None
        self.going_next_level = False
        self.sending_no_stop = False
        self.final_bit = None
        self.bitstring4 = [{"GenBit": 1, "AliceMeasure": "LR", "EveMeasure": None, "BobMeasure": "LR"}, {"GenBit": 0, "AliceMeasure": "WB", "EveMeasure": None, "BobMeasure": "LR"},
                        {"GenBit": 0, "AliceMeasure": "LR", "EveMeasure": None, "BobMeasure": "WB"}, {"GenBit": 1, "AliceMeasure": "LR", "EveMeasure": None, "BobMeasure": "LR"},
                        {"GenBit": 0, "AliceMeasure": "WB", "EveMeasure": None, "BobMeasure": "WB"}, {"GenBit": 1, "AliceMeasure": "WB", "EveMeasure": None, "BobMeasure": "LR"},
                        {"GenBit": 1, "AliceMeasure": "LR", "EveMeasure": None, "BobMeasure": "WB"}, {"GenBit": 0, "AliceMeasure": "WB", "EveMeasure": None, "BobMeasure": "WB"}]
        self.bitstring6 = [{"GenBit": 0, "AliceMeasure": "LR", "EveMeasure": "WB", "BobMeasure": "WB", "FinalBit": None}, {"GenBit": 0, "AliceMeasure": "LR", "EveMeasure": "LR", "BobMeasure": "LR", "FinalBit": None},
                        {"GenBit": 1, "AliceMeasure": "WB", "EveMeasure": "LR", "BobMeasure": "WB", "FinalBit": 0}, {"GenBit": 1, "AliceMeasure": "WB", "EveMeasure": "LR", "BobMeasure": "LR", "FinalBit": None},
                        {"GenBit": 1, "AliceMeasure": "LR", "EveMeasure": "WB", "BobMeasure": "LR" , "FinalBit": 1}, {"GenBit": 0, "AliceMeasure": "LR", "EveMeasure": "WB", "BobMeasure": "WB", "FinalBit": None},
                        {"GenBit": 0, "AliceMeasure": "WB", "EveMeasure": "WB", "BobMeasure": "WB", "FinalBit": None}, {"GenBit": 0, "AliceMeasure": "LR", "EveMeasure": "WB", "BobMeasure": "LR", "FinalBit": 1}]

        map_name = "resources/maps/level4.tmx"
        self.tile_map = arcade.load_tilemap(get_resource(map_name), scaling=1.0)
        self.scene = arcade.Scene.from_tilemap(self.tile_map)
        self.wall_list = arcade.SpriteList(use_spatial_hash=True)
        self.info_sprites = self.scene.get_sprite_list("Info")
        self.box_sprites = self.scene.get_sprite_list("Box")
        self.evemeasure_sprites = self.scene.get_sprite_list("MeasureEve")
        self.bobmeasure_sprites = self.scene.get_sprite_list("MeasureBob")
        self.alicemeasure_sprites = self.scene.get_sprite_list("MeasureAlice")
        self.sendbutton_sprites = self.scene.get_sprite_list("SendButton")
        self.blocker_sprites = self.scene.get_sprite_list("Blocker")
        self.finish_sprites = self.scene.get_sprite_list("Finish")
        self.wall_list.extend(self.scene.get_sprite_list("Walls"))

        self.wall_list.extend(self.info_sprites)
        self.wall_list.extend(self.blocker_sprites)
        self.wall_list.extend(self.sendbutton_sprites)
        self.interactable_sprites.extend(self.info_sprites)
        self.interactable_sprites.extend(self.sendbutton_sprites)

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
        measure_anims = self.scene.get_sprite_list("MeasureAnim")
        self.LR_anim = next((s for s in measure_anims if s.properties.get("name") == "LR"), None).animation
        self.WB_anim = next((s for s in measure_anims if s.properties.get("name") == "WB"), None).animation

        self.bit_sprite = []
        self.alicebit_sprites = {}
        self.bobbit_sprites = {}
        self.evebit_sprites = {}
        self.bitsequence_sprites = {}
        self.scaling = self.tile_map.scaling
        for layer in self.tile_map.tiled_map.layers:
            if isinstance(layer, pytiled_parser.layer.ObjectLayer) and layer.name in ("Text", "Bit", "BobBitGet", "AliceBitSend", "EveBitSteal", "BitSequence"):
                for obj in layer.tiled_objects:
                    map_height_px = self.tile_map.height * self.tile_map.tile_height
                    x = obj.coordinates.x * self.scaling
                    y = (map_height_px - obj.coordinates.y) * self.scaling

                    text_ui = UIStyle.make_textobj_label(x, y, obj, self.scaling)
                    self.text_objects.append(text_ui)
                    if layer.name == "Bit":
                        self.bit_sprite.append(obj)
                        self.bit_sprite.append(text_ui)
                    elif layer.name == "BobBitGet":
                        self.bobbit_sprites[obj.name[-1]] = text_ui
                    elif layer.name == "AliceBitSend":
                        self.alicebit_sprites[obj.name[-1]] = text_ui
                    elif layer.name == "EveBitSteal":
                        self.evebit_sprites[obj.name[-1]] = text_ui
                    elif layer.name == "BitSequence":
                        self.bitsequence_sprites[obj.name[-1]] = text_ui
        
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

        elif closest_sprite in self.sendbutton_sprites:
            if self.sending_no_stop:
                return

            self.window.sound_manager.play("select", self.window.sfx_volume)
            if closest_sprite.properties.get("name")[-1] in ("1", "2"):
                for i in range(len(self.blocker_sprites) - 1, -1, -1):
                    if self.blocker_sprites[i].properties.get("name")[-1] == closest_sprite.properties.get("name")[-1]:
                        self.blocker_sprites[i].remove_from_sprite_lists()

            if closest_sprite.properties.get("name")[-1] == "4":
                self.sending_no_stop = True
                self.send_bit(0, closest_sprite, self.bitstring4, 0)
            elif closest_sprite.properties.get("name")[-1] == "6":
                self.sending_no_stop = True
                self.send_bit(0, closest_sprite, self.bitstring6, 0)
            else:
                self.send_bit(0, closest_sprite)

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

    def send_bit(self, delta_time, sender, bitstring = None, currbit = 0):
        id = sender.properties.get("name")[-1]

        if bitstring is None:
            generated_bit = randint(0, 1)
            if id == "1":
                self.bit_sprite[0].properties["bit"] = generated_bit
                self.currentsend = self.bit_sprite[1]
                self.currentsend.visible = True
                self.currentsend.text = str(generated_bit)
                self.currentsend.x = self.bit_sprite[0].properties["original1"] * self.scaling
                self.bit_sprite[0].properties["move1"] = True
            else:
                self.currentsend = next((s for s in self.box_sprites if s.properties["name"][-1] == id), None)
                self.currentsend.properties["hidden"] = False
                self.currentsend.properties["bit"] = generated_bit
                self.currentsend.center_x = self.currentsend.properties["original1"] + (self.currentsend.width / 2)
                self.currentsend.properties["move1"] = True

            alice_measuresprite = next((s for s in self.alicemeasure_sprites if s.properties.get("name")[-1] == id), None)
            bob_measuresprite = next((s for s in self.bobmeasure_sprites if s.properties.get("name")[-1] == id), None)
            eve_measuresprite = next((s for s in self.evemeasure_sprites if s.properties.get("name")[-1] == id), None)
            self.alice_measuretype = alice_measuresprite.properties.get("basis") if alice_measuresprite is not None else None
            self.bob_measuretype = bob_measuresprite.properties.get("basis") if bob_measuresprite is not None else None
            self.eve_measuretype = eve_measuresprite.properties.get("basis") if eve_measuresprite is not None else None
            self.alice_text = next((s for i, s in self.alicebit_sprites.items() if i == id), None)
            self.bob_text = next((s for i, s in self.bobbit_sprites.items() if i == id), None)
            self.eve_text = next((s for i, s in self.evebit_sprites.items() if i == id), None)
            self.alice_text.text = str(generated_bit)
            self.bob_text.text = "?"
            self.eve_text.text = "?"

            if sender.properties.get("randomAlice"):
                chosen_basis = ("LR", "WB")[randint(0, 1)]
                self.alice_measuretype = chosen_basis
                alice_measuresprite.animation = self.LR_anim if chosen_basis == "LR" else self.WB_anim
            if sender.properties.get("randomBob"):
                chosen_basis = ("LR", "WB")[randint(0, 1)]
                self.bob_measuretype = chosen_basis
                bob_measuresprite.animation = self.LR_anim if chosen_basis == "LR" else self.WB_anim
            if sender.properties.get("randomEve"):
                chosen_basis = ("LR", "WB")[randint(0, 1)]
                self.eve_measuretype = chosen_basis
                eve_measuresprite.animation = self.LR_anim if chosen_basis == "LR" else self.WB_anim

            if self.alice_measuretype == "LR":
                self.currentsend.animation = self.defined_anim
            elif self.alice_measuretype == "WB":
                self.currentsend.animation = self.superposition_anim

        else:
            generated_bit = bitstring[currbit]["GenBit"]
            self.currentsend = next((s for s in self.box_sprites if s.properties["name"][-1] == id), None)
            self.currentsend.properties["hidden"] = False
            self.currentsend.properties["bit"] = generated_bit
            self.currentsend.center_x = self.currentsend.properties["original1"] + (self.currentsend.width / 2)
            self.currentsend.properties["move1"] = True

            alice_measuresprite = next((s for s in self.alicemeasure_sprites if s.properties.get("name")[-1] == id), None)
            bob_measuresprite = next((s for s in self.bobmeasure_sprites if s.properties.get("name")[-1] == id), None)
            eve_measuresprite = next((s for s in self.evemeasure_sprites if s.properties.get("name")[-1] == id), None)
            self.alice_measuretype = bitstring[currbit]["AliceMeasure"]
            self.bob_measuretype = bitstring[currbit]["BobMeasure"]
            self.eve_measuretype = bitstring[currbit]["EveMeasure"]
            self.alice_text = next((s for i, s in self.alicebit_sprites.items() if i == id), None)
            self.bob_text = next((s for i, s in self.bobbit_sprites.items() if i == id), None)
            self.eve_text = next((s for i, s in self.evebit_sprites.items() if i == id), None)
            self.bitsequence_text = next((s for i, s in self.bitsequence_sprites.items() if i == id), None)
            self.alice_text.text = str(generated_bit)
            self.bob_text.text = "?"
            self.eve_text.text = "?"
            self.bitsequence_text.text = f"{currbit + 1}/{len(bitstring)}"

            alice_measuresprite.animation = self.LR_anim if self.alice_measuretype == "LR" else self.WB_anim
            bob_measuresprite.animation = self.LR_anim if self.bob_measuretype == "LR" else self.WB_anim
            if self.eve_measuretype is not None:
                eve_measuresprite.animation = self.LR_anim if self.eve_measuretype == "LR" else self.WB_anim

            if self.alice_measuretype == "LR":
                self.currentsend.animation = self.defined_anim
            elif self.alice_measuretype == "WB":
                self.currentsend.animation = self.superposition_anim

            if bitstring == self.bitstring6:
                self.final_bit = bitstring[currbit]["FinalBit"]

            if currbit < len(bitstring) - 1:
                if bitstring == self.bitstring4:
                    arcade.schedule_once(lambda dt: self.send_bit(dt, sender, bitstring, currbit + 1), 3)
                else:
                    arcade.schedule_once(lambda dt: self.send_bit(dt, sender, bitstring, currbit + 1), 4.5)
            else:
                arcade.schedule_once(lambda dt: self.allow_send(dt), 2)

    def allow_send(self, delta_time):
        self.sending_no_stop = False
    
    def eve_steal(self, properties, isbox):
        if self.eve_measuretype != None:
            properties["bit"] = randint(0, 1) if self.eve_measuretype != self.alice_measuretype else properties["bit"]
            if isbox:
                self.currentsend.animation = self.defined_anim if self.eve_measuretype == "LR" else self.superposition_anim
        self.eve_text.text = properties["bit"]
        properties["move2"] = True

    def bob_get(self, properties, isbox):
        if self.eve_measuretype == None:
            properties["bit"] = randint(0, 1) if self.alice_measuretype != self.bob_measuretype else properties["bit"]
        else:
            properties["bit"] = randint(0, 1) if self.eve_measuretype != self.bob_measuretype else properties["bit"]
        if self.final_bit is not None:
            properties["bit"] = self.final_bit
        self.bob_text.text = properties["bit"]
        if isbox:
            self.currentsend.animation = self.defined_anim if self.bob_measuretype == "LR" else self.superposition_anim

    def complete_level(self):
        self.level_won = True
        self.window.sound_manager.play("level_complete", self.window.sfx_volume)
        completions_data = self.window.data_manager.get("Completions")
        completions_data[3] = True
        self.window.data_manager.set("Completions", completions_data)
        self.player_sprite.change_x = 0
        self.player_sprite.change_y = 0
        win_frame = UIStyle.WinFrame("Level 4: The Uncopyable Key")
        self.anchor.add(anchor_x="center", anchor_y="center", child=win_frame)

        @win_frame.button1.event("on_click")
        def on_click_next_level_button(event):
            self.going_next_level = True
            level5_view = Level5(self.level_select_view)
            self.window.show_view(level5_view)
            level5_view.setup()
        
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
                for sprite in self.box_sprites:
                    if sprite.properties.get("hidden", True):
                        sprite.alpha = 0
                    else:
                        sprite.alpha = 255
                self.check_interactions()
                self.check_door_tp_proximity()
                if self.popup_label.visible:
                    self.check_info_proximity()
                if sprites := arcade.check_for_collision_with_list(self.player_sprite, self.tile_tpfroms):
                    self.player_sprite.position = self.tiletp_destinations[sprites[0].properties.get("name")]
                    self.window.sound_manager.play("wrong", self.window.sfx_volume)
                if arcade.check_for_collision_with_list(self.player_sprite, self.finish_sprites):
                    self.complete_level()

            if self.currentsend is not None:
                if self.currentsend == self.bit_sprite[1]:
                    properties = self.bit_sprite[0].properties
                    if properties["move1"]:
                        self.bit_sprite[1].x += properties["speed"] * self.scaling * delta_time
                        if self.bit_sprite[1].x >= (properties["original1"] + properties["offset1"]) * self.scaling:
                            self.bit_sprite[1].x = (properties["original1"] + properties["offset1"]) * self.scaling
                            properties["move1"] = False
                            self.eve_steal(properties, False)

                    elif properties["move2"]:
                        self.bit_sprite[1].x += properties["speed"] * self.scaling * delta_time
                        if self.bit_sprite[1].x >= (properties["original2"] + properties["offset2"]) * self.scaling:
                            self.bit_sprite[1].x = (properties["original2"] + properties["offset2"]) * self.scaling
                            properties["move2"] = False
                            self.bob_get(properties, False)

                else:
                    properties = self.currentsend.properties
                    if properties["move1"]:
                        self.currentsend.center_x += properties["speed"] * delta_time
                        if self.currentsend.center_x - (self.currentsend.width / 2) >= properties["original1"] + properties["offset1"]:
                            self.currentsend.center_x = properties["original1"] + properties["offset1"] + (self.currentsend.width / 2)
                            properties["move1"] = False
                            self.eve_steal(properties, True)

                    elif properties["move2"]:
                        self.currentsend.center_x += properties["speed"] * delta_time
                        if self.currentsend.center_x - (self.currentsend.width / 2) >= properties["original2"] + properties["offset2"]:
                            self.currentsend.center_x = properties["original2"] + properties["offset2"] + (self.currentsend.width / 2)
                            properties["move2"] = False
                            self.bob_get(properties, True)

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
            self.interacting = True

    def scroll_to_player(self):
        position = (self.player_sprite.center_x, self.player_sprite.center_y)
        self.camera_sprites.position = arcade.math.lerp_2d(self.camera_sprites.position, position, self.camera_speed)