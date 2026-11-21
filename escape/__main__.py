try:
    import escape.menu as menu
    from escape.video_player import ArcadeVideoPlayer
except ImportError:
    print("\033[33mPlease run the following from the root directory:\x1b[0m python -m escape")
    exit()

import arcade
import json
from pathlib import Path
from arcade.gui import UIManager, UIAnchorLayout, UITextureToggle

initial_data = {
    "Completions": [False, False, False, False, False]
}

class EscapeGame(arcade.Window):
    def __init__(self):
        super().__init__(1280, 720, "Quantum Escape")
        self.player = ArcadeVideoPlayer("resources/videos/space_bg.mp4")
        self.manager = UIManager()
        self.manager.enable()

        self.menu_music = arcade.load_sound("resources/music/menu.mp3", streaming=False)
        self.level1_music = arcade.load_sound("resources/music/level1.ogg", streaming=False)

        self.music_player = self.menu_music.play(volume=0.5, loop=True)
        self.sfx_volume = 0.5
        self.music_volume = 0.5
        self.sfx_on = True
        self.music_on = True

        music_on_texture = arcade.load_texture(":resources:/onscreen_controls/shaded_dark/music_on.png")
        music_off_texture = arcade.load_texture(":resources:/onscreen_controls/shaded_dark/music_off.png")
        self.music_button = UITextureToggle(on_texture=music_on_texture, off_texture=music_off_texture, width=48, height=48, value=True)
        sfx_on_texture = arcade.load_texture(":resources:/onscreen_controls/shaded_dark/sound_on.png")
        sfx_off_texture = arcade.load_texture(":resources:/onscreen_controls/shaded_dark/sound_off.png")
        self.sfx_button = UITextureToggle(on_texture=sfx_on_texture, off_texture=sfx_off_texture, width=48, height=48, value=True)

        @self.music_button.event("on_change")
        def on_toggle_music(event):
            self.music_on = not self.music_on
            if not self.music_on:
                self.music_player.pause()
            else:
                self.music_player.play()

        @self.sfx_button.event("on_change")
        def on_toggle_sfx(event):
            self.sfx_on = not self.sfx_on

        self.anchor = self.manager.add(UIAnchorLayout())
        self.anchor.add(anchor_x="left", anchor_y="bottom", align_x=10, align_y=10, child=self.music_button)
        self.anchor.add(anchor_x="left", anchor_y="bottom", align_x=68, align_y=10, child=self.sfx_button)

    def on_update(self, delta_time):
        pass
        
    def on_close(self):
        self.player.release()
        super().on_close()

def main():
    file_path = Path("data/game_data.json")
    if not file_path.exists():
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with file_path.open("w", encoding="utf-8") as file:
            json.dump(initial_data, file, indent=4)

    window = EscapeGame()
    main_menu = menu.MainMenu()
    window.show_view(main_menu)
    arcade.run()

if __name__ == "__main__":
    main()