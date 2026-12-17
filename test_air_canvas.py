import unittest
from unittest.mock import patch

import numpy as np

import air_canvas as app


class CanvasTests(unittest.TestCase):
    def test_strokes_selection_and_tracking_loss(self):
        canvas = app.Canvas()

        def move(tip):
            canvas.render(np.zeros((480, 640, 3), np.uint8), [tip] * 21 if tip else [])

        move((50, 200))
        move((150, 200))
        move(None)
        move((350, 200))
        self.assertEqual(tuple(canvas.ink[200, 100]), (255, 0, 0))
        self.assertFalse(canvas.ink[200, 250].any())
        for i in range(1, 5):
            move((70 + i * 120, 30))
            self.assertEqual(canvas.color, app.TOOLS[i][1])
            self.assertIsNone(canvas.previous)
        move((70, 30))
        self.assertFalse(canvas.ink.any())

    def test_small_frame(self):
        canvas = app.Canvas()
        canvas.render(np.zeros((240, 320, 3), np.uint8), [(275, 15)] * 21)
        self.assertEqual(canvas.color, (0, 255, 255))

    @patch.object(app.cv2, "destroyAllWindows")
    @patch.object(app.cv2, "waitKey", return_value=ord("q"))
    @patch.object(app.cv2, "imshow")
    @patch.object(app.cv2, "VideoCapture")
    def test_real_detector_with_blank_frame(self, capture, show, wait, destroy):
        camera = capture.return_value
        camera.read.return_value = True, np.zeros((480, 640, 3), np.uint8)
        app.run(0)
        show.assert_called_once()
        camera.release.assert_called_once()
        destroy.assert_called_once()

    @patch.object(app, "create_detector")
    @patch.object(app.cv2, "destroyAllWindows")
    @patch.object(app.cv2, "VideoCapture")
    def test_camera_failure(self, capture, destroy, detector):
        camera = capture.return_value
        camera.read.return_value = False, None
        with self.assertRaisesRegex(RuntimeError, "Cannot read"):
            app.run(0)
        camera.release.assert_called_once()
        destroy.assert_called_once()
        detector.return_value.__exit__.assert_called_once()
