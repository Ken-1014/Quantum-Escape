import arcade
from arcade.gui import UIFlatButton, UILabel

arcade.load_font(":resources:/fonts/ttf/Kenney/Kenney_Future_Narrow.ttf")
arcade.load_font(":resources:/fonts/ttf/Liberation/Liberation_Mono_Regular.ttf")

class AdjustedFlatButton(UIFlatButton):
    def do_render(self, surface):
        super().do_render(surface)
        self._label.center_x += 3
        self._label.center_y -= 1

def make_styled_label(styletype, textstring, width, height, textsize, bottommargin):
    if styletype == 1:
        lbl = UILabel(text=textstring, font_name=("Liberation Mono", "Arial"), font_size=textsize, text_color=arcade.color.WHITE, width=width, height=height, size_hint=(None, None), align="center")
        lbl._label.anchor_y = "center"
        lbl._label.y = lbl.center_y
        lbl.with_padding(top=-10, bottom=bottommargin)
        lbl.with_background(color=arcade.types.Color(20, 30, 48, 220))
        lbl.with_border(width=4, color=arcade.color.STEEL_BLUE)
        return lbl
    return None
    
button_style = {
    "normal": UIFlatButton.UIStyle(
        font_name=("Kenney Future", "Kenney Future Narrow", "Arial"),
        font_size=20,
        font_color=arcade.color.WHITE,
        bg=arcade.color.DARK_BLUE_GRAY
    ),
    "hover": UIFlatButton.UIStyle(
        font_name=("Kenney Future", "Kenney Future Narrow", "Arial"),
        font_size=20,
        font_color=arcade.color.YELLOW,
        bg=arcade.color.BLUE_GRAY
    ),
    "press": UIFlatButton.UIStyle(
        font_name=("Kenney Future", "Kenney Future Narrow", "Arial"),
        font_size=20,
        font_color=arcade.color.BLACK,
        bg=arcade.color.LIGHT_GRAY
    ),
    "disabled": UIFlatButton.UIStyle(
        font_name=("Kenney Future", "Kenney Future Narrow", "Arial"),
        font_size=20,
        font_color=arcade.color.GRAY,
        bg=arcade.color.BLACK
    )
}