# FaceID

FaceID is a small learning project for webcam-based face authentication.

The first version keeps the flow simple:

```text
Open webcam
Detect face
Compare with stored face
Access Granted / Access Denied
```

## Version 1 Goal

Build a local app that can recognize registered users from a webcam frame.

V1 includes:

* webcam input
* face detection
* face embedding comparison
* registered-user enrollment
* access granted or denied result

## Project Docs

* [Project scope](docs/scope.md)
* [System architecture](docs/architecture.md)
* [Runtime notes](docs/runtime-notes.md)

## Run Locally

Create a local `.env` file from the example:

```bash
cp .env.example .env
```

Run the webcam face detector:

```bash
venv/bin/python src/main.py
```

Press `q` or close the camera window to stop the app. The app releases the
camera and destroys OpenCV windows during shutdown, including when interrupted
with `Ctrl+C`.

If OpenCV cannot open camera index `0`, check which video devices are visible:

```bash
ls /dev/video*
```

Then set `CAMERA_INDEX` in `.env` to the matching index. For example, `/dev/video2`
usually means:

```bash
CAMERA_INDEX=2
```

If the camera opens but OpenCV crashes with a Qt platform plugin error on Wayland,
run without opening an OpenCV window:

```bash
DISPLAY_MODE=none venv/bin/python src/main.py
```

You can also put this in `.env`:

```bash
DISPLAY_MODE=none
```

To try the GUI window on a Wayland desktop through XWayland:

```bash
QT_QPA_PLATFORM=xcb venv/bin/python src/main.py
```

## Planned Structure

```text
src/
├── main.py
├── camera/
├── detection/
├── recognition/
├── enrollment/
├── data/
├── config/
└── utils/
```

## Status

The project is currently in the planning stage. The scope and architecture are documented, and implementation will start with the simple webcam FaceID flow.

## Privacy

Face data is sensitive. Registered-user images and embeddings should stay local, stay out of source control, and only be created with permission.
