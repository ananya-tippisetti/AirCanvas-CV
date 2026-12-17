"""Draw on a mirrored webcam feed using MediaPipe hand landmarks."""

import argparse
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

MODEL = Path(__file__).resolve().with_name("hand_landmarker.task")
WINDOW = "Air Canvas - OpenCV"
TOOLS = (
    ("CLEAR ALL", (0, 0, 0)),
    ("BLUE", (255, 0, 0)),
    ("GREEN", (0, 255, 0)),
    ("RED", (0, 0, 255)),
    ("YELLOW", (0, 255, 255)),
)


def create_detector():
    if not MODEL.is_file():
        raise FileNotFoundError(f"Restore the model at {MODEL} (see README.md)")
    options = vision.HandLandmarkerOptions(
        base_options=python.BaseOptions(model_asset_buffer=MODEL.read_bytes()),
        num_hands=1,
        min_hand_detection_confidence=0.7,
        min_hand_presence_confidence=0.7,
        min_tracking_confidence=0.7,
    )
    return vision.HandLandmarker.create_from_options(options)


class Canvas:
    def __init__(self):
        self.color = TOOLS[1][1]
        self.ink = None
        self.previous = None

    def render(self, frame, points):
        h, w = frame.shape[:2]
        if self.ink is None or self.ink.shape != frame.shape:
            self.ink = np.zeros_like(frame)
            self.previous = None

        scale = min(w / 640, h / 480)
        top, bottom = round(10 * scale), round(60 * scale)
        boundary = 70 * scale
        buttons = []
        for i, (label, color) in enumerate(TOOLS):
            left = round((20 + i * 120) * w / 640)
            right = round((120 + i * 120) * w / 640)
            buttons.append((left, right))
            cv2.rectangle(frame, (left, top), (right, bottom), color, -1)
            font = cv2.FONT_HERSHEY_SIMPLEX
            size = 0.5 * scale
            thickness = max(1, round(1.5 * scale))
            (tw, th), _ = cv2.getTextSize(label, font, size, thickness)
            origin = ((left + right - tw) // 2, (top + bottom + th) // 2)
            text_color = (255, 255, 255) if i < 2 else (0, 0, 0)
            cv2.putText(frame, label, origin, font, size, text_color, thickness)

        for point in points:
            cv2.circle(frame, point, 2, (0, 255, 0), -1)

        if points and points[8][1] > boundary:
            tip = points[8]
            if self.previous is not None:
                cv2.line(self.ink, self.previous, tip, self.color, 4)
            self.previous = tip
            cv2.circle(frame, tip, 8, self.color, -1)
        else:
            self.previous = None
            if points and abs(points[8][1] - points[12][1]) < 30 * scale:
                for i, (left, right) in enumerate(buttons):
                    if left <= points[8][0] <= right:
                        if i == 0:
                            self.ink.fill(0)
                        else:
                            self.color = TOOLS[i][1]
                        break

        # Every pen color has at least one nonzero channel.
        cv2.copyTo(self.ink, cv2.cvtColor(self.ink, cv2.COLOR_BGR2GRAY), frame)


def run(camera):
    canvas = Canvas()
    with create_detector() as detector:
        cap = cv2.VideoCapture(camera)
        try:
            if not cap.isOpened():
                raise RuntimeError(f"Cannot open camera {camera}. Check permissions or --camera.")
            while True:
                ok, frame = cap.read()
                if not ok or frame is None or not frame.size:
                    raise RuntimeError(f"Cannot read from camera {camera}.")
                frame = cv2.flip(frame, 1)
                h, w = frame.shape[:2]
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                result = detector.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb))
                hand = result.hand_landmarks[0] if result.hand_landmarks else []
                canvas.render(frame, [(int(p.x * w), int(p.y * h)) for p in hand])
                cv2.imshow(WINDOW, frame)
                if cv2.waitKey(1) & 0xFF in (ord("q"), 27):
                    break
                if cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) == 0:
                    break
        finally:
            cap.release()
            cv2.destroyAllWindows()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--camera", type=int, default=0, help="webcam index (default 0)")
    args = parser.parse_args()
    try:
        run(args.camera)
    except (OSError, RuntimeError, ValueError, cv2.error) as error:
        parser.exit(1, f"Air Canvas: {error}\n")
