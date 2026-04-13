import cv2
import mediapipe as mp
import pyautogui
import time
import math

# Screen size
screen_width, screen_height = pyautogui.size()

# MediaPipe
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(min_detection_confidence=0.8, min_tracking_confidence=0.8)

cap = cv2.VideoCapture(0)

# Controls
prev_x, prev_y = 0, 0
smoothening = 8
frame_reduction = 100

last_click_time = 0
last_action_time = 0
last_volume_time = 0
gesture_hold_start = 0

def distance(p1, p2):
    return math.hypot(p1.x - p2.x, p1.y - p2.y)

while True:
    success, img = cap.read()
    if not success:
        break

    img = cv2.flip(img, 1)
    h, w, _ = img.shape

    cv2.rectangle(img, (frame_reduction, frame_reduction),
                  (w-frame_reduction, h-frame_reduction),
                  (255, 0, 255), 2)

    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(imgRGB)

    gesture = "None"

    if results.multi_hand_landmarks:
        for handLms in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(img, handLms, mp_hands.HAND_CONNECTIONS)

            lm = handLms.landmark
            current_time = time.time()

            # Finger states (STRICT)
            index_up = lm[8].y < lm[6].y - 0.02
            middle_up = lm[12].y < lm[10].y - 0.02
            ring_up = lm[16].y < lm[14].y
            pinky_up = lm[20].y < lm[18].y
            thumb_up = lm[4].y < lm[3].y

            # ========================
            # 🖱️ MOVE (HIGHEST PRIORITY)
            # ========================
            if index_up and not middle_up:
                gesture = "Move"

                x = int(lm[8].x * w)
                y = int(lm[8].y * h)

                x = max(frame_reduction, min(x, w - frame_reduction))
                y = max(frame_reduction, min(y, h - frame_reduction))

                screen_x = screen_width * (x - frame_reduction) / (w - 2 * frame_reduction)
                screen_y = screen_height * (y - frame_reduction) / (h - 2 * frame_reduction)

                curr_x = prev_x + (screen_x - prev_x) / smoothening
                curr_y = prev_y + (screen_y - prev_y) / smoothening

                pyautogui.moveTo(curr_x, curr_y)
                prev_x, prev_y = curr_x, curr_y

            # ========================
            # 🔊 VOLUME CONTROL
            # ========================
            elif index_up and thumb_up and not middle_up:
                dist = distance(lm[4], lm[8])

                if current_time - last_volume_time > 0.3:
                    if dist > 0.1:
                        pyautogui.press("volumeup")
                        gesture = "Volume Up"
                    elif dist < 0.05:
                        pyautogui.press("volumedown")
                        gesture = "Volume Down"

                    last_volume_time = current_time

            # ========================
            # 🖐️ CLICK (OPEN PALM)
            # ========================
            elif index_up and middle_up and ring_up and pinky_up and thumb_up:
                gesture = "Click"

                if gesture_hold_start == 0:
                    gesture_hold_start = current_time

                if current_time - gesture_hold_start > 0.5:
                    if current_time - last_click_time > 1:
                        pyautogui.click()
                        last_click_time = current_time
                        gesture_hold_start = 0
            else:
                gesture_hold_start = 0

            # ========================
            # 👍 THUMBS UP
            # ========================
            if (thumb_up and not index_up and not middle_up and not ring_up and not pinky_up):
                gesture = "Space"

                if current_time - last_action_time > 1:
                    pyautogui.press("space")
                    last_action_time = current_time

            # ========================
            # ✌️ TWO FINGERS (STRICT FIX)
            # ========================
            if (index_up and middle_up and
                not ring_up and not pinky_up and
                abs(lm[8].y - lm[12].y) < 0.05):

                gesture = "Two Fingers"

                if current_time - last_action_time > 2:
                    pyautogui.press("win")
                    time.sleep(0.5)
                    pyautogui.write("notepad")
                    pyautogui.press("enter")
                    last_action_time = current_time

    cv2.putText(img, gesture, (10, 70),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 3)

    cv2.imshow("Gesture AI PRO", img)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()