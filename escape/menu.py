import arcade
import escape.utility.ui_style as UIStyle
from arcade.gui import UIManager, UIGridLayout, UIAnchorLayout, UIImage, UISlider
from escape.level_select import LevelSelectView
from escape.utility.paths import get_resource

class MainMenu(arcade.View):
    def __init__(self):
        super().__init__()
        self.manager = UIManager()

        play = UIStyle.AdjustedFlatButton(text="Play", width=320, style=UIStyle.button_style)
        controls = UIStyle.AdjustedFlatButton(text="Controls", width=320, style=UIStyle.button_style)
        tutorial = UIStyle.AdjustedFlatButton(text="Tutorial", width=320, style=UIStyle.button_style)
        options = UIStyle.AdjustedFlatButton(text="Options", width=320, style=UIStyle.button_style)
        exit = UIStyle.AdjustedFlatButton(text="Exit", width=320, style=UIStyle.button_style)
        self.grid = UIGridLayout(column_count=1, row_count=5, horizontal_spacing=0, vertical_spacing=30)
        title_texture = arcade.load_texture(get_resource("resources/images/title.png"))
        title = UIImage(texture=title_texture, width=1007, height=68)

        self.grid.add(play, column=0, row=0)
        self.grid.add(controls, column=0, row=1)
        self.grid.add(tutorial, column=0, row=2)
        self.grid.add(options, column=0, row=3)
        self.grid.add(exit, column=0, row=4)

        self.anchor = self.manager.add(UIAnchorLayout())
        self.anchor.add(anchor_x="center_x", anchor_y="center_y", align_y=-60, child=self.grid)
        self.anchor.add(anchor_x="center_x", anchor_y="center_y", align_y=240, child=title)

        @play.event("on_click")
        def on_click_play_button(event):
            self.window.sound_manager.play("select", self.window.sfx_volume)
            menu_view = LevelSelectView(self)
            self.window.show_view(menu_view)

        @controls.event("on_click")
        def on_click_controls_button(event):
            self.window.sound_manager.play("select", self.window.sfx_volume)
            controls_view = Controls(self)
            self.window.show_view(controls_view)

        @tutorial.event("on_click")
        def on_click_tutorial_button(event):
            self.window.sound_manager.play("select", self.window.sfx_volume)
            tutorial_view = Tutorial(self)
            self.window.show_view(tutorial_view)

        @options.event("on_click")
        def on_click_tutorial_button(event):
            self.window.sound_manager.play("select", self.window.sfx_volume)
            options_view = Options(self)
            self.window.show_view(options_view)

        @exit.event("on_click")
        def on_click_exit_button(event):
            arcade.exit()

    def on_show_view(self):
        self.manager.enable()

    def on_hide_view(self):
        self.manager.disable()

    def on_draw(self):
        self.clear()
        self.window.player.draw(0, 0, 1280, 720)
        self.manager.draw()
        self.window.manager.draw()

    def on_update(self, delta_time):
        self.window.player.update(delta_time)

class Controls(arcade.View):
    def __init__(self, menu_view):
        super().__init__()
        self.manager = UIManager()
        self.menu_view = menu_view

        return_ = UIStyle.AdjustedFlatButton(text="Return", width=320, style=UIStyle.button_style)
        self.grid = UIGridLayout(column_count=2, row_count=3, horizontal_spacing=30, vertical_spacing=40)

        controls_info = ("WASD", "Move Character", "E/Space", "Interact & Close Text")
        for i, line in enumerate(controls_info):
            width = 160 if (i % 2 == 0) else 400
            label = UIStyle.make_styled_label(1, line, width, 80, 20, 18)
            self.grid.add(label, column=i%2, row=i//2)

        game_controls_texture = arcade.load_texture(get_resource("resources/images/game_controls.png"))
        title = UIImage(texture=game_controls_texture, width=1007, height=68)

        self.anchor = self.manager.add(UIAnchorLayout())
        self.anchor.add(anchor_x="center_x", anchor_y="center_y", align_y=-30, child=self.grid)
        self.anchor.add(anchor_x="center_x", anchor_y="center_y", align_y=240, child=title)
        self.anchor.add(anchor_x="center_x", anchor_y="bottom", align_y=50, child=return_)

        @return_.event("on_click")
        def on_click_return_button(event):
            self.window.sound_manager.play("cancel", self.window.sfx_volume)
            self.window.show_view(self.menu_view)

    def on_show_view(self):
        self.manager.enable()

    def on_hide_view(self):
        self.manager.disable()

    def on_draw(self):
        self.clear()
        self.window.player.draw(0, 0, 1280, 720)
        self.manager.draw()
        self.window.manager.draw()

    def on_update(self, delta_time):
        self.window.player.update(delta_time)

class Tutorial(arcade.View):
    def __init__(self, menu_view):
        super().__init__()
        self.manager = UIManager()
        self.menu_view = menu_view

        return_ = UIStyle.AdjustedFlatButton(text="Return", width=320, style=UIStyle.button_style)
        self.grid = UIGridLayout(column_count=1, row_count=6, horizontal_spacing=0, vertical_spacing=10)

        tutorial_info = ("Welcome to Quantum Escape!", 
                         "Before you play, the prerequesite knowledge below is required:", 
                         "Nothing! You'll learn the quantum concepts on the way :)", 
                         "Regardless, be sure to check out the controls first", 
                         "Besides that, there is no actual tutorial :D", 
                         "Thank you for playing & have fun!")
        for i, line in enumerate(tutorial_info):
            width = 410 if (i == 0) else 940
            label = UIStyle.make_styled_label(1, line, width, 60, 18, 12)
            self.grid.add(label, column=0, row=i)

        tutorial_texture = arcade.load_texture(get_resource("resources/images/tutorial.png"))
        title = UIImage(texture=tutorial_texture, width=503, height=96)

        self.anchor = self.manager.add(UIAnchorLayout())
        self.anchor.add(anchor_x="center_x", anchor_y="center_y", align_y=-20, child=self.grid)
        self.anchor.add(anchor_x="center_x", anchor_y="center_y", align_y=260, child=title)
        self.anchor.add(anchor_x="center_x", anchor_y="bottom", align_y=50, child=return_)

        @return_.event("on_click")
        def on_click_return_button(event):
            self.window.sound_manager.play("cancel", self.window.sfx_volume)
            self.window.show_view(self.menu_view)

    def on_show_view(self):
        self.manager.enable()

    def on_hide_view(self):
        self.manager.disable()

    def on_draw(self):
        self.clear()
        self.window.player.draw(0, 0, 1280, 720)
        self.manager.draw()
        self.window.manager.draw()

    def on_update(self, delta_time):
        self.window.player.update(delta_time)

class Options(arcade.View):
    def __init__(self, menu_view):
        super().__init__()
        self.manager = UIManager()
        self.menu_view = menu_view

        return_ = UIStyle.AdjustedFlatButton(text="Return", width=320, style=UIStyle.button_style)
        self.grid = UIGridLayout(column_count=2, row_count=3, horizontal_spacing=30, vertical_spacing=40)

        clear_label = UIStyle.make_styled_label(1, "Clear all levels data:", 500, 60, 18, 12)
        clear_data = UIStyle.AdjustedFlatButton(text="Clear", width=320, style=UIStyle.button_style)
        music_label = UIStyle.make_styled_label(1, f"Music Volume: {int(self.window.music_volume * 100)}%", 500, 60, 18, 12)
        music_slider = UISlider(value=self.window.music_volume, min_value=0.0, max_value=1.0, width=340, height=30)
        sfx_label = UIStyle.make_styled_label(1, f"Sound Effects Volume: {int(self.window.sfx_volume * 100)}%", 500, 60, 18, 12)
        sfx_slider = UISlider(value=self.window.sfx_volume, min_value=0.0, max_value=1.0, width=340, height=30)
        
        self.grid.add(clear_label, column=0, row=0)
        self.grid.add(clear_data, column=1, row=0)
        self.grid.add(music_label, column=0, row=1)
        self.grid.add(music_slider, column=1, row=1)
        self.grid.add(sfx_label, column=0, row=2)
        self.grid.add(sfx_slider, column=1, row=2)

        options_texture = arcade.load_texture(get_resource("resources/images/options.png"))
        title = UIImage(texture=options_texture, width=503, height=119)

        self.anchor = self.manager.add(UIAnchorLayout())
        self.anchor.add(anchor_x="center_x", anchor_y="center_y", align_y=-20, child=self.grid)
        self.anchor.add(anchor_x="center_x", anchor_y="center_y", align_y=260, child=title)
        self.anchor.add(anchor_x="center_x", anchor_y="bottom", align_y=50, child=return_)

        @return_.event("on_click")
        def on_click_return_button(event):
            self.window.sound_manager.play("cancel", self.window.sfx_volume)
            self.window.data_manager.set("sfx_volume", self.window.sfx_volume)
            self.window.data_manager.set("music_volume", self.window.music_volume)
            self.window.show_view(self.menu_view)

        self.clicked_clear = False
        self.cleared = False
        @clear_data.event("on_click")
        def on_click_clear_button(event):
            if self.clicked_clear:
                if not self.cleared:
                    self.cleared = True
                    self.window.sound_manager.play("select", self.window.sfx_volume)
                    self.window.data_manager.reset_level()
                    clear_data.text = "Done."
            else:
                self.window.sound_manager.play("select", self.window.sfx_volume)
                self.clicked_clear = True
                clear_data.text = "Confirm?"

        @music_slider.event("on_change")
        def on_music_volume_change(event):
            new_vol = event.new_value
            self.window.music_volume = new_vol
            self.window.music_player.volume = new_vol
            music_label.text = f"Music Volume: {int(new_vol * 100)}%"

        @sfx_slider.event("on_change")
        def on_sfx_volume_change(event):
            new_vol = event.new_value
            self.window.sfx_volume = new_vol
            sfx_label.text = f"Sound Effects Volume: {int(new_vol * 100)}%"

    def on_show_view(self):
        self.manager.enable()

    def on_hide_view(self):
        self.manager.disable()

    def on_draw(self):
        self.clear()
        self.window.player.draw(0, 0, 1280, 720)
        self.manager.draw()
        self.window.manager.draw()

    def on_update(self, delta_time):
        self.window.player.update(delta_time)