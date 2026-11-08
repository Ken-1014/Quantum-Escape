import arcade
import arcade.gui
from escape.level_select import LevelSelectView

class MainMenu(arcade.View):
    def __init__(self):
        super().__init__()
        self.manager = arcade.gui.UIManager()
        self.sprite_list = arcade.SpriteList()

        play = arcade.gui.UIFlatButton(text="Play", width=320)
        controls = arcade.gui.UIFlatButton(text="Controls", width=320)
        tutorial = arcade.gui.UIFlatButton(text="Tutorial", width=320)
        options = arcade.gui.UIFlatButton(text="Options", width=320)
        exit = arcade.gui.UIFlatButton(text="Exit", width=320)
        self.grid = arcade.gui.UIGridLayout(
            column_count=1, row_count=5, horizontal_spacing=0, vertical_spacing=20
        )

        self.grid.add(play, column=0, row=0)
        self.grid.add(controls, column=0, row=1)
        self.grid.add(tutorial, column=0, row=2)
        self.grid.add(options, column=0, row=3)
        self.grid.add(exit, column=0, row=4)

        self.anchor = self.manager.add(arcade.gui.UIAnchorLayout())
        self.anchor.add(
            anchor_x="center_x",
            anchor_y="center_y",
            child=self.grid,
        )

        @play.event("on_click")
        def on_click_play_button(event):
            menu_view = LevelSelectView(self)
            self.window.show_view(menu_view)

        @controls.event("on_click")
        def on_click_controls_button(event):
            pass

        @tutorial.event("on_click")
        def on_click_tutorial_button(event):
            pass

        @options.event("on_click")
        def on_click_tutorial_button(event):
            pass

        @exit.event("on_click")
        def on_click_exit_button(event):
            arcade.exit()

    def on_show_view(self):
        arcade.set_background_color(arcade.color.AERO_BLUE)
        self.manager.enable()

    def on_hide_view(self):
        self.manager.disable()

    def on_draw(self):
        self.clear()
        self.window.player.draw(0, 0, 1280, 720)
        self.sprite_list.draw()
        self.manager.draw()

    def on_update(self, delta_time):
        self.window.player.update(delta_time)