import arcade
import data.ui_style as UIStyle
from arcade.gui import UIManager, UIGridLayout, UIAnchorLayout, UIImage
from escape.level_select import LevelSelectView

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
        title_texture = arcade.load_texture("resources/images/title.png")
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
            menu_view = LevelSelectView(self)
            self.window.show_view(menu_view)

        @controls.event("on_click")
        def on_click_controls_button(event):
            controls_view = Controls(self)
            self.window.show_view(controls_view)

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

        controls_info = ("WASD", "Move Character", "E", "Interact with Objects", "Spacebar", "Close Dialogue")
        for i, line in enumerate(controls_info):
            width = 160 if (i % 2 == 0) else 400
            label = UIStyle.make_styled_label(1, line, width)
            self.grid.add(label, column=i%2, row=i//2)

        game_controls_texture = arcade.load_texture("resources/images/game_controls.png")
        title = UIImage(texture=game_controls_texture, width=1007, height=68)

        self.anchor = self.manager.add(UIAnchorLayout())
        self.anchor.add(anchor_x="center_x", anchor_y="center_y", align_y=-30, child=self.grid)
        self.anchor.add(anchor_x="center_x", anchor_y="center_y", align_y=240, child=title)
        self.anchor.add(anchor_x="center_x", anchor_y="bottom", align_y=50, child=return_)

        @return_.event("on_click")
        def on_click_return_button(event):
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