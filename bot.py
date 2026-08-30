import os
import random
import time
from instagrapi import Client
from moviepy.editor import ImageClip, VideoFileClip, concatenate_videoclips

# --- Random Delay (25-40 min effect ke liye) ---
# GitHub har 30 min mein chalega, aur script start hone se pehle 0 se 10 min (600 sec) wait karegi
random_wait = random.randint(0, 600)
print(f"Bot start ho gaya hai, par random lagne ke liye {random_wait} seconds wait kar raha hai...")
time.sleep(random_wait)

# --- CONFIGURATION ---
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

# List nikalo
photos = [f for f in os.listdir(PHOTO_FOLDER) if f.endswith((".jpg", ".jpeg", ".png", ".JPG", ".PNG"))]
hooks = [f for f in os.listdir(HOOK_FOLDER) if f.endswith((".mp4", ".mov", ".MOV"))]

if not photos or not hooks:
  print("Error: Photos ya Hooks folder khali hai!")
  exit()

current_photo = random.choice(photos)
selected_hook = random.choice(hooks)
photo_path = os.path.join(PHOTO_FOLDER, current_photo)
hook_path = os.path.join(HOOK_FOLDER, selected_hook)
processed_video_path = os.path.join(PROCESSED_FOLDER, "final_reel.mp4")

print(f"Processing: Photo -> {current_photo} | Hook -> {selected_hook}")

try:
  # 1. Video Editing (DYNAMIC 8 Seconds Logic)
  hook_clip = VideoFileClip(hook_path)
  actual_hook_dur = hook_clip.duration

  # Logic: Agar hook 3s se bada hai, toh cut karke 3s kar do. Agar chota hai toh waise hi rehne do.
  if actual_hook_dur > 3.0:
      hook_clip = hook_clip.subclip(0, 3)
      hook_dur = 3.0
  else:
      hook_dur = actual_hook_dur

  # Photo ki timing aisi set karo ki total reel humesha 8 seconds ki bane
  photo_dur = 8.0 - hook_dur
  
  print(f"Hook timing: {hook_dur}s | Photo timing: {photo_dur}s | Total: 8.0s")

  photo_clip = ImageClip(photo_path).set_duration(photo_dur).set_fps(24)
  photo_clip = photo_clip.resize(hook_clip.size)

  final_clip = concatenate_videoclips([hook_clip, photo_clip], method="compose")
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

  # 2. Viral Captions ki List (Har baar naya uthayega)
  viral_captions = [
      "Wait for the end! 🤯 #viral #trending #reels #explore #foryou",
      "This is unbelievable! 🔥 #viralvideo #trendingreels #foryoupage #explorepage",
      "Mind blown! 🚀 Drop your thoughts below 👇 #viral #foryou #reelsinstagram #trending",
      "You need to see this! 💯 #explore #trending #reels #fyp #viral",
      "Amazing vibes! ✨ #viral #reels #foryou #trending #explore",
      "Wait for it... 😱 #trending #viral #fyp #reelsinstagram",
      "Can't stop watching this! 😍 #foryou #explorepage #viralreels #trending",
      "What do you think about this? 🤔 #viral #explore #fyp #reels",
      "Next level awesome! 🌟 #trending #foryou #reels #viralvideo",
      "Too good to be true! 💥 #explorepage #foryou #viral #trending"
  ]
  
  selected_caption = random.choice(viral_captions)

  # 3. Instagram Upload (यहाँ बदलाव किया गया है फेसबुक शेयरिंग के लिए)
  print(f"Instagram par Reel upload ho rahi hai. Caption: {selected_caption}")
  media = cl.clip_upload(processed_video_path, caption=selected_caption, share_to_facebook=True)
  print(f"✅ Upload Successful! Media ID: {media.pk}")

  # 4. Cleanup
  if os.path.exists(processed_video_path):
    os.remove(processed_video_path)

except Exception as e:
  print(f"❌ Error aaya: {e}")
  exit(1)
