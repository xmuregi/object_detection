import os
from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_FACE_CASCADE_PATH = "public/haar/haarcascade_frontalface_default.xml"
DEFAULT_CAMERA_INDEX = 0
DEFAULT_DISPLAY_MODE = "window"
DEFAULT_EMOTION_INTERVAL_SECONDS = 10.0
VALID_DISPLAY_MODES = {"window", "none"}


def load_env_file(env_path: Path = PROJECT_ROOT / ".env") -> None:
    if not env_path.exists():
        return

    for line in env_path.read_text().splitlines():
        line = line.strip()

        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


def resolve_project_path(path_value: str) -> Path:
    path = Path(path_value)

    if path.is_absolute():
        return path

    return PROJECT_ROOT / path


def parse_int(value: str | None, default: int) -> int:
    if value is None:
        return default

    try:
        return int(value)
    except ValueError:
        return default


def parse_float(value: str | None, default: float) -> float:
    if value is None:
        return default

    try:
        parsed_value = float(value)
    except ValueError:
        return default

    if parsed_value <= 0:
        return default

    return parsed_value


def parse_display_mode(value: str | None) -> str:
    if value is None:
        return DEFAULT_DISPLAY_MODE

    display_mode = value.strip().lower()

    if display_mode in VALID_DISPLAY_MODES:
        return display_mode

    return DEFAULT_DISPLAY_MODE


@dataclass(frozen=True)
class Settings:
    face_cascade_path: Path
    camera_device: str | None
    camera_index: int
    display_mode: str
    emotion_interval_seconds: float

    @classmethod
    def from_env(cls, load_dotenv: bool = True) -> "Settings":
        if load_dotenv:
            load_env_file()

        return cls(
            face_cascade_path=resolve_project_path(
                os.getenv("FACE_CASCADE_PATH", DEFAULT_FACE_CASCADE_PATH)
            ),
            camera_device=os.getenv("CAMERA_DEVICE") or None,
            camera_index=parse_int(os.getenv("CAMERA_INDEX"), DEFAULT_CAMERA_INDEX),
            display_mode=parse_display_mode(os.getenv("DISPLAY_MODE")),
            emotion_interval_seconds=parse_float(
                os.getenv("EMOTION_INTERVAL_SECONDS"),
                DEFAULT_EMOTION_INTERVAL_SECONDS,
            ),
        )


settings = Settings.from_env()
