import cv2
import mediapipe as mp
import pyautogui
import time

# Initialize MediaPipe
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.7)

# Start webcam
cap = cv2.VideoCapture(0)

# Cooldown timer
last_action_time = 0
gesture = "None"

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

            # 👍 THUMBS UP (only thumb up, others down)
            if (lm[4].y < lm[3].y and
                lm[8].y > lm[6].y and
                lm[12].y > lm[10].y and
                lm[16].y > lm[14].y and
                lm[20].y > lm[18].y):

                gesture = "Thumbs Up"

                if current_time - last_action_time > 1:
                    pyautogui.press("space")
                    print("👍 Space pressed")
                    last_action_time = current_time

            # ✌️ TWO FINGERS (index + middle up)
            elif (lm[8].y < lm[6].y and
                  lm[12].y < lm[10].y and
                  lm[16].y > lm[14].y and
                  lm[20].y > lm[18].y):

                gesture = "Two Fingers"

                if current_time - last_action_time > 2:
                    pyautogui.press("win")
                    time.sleep(0.5)
                    pyautogui.write("notepad")
                    pyautogui.press("enter")
                    print("✌️ Opened Notepad")
                    last_action_time = current_time

    # Display gesture on screen
    cv2.putText(img, gesture, (10, 70),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 3)

    cv2.imshow("Gesture Control", img)

    # Press ESC to exit
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()