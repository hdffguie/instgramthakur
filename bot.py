import os
import random
import time
from instagrapi import Client
from moviepy.editor import ImageClip, VideoFileClip, concatenate_videoclips

# GitHub Secrets se Session ID uthayega (Security ke liye safe hai)
SESSION_ID = os.environ.get("INSTA_SESSION_ID")

PHOTO_FOLDER = "./photos"
HOOK_FOLDER = "./hooks"
PROCESSED_FOLDER = "./processed_videos"
os.makedirs(PROCESSED_FOLDER, exist_ok=True)

print("Session ID se Instagram login ho raha hai...")
cl = Client()
try:
  cl.login_by_sessionid(SESSION_ID)
  print("Login Successful!")
except Exception as e:
  print(f"Login Failed: {e}")
  exit()

# Photos aur Hooks ki list nikalo
photos = [
    f
    for f in os.listdir(PHOTO_FOLDER)
    if f.endswith((".jpg", ".jpeg", ".png", ".JPG", ".PNG"))
]
hooks = [
    f for f in os.listdir(HOOK_FOLDER) if f.endswith((".mp4", ".mov", ".MOV"))
]

if not photos or not hooks:
  print("Error: Photos ya Hooks folder khali hai!")
  exit()

# Ek random photo aur ek random hook uthao
current_photo = random.choice(photos)
selected_hook = random.choice(hooks)

photo_path = os.path.join(PHOTO_FOLDER, current_photo)
hook_path = os.path.join(HOOK_FOLDER, selected_hook)
processed_video_path = os.path.join(PROCESSED_FOLDER, "final_reel.mp4")

print(f"Processing: Photo -> {current_photo} | Hook -> {selected_hook}")

try:
  # 1. Video Editing (Hook 3s + Photo 7s)
  hook_clip = VideoFileClip(hook_path).subclip(0, 3)
  photo_clip = ImageClip(photo_path).set_duration(7).set_fps(24)
  photo_clip = photo_clip.resize(hook_clip.size)

  final_clip = concatenate_videoclips(
      [hook_clip, photo_clip], method="compose"
  )
  final_clip.write_videofile(
      processed_video_path,
      codec="libx264",
      audio_codec="aac",
      fps=24,
      logger=None,
  )

  hook_clip.close()
  photo_clip.close()
  final_clip.close()

  # 2. Instagram Upload
  caption = "Amazing visuals! 🚀 #trending #viral #reels #explore #foryou"
  print("Instagram par Reel upload ho rahi hai...")
  media = cl.clip_upload(processed_video_path, caption=caption)
  print(f"✅ Upload Successful! Media ID: {media.pk}")

  # 3. Cleanup
  if os.path.exists(processed_video_path):
    os.remove(processed_video_path)

except Exception as e:
  print(f"❌ Error aaya: {e}")
  exit(1)