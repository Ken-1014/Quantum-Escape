try:
    import escape.menu as menu
    from escape.video_player import ArcadeVideoPlayer
except ImportError:
    print("\033[33mPlease run the following from the root directory:\x1b[0m python -m escape")
    exit()

import arcade

class EscapeGame(arcade.Window):
    def __init__(self):
        super().__init__(1280, 720, "Quantum Escape")
        self.player = ArcadeVideoPlayer("resources/videos/space_bg.mp4")

    def on_update(self, delta_time):
        pass
        
    def on_close(self):
        self.player.release()
        super().on_close()

def main() -> None:
    window = EscapeGame()
    main_menu = menu.MainMenu()
    window.show_view(main_menu)
    arcade.run()

if __name__ == "__main__":
    main()