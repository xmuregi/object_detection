from glob import glob

import cv2


DEFAULT_CAMERA_WIDTH = 640
DEFAULT_CAMERA_HEIGHT = 480


def get_video_device_names() -> list[str]:
    return sorted(glob("/dev/video*"))


def format_camera_open_error(camera_index: int, device_names: list[str]) -> str:
    message = f"Error: Could not open camera index {camera_index}."

    if device_names:
        return (
            f"{message} Available camera devices: {', '.join(device_names)}. "
            "If the expected device is listed, check whether another app is using "
            "the camera and whether your user is in the video group."
        )

    return (
        f"{message} No /dev/video* devices are visible. "
        "Check that a webcam is connected and available to this environment."
    )


def candidate_camera_sources(app_settings) -> list[int | str]:
    if app_settings.camera_device:
        return [app_settings.camera_device, app_settings.camera_index]

    return [app_settings.camera_index, f"/dev/video{app_settings.camera_index}"]


def _candidate_backends() -> list[tuple[str, int | None]]:
    return [
        ("default", None),
        ("v4l2", cv2.CAP_V4L2),
    ]


def _configure_camera(cam) -> None:
    cam.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
    cam.set(cv2.CAP_PROP_FRAME_WIDTH, DEFAULT_CAMERA_WIDTH)
    cam.set(cv2.CAP_PROP_FRAME_HEIGHT, DEFAULT_CAMERA_HEIGHT)


def open_camera(sources: list[int | str]):
    for source in sources:
        for _backend_name, backend in _candidate_backends():
            cam = cv2.VideoCapture(source) if backend is None else cv2.VideoCapture(source, backend)
            _configure_camera(cam)

            if cam.isOpened():
                return cam

            cam.release()

    return cv2.VideoCapture()


def is_window_open(window_name: str) -> bool:
    return cv2.getWindowProperty(window_name, cv2.WND_PROP_VISIBLE) >= 1
