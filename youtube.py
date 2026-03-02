import os
import time
import pickle
import random
import json
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

# --- SETTINGS ---
SCOPES = ['https://www.googleapis.com/auth/youtube.upload']
CREDENTIALS_FILE = 'client_secret.json'
TOKEN_FILE = 'token.pickle'
CATEGORY_ID = '22'  # People & Blogs

metadata_file_path = ''
progress_var = None
progress_bar = None
log_text = None


def authenticate_youtube():
    creds = None
    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, 'rb') as token:
            creds = pickle.load(token)
    if not creds or not creds.valid:
        flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
        creds = flow.run_local_server(port=0)
        with open(TOKEN_FILE, 'wb') as token:
            pickle.dump(creds, token)
    return build('youtube', 'v3', credentials=creds)


def get_video_metadata(video_name):
    global metadata_file_path
    with open(metadata_file_path, 'r', encoding='utf-8') as f:
        metadata_dict = json.load(f)

    key = video_name.lower()
    return metadata_dict.get(key, metadata_dict['default'])


def upload_video(youtube, file_path, title, description, tags):
    request_body = {
        'snippet': {
            'title': title,
            'description': description,
            'tags': tags,
            'categoryId': CATEGORY_ID
        },
        'status': {
            'privacyStatus': 'public',
            'madeForKids': False
        }
    }

    media_file = MediaFileUpload(file_path, chunksize=-1, resumable=True)
    upload = youtube.videos().insert(
        part="snippet,status",
        body=request_body,
        media_body=media_file
    )
    response = upload.execute()
    return response


def upload_selected_videos(video_paths):
    youtube = authenticate_youtube()
    total = len(video_paths)
    for i, file_path in enumerate(video_paths):
        base_name = os.path.splitext(os.path.basename(file_path))[0]

        meta = get_video_metadata(base_name)
        market = meta['market']
        link = meta['shopee_link']
        hashtags = meta['hashtags']
        hashtag_text = ' '.join(hashtags)

        title = f"{base_name.replace('_', ' ').title()} {hashtags[0]} Order here 👇"
        description = f"🔗 Buy now: {link}\n\n{hashtag_text}\n\n📦 Market: {market}"

        try:
            response = upload_video(
                youtube,
                file_path,
                title,
                description,
                hashtags + ['Shopee', 'affiliate', 'shorts']
            )
            video_url = f"https://youtu.be/{response['id']}"
            log_text.insert(tk.END, f"✅ Uploaded: {video_url}\n")
        except Exception as e:
            log_text.insert(tk.END, f"❌ Upload failed: {str(e)}\n")
        log_text.see(tk.END)

        progress = int(((i + 1) / total) * 100)
        progress_var.set(progress)
        progress_bar.update()
        time.sleep(random.randint(30, 60))


# --- GUI ---
def select_metadata_file():
    global metadata_file_path
    path = filedialog.askopenfilename(
        title="Chọn file video_metadata.json",
        filetypes=[("JSON files", "*.json")]
    )
    if path:
        metadata_file_path = path
        messagebox.showinfo("Đã chọn file", f"File metadata: {metadata_file_path}")


def start_upload():
    if not metadata_file_path:
        messagebox.showwarning("Thiếu file", "Vui lòng chọn file video_metadata.json trước!")
        return
    file_paths = filedialog.askopenfilenames(
        title="Chọn các video để upload",
        filetypes=[("Video files", "*.mp4 *.mov")]
    )
    if not file_paths:
        return
    upload_selected_videos(file_paths)


def main():
    global progress_var, progress_bar, log_text

    root = tk.Tk()
    root.title("YouTube Affiliate Uploader")
    root.geometry("500x400")

    tk.Label(root, text="YouTube Shopee Affiliate Uploader", font=("Arial", 14)).pack(pady=10)
    tk.Button(root, text="1. Chọn file video_metadata.json", command=select_metadata_file, font=("Arial", 12)).pack(pady=5)
    tk.Button(root, text="2. Chọn Video và Upload", command=start_upload, font=("Arial", 12), bg="green", fg="white").pack(pady=5)

    progress_var = tk.IntVar()
    progress_bar = ttk.Progressbar(root, orient="horizontal", length=400, mode="determinate", variable=progress_var)
    progress_bar.pack(pady=10)

    log_text = tk.Text(root, height=10, wrap=tk.WORD)
    log_text.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

    root.mainloop()


if __name__ == '__main__':
    main()
