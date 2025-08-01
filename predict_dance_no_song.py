import cv2
import mediapipe as mp
import numpy as np
import pickle

# Load the trained model
with open("dance_model.pkl", "rb") as f:
    model = pickle.load(f)

# Label mapping for dance steps
label_map = {
    0: "Chammak Step",
    1: "Desi Thumka",
    2: "Chull Move",
    3: "Freestyle Spin"
}

# Initialize MediaPipe Pose
mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose
pose = mp_pose.Pose()

# Open webcam
cap = cv2.VideoCapture(0)

print("🎥 Press 'q' to quit.")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    # Convert the frame to RGB
    image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = pose.process(image)

    if results.pose_landmarks:
        landmarks = results.pose_landmarks.landmark

        # Extract features: only x, y, z (ignoring visibility to match 99 features)
        features = []
        for lm in landmarks:
            features.extend([lm.x, lm.y, lm.z])  

        # Ensure feature size matches model input
        if len(features) > 99:
            features = features[:99]  # Trim extra features if needed
        elif len(features) < 99:
            features.extend([0] * (99 - len(features)))  # Pad if missing

        # Predict the dance move
        features = np.array(features).reshape(1, -1)
        predicted_label = model.predict(features)[0]
        step_name = label_map.get(predicted_label, "Unknown Step")

        # Display prediction
        cv2.putText(frame, f"Dance Move: {step_name}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2, cv2.LINE_AA)

        # Draw landmarks
        mp_drawing.draw_landmarks(frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

    cv2.imshow("Dance Move Predictor", frame)

    if cv2.waitKey(10) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
