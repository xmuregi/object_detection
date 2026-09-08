from abc import ABC, abstractmethod
from typing import Any, cast
import numpy as np
import cv2

try:
    from src.config import settings
except ModuleNotFoundError:
    from config import settings

Point = tuple[int, int]
FaceBox = tuple[Point, Point]
EmotionAnalysis = dict[str, Any] | list[dict[str, Any]]


def extract_dominant_emotion(result: EmotionAnalysis) -> str | None:
    analysis = result[0] if isinstance(result, list) and result else result

    if not isinstance(analysis, dict):
        return None

    emotion = analysis.get("dominant_emotion")

    if not isinstance(emotion, str):
        return None

    return emotion

class IFaceDetector(ABC):
    """Detects faces from frames"""
    @abstractmethod
    def detect_face(self, frame: np.ndarray) -> list[FaceBox] | None:
        pass

    @abstractmethod
    def detect_emotion(self, frame:np.ndarray)-> str | None:
        pass

    

class HaarCascadeFaceDetector(IFaceDetector):
    """Uses HaarCascades to detect faces in frames"""
    
    face_cascade = cv2.CascadeClassifier(str(settings.face_cascade_path))

    def detect_face(self, frame: np.ndarray) -> list[FaceBox] | None:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(120, 120))
        coordinates: list[FaceBox] = []

        for (x,y,w,h) in faces:
            coordinates.append(((x, y), (x + w, y + h)))

        return coordinates
    
    def detect_emotion(self, frame:np.ndarray)-> str | None:
        pass

class DeepFaceDetector(IFaceDetector):
    """Uses Deep Face library for face detection"""

    def __init__(self, _detector_backend: str="opencv"):
        self.detector_backend = _detector_backend

    def detect_face(self, frame: np.ndarray) -> list[FaceBox] | None:
        from deepface import DeepFace

        faces = cast(
            list[dict[str, Any]],
            DeepFace.extract_faces(
                img_path=frame,
                detector_backend=self.detector_backend,
                enforce_detection=False,
                align=False
            )
        )
        coordinates: list[FaceBox] = []

        for face in faces:
            area: dict[str, int] = cast(dict[str, int], face["facial_area"])

            x: int = area["x"]
            y: int = area["y"]
            w: int = area["w"]
            h: int = area["h"]
            top_left: Point = (x, y)
            bottom_right: Point = (x + w, y + h)

            coordinates.append((top_left, bottom_right))

        return coordinates
    
    def detect_emotion(self, frame:np.ndarray)-> str | None:
        from deepface import DeepFace

        result = cast(
            EmotionAnalysis,
            DeepFace.analyze(
                img_path=frame,
                actions=["emotion"],
                detector_backend="retinaface",
                enforce_detection=False
            )
        )
        return extract_dominant_emotion(result)
    
