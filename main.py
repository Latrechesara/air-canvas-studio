from air_canvas_studio.canvas_manager import CanvasManager
from air_canvas_studio.hand_tracker import HandTracker

import cv2
def main():
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    tracker = HandTracker(detection_con=0.85, tracking_con=0.8)
    manager = CanvasManager(1280, 720)

    xp, yp = 0, 0

    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            break

        frame = cv2.flip(frame, 1)
        frame = tracker.find_hands(frame, draw=False)
        lm_list = tracker.get_position(frame)

        if len(lm_list) != 0:
            x1, y1 = lm_list[8][1:]   # Index Tip
            x2, y2 = lm_list[12][1:]  # Middle Tip

            fingers = tracker.fingers_up()

            # Selection Mode: Index and Middle finger up
            if len(fingers) >= 3 and fingers[1] and fingers[2]:
                xp, yp = 0, 0
                cv2.rectangle(frame, (x1, y1 - 25), (x2, y2 + 25), manager.current_color, cv2.FILLED)
                manager.select_color(x1, y1)

            # Drawing Mode: Only Index finger up
            elif len(fingers) >= 3 and fingers[1] and not fingers[2]:
                thickness = manager.eraser_size if manager.current_color == (0, 0, 0) else manager.brush_size
                cv2.circle(frame, (x1, y1), thickness, manager.current_color, cv2.FILLED)

                if xp == 0 and yp == 0:
                    xp, yp = x1, y1

                cv2.line(manager.canvas, (xp, yp), (x1, y1), manager.current_color, thickness)
                xp, yp = x1, y1

            else:
                xp, yp = 0, 0

        frame = manager.draw_header(frame)
        output_frame = manager.blend(frame)

        cv2.putText(output_frame, "Keys: 'c' Clear | 'q' Quit", (20, 700),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

        cv2.imshow("Air Canvas Studio", output_frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('c'):
            manager.clear()
        elif key == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()