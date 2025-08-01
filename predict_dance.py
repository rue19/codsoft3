import cv2
import mediapipe as mp
import numpy as np
import pickle
import pygame
import os
import yt_dlp

# Load model and label encoder
with open("dance_model.pkl", "rb") as f:
    model = pickle.load(f)

with open("label_encoder.pkl", "rb") as f:
    label_encoder = pickle.load(f)

# Initialize MediaPipe Pose
mp_pose = mp.solutions.pose
pose = mp_pose.Pose()
mp_drawing = mp.solutions.drawing_utils

# Initialize Pygame mixer for audio
pygame.mixer.init()

# YouTube links for each dance
youtube_links = {
    "chammak": "https://www.youtube.com/watch?v=IW6YB4XWw3Y",
    "lat": "https://www.youtube.com/watch?v=p21jwJJtJug",
    "desi": "https://www.youtube.com/watch?v=F57P9C4SAW4",
    "disco": "https://www.youtube.com/watch?v=vx2u5uUu3DE",
    "chull": "https://www.youtube.com/watch?v=0I9T9hPvPjk"
}

current_song = None
import os
import zipfile
import urllib.request
import shutil

def get_ffmpeg_path():
    ffmpeg_dir = os.path.join(os.getcwd(), "ffmpeg")
    ffmpeg_bin = os.path.join(ffmpeg_dir, "bin", "ffmpeg.exe")

    # If ffmpeg already exists, return it
    if os.path.exists(ffmpeg_bin):
        return os.path.join(ffmpeg_dir, "bin")

    print("⬇ Downloading FFmpeg...")

    # Download ffmpeg zip
    url = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
    zip_path = "ffmpeg.zip"
    urllib.request.urlretrieve(url, zip_path)

    # Extract ffmpeg
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall("ffmpeg_temp")

    # Move the extracted folder to "ffmpeg"
    extracted_folder = next(
        (os.path.join("ffmpeg_temp", d) for d in os.listdir("ffmpeg_temp") if os.path.isdir(os.path.join("ffmpeg_temp", d))),
        None
    )
    if extracted_folder:
        shutil.move(extracted_folder, ffmpeg_dir)

    # Clean up
    os.remove(zip_path)
    shutil.rmtree("ffmpeg_temp", ignore_errors=True)

    print("✅ FFmpeg installed successfully!")
    return os.path.join(ffmpeg_dir, "bin")

def download_song(dance_name):
    from yt_dlp import YoutubeDL

    ffmpeg_path = get_ffmpeg_path()

    ydl_opts = {
         'format': 'bestaudio/best',
    'outtmpl': 'songs/%(title)s.%(ext)s',
    'postprocessors': [{
        'key': 'FFmpegExtractAudio',
        'preferredcodec': 'mp3',
        'preferredquality': '192',
    }],
    'postprocessor_args': ['-y'],
    'prefer_ffmpeg': True,
}

    youtube_links = {
        "chull": "https://www.youtube.com/watch?v=NTHz9ephYTw",  # Chammak Challo example link
        # Add more dances here if needed
    }

    with YoutubeDL(ydl_opts) as ydl:
        if dance_name in youtube_links:
            ydl.download([youtube_links[dance_name]])
        else:
            ydl.download([f"ytsearch1:{dance_name} song bollywood"])

    return f"songs/{dance_name}.mp3"


    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # Automatically search YouTube for the dance name
            ydl.download([f"ytsearch1:{dance_name} song bollywood"])
    return song_path


# Start webcam
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
print("🎥 Press 'q' to quit.")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = pose.process(image)
    image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

    if results.pose_landmarks:
        mp_drawing.draw_landmarks(image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

        keypoints = []
        for lm in results.pose_landmarks.landmark:
            keypoints.extend([lm.x, lm.y, lm.z])

        keypoints = np.array(keypoints).reshape(1, -1)
        prediction = model.predict(keypoints)
        dance_name = label_encoder.inverse_transform(prediction)[0]

        # Download song if not available
        song_path = download_song(dance_name)

        # Play song if not already playing
        if current_song != song_path:
            pygame.mixer.music.load(song_path)
            pygame.mixer.music.play(-1)
            current_song = song_path

        cv2.putText(image, f"Dance: {dance_name}", (10, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    cv2.imshow("Dance Recognition with YouTube Music", image)

    if cv2.waitKey(10) & 0xFF == ord('q'):
        break

pygame.mixer.music.stop()
cap.release()
cv2.destroyAllWindows()
