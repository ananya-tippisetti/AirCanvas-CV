# AirCanvas-CV

Draw over a mirrored webcam feed with your index finger. MediaPipe tracks one hand, and OpenCV overlays your strokes and a four-color toolbar. Frames are processed locally. Closing the app discards the drawing.

## Quick start

Use a desktop with a webcam, camera access, and a graphical display. The development environment used 64-bit Python 3.14 on Windows. Other platforms require compatible wheels for the pinned packages.

```sh
git clone https://github.com/ananya-tippisetti/AirCanvas-CV.git
cd AirCanvas-CV
python -m venv .venv
```

Activate the environment with `.\.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` on macOS and Linux. Use `python3` to create it if needed.

```sh
python -m pip install -r requirements.txt
python air_canvas.py
```

The model is included. No separate download or API key is required.

## Controls

| Action | Gesture or key |
| --- | --- |
| Draw | Move your index fingertip below the toolbar. Blue is selected initially. |
| Change color | Hold your index and middle fingertips at about the same height near the top. Place the index fingertip over blue, green, red, or yellow. |
| Clear | Use the same two-finger gesture over **CLEAR ALL**. |
| Start a separate stroke | Move your hand out of view, then bring it back. Entering the toolbar also ends a stroke. |
| Quit | Focus the preview and press **Q** (lowercase) or **Esc**. |

## Troubleshooting

- If the camera fails to open, close other camera apps, check camera permissions, or try `python air_canvas.py --camera 1`.
- For missing GUI support, recreate the environment using the requirements file. Install only `opencv-contrib-python` because OpenCV packages share the same `cv2` module.
- Keep `hand_landmarker.task` beside `air_canvas.py`. Restore it with `git restore hand_landmarker.task` if missing.

## Testing

Run `python -m unittest -v` from the project directory. Tests cover gestures, stroke separation, toolbar scaling, camera failure and cleanup. A blank frame passes through the bundled detector with the webcam and display mocked.

For a live check, draw in each color, move out of frame and return, then clear the drawing and quit. Confirm the camera is released.

## Model attribution

The unmodified [MediaPipe Hand Landmarker (full)](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker/index) bundle from Google is distributed under the [Apache License 2.0](MODEL-LICENSE.txt). See the [model card](https://huggingface.co/litert-community/MediaPipe-HandLandmarker-Full) and [original float16 v1 download](https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task).

SHA-256 of `hand_landmarker.task` is `fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1`.

The model license applies to the bundled model. No separate license is granted here for the application code.
