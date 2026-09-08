import unittest
from unittest.mock import patch

import numpy as np

from src.main import (
    EmotionAnalysisWorker,
    create_face_detector,
    crop_face,
    process_frame,
)


class FakeDetector:
    def __init__(self, faces=None):
        self.faces = [] if faces is None else faces

    def detect_face(self, frame):
        return self.faces


class FakeThread:
    created = []

    def __init__(self, target, daemon):
        self.target = target
        self.daemon = daemon
        self.started = False
        FakeThread.created.append(self)

    def start(self):
        self.started = True


class EmotionDetector:
    def __init__(self, emotion):
        self.emotion = emotion

    def detect_emotion(self, frame):
        return self.emotion


class MainTest(unittest.TestCase):
    def setUp(self):
        FakeThread.created = []

    def test_crop_face_returns_face_region(self):
        frame = np.zeros((10, 20, 3), dtype=np.uint8)

        cropped = crop_face(frame, ((2, 3), (8, 9)))

        self.assertEqual(cropped.shape, (6, 6, 3))

    def test_crop_face_clamps_coordinates_to_frame(self):
        frame = np.zeros((10, 20, 3), dtype=np.uint8)

        cropped = crop_face(frame, ((-5, -3), (25, 15)))

        self.assertEqual(cropped.shape, (10, 20, 3))

    def test_emotion_worker_shows_analyzing_while_thread_is_running(self):
        worker = EmotionAnalysisWorker(
            interval_seconds=10.0,
            detector_factory=lambda: EmotionDetector("happy"),
            thread_class=FakeThread,
        )
        frame = np.zeros((10, 20, 3), dtype=np.uint8)

        worker.start_if_due(frame, now=1.0)

        self.assertEqual(worker.label(), "Analyzing...")
        self.assertEqual(len(FakeThread.created), 1)
        self.assertTrue(FakeThread.created[0].started)

    def test_emotion_worker_updates_label_after_analysis_finishes(self):
        worker = EmotionAnalysisWorker(
            interval_seconds=10.0,
            detector_factory=lambda: EmotionDetector("happy"),
            thread_class=FakeThread,
        )
        frame = np.zeros((10, 20, 3), dtype=np.uint8)

        worker.start_if_due(frame, now=1.0)
        FakeThread.created[0].target()

        self.assertEqual(worker.label(), "happy")

    def test_emotion_worker_does_not_start_overlapping_analysis(self):
        worker = EmotionAnalysisWorker(
            interval_seconds=10.0,
            detector_factory=lambda: EmotionDetector("happy"),
            thread_class=FakeThread,
        )
        frame = np.zeros((10, 20, 3), dtype=np.uint8)

        worker.start_if_due(frame, now=1.0)
        worker.start_if_due(frame, now=20.0)

        self.assertEqual(len(FakeThread.created), 1)

    def test_emotion_worker_waits_for_interval_after_fast_analysis(self):
        worker = EmotionAnalysisWorker(
            interval_seconds=10.0,
            detector_factory=lambda: EmotionDetector("happy"),
            thread_class=FakeThread,
        )
        frame = np.zeros((10, 20, 3), dtype=np.uint8)

        worker.start_if_due(frame, now=1.0)
        FakeThread.created[0].target()
        worker.start_if_due(frame, now=5.0)

        self.assertEqual(len(FakeThread.created), 1)

    def test_emotion_worker_starts_next_analysis_after_interval_and_completion(self):
        worker = EmotionAnalysisWorker(
            interval_seconds=10.0,
            detector_factory=lambda: EmotionDetector("happy"),
            thread_class=FakeThread,
        )
        frame = np.zeros((10, 20, 3), dtype=np.uint8)

        worker.start_if_due(frame, now=1.0)
        FakeThread.created[0].target()
        worker.start_if_due(frame, now=11.0)

        self.assertEqual(len(FakeThread.created), 2)

    def test_emotion_worker_creates_detector_inside_analysis_thread(self):
        factory_calls = []

        def detector_factory():
            factory_calls.append("called")
            return EmotionDetector("happy")

        worker = EmotionAnalysisWorker(
            interval_seconds=10.0,
            detector_factory=detector_factory,
            thread_class=FakeThread,
        )
        frame = np.zeros((10, 20, 3), dtype=np.uint8)

        worker.start_if_due(frame, now=1.0)
        self.assertEqual(factory_calls, [])

        FakeThread.created[0].target()
        self.assertEqual(factory_calls, ["called"])

    def test_create_face_detector_does_not_import_deepface(self):
        original_import = __import__

        def fail_on_deepface_import(name, *args, **kwargs):
            if name == "deepface":
                raise AssertionError("live face detector should not import DeepFace")

            return original_import(name, *args, **kwargs)

        with patch("builtins.__import__", side_effect=fail_on_deepface_import):
            detector = create_face_detector()

        self.assertTrue(hasattr(detector, "detect_face"))

    def test_process_frame_draws_face_and_schedules_emotion_analysis(self):
        frame = np.zeros((20, 20, 3), dtype=np.uint8)
        face_detector = FakeDetector(faces=[((2, 3), (8, 9))])
        worker = EmotionAnalysisWorker(
            interval_seconds=10.0,
            detector_factory=lambda: EmotionDetector("happy"),
            thread_class=FakeThread,
        )

        with (
            patch("src.main.cv2.rectangle") as rectangle,
            patch("src.main.cv2.putText") as put_text,
        ):
            processed_frame = process_frame(frame, face_detector, worker, now=1.0)

        self.assertIs(processed_frame, frame)
        rectangle.assert_called_once()
        put_text.assert_called_once()
        self.assertEqual(len(FakeThread.created), 1)


if __name__ == "__main__":
    unittest.main()
