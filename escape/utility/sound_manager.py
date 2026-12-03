from random import uniform
from escape.utility.paths import get_resource
import arcade

class SoundManager:
    def __init__(self):
        self.sounds = {}
        self.sfx_on = True
        self.load_sounds("resources/sounds")

    def load_sounds(self, folder_path):
        for file in get_resource(folder_path).glob("*.wav"):
            self.sounds[file.stem] = arcade.load_sound(file, streaming=False)

        for file in get_resource(folder_path).glob("*.mp3"):
            self.sounds[file.stem] = arcade.load_sound(file, streaming=False)

    def play(self, key, volume = 0.5, pitch_variance = 0.0):
        sound = self.sounds.get(key)
        if not sound or not self.sfx_on:
            return None

        speed = 1.0
        if pitch_variance > 0.0:
            speed = uniform(1.0 - pitch_variance, 1.0 + pitch_variance)

        return arcade.play_sound(sound, volume=volume * 2, speed=speed)