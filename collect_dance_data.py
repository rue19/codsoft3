import cv2
import mediapipe as mp
import pandas as pd

# Initialize MediaPipe Pose
mp_pose = mp.solutions.pose
pose = mp_pose.Pose()
mp_drawing = mp.solutions.drawing_utils

# Open webcam
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

data = []
dance_label = input("Enter the dance step name: ")  # e.g. "lungi_dance"

print("\nControls: ")
print("  Press 's' to START/STOP recording")
print("  Press 'q' to QUIT\n")

save_data = False

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = pose.process(image)
    image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

    if results.pose_landmarks:
        mp_drawing.draw_landmarks(image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

        if save_data:  # Only save when recording is ON
            keypoints = []
            for lm in results.pose_landmarks.landmark:
                keypoints.extend([lm.x, lm.y, lm.z])
            keypoints.append(dance_label)
            data.append(keypoints)

    # Display recording status
    status_text = "RECORDING..." if save_data else "Press 's' to record"
    color = (0, 0, 255) if save_data else (0, 255, 0)
    cv2.putText(image, status_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)

    cv2.imshow("Dance Data Collection", image)

    key = cv2.waitKey(10) & 0xFF
    if key == ord('s'):
        save_data = not save_data  # Toggle recording
    elif key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

columns = [f"{axis}{i}" for i in range(33) for axis in ['x', 'y', 'z']] + ['label']
df = pd.DataFrame(data, columns=columns)
df.to_csv(f"dance_data_{dance_label}.csv", index=False)

print(f"\n✅ Data saved to dance_data_{dance_label}.csv")


