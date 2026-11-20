import arcade
from arcade.gui import UIFlatButton, UILabel, UIImage, UIBoxLayout

arcade.load_font(":resources:/fonts/ttf/Kenney/Kenney_Future_Narrow.ttf")
arcade.load_font(":resources:/fonts/ttf/Liberation/Liberation_Mono_Regular.ttf")

class AdjustedFlatButton(UIFlatButton):
    def do_render(self, surface):
        super().do_render(surface)
        self._label.center_x += 3
        self._label.center_y -= 1

class AnimatedUIImage(UIImage):
    def __init__(self, animations: dict[str, list[arcade.Texture]], initial_state = None, frame_duration = 0.1, **kwargs):
        first_tex = next(iter(animations.values()))[0]
        super().__init__(texture=first_tex, **kwargs)

        self.animations = animations
        self.frame_duration = frame_duration
        self.current_state = None
        self.current_frame = 0
        self.time_elapsed = 0.0
        self.set_animation(initial_state)
        
    def set_animation(self, name = None):
        if name == self.current_state:
            return

        self.current_state = name
        self.current_frame = 0
        self.time_elapsed = 0.0

        if self.current_state is not None:
            self.texture = self.animations[self.current_state][0]

        self.trigger_render()

    def on_update(self, dt):
        if self.current_state is None:
            return

        frames = self.animations[self.current_state]
        self.time_elapsed += dt

        if self.time_elapsed >= self.frame_duration:
            self.time_elapsed %= self.frame_duration
            self.current_frame = (self.current_frame + 1) % len(frames)
            self.texture = frames[self.current_frame]
            self.trigger_render()

    def do_render(self, surface):
        if self.current_state is None:
            return
        super().do_render(surface)

class InventoryFrame(UIBoxLayout):
    def __init__(self):
        super().__init__()
        self.background_color = arcade.color.DARK_SLATE_BLUE

        box_frames = [arcade.load_texture(f"resources/images/boxanim1/box{i}.png") for i in range(1, 5)]
        sbox_frames = [arcade.load_texture(f"resources/images/boxanim2/sbox{i}.png" ) for i in range(1, 5)]

        self.anim_widget = AnimatedUIImage(animations={"box": box_frames, "sbox": sbox_frames,}, initial_state=None, frame_duration=0.2, width=64, height=64)
        self.status_label = UILabel(text="No Item", font_name=("Liberation Mono", "Arial"), font_size=12)
        self.status_label.with_padding(left=2, top=20)
        self.add(self.anim_widget)
        self.add(self.status_label)
        self.with_padding(all=12)
        self.with_background(color=(44, 62, 80, 200))
        self.with_border(width=2, color=arcade.color.STEEL_BLUE)

    def change_state(self, anim_name, label_text):
        self.anim_widget.set_animation(anim_name)
        self.status_label.text = label_text

def make_styled_label(styletype, textstring, width, height, textsize, bottommargin, topmargin=-10):
    if styletype == 1:
        lbl = UILabel(text=textstring, font_name=("Liberation Mono", "Arial"), font_size=textsize, text_color=arcade.color.WHITE, width=width, height=height, size_hint=(None, None), align="center", multiline=True)
        lbl._label.anchor_y = "center"
        lbl._label.y = lbl.center_y
        lbl.with_padding(top=topmargin, bottom=bottommargin)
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