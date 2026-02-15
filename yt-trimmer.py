import tkinter as tk
from tkinter import messagebox
import yt_dlp
from yt_dlp.utils import download_range_func

def timestamp_to_seconds(timestamp):
    """Converts HH:MM:SS or MM:SS to total seconds."""
    try:
        parts = list(map(float, timestamp.split(':')))
        if len(parts) == 3:  # hr:min:sec
            return parts[0] * 3600 + parts[1] * 60 + parts[2]
        elif len(parts) == 2:  # min:sec
            return parts[0] * 60 + parts[1]
        elif len(parts) == 1:  # just sec
            return parts[0]
        else:
            raise ValueError
    except Exception:
        raise ValueError(f"Invalid format: {timestamp}. Use HH:MM:SS")

def download_section():
    url = url_entry.get()
    start_raw = start_entry.get()
    end_raw = end_entry.get()
    
    if not url or not start_raw or not end_raw:
        messagebox.showerror("Error", "All fields are required!")
        return

    try:
        # Convert HH:MM:SS strings to float seconds
        start_time = timestamp_to_seconds(start_raw)
        end_time = timestamp_to_seconds(end_raw)

        ydl_opts = {
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/mp4',
            'download_ranges': download_range_func(None, [(start_time, end_time)]),
            'force_keyframes_at_cuts': True,
            'outtmpl': '%(title)s_clip.%(ext)s',
            'quiet': True,
            'no_warnings': True,
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            status_label.config(text="Downloading section...")
            root.update()
            ydl.download([url])
            
        messagebox.showinfo("Success", "Clip downloaded successfully!")
        status_label.config(text="Idle")
    except ValueError as ve:
        messagebox.showerror("Format Error", str(ve))
    except Exception as e:
        messagebox.showerror("Download Error", str(e))
        status_label.config(text="Idle")

# GUI Setup
root = tk.Tk()
root.title("Video Section Downloader")
root.geometry("400x320")

tk.Label(root, text="YouTube URL:").pack(pady=5)
url_entry = tk.Entry(root, width=50)
url_entry.pack(pady=5)

# Update instructions to show the format
tk.Label(root, text="Start Time (HH:MM:SS):").pack(pady=5)
start_entry = tk.Entry(root, width=15)
start_entry.insert(0, "00:00:00")
start_entry.pack(pady=5)

tk.Label(root, text="End Time (HH:MM:SS):").pack(pady=5)
end_entry = tk.Entry(root, width=15)
end_entry.insert(0, "00:00:10")
end_entry.pack(pady=5)

download_btn = tk.Button(root, text="Download Clip", command=download_section, bg="green", fg="white")
download_btn.pack(pady=20)

status_label = tk.Label(root, text="Idle")
status_label.pack()

root.mainloop()
