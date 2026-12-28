import os
import tkinter as tk
import customtkinter as ctk
import pygame

# init audio engine
pygame.mixer.init()

# colors colors colors wow and themes
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class RmC7Player(ctk.CTk):

  def __init__(self):
    super().__init__()
    self.title("RmC7-Player")
    self.geometry("420x520")
    self.resizable(False, False)

    self.playlist = []
    self.current_index = 0
    self.is_paused = False

    # --- UI Layout ---
    self.track_label = ctk.CTkLabel(
        self,
        text="No track loaded",
        font=("Segoe UI", 16, "bold"),
        wraplength=360,
    )
    self.track_label.pack(pady=(20, 10))

    # playlist scrollable frame
    self.playlist_frame = ctk.CTkScrollableFrame(self, width=360, height=260)
    self.playlist_frame.pack(pady=10, padx=20)

    # controls frame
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

    # this is the volume slider
    vol_frame = ctk.CTkFrame(self, fg_color="transparent")
    vol_frame.pack(pady=5)
    ctk.CTkLabel(vol_frame, text="🔊").pack(side="left", padx=5)
    self.vol_slider = ctk.CTkSlider(
        vol_frame, from_=0, to=1, width=200, command=self.set_volume
    )
    self.vol_slider.set(0.7)
    pygame.mixer.music.set_volume(0.7)
    self.vol_slider.pack(side="left")

    # load folder button
    self.load_btn = ctk.CTkButton(
        self,
        text="Load Music Folder",
        fg_color="#2b2b2b",
        hover_color="#3a3a3a",
        command=self.load_folder,
    )
    self.load_btn.pack(pady=(15, 10))

  def load_folder(self):
    folder = tk.filedialog.askdirectory()
    if not folder:
      return

    # clear the old playlist
    for widget in self.playlist_frame.winfo_children():
      widget.destroy()
    self.playlist.clear()

    # supported file types and other stuff
    supported = (".mp3", ".wav", ".ogg", ".flac")
    for file in sorted(os.listdir(folder)):
      if file.lower().endswith(supported):
        full_path = os.path.join(folder, file)
        self.playlist.append(full_path)
        idx = len(self.playlist) - 1
        btn = ctk.CTkButton(
            self.playlist_frame,
            text=file,
            anchor="w",
            fg_color="transparent",
            hover_color="#333333",
            command=lambda i=idx: self.play_track(i),
        )
        btn.pack(fill="x", pady=2)

    if self.playlist:
      self.play_track(0)

  def play_track(self, index):
    if not self.playlist:
      return
    self.current_index = index
    track_path = self.playlist[index]
    pygame.mixer.music.load(track_path)
    pygame.mixer.music.play()
    self.is_paused = False
    self.play_btn.configure(text="⏸")
    self.track_label.configure(text=os.path.basename(track_path))

  def toggle_play(self):
    if not self.playlist:
      return
    if self.is_paused:
      pygame.mixer.music.unpause()
      self.is_paused = False
      self.play_btn.configure(text="⏸")
    elif pygame.mixer.music.get_busy():
      pygame.mixer.music.pause()
      self.is_paused = True
      self.play_btn.configure(text="▶")
    else:
      self.play_track(self.current_index)

  def next_track(self):
    if self.playlist:
      self.play_track((self.current_index + 1) % len(self.playlist))

  def prev_track(self):
    if self.playlist:
      self.play_track((self.current_index - 1) % len(self.playlist))

  def set_volume(self, value):
    pygame.mixer.music.set_volume(float(value))


if __name__ == "__main__":
  app = RmC7Player()
  app.mainloop()
