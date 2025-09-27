import os
import shutil
import sys
import yt_dlp

# ---------- EDIT THIS if your ffmpeg is not in PATH ----------
ffmpeg_path = r"C:\ffmpeg\ffmpeg-7.1.1-essentials_build\bin"  # change if needed; leave empty to use PATH
# ----------------------------------------------------------------

# If a custom ffmpeg_path exists, prepend it to PATH for this run
if ffmpeg_path:
    if os.path.isdir(ffmpeg_path):
        os.environ["PATH"] = ffmpeg_path + os.pathsep + os.environ.get("PATH", "")
    else:
        print(f"Warning: ffmpeg_path {ffmpeg_path} not found. Will try system PATH.")

# quick ffmpeg availability check
if not shutil.which("ffmpeg"):
    print("ERROR: ffmpeg not found. Install ffmpeg and either add it to PATH or set ffmpeg_path in this script.")
    sys.exit(1)

def download_audio(url):
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": "%(title)s.%(ext)s",
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192"
        }],
        "noplaylist": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

def download_video(url, quality):
    # build format selector
    if quality and quality.lower() != "best":
        try:
            q = int(quality)
            format_selector = f"bestvideo[height<={q}]+bestaudio/best[height<={q}]"
        except Exception:
            format_selector = "bestvideo+bestaudio/best"
    else:
        format_selector = "bestvideo+bestaudio/best"

    ydl_opts = {
        "format": format_selector,
        "outtmpl": "%(title)s.%(ext)s",
        # force mp4 container and provide ffmpeg args to copy video + encode audio->AAC 192kbps
        "merge_output_format": "mp4",
        "postprocessor_args": ["-c:v", "copy", "-c:a", "aac", "-b:a", "192k"],
        "noplaylist": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

def main():
    url = input("Enter YouTube URL: ").strip()
    if not url:
        print("No URL entered. Exiting.")
        return

    mode = input("Download type? (audio/video): ").strip().lower()
    if mode == "audio":
        print("Downloading best audio (MP3 192kbps)...")
        download_audio(url)
    elif mode == "video":
        quality = input("Enter video quality (e.g., 1080, 720, 480) or 'best': ").strip()
        if not quality:
            quality = "best"
        print(f"Downloading video at up to {quality} with AAC audio (MP4)...")
        download_video(url, quality)
    else:
        print("Invalid choice. Type 'audio' or 'video'.")

if __name__ == "__main__":
    main()
