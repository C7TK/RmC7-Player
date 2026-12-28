import pygame
from mutagen import File as MutagenFile


class Audio:
  """Wrapper around pygame.mixer.music that tracks state and position."""

  def __init__(self):
    pygame.mixer.init()
    self.stop()

  def stop(self):
    pygame.mixer.music.stop()
    self.playing = self.paused = False
    self.duration = self.offset = 0

  def play(self, path):
    self.stop()
    try:
      pygame.mixer.music.load(path)
      pygame.mixer.music.play()
    except pygame.error:
      return False
    try:
      self.duration = MutagenFile(path).info.length
    except Exception:  # broken or unrecognised metadata
      self.duration = 0
    self.playing = True
    return True

  def toggle_pause(self):
    if self.paused:
      pygame.mixer.music.unpause()
    else:
      pygame.mixer.music.pause()
    self.paused = not self.paused

  def position(self):
    if not self.playing:
      return 0
    return self.offset + max(pygame.mixer.music.get_pos(), 0) / 1000

  def seek(self, seconds):
    if not self.playing or not self.duration:
      return
    seconds = min(max(seconds, 0), max(self.duration - 0.5, 0))
    try:
      pygame.mixer.music.play(start=seconds)
    except pygame.error:  # format can't seek
      return
    self.offset = seconds
    if self.paused:
      pygame.mixer.music.pause()

  def finished(self):
    return self.playing and not self.paused and not pygame.mixer.music.get_busy()

  def set_volume(self, value):
    pygame.mixer.music.set_volume(float(value))