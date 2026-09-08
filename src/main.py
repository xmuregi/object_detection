from threading import Lock, Thread
from time import monotonic
from typing import Callable

import cv2
import numpy as np

try:
    from src.camera.webcam import (
        candidate_camera_sources,
        format_camera_open_error,
        get_video_device_names,
        is_window_open,
        open_camera,
    )
    from src.config import settings
except ModuleNotFoundError:
    from camera.webcam import (
        candidate_camera_sources,
        format_camera_open_error,
        get_video_device_names,
        is_window_open,
        open_camera,
    )
    from config import settings

ANALYZING_LABEL = "Analyzing..."
FACE_DETECTION_WINDOW = "Face Detection"


def crop_face(frame: np.ndarray, face) -> np.ndarray:
    (x1, y1), (x2, y2) = face
    height, width = frame.shape[:2]
    left = max(0, x1)
    top = max(0, y1)
    right = min(width, x2)
    bottom = min(height, y2)
    return frame[top:bottom, left:right]


class EmotionAnalysisWorker:
    def __init__(
        self,
        interval_seconds: float,
        detector_factory,
        thread_class: Callable[..., Thread] = Thread,
    ):
        self.interval_seconds = interval_seconds
        self.detector_factory = detector_factory
        self.detector = None
        self.thread_class = thread_class
        self.emotion = "Unknown"
        self.analyzing = False
        self.last_started_at: float | None = None
        self.lock = Lock()

    def label(self) -> str:
        with self.lock:
            if self.analyzing:
                return ANALYZING_LABEL

            return self.emotion

    def start_if_due(self, frame: np.ndarray, now: float) -> None:
        with self.lock:
            if self.analyzing:
                return

            if (
                self.last_started_at is not None
                and now - self.last_started_at < self.interval_seconds
            ):
                return

            self.analyzing = True
            self.last_started_at = now

        frame_for_analysis = frame.copy()
        thread = self.thread_class(
            target=lambda: self._analyze(frame_for_analysis),
            daemon=True,
        )
        thread.start()

    def _analyze(self, frame: np.ndarray) -> None:
        try:
            if self.detector is None:
                self.detector = self.detector_factory()

            emotion = self.detector.detect_emotion(frame=frame) or "Unknown"
        except Exception as error:
            print(f"Emotion analysis failed: {error}")
            emotion = "Unknown"

        with self.lock:
            self.emotion = emotion
            self.analyzing = False


def create_face_detector():
    try:
        from src.detection.face_detector import HaarCascadeFaceDetector
    except ModuleNotFoundError:
        from detection.face_detector import HaarCascadeFaceDetector

    return HaarCascadeFaceDetector()


def create_emotion_detector():
    try:
        from src.detection.face_detector import DeepFaceDetector
    except ModuleNotFoundError:
        from detection.face_detector import DeepFaceDetector

    return DeepFaceDetector()


def create_emotion_worker() -> EmotionAnalysisWorker:
    return EmotionAnalysisWorker(
        settings.emotion_interval_seconds,
        create_emotion_detector,
    )


def process_frame(
    frame: np.ndarray,
    face_detector,
    emotion_worker: EmotionAnalysisWorker,
    now: float | None = None,
) -> np.ndarray:
    faces = face_detector.detect_face(frame=frame)
    analysis_time = monotonic() if now is None else now

    if not faces:
        return frame

    for face in faces:
        cv2.rectangle(frame, *face, (0, 255, 0), 2)
        x: int = face[0][0]
        y: int = face[0][1]

        emotion_worker.start_if_due(crop_face(frame, face), analysis_time)

        cv2.putText(
            frame,
            emotion_worker.label(),
            (x, y - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2,
        )

    return frame


def should_show_window() -> bool:
    return settings.display_mode == "window"


def main():
    cam = open_camera(candidate_camera_sources(settings))
    show_window = should_show_window()

    try:
        if not cam.isOpened():
            print(format_camera_open_error(settings.camera_index, get_video_device_names()))
            return

        face_detector = create_face_detector()
        emotion_worker = create_emotion_worker()

        if not show_window:
            print("Display mode is 'none'; processing camera frames without opening a window.")

        while True:
            ret, frame = cam.read()

            if not ret:
                print("Error: Could not read frame.")
                break

            frame = process_frame(frame, face_detector, emotion_worker)

            if not show_window:
                continue

            cv2.imshow(FACE_DETECTION_WINDOW, frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

            if not is_window_open(FACE_DETECTION_WINDOW):
                break
    except KeyboardInterrupt:
        print("Interrupted. Closing camera and windows.")
    finally:
        cam.release()

        if show_window:
            cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
