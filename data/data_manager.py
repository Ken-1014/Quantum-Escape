import json
from pathlib import Path

class DataManager:
    def __init__(self):
        self.filepath = Path("data/game_data.json")
        self.default_data = {
            "Completions": [False, False, False, False, False],
            "sfx_volume": 0.5,
            "music_volume": 0.5
        }
        
        if not self.filepath.exists():
            self.save(self.default_data)

    def load(self):
        try:
            with self.filepath.open("r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return {}

    def save(self, data):
        with self.filepath.open("w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

    def get(self, key, default = None):
        return self.load().get(key, default)

    def set(self, key, value):
        data = self.load()
        data[key] = value
        self.save(data)

    def reset_level(self):
        self.set("Completions", [False, False, False, False, False])