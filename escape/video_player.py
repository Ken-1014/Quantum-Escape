import arcade
import cv2
from PIL import Image

class ArcadeVideoPlayer:
    def __init__(self, video_path):
        self.cap = cv2.VideoCapture(video_path)
        self.texture = None
        self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 30
        self.frame_delay = 1.0 / self.fps
        self.time_since_last_frame = 0.0
        self.is_playing = True
        self._update_frame()

    def _update_frame(self):
        if not self.cap.isOpened():
            return
            
        ret, frame = self.cap.read()
        if ret:
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pil_img = Image.fromarray(frame_rgb)
            pil_img_rgba = pil_img.convert('RGBA')
            self.texture = arcade.Texture(pil_img_rgba)
        else:
            self.is_playing = False
            self.cap.release()

    def update(self, delta_time):
        if not self.is_playing:
            return
            
        self.time_since_last_frame += delta_time
        if self.time_since_last_frame >= self.frame_delay:
            self._update_frame()
            self.time_since_last_frame = 0.0

    def draw(self, left, bottom, width=None, height=None):
        if self.texture:
            w = width if width else self.texture.width
            h = height if height else self.texture.height
            arcade.draw_texture_rect(
                texture=self.texture,
                rect=arcade.LBWH(left, bottom, w, h)
            )

    def release(self):
        if self.cap.isOpened():
            self.cap.release()