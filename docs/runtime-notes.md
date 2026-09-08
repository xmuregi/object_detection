# Runtime Notes

This document captures the runtime fixes and guardrails added while getting the
local webcam detector running on Pop!_OS.

## Configuration

The app reads local runtime settings from `.env`.

Supported values:

```bash
FACE_CASCADE_PATH=public/haar/haarcascade_frontalface_default.xml
CAMERA_DEVICE=
CAMERA_INDEX=0
DISPLAY_MODE=window
EMOTION_INTERVAL_SECONDS=10.0
```

`CAMERA_DEVICE` can select a concrete device path such as `/dev/video0`. When it
is set, the app tries that path before falling back to `CAMERA_INDEX`.

`CAMERA_INDEX` selects the OpenCV camera index. If the default camera does not
open, check visible devices:

```bash
ls /dev/video*
```

Then set `CAMERA_INDEX` to the matching index. For example, `/dev/video2`
usually maps to:

```bash
CAMERA_INDEX=2
```

If opening by device path works better than opening by index, set:

```bash
CAMERA_DEVICE=/dev/video0
```

Some webcams expose multiple `/dev/video*` nodes for one physical camera. Use
the node that lists real capture formats such as `MJPG` or `YUYV`:

```bash
v4l2-ctl --device=/dev/video0 --list-formats-ext
v4l2-ctl --device=/dev/video1 --list-formats-ext
```

If a valid capture device is listed but OpenCV still cannot open it, check
whether another app owns the camera:

```bash
fuser -v /dev/video0 /dev/video1
```

Also confirm that your user can access video devices:

```bash
ls -l /dev/video0 /dev/video1
groups
```

If your user is not in the `video` group, add it and then log out and back in:

```bash
sudo usermod -aG video "$USER"
```

`DISPLAY_MODE` controls whether the app opens an OpenCV preview window.

Valid values:

* `window` - show the `Face Detection` OpenCV window
* `none` - process frames without opening a window

`EMOTION_INTERVAL_SECONDS` controls how often DeepFace emotion analysis runs.
Face boxes are still detected every frame, but emotion analysis is throttled and
uses a cropped face image so the preview stays responsive.

`src/main.py` is still the local webcam entry point for now. Its frame
processing is kept in `process_frame(...)` so it can be reused by a future
websocket handler when the project shifts toward backend functionality.

Live face boxes use the Haar cascade detector so the preview loop avoids
DeepFace work. Emotion analysis runs in a background thread and lazily loads the
DeepFace detector only inside that worker. The video loop never waits for
DeepFace emotion analysis to finish; while analysis is active, the overlay shows
`Analyzing...`. The next analysis starts only after the previous analysis has
finished and the configured interval has elapsed.

## Wayland and Qt

On Pop!_OS / Wayland, OpenCV's Qt window backend may fail with a platform plugin
error. If the app can use the camera but crashes when opening the preview window,
run without the window:

```bash
DISPLAY_MODE=none venv/bin/python src/main.py
```

To try the preview window through XWayland:

```bash
QT_QPA_PLATFORM=xcb venv/bin/python src/main.py
```

## Shutdown Guardrails

The app now cleans up camera and window resources during shutdown.

Handled exits:

* pressing `q`
* closing the `Face Detection` window
* camera read failure
* `Ctrl+C`
* early camera-open failure

Cleanup behavior:

* always calls `cam.release()`
* calls `cv2.destroyAllWindows()` when running in `DISPLAY_MODE=window`
* keeps DeepFace/TensorFlow out of the live webcam capture path

One limitation remains: if Qt aborts the Python process with `core dumped`,
Python cannot run cleanup code because the interpreter is terminated by the Qt
backend.

## Tests Added

The project now has `unittest` coverage for:

* camera index config parsing
* display mode config parsing
* camera-open error messages
* avoiding detector import when the camera cannot open
* window-open/window-closed detection
* releasing camera and destroying windows during interruption

Run tests with:

```bash
venv/bin/python -m unittest discover
```
