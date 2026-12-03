import sys
from pathlib import Path

def get_resource(path):
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        base_path = Path(sys._MEIPASS)
    else:
        base_path = Path(__file__).resolve().parent.parent.parent
    return base_path / path

def get_save(path):
    if getattr(sys, "frozen", False):
        base_path = Path(sys.executable).resolve().parent
    else:
        base_path = Path(__file__).resolve().parent.parent.parent
    
    full_path = base_path / path
    full_path.parent.mkdir(parents=True, exist_ok=True)
    return full_path