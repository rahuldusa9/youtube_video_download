import os
import sys
import threading
import yt_dlp
import tkinter as tk
from tkinter import ttk, messagebox

# ---------- EDIT THIS if your ffmpeg is not in PATH ----------
ffmpeg_path = r"C:\ffmpeg\ffmpeg-7.1.1-essentials_build\bin"  # Change as needed, or leave empty to use system PATH
# -------------------------------------------------------------

if ffmpeg_path:
    if os.path.isdir(ffmpeg_path):
        os.environ["PATH"] = ffmpeg_path + os.pathsep + os.environ.get("PATH", "")
    else:
        print(f"Warning: ffmpeg_path {ffmpeg_path} not found. Will try system PATH.")

if not os.getenv("PATH") or not sys.platform.startswith("win") and not os.system("ffmpeg -version >nul 2>&1") == 0:
    import shutil
    if not shutil.which("ffmpeg"):
        messagebox.showerror("Error", "ffmpeg not found. Please install ffmpeg and add to PATH or set ffmpeg_path.")
        sys.exit(1)

class YouTubeDownloader(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("YouTube Downloader - Powered by yt-dlp")
        self.geometry("900x600")
        self.configure(bg="#282828")
        self.state('zoomed')  # fullscreen maximize

        # Style configuration
        style = ttk.Style(self)
        style.theme_use('clam')
        style.configure("TLabel", background="#282828", foreground="white", font=("Arial", 14))
        style.configure("TButton", font=("Arial", 13, "bold"))
        style.configure("TEntry", font=("Arial", 13))
        style.configure("TCombobox", font=("Arial", 13))

        self.download_thread = None
        self.cancel_download = False

        self.create_widgets()

    def create_widgets(self):
        # Header label
        header = tk.Label(self, text="YouTube Downloader", bg="#FF0000", fg="white",
                          font=("Helvetica", 30, "bold"))
        header.pack(fill=tk.X, pady=10)

        # URL input
        url_frame = ttk.Frame(self)
        url_frame.pack(pady=20, padx=30, fill=tk.X)

        url_label = ttk.Label(url_frame, text="YouTube URL:")
        url_label.pack(side=tk.LEFT, padx=(0, 10))
        self.url_entry = ttk.Entry(url_frame)
        self.url_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # Mode selection (audio/video) dropdown
        mode_frame = ttk.Frame(self)
        mode_frame.pack(pady=10, padx=30, fill=tk.X)

        mode_label = ttk.Label(mode_frame, text="Download type:")
        mode_label.pack(side=tk.LEFT, padx=(0, 10))
        self.mode_var = tk.StringVar(value="video")
        self.mode_dropdown = ttk.Combobox(mode_frame, textvariable=self.mode_var, state="readonly",
                                          values=["video", "audio"])
        self.mode_dropdown.pack(side=tk.LEFT)

        # Quality selection dropdown
        quality_frame = ttk.Frame(self)
        quality_frame.pack(pady=10, padx=30, fill=tk.X)

        quality_label = ttk.Label(quality_frame, text="Video Quality:")
        quality_label.pack(side=tk.LEFT, padx=(0, 10))
        self.quality_var = tk.StringVar(value="best")
        self.quality_dropdown = ttk.Combobox(quality_frame, textvariable=self.quality_var, state="readonly",
                                             values=["best", "1080", "720", "480", "360", "240"])
        self.quality_dropdown.pack(side=tk.LEFT)

        # Download button & Cancel button
        btn_frame = ttk.Frame(self)
        btn_frame.pack(pady=20)

        self.download_btn = ttk.Button(btn_frame, text="Download", command=self.start_download)
        self.download_btn.pack(side=tk.LEFT, padx=10)

        self.cancel_btn = ttk.Button(btn_frame, text="Cancel", command=self.cancel_current_download, state=tk.DISABLED)
        self.cancel_btn.pack(side=tk.LEFT, padx=10)

        # Progress bar and label
        progress_frame = ttk.Frame(self)
        progress_frame.pack(pady=10, padx=30, fill=tk.X)

        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill=tk.X, expand=True)

        self.progress_label = ttk.Label(progress_frame, text="Progress: 0.00%")
        self.progress_label.pack(pady=5)

        # Status message
        self.status_label = ttk.Label(self, text="", font=("Arial", 12), foreground="#00FF00")
        self.status_label.pack(pady=10)

    def cancel_current_download(self):
        if self.download_thread and self.download_thread.is_alive():
            self.cancel_download = True
            self.status_label.config(text="Canceling download... Please wait.")
            self.cancel_btn.config(state=tk.DISABLED)

    def start_download(self):
        url = self.url_entry.get().strip()
        mode = self.mode_var.get()
        quality = self.quality_var.get()

        if not url:
            messagebox.showerror("Error", "Please enter a YouTube URL.")
            return

        self.download_btn.config(state=tk.DISABLED)
        self.cancel_btn.config(state=tk.NORMAL)
        self.progress_var.set(0)
        self.progress_label.config(text="Progress: 0.00%")
        self.status_label.config(text=f"Starting {mode} download...")

        self.cancel_download = False
        self.download_thread = threading.Thread(target=self.download_content, args=(url, mode, quality), daemon=True)
        self.download_thread.start()

    def download_content(self, url, mode, quality):
        try:
            ydl_opts = {
                "outtmpl": "%(title)s.%(ext)s",
                "noplaylist": True,
                "progress_hooks": [self.progress_hook],
            }

            if mode == "audio":
                ydl_opts.update({
                    "format": "bestaudio/best",
                    "postprocessors": [{
                        "key": "FFmpegExtractAudio",
                        "preferredcodec": "mp3",
                        "preferredquality": "192",
                    }],
                })
            else:  # video
                if quality != "best":
                    try:
                        q = int(quality)
                        format_selector = f"bestvideo[height<={q}]+bestaudio/best[height<={q}]"
                    except Exception:
                        format_selector = "bestvideo+bestaudio/best"
                else:
                    format_selector = "bestvideo+bestaudio/best"

                ydl_opts.update({
                    "format": format_selector,
                    "merge_output_format": "mp4",
                    "postprocessor_args": ["-c:v", "copy", "-c:a", "aac", "-b:a", "192k"],
                })

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])

            if not self.cancel_download:
                self.after(0, self.download_finished)

        except Exception as e:
            self.after(0, self.download_failed, str(e))

    def progress_hook(self, d):
        if self.cancel_download:
            raise yt_dlp.utils.DownloadError("Download cancelled by user.")

        try:
            if d['status'] == 'downloading':
                if 'percent' in d:
                    pct = float(d['percent'])
                elif '_percent_str' in d:
                    pct = float(d['_percent_str'].strip('%'))
                elif 'downloaded_bytes' in d and 'total_bytes' in d and d['total_bytes']:
                    pct = d['downloaded_bytes'] / d['total_bytes'] * 100
                else:
                    pct = 0.0
                self.after(0, self._update_progress, pct)
            elif d['status'] == 'finished':
                self.after(0, self._update_progress, 100.0)
                self.after(0, lambda: self.progress_label.config(text="Download completed!"))
        except Exception:
            pass

    def _update_progress(self, pct):
        self.progress_var.set(pct)
        self.progress_label.config(text=f"Progress: {pct:.2f}%")

    def download_finished(self):
        self.status_label.config(text="Download completed successfully!", foreground="#00FF00")
        self.download_btn.config(state=tk.NORMAL)
        self.cancel_btn.config(state=tk.DISABLED)

    def download_failed(self, error_message):
        self.status_label.config(text=f"Download failed: {error_message}", foreground="#FF0000")
        self.download_btn.config(state=tk.NORMAL)
        self.cancel_btn.config(state=tk.DISABLED)
        messagebox.showerror("Download Error", error_message)


if __name__ == "__main__":
    app = YouTubeDownloader()
    app.mainloop()
