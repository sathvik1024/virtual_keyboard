import cv2
import numpy as np
import mediapipe as mp

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.8)
mp_draw = mp.solutions.drawing_utils

def detect_hand_landmarks(img, w, h):
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)
    index_finger = (0, 0)
    landmark_list = []
    raw_tap = False
    gesture = None

    if results.multi_hand_landmarks:
        hand_landmarks = results.multi_hand_landmarks[0]
        for id, lm in enumerate(hand_landmarks.landmark):
            cx, cy = int(lm.x * w), int(lm.y * h)
            landmark_list.append((cx, cy))
        mp_draw.draw_landmarks(img, hand_landmarks, mp_hands.HAND_CONNECTIONS)

        if len(landmark_list) > 8:
            index_finger = landmark_list[8]
            raw_tap = is_tap(landmark_list)
            gesture = detect_gesture(landmark_list)

    return landmark_list, index_finger, raw_tap, gesture


def is_tap(landmarks, threshold=25):
    """Returns True if thumb and index are close (raw press)."""
    if len(landmarks) < 9:
        return False
    x1, y1 = landmarks[4]  # Thumb tip
    x2, y2 = landmarks[8]  # Index tip
    dist = np.linalg.norm(np.array([x2 - x1, y2 - y1]))
    return dist < threshold


def detect_gesture(landmarks):
    """
    Detects simple gestures based on finger positions.
    Returns "ONE", "TWO", "THREE", "FOUR", "FIVE" or None.
    """
    finger_tips = [8, 12, 16, 20]  # index, middle, ring, pinky tips
    finger_states = []

    for tip in finger_tips:
        if landmarks[tip][1] < landmarks[tip - 2][1]:  # finger extended
            finger_states.append(1)
        else:
            finger_states.append(0)

    total_fingers = sum(finger_states)

    if total_fingers == 1:
        return "ONE"
    elif total_fingers == 2:
        return "TWO"
    elif total_fingers == 3:
        return "THREE"
    elif total_fingers == 4:
        return "FOUR"
    elif total_fingers == 5:
        return "FIVE"
    else:
        return None
