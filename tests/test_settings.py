import os
import unittest
from unittest.mock import patch

from src.config.settings import Settings


class SettingsTest(unittest.TestCase):
    def test_reads_camera_index_from_environment(self):
        with patch.dict(os.environ, {"CAMERA_INDEX": "2"}, clear=True):
            settings = Settings.from_env(load_dotenv=False)

        self.assertEqual(settings.camera_index, 2)

    def test_reads_camera_device_from_environment(self):
        with patch.dict(os.environ, {"CAMERA_DEVICE": "/dev/video0"}, clear=True):
            settings = Settings.from_env(load_dotenv=False)

        self.assertEqual(settings.camera_device, "/dev/video0")

    def test_defaults_camera_index_to_zero_when_environment_value_is_invalid(self):
        with patch.dict(os.environ, {"CAMERA_INDEX": "not-a-number"}, clear=True):
            settings = Settings.from_env(load_dotenv=False)

        self.assertEqual(settings.camera_index, 0)

    def test_reads_emotion_interval_from_environment(self):
        with patch.dict(os.environ, {"EMOTION_INTERVAL_SECONDS": "2.5"}, clear=True):
            settings = Settings.from_env(load_dotenv=False)

        self.assertEqual(settings.emotion_interval_seconds, 2.5)

    def test_defaults_emotion_interval_when_environment_value_is_invalid(self):
        with patch.dict(os.environ, {"EMOTION_INTERVAL_SECONDS": "bad"}, clear=True):
            settings = Settings.from_env(load_dotenv=False)

        self.assertEqual(settings.emotion_interval_seconds, 10.0)

    def test_reads_display_mode_from_environment(self):
        with patch.dict(os.environ, {"DISPLAY_MODE": "none"}, clear=True):
            settings = Settings.from_env(load_dotenv=False)

        self.assertEqual(settings.display_mode, "none")

    def test_defaults_display_mode_to_window_when_environment_value_is_invalid(self):
        with patch.dict(os.environ, {"DISPLAY_MODE": "invalid"}, clear=True):
            settings = Settings.from_env(load_dotenv=False)

        self.assertEqual(settings.display_mode, "window")


if __name__ == "__main__":
    unittest.main()
