import tkinter as tk
from tkinter import messagebox, ttk
import yt_dlp
from yt_dlp.utils import download_range_func
import threading
import re

def timestamp_to_seconds(timestamp):
    try:
        parts = list(map(float, timestamp.split(':')))
        if len(parts) == 3: return parts[0] * 3600 + parts[1] * 60 + parts[2]
        elif len(parts) == 2: return parts[0] * 60 + parts[1]
        elif len(parts) == 1: return parts[0]
        else: raise ValueError
    except:
        raise ValueError(f"Invalid format: {timestamp}. Use HH:MM:SS")

def progress_hook(d):
    """Updates progress using raw byte counts for better reliability."""
    if d['status'] == 'downloading':
        # Try to get total bytes or the estimate
        total = d.get('total_bytes') or d.get('total_bytes_estimate')
        downloaded = d.get('downloaded_bytes', 0)
        
        if total:
            percentage = (downloaded / total) * 100
            progress_bar['value'] = percentage
            status_label.config(text=f"Downloading: {percentage:.1f}%")
        else:
            # Fallback if size is unknown: show activity
            status_label.config(text="Downloading (calculating size...)")
            progress_bar['mode'] = 'indeterminate'
            progress_bar.start(10)
            
        root.update_idletasks()

    elif d['status'] == 'finished':
        progress_bar.stop()
        progress_bar['mode'] = 'determinate'
        progress_bar['value'] = 100
        status_label.config(text="Processing/Merging...")


def run_download():
    """The background task for downloading."""
    url = url_entry.get()
    start_raw = start_entry.get()
    end_raw = end_entry.get()
    
    if not url or not start_raw or not end_raw:
        messagebox.showerror("Error", "All fields are required!")
        download_btn.config(state=tk.NORMAL)
        return

    try:
        start_time = timestamp_to_seconds(start_raw)
        end_time = timestamp_to_seconds(end_raw)

        ydl_opts = {
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/mp4',
            'download_ranges': download_range_func(None, [(start_time, end_time)]),
            'force_keyframes_at_cuts': True,
            'outtmpl': '%(title)s_clip.%(ext)s',
            'progress_hooks': [progress_hook],
            'quiet': True,
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
            
        messagebox.showinfo("Success", "Clip downloaded successfully!")
    except Exception as e:
        messagebox.showerror("Download Error", str(e))
    finally:
        status_label.config(text="Idle")
        progress_bar['value'] = 0
        download_btn.config(state=tk.NORMAL)

def start_download_thread():
    """Triggers the download in a separate thread."""
    download_btn.config(state=tk.DISABLED)
    status_label.config(text="Starting...")
    # Using daemon=True so the thread closes if the window is closed
    threading.Thread(target=run_download, daemon=True).start()

# GUI Setup
root = tk.Tk()
root.title("Async Video Downloader")
root.geometry("400x380")

tk.Label(root, text="YouTube URL:").pack(pady=5)
url_entry = tk.Entry(root, width=50)
url_entry.pack(pady=5)

tk.Label(root, text="Start Time (HH:MM:SS):").pack(pady=2)
start_entry = tk.Entry(root, width=15)
start_entry.insert(0, "00:00:00")
start_entry.pack()

tk.Label(root, text="End Time (HH:MM:SS):").pack(pady=2)
end_entry = tk.Entry(root, width=15)
end_entry.insert(0, "00:00:10")
end_entry.pack()

download_btn = tk.Button(root, text="Download Clip", command=start_download_thread, bg="#2ecc71", fg="white", font=('Arial', 10, 'bold'))
download_btn.pack(pady=20)

progress_bar = ttk.Progressbar(root, orient=tk.HORIZONTAL, length=300, mode='determinate')
progress_bar.pack(pady=5)

status_label = tk.Label(root, text="Idle")
status_label.pack()

root.mainloop()
