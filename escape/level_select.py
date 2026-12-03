import arcade
import escape.utility.ui_style as UIStyle
from arcade.gui import UIManager, UIGridLayout, UIAnchorLayout, UIImage
from escape.utility.paths import get_resource
from escape.levels.level1 import Level1
from escape.levels.level2 import Level2
from escape.levels.level3 import Level3
from escape.levels.level4 import Level4
from escape.levels.level5 import Level5

class LevelSelectView(arcade.View):
    def __init__(self, menu_view):
        super().__init__()
        self.manager = UIManager()
        self.menu_view = menu_view

        self.level1 = UIStyle.AdjustedFlatButton(text="Level 1: The Impossible Box", width=640, style=UIStyle.button_style)
        self.level2 = UIStyle.AdjustedFlatButton(text="Level 2: Taking a Look Inside", width=640, style=UIStyle.button_style)
        self.level3 = UIStyle.AdjustedFlatButton(text="Level 3: Separated, Yet Connected", width=640, style=UIStyle.button_style)
        self.level4 = UIStyle.AdjustedFlatButton(text="Level 4: The Uncopyable Key", width=640, style=UIStyle.button_style)
        self.level5 = UIStyle.AdjustedFlatButton(text="Level 5: The Unwinnable? Game", width=640, style=UIStyle.button_style)
        return_ = UIStyle.AdjustedFlatButton(text="Return", width=320, style=UIStyle.button_style)
        self.grid = UIGridLayout(column_count=1, row_count=5, horizontal_spacing=0, vertical_spacing=30)
        level_select_texture = arcade.load_texture(get_resource("resources/images/level_select.png"))
        level_select_title = UIImage(texture=level_select_texture, width=918, height=93)

        self.grid.add(self.level1, column=0, row=0)
        self.grid.add(self.level2, column=0, row=1)
        self.grid.add(self.level3, column=0, row=2)
        self.grid.add(self.level4, column=0, row=3)
        self.grid.add(self.level5, column=0, row=4)

        self.anchor = self.manager.add(UIAnchorLayout())
        self.anchor.add(anchor_x="center_x", anchor_y="center_y", align_y=-20, child=self.grid)
        self.anchor.add(anchor_x="center_x", anchor_y="bottom", align_y=50, child=return_)
        self.anchor.add(anchor_x="center_x", anchor_y="center_y", align_y=260, child=level_select_title)

        @self.level1.event("on_click")
        def on_click_level1_button(event):
            self.window.sound_manager.play("select", self.window.sfx_volume)
            level1_view = Level1(self)
            self.window.show_view(level1_view)
            level1_view.setup()

        @self.level2.event("on_click")
        def on_click_level2_button(event):
            self.window.sound_manager.play("select", self.window.sfx_volume)
            level2_view = Level2(self)
            self.window.show_view(level2_view)
            level2_view.setup()

        @self.level3.event("on_click")
        def on_click_level3_button(event):
            self.window.sound_manager.play("select", self.window.sfx_volume)
            level3_view = Level3(self)
            self.window.show_view(level3_view)
            level3_view.setup()

        @self.level4.event("on_click")
        def on_click_level4_button(event):
            self.window.sound_manager.play("select", self.window.sfx_volume)
            level4_view = Level4(self)
            self.window.show_view(level4_view)
            level4_view.setup()

        @self.level5.event("on_click")
        def on_click_level5_button(event):
            self.window.sound_manager.play("select", self.window.sfx_volume)
            level5_view = Level5(self)
            self.window.show_view(level5_view)
            level5_view.setup()

        @return_.event("on_click")
        def on_click_return_button(event):
            self.window.sound_manager.play("cancel", self.window.sfx_volume)
            self.window.show_view(self.menu_view)

    def on_hide_view(self):
        self.manager.disable()

    def on_show_view(self):
        completion_data = self.window.data_manager.get("Completions")
        self.level2.disabled = not completion_data[0]
        self.level3.disabled = not completion_data[1]
        self.level4.disabled = not completion_data[2]
        self.level5.disabled = not completion_data[3]

        self.manager.enable()

    def on_draw(self):
        self.clear()
        self.window.player.draw(0, 0, 1280, 720)
        self.manager.draw()
        self.window.manager.draw()

    def on_update(self, delta_time):
            self.window.player.update(delta_time)