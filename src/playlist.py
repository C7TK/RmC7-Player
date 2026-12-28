import os
import random

from config import SUPPORTED


class Playlist:
  """Track list and playback order."""

  def __init__(self):
    self.tracks = []
    self.history = []
    self.current = 0
    self.shuffle = False

  def load(self, folder):
    files = sorted(os.listdir(folder), key=str.lower)
    self.tracks = [
        os.path.join(folder, f) for f in files if f.lower().endswith(SUPPORTED)
    ]
    self.history.clear()
    self.current = 0

  def select(self, index):
    if index != self.current:
      self.history.append(self.current)
    self.current = index

  def next_index(self):
    count = len(self.tracks)
    if self.shuffle and count > 1:
      return random.choice([i for i in range(count) if i != self.current])
    return (self.current + 1) % count

  def back(self):
    """Move to the previous track and return its index."""
    if self.shuffle and self.history:
      self.current = self.history.pop()
    else:
      self.current = (self.current - 1) % len(self.tracks)
    return self.current