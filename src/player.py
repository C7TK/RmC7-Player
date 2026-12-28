import os
from tkinter import filedialog
import customtkinter as ctk

from audio import Audio
from config import ACCENT, MUTED, load_config, save_config
from playlist import Playlist

# colors colors colors wow and themes
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


def fmt(seconds):
  return f"{int(seconds) // 60}:{int(seconds) % 60:02d}"


class RmC7Player(ctk.CTk):

  def __init__(self):
    super().__init__()
    self.title("RmC7-Player")
    self.geometry("420x640")
    self.resizable(False, False)

    self.audio = Audio()
    self.playlist = Playlist()
    self.repeat = False
    self.buttons = []
    self.folder = None
    self.dragging = False

    # --- UI Layout ---
    self.track_label = ctk.CTkLabel(
        self,
        text="No track loaded",
        font=("Segoe UI", 16, "bold"),
        wraplength=360,
    )
    self.track_label.pack(pady=(20, 10))

    # Search box
    self.search = ctk.CTkEntry(self, width=360, placeholder_text="Search")
    self.search.pack()
    self.search.bind("<KeyRelease>", lambda e: self.filter_list())

    # Playlist Scrollable Frame
    self.playlist_frame = ctk.CTkScrollableFrame(self, width=360, height=260)
    self.playlist_frame.pack(pady=10, padx=20)

    # Seek bar
    self.seek_slider = ctk.CTkSlider(self, from_=0, to=1, width=360)
    self.seek_slider.set(0)
    self.seek_slider.pack()
    self.seek_slider.bind("<ButtonPress-1>", self.start_drag, add="+")
    self.seek_slider.bind("<ButtonRelease-1>", self.end_drag, add="+")
    self.time_label = ctk.CTkLabel(self, text="0:00 / 0:00")
    self.time_label.pack()

    # Controls Frame
    controls_frame = ctk.CTkFrame(self, fg_color="transparent")
    controls_frame.pack(pady=15)

    self.prev_btn = ctk.CTkButton(
        controls_frame, text="⏮", width=50, command=self.prev_track
    )
    self.prev_btn.grid(row=0, column=0, padx=8)

    self.play_btn = ctk.CTkButton(
        controls_frame, text="▶", width=65, command=self.toggle_play
    )
    self.play_btn.grid(row=0, column=1, padx=8)

    self.next_btn = ctk.CTkButton(
        controls_frame, text="⏭", width=50, command=self.next_track
    )
    self.next_btn.grid(row=0, column=2, padx=8)

    self.shuffle_btn = ctk.CTkButton(
        controls_frame, text="🔀", width=40, fg_color=MUTED,
        command=self.toggle_shuffle,
    )
    self.shuffle_btn.grid(row=0, column=3, padx=4)

    self.repeat_btn = ctk.CTkButton(
        controls_frame, text="🔁", width=40, fg_color=MUTED,
        command=self.toggle_repeat,
    )
    self.repeat_btn.grid(row=0, column=4, padx=4)

    # Volume Slider
    vol_frame = ctk.CTkFrame(self, fg_color="transparent")
    vol_frame.pack(pady=5)
    ctk.CTkLabel(vol_frame, text="🔊").pack(side="left", padx=5)
    self.vol_slider = ctk.CTkSlider(
        vol_frame, from_=0, to=1, width=200, command=self.set_volume
    )
    self.vol_slider.set(0.7)
    self.vol_slider.pack(side="left")

    # Load Folder Button
    self.load_btn = ctk.CTkButton(
        self,
        text="Load Music Folder",
        fg_color=MUTED,
        hover_color="#3a3a3a",
        command=self.load_folder,
    )
    self.load_btn.pack(pady=(15, 10))

    # Keyboard shortcuts (ignored while typing in the search box)
    self.bind_key("<space>", self.toggle_play)
    self.bind_key("<Left>", lambda: self.skip(-5))
    self.bind_key("<Right>", lambda: self.skip(5))
    self.bind_key("<Control-Left>", self.prev_track)
    self.bind_key("<Control-Right>", self.next_track)

    self.protocol("WM_DELETE_WINDOW", self.on_close)
    self.restore()
    self.tick()

  def bind_key(self, key, action):
    def handler(event):
      if event.widget is not self.search._entry:
        action()

    self.bind(key, handler)

  def load_folder(self):
    folder = filedialog.askdirectory()
    if folder:
      self.open_folder(folder)
      if self.playlist.tracks:
        self.play_track(0)

  def open_folder(self, folder):
    try:
      self.playlist.load(folder)
    except OSError:
      return
    self.audio.stop()
    self.folder = folder
    self.play_btn.configure(text="▶")
    self.track_label.configure(text="No track loaded")
    for btn in self.buttons:
      btn.destroy()
    self.buttons = [
        ctk.CTkButton(
            self.playlist_frame,
            text=os.path.basename(path),
            anchor="w",
            fg_color="transparent",
            hover_color="#333333",
            command=lambda i=i: self.play_track(i),
        )
        for i, path in enumerate(self.playlist.tracks)
    ]
    self.filter_list()

  def filter_list(self):
    query = self.search.get().lower()
    for btn in self.buttons:
      btn.pack_forget()
    for btn in self.buttons:
      if query in btn.cget("text").lower():
        btn.pack(fill="x", pady=2)

  def play_track(self, index):
    if not self.playlist.tracks:
      return
    self.playlist.select(index)
    self.start_current()

  def start_current(self):
    for i, btn in enumerate(self.buttons):
      btn.configure(fg_color=ACCENT if i == self.playlist.current else "transparent")
    path = self.playlist.tracks[self.playlist.current]
    name = os.path.basename(path)
    ok = self.audio.play(path)
    self.play_btn.configure(text="⏸" if ok else "▶")
    self.track_label.configure(text=name if ok else f"Can't play {name}")

  def toggle_play(self):
    if not self.playlist.tracks:
      return
    if not self.audio.playing:
      self.start_current()
      return
    self.audio.toggle_pause()
    self.play_btn.configure(text="▶" if self.audio.paused else "⏸")

  def next_track(self):
    if self.playlist.tracks:
      self.play_track(self.playlist.next_index())

  def prev_track(self):
    if not self.playlist.tracks:
      return
    # restart the song if we're a few seconds in
    if self.audio.position() <= 3:
      self.playlist.back()
    self.start_current()

  def toggle_shuffle(self):
    self.playlist.shuffle = not self.playlist.shuffle
    self.shuffle_btn.configure(fg_color=ACCENT if self.playlist.shuffle else MUTED)

  def toggle_repeat(self):
    self.repeat = not self.repeat
    self.repeat_btn.configure(fg_color=ACCENT if self.repeat else MUTED)

  def skip(self, seconds):
    self.audio.seek(self.audio.position() + seconds)

  def start_drag(self, event):
    self.dragging = True

  def end_drag(self, event):
    self.dragging = False
    self.audio.seek(self.seek_slider.get() * self.audio.duration)

  def tick(self):
    # auto advance when a track finishes
    if self.audio.finished():
      if self.repeat:
        self.start_current()
      else:
        self.next_track()

    duration = self.audio.duration
    pos = self.audio.position()
    if self.dragging:
      pos = self.seek_slider.get() * duration
    else:
      self.seek_slider.set(min(pos / duration, 1) if duration else 0)
    self.time_label.configure(text=f"{fmt(pos)} / {fmt(duration)}")
    self.after(250, self.tick)

  def set_volume(self, value):
    self.audio.set_volume(value)

  def restore(self):
    folder, volume = load_config()
    self.vol_slider.set(volume)
    self.set_volume(volume)
    if folder and os.path.isdir(folder):
      self.open_folder(folder)

  def on_close(self):
    save_config(self.folder, self.vol_slider.get())
    self.destroy()


if __name__ == "__main__":
  app = RmC7Player()
  app.mainloop()