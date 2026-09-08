import importlib
import sys
import unittest
from unittest.mock import patch

from src.detection.face_detector import extract_dominant_emotion


class FaceDetectorTest(unittest.TestCase):
    def test_extracts_emotion_from_list_result(self):
        result = [{"dominant_emotion": "happy"}]

        self.assertEqual(extract_dominant_emotion(result), "happy")

    def test_extracts_emotion_from_dict_result(self):
        result = {"dominant_emotion": "neutral"}

        self.assertEqual(extract_dominant_emotion(result), "neutral")

    def test_returns_none_when_result_is_empty(self):
        self.assertIsNone(extract_dominant_emotion([]))

    def test_returns_none_when_emotion_is_not_a_string(self):
        result = [{"dominant_emotion": 12}]

        self.assertIsNone(extract_dominant_emotion(result))

    def test_module_import_does_not_import_deepface(self):
        original_import = __import__

        def fail_on_deepface_import(name, *args, **kwargs):
            if name == "deepface":
                raise AssertionError("face detector module import should be lightweight")

            return original_import(name, *args, **kwargs)

        sys.modules.pop("src.detection.face_detector", None)

        try:
            with patch("builtins.__import__", side_effect=fail_on_deepface_import):
                importlib.import_module("src.detection.face_detector")
        finally:
            importlib.import_module("src.detection.face_detector")


if __name__ == "__main__":
    unittest.main()
