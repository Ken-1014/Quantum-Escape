import arcade
from arcade.gui import UIFlatButton, UITextureButton

arcade.load_font(":resources:/fonts/ttf/Kenney/Kenney_Future_Narrow.ttf")

class AdjustedFlatButton(UIFlatButton):
    def do_render(self, surface):
        super().do_render(surface)
        self._label.center_x += 3
        self._label.center_y -= 1

button_style = {
    "normal": UIFlatButton.UIStyle(
        font_name=("Kenney Future", "Arial"),
        font_size=20,
        font_color=arcade.color.WHITE,
        bg=arcade.color.DARK_BLUE_GRAY
    ),
    "hover": UIFlatButton.UIStyle(
        font_name=("Kenney Future", "Arial"),
        font_size=20,
        font_color=arcade.color.YELLOW,
        bg=arcade.color.BLUE_GRAY
    ),
    "press": UIFlatButton.UIStyle(
        font_name=("Kenney Future", "Arial"),
        font_size=20,
        font_color=arcade.color.BLACK,
        bg=arcade.color.LIGHT_GRAY
    ),
    "disabled": UIFlatButton.UIStyle(
        font_name=("Kenney Future", "Arial"),
        font_size=20,
        font_color=arcade.color.GRAY,
        bg=arcade.color.BLACK
    )
}