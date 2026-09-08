import unittest
from types import SimpleNamespace
from unittest.mock import patch

from src.camera.webcam import (
    candidate_camera_sources,
    format_camera_open_error,
    is_window_open,
    open_camera,
)


class ConfigurableCamera:
    def __init__(self, opened=True):
        self.opened = opened
        self.properties = []
        self.released = False

    def set(self, prop_id, value):
        self.properties.append((prop_id, value))

    def isOpened(self):
        return self.opened

    def release(self):
        self.released = True


class WebcamTest(unittest.TestCase):
    def test_detects_closed_window(self):
        with patch("src.camera.webcam.cv2.getWindowProperty", return_value=0):
            self.assertFalse(is_window_open("Face Detection"))

    def test_detects_open_window(self):
        with patch("src.camera.webcam.cv2.getWindowProperty", return_value=1):
            self.assertTrue(is_window_open("Face Detection"))

    def test_camera_error_mentions_missing_video_devices(self):
        message = format_camera_open_error(camera_index=0, device_names=[])

        self.assertIn("Could not open camera index 0", message)
        self.assertIn("No /dev/video* devices are visible", message)

    def test_camera_error_lists_available_video_devices(self):
        message = format_camera_open_error(
            camera_index=1,
            device_names=["/dev/video0", "/dev/video2"],
        )

        self.assertIn("Available camera devices: /dev/video0, /dev/video2", message)
        self.assertIn("check whether another app is using the camera", message)

    def test_camera_sources_prefer_device_path_when_configured(self):
        settings = SimpleNamespace(camera_device="/dev/video0", camera_index=0)

        self.assertEqual(candidate_camera_sources(settings), ["/dev/video0", 0])

    def test_camera_sources_fall_back_to_index_and_default_device_path(self):
        settings = SimpleNamespace(camera_device=None, camera_index=0)

        self.assertEqual(candidate_camera_sources(settings), [0, "/dev/video0"])

    def test_open_camera_uses_first_open_source_and_configures_capture_mode(self):
        camera = ConfigurableCamera()

        with (
            patch("src.camera.webcam.cv2.VideoCapture", return_value=camera) as video_capture,
            patch("src.camera.webcam.cv2.VideoWriter_fourcc", return_value=1196444237),
        ):
            opened_camera = open_camera(["/dev/video0", 0])

        self.assertIs(opened_camera, camera)
        video_capture.assert_called_once_with("/dev/video0")
        self.assertIn((6, 1196444237), camera.properties)
        self.assertIn((3, 640), camera.properties)
        self.assertIn((4, 480), camera.properties)

    def test_open_camera_releases_failed_candidates_before_fallback(self):
        failed_camera = ConfigurableCamera(opened=False)
        opened_camera = ConfigurableCamera(opened=True)

        with patch(
            "src.camera.webcam.cv2.VideoCapture",
            side_effect=[failed_camera, opened_camera],
        ):
            result = open_camera(["/dev/video0"])

        self.assertTrue(failed_camera.released)
        self.assertIs(result, opened_camera)


if __name__ == "__main__":
    unittest.main()
