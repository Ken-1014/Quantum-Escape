import arcade
from arcade.gui import UIFlatButton, UILabel, UIImage, UIBoxLayout, UITextArea
from escape.utility.paths import get_resource

arcade.load_font(":resources:/fonts/ttf/Kenney/Kenney_Future_Narrow.ttf")
arcade.load_font(":resources:/fonts/ttf/Liberation/Liberation_Mono_Regular.ttf")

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

        box_frames = [arcade.load_texture(get_resource(f"resources/images/boxanim1/box{i}.png")) for i in range(1, 5)]
        sbox_frames = [arcade.load_texture(get_resource(f"resources/images/boxanim2/sbox{i}.png")) for i in range(1, 5)]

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

class AnalyzerFrame(UIBoxLayout):
    def __init__(self):
        super().__init__()
        self.background_color = arcade.color.DARK_SLATE_BLUE
        self.label1 = UILabel(text="Magic Box State Analyzer", font_name=("Liberation Mono", "Arial"), font_size=20)
        self.label2 = UILabel(text="Left Probability: 0%   Right Probability: 0%", font_name=("Liberation Mono", "Arial"), font_size=20)
        self.label3 = UILabel(text="Determined State: Defined", font_name=("Liberation Mono", "Arial"), font_size=20)
        self.label1.with_padding(top=10)
        self.label2.with_padding(top=10)
        self.label3.with_padding(top=10)
        self.add(self.label1)
        self.add(self.label2)
        self.add(self.label3)
        self.with_padding(all=12)
        self.with_background(color=(44, 62, 80, 200))
        self.with_border(width=2, color=arcade.color.STEEL_BLUE)

class DoubleAnalyzerFrame(UIBoxLayout):
    def __init__(self):
        super().__init__()
        self.background_color = arcade.color.DARK_SLATE_BLUE
        self.label1 = UILabel(text="Magic Box State Analyzer (Alice and Bob)", font_name=("Liberation Mono", "Arial"), font_size=20)
        self.label2 = UILabel(text="", font_name=("Liberation Mono", "Arial"), font_size=20)
        self.label3 = UILabel(text="", font_name=("Liberation Mono", "Arial"), font_size=20)
        self.label1.with_padding(top=10)
        self.label2.with_padding(top=10)
        self.label3.with_padding(top=10)
        self.add(self.label1)
        self.add(self.label2)
        self.add(self.label3)
        self.with_padding(all=12)
        self.with_background(color=(44, 62, 80, 200))
        self.with_border(width=2, color=arcade.color.STEEL_BLUE)

class EntangledAnalyzerFrame(UIBoxLayout):
    def __init__(self):
        super().__init__()
        self.background_color = arcade.color.DARK_SLATE_BLUE
        self.label1 = UILabel(text="Magic Box State Analyzer (Alice and Bob)", font_name=("Liberation Mono", "Arial"), font_size=20)
        self.label2 = UILabel(text="Alice | P(Left): ? P(Right): ? P(White): ? P(Black): ?", font_name=("Liberation Mono", "Arial"), font_size=20)
        self.label3 = UILabel(text="Bob   | P(Left): ? P(Right): ? P(White): ? P(Black): ?", font_name=("Liberation Mono", "Arial"), font_size=20)
        self.label4 = UILabel(text="Determined State: Entangled", font_name=("Liberation Mono", "Arial"), font_size=20)
        self.label1.with_padding(top=10)
        self.label2.with_padding(top=10)
        self.label3.with_padding(top=10)
        self.label4.with_padding(top=10)
        self.add(self.label1)
        self.add(self.label2)
        self.add(self.label3)
        self.add(self.label4)
        self.with_padding(all=12)
        self.with_background(color=(44, 62, 80, 200))
        self.with_border(width=2, color=arcade.color.STEEL_BLUE)

class MeasureFrame(UIBoxLayout):
    def __init__(self):
        super().__init__()
        self.background_color = arcade.color.DARK_SLATE_BLUE
        self.label1 = UILabel(text="Measured Output:", font_name=("Liberation Mono", "Arial"), font_size=20)
        self.label2 = UILabel(text="Ball is found to be on the left side!", font_name=("Liberation Mono", "Arial"), font_size=20)
        self.label1.with_padding(top=10)
        self.label2.with_padding(top=10)
        self.add(self.label1)
        self.add(self.label2)
        self.with_padding(all=12)
        self.with_background(color=(44, 62, 80, 200))
        self.with_border(width=2, color=arcade.color.STEEL_BLUE)

class WinFrame(UIBoxLayout):
    def __init__(self, level_name):
        super().__init__()
        self.background_color = arcade.color.DARK_SLATE_BLUE
        self.label1 = UILabel(text=level_name, font_name=("Liberation Mono", "Arial"), font_size=20)
        self.label2 = UILabel(text="COMPLETED!", font_name=("Liberation Mono", "Arial"), font_size=20)
        self.button1 = AdjustedFlatButton(text="Next Level", width=300, style=button_style)
        self.button2 = AdjustedFlatButton(text="Go to Level Select", width=300, style=button_style)
        self.label1.with_padding(top=10)
        self.label2.with_padding(top=10)
        self.button1.with_padding(top=10)
        self.button2.with_padding(top=10)
        self.add(self.label1)
        self.add(self.label2)
        self.add(self.button1)
        self.add(self.button2)
        self.with_padding(all=12)
        self.with_background(color=(44, 62, 80, 200))
        self.with_border(width=2, color=arcade.color.STEEL_BLUE)

class EndScreen(UIBoxLayout):
    def __init__(self, level_name):
        super().__init__()
        self.background_color = arcade.color.DARK_SLATE_BLUE
        self.label1 = UILabel(text=level_name, font_name=("Liberation Mono", "Arial"), font_size=20)
        self.label2 = UILabel(text="COMPLETED!", font_name=("Liberation Mono", "Arial"), font_size=20)
        self.label3 = UILabel(text="Congratulations! You have escaped the quantum facility :D", font_name=("Liberation Mono", "Arial"), font_size=20)
        self.label4 = UILabel(text="Hope you enjoyed learning quantum mechanics, goodbye!", font_name=("Liberation Mono", "Arial"), font_size=20)
        self.button2 = AdjustedFlatButton(text="Go to Level Select", width=300, style=button_style)
        self.label1.with_padding(top=10)
        self.label2.with_padding(top=10)
        self.label3.with_padding(top=10)
        self.label4.with_padding(top=10)
        self.button2.with_padding(top=10)
        self.add(self.label1)
        self.add(self.label2)
        self.add(self.label3)
        self.add(self.label4)
        self.add(self.button2)
        self.with_padding(all=12)
        self.with_background(color=(44, 62, 80, 200))
        self.with_border(width=2, color=arcade.color.STEEL_BLUE)

class PopUpTextArea(UITextArea):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.layout.content_valign = "center"
        self._apply_styles()

    def _apply_styles(self):
        if self.text:
            self.doc.set_style(0, len(self.text), {"align": "center", "font_size": self.font_size})

    def set_font_size(self, size):
        self.font_size = size
        self._apply_styles()
        self.trigger_render()

    def do_render(self, surface):
        self.layout.content_valign = "center"
        self._apply_styles()
        super().do_render(surface)

def make_styled_label(styletype, textstring, width, height, textsize, bottommargin=0, topmargin=-10):
    if styletype == 1:
        lbl = UILabel(text=textstring, font_name=("Liberation Mono", "Arial"), font_size=textsize, text_color=arcade.color.WHITE, width=width, height=height, size_hint=(None, None), align="center", multiline=True)
        lbl._label.anchor_y = "center"
        lbl._label.y = lbl.center_y
        lbl.with_padding(top=topmargin, bottom=bottommargin)
        lbl.with_background(color=arcade.types.Color(20, 30, 48, 220))
        lbl.with_border(width=4, color=arcade.color.STEEL_BLUE)
        return lbl
    elif styletype == 2:
        lbl = PopUpTextArea(text=textstring, font_name=("Liberation Mono", "Arial"), font_size=textsize, text_color=arcade.color.WHITE, width=width, height=height)
        lbl.with_background(color=arcade.types.Color(20, 30, 48, 220))
        lbl.with_border(width=4, color=arcade.color.STEEL_BLUE)
        return lbl
    return None

def make_textobj_label(x, y, obj, scaling):
    text_ui = arcade.Text(
        text=obj.text,
        x=x,
        y=y - ((obj.size.height * scaling) / 2),
        color=obj.color or arcade.color.WHITE,
        font_size=(obj.font_size or 16) * 0.75 * scaling,
        font_name=obj.font_family or "arial",
        width=int(obj.size.width * scaling),
        anchor_x="left",
        anchor_y="center",
        multiline=True,
        align=obj.horizontal_align
    )
    return text_ui