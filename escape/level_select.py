import arcade
import arcade.gui

class LevelSelectView(arcade.View):
    def __init__(self, menu_view):
        super().__init__()
        self.manager = arcade.gui.UIManager()
        self.menu_view = menu_view

        return_ = arcade.gui.UIFlatButton(text="Return", width=150)
        self.anchor = self.manager.add(arcade.gui.UIAnchorLayout())
        self.anchor.add(
            anchor_x="center_x",
            anchor_y="center_y",
            child=return_,
        )

        @return_.event("on_click")
        def on_click_return_button(event):
            self.window.show_view(self.menu_view)

    def on_hide_view(self):
        self.manager.disable()

    def on_show_view(self):
        self.manager.enable()

    def on_draw(self):
        self.clear()
        self.window.player.draw(0, 0, 1280, 720)
        self.manager.draw()

    def on_update(self, delta_time):
            self.window.player.update(delta_time)