import json
from escape.utility.paths import get_save

class DataManager:
    def __init__(self):
        self.filepath = get_save("data/game_data.json")
        self.default_data = {
            "Completions": [False, False, False, False, False],
            "sfx_volume": 0.5,
            "music_volume": 0.5
        }

        if not self.filepath.exists():
            self.save(self.default_data)

    def load(self):
        return json.loads(self.filepath.read_text(encoding="utf-8"))

    def save(self, data):
        self.filepath.write_text(json.dumps(data, indent=4), encoding="utf-8")

    def get(self, key, default = None):
        return self.load().get(key, default)

    def set(self, key, value):
        data = self.load()
        data[key] = value
        self.save(data)

    def reset_level(self):
        self.set("Completions", [False, False, False, False, False])