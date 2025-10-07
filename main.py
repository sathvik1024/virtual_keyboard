from utils.hand_tracking import detect_hand_landmarks
from ui.keyboard import create_keyboard_buttons, draw_keyboard, erase_button, submit_button
from ui.platform import draw_platform_buttons, detect_platform_selection
from utils.search import perform_search
from utils.enhancements import autocorrect_and_predict, translate_text, custom_gestures
import cv2
import time

# ------------------ Global Variables ------------------
typed_text = ""
selected_platform = "YouTube"
last_gesture_time = 0
gesture_buffer = []
lang_code = "en"
gesture_enabled = False

tap_active = False  # track press state

buttons = create_keyboard_buttons()

# Capture video
cap = cv2.VideoCapture(0)
cv2.namedWindow("Gesture Keyboard Search", cv2.WINDOW_NORMAL)
cv2.resizeWindow("Gesture Keyboard Search", 1000, 800)

while True:
    success, img = cap.read()
    if not success:
        break

    img = cv2.flip(img, 1)
    h, w, _ = img.shape

    # Detect hand + raw tap + gestures
    landmark_list, index_finger, raw_tap, gesture = detect_hand_landmarks(img, w, h)

    # ------------------ Tap Handling (press + release) ------------------
    tap = False
    if raw_tap and not tap_active:
        tap_active = True  # pressed
    elif not raw_tap and tap_active:
        tap = True         # full click event
        tap_active = False

    # Draw platform buttons
    draw_platform_buttons(img, selected_platform)
    if tap:
        selected_platform = detect_platform_selection(index_finger, selected_platform)

    # Draw keyboard
    draw_keyboard(img, buttons)

    # Keyboard typing
    if tap:
        for btn in buttons:
            if btn.is_hover(*index_finger):
                typed_text += btn.text
                # Highlight tapped key
                cv2.rectangle(img, (btn.rect[0], btn.rect[1]),
                              (btn.rect[0] + btn.rect[2], btn.rect[1] + btn.rect[3]),
                              (0, 255, 255), cv2.FILLED)
                cv2.putText(img, btn.text, (btn.rect[0] + 10, btn.rect[1] + 40),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)

    # ------------------ Gesture Handling ------------------
    if gesture_enabled:
        if gesture:
            gesture_buffer.append(gesture)
            if len(gesture_buffer) > 3:
                gesture_buffer.pop(0)

            if len(set(gesture_buffer)) == 1 and (time.time() - last_gesture_time > 2):
                typed_text += custom_gestures[gesture] + " "
                last_gesture_time = time.time()
        else:
            gesture_buffer.clear()

    # Draw erase & submit buttons
    erase_button.draw(img)
    submit_button.draw(img)

    # ------------------ OUTPUT DISPLAY ------------------
    y_base = 420
    line_gap = 40

    cv2.putText(img, f"Typed: {typed_text}", (50, y_base),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
    cv2.putText(img, f"Platform: {selected_platform}", (50, y_base + line_gap),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 165, 255), 2)

    if typed_text.strip():
        words = typed_text.strip().split()
        corrected, predictions = autocorrect_and_predict(words[-1])

        cv2.putText(img, f"Suggestion: {corrected}", (50, y_base + 2 * line_gap),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
        if predictions:
            cv2.putText(img, f"Predictions: {', '.join(predictions[:3])}", (50, y_base + 3 * line_gap),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 0), 2)

    translated_output = translate_text(typed_text, lang_code)
    cv2.putText(img, f"Translated ({lang_code}): {translated_output}", (50, y_base + 4 * line_gap),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (200, 0, 200), 2)

    # Show Gesture Mode status
    status_text = f"Gesture Mode: {'ON' if gesture_enabled else 'OFF'}"
    cv2.putText(img, status_text, (50, 60),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)

    # Tap indicator
    if raw_tap:
        cv2.circle(img, index_finger, 15, (0, 255, 0), cv2.FILLED)

    # Erase functionality
    if tap and erase_button.is_hover(*index_finger):
        typed_text = typed_text[:-1]

    # Submit functionality
    if tap and submit_button.is_hover(*index_finger):
        final_text = translate_text(typed_text, lang_code)
        perform_search(selected_platform, final_text)
        typed_text = ""

    # Show window
    cv2.imshow("Gesture Keyboard Search", img)

    # Keyboard shortcuts
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break
    elif key == ord('h'):
        lang_code = "hi"
    elif key == ord('t'):
        lang_code = "te"
    elif key == ord('e'):
        lang_code = "en"
    elif key == ord('g'):  # Toggle gesture mode
        gesture_enabled = not gesture_enabled
        print(f"Gesture Mode: {'ON' if gesture_enabled else 'OFF'}")

cap.release()
cv2.destroyAllWindows()
