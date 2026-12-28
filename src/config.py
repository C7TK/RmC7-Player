import json
import os

SUPPORTED = (".mp3", ".wav", ".ogg", ".flac")
CONFIG = os.path.join(os.path.expanduser("~"), ".rmc7-player.json")
ACCENT = "#1f538d"
MUTED = "#2b2b2b"


def load_config():
  """Return (folder, volume), falling back to defaults."""
  try:
    with open(CONFIG, encoding="utf-8") as f:
      config = json.load(f)
    return config.get("folder"), float(config.get("volume", 0.7))
  except (OSError, ValueError, TypeError, AttributeError):
    return None, 0.7


def save_config(folder, volume):
  try:
    with open(CONFIG, "w", encoding="utf-8") as f:
      json.dump({"folder": folder, "volume": volume}, f)
  except OSError:
    pass