import cv2
import mediapipe as mp
import pyautogui
import time

# Initialize MediaPipe
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.7)

cap = cv2.VideoCapture(0)

last_volume_time = 0

while True:
    success, img = cap.read()
    if not success:
        break

    img = cv2.flip(img, 1)
    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(imgRGB)

    gesture = "None"

    if results.multi_hand_landmarks:
        for handLms in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(img, handLms, mp_hands.HAND_CONNECTIONS)

            lm = handLms.landmark
            current_time = time.time()

            # 👍 THUMBS UP → VOLUME UP
            if (lm[4].y < lm[3].y and   # thumb up
                lm[8].y > lm[6].y and   # index down
                lm[12].y > lm[10].y and # middle down
                lm[16].y > lm[14].y and # ring down
                lm[20].y > lm[18].y):   # pinky down

                gesture = "Volume Up"

                if current_time - last_volume_time > 0.7:
                    pyautogui.press("volumeup")
                    print("Volume Up")
                    last_volume_time = current_time

            # 👎 THUMBS DOWN → VOLUME DOWN
            elif (lm[4].y > lm[3].y and  # thumb down
                  lm[8].y > lm[6].y and
                  lm[12].y > lm[10].y and
                  lm[16].y > lm[14].y and
                  lm[20].y > lm[18].y):

                gesture = "Volume Down"

                if current_time - last_volume_time > 0.7:
                    pyautogui.press("volumedown")
                    print("Volume Down")
                    last_volume_time = current_time

    # Display gesture
    cv2.putText(img, gesture, (10, 70),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 3)

    cv2.imshow("Volume Control (Gesture)", img)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()