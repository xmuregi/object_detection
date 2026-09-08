# Camera Module Refactor Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Move local webcam capture and preview concerns out of `src/main.py` so backend frame processing is reusable for future websocket-provided frames.

**Architecture:** `src/main.py` becomes the backend-style frame processor and emotion worker home. `src/camera/webcam.py` owns camera opening, device diagnostics, and capture fallback. `src/run_webcam_demo.py` owns the local OpenCV preview loop for manual testing.

**Tech Stack:** Python, OpenCV, unittest.

---

### Task 1: Extract Camera Capture

**Files:**
- Create: `src/camera/__init__.py`
- Create: `src/camera/webcam.py`
- Modify: `tests/test_main.py` and create `tests/test_webcam.py`

- [ ] Move camera source/backend/open/error helpers from `src/main.py` into `src/camera/webcam.py`.
- [ ] Move the corresponding tests from `tests/test_main.py` into `tests/test_webcam.py`.
- [ ] Run `venv/bin/python -m unittest tests.test_webcam tests.test_main`.

### Task 2: Backend Frame Processor

**Files:**
- Modify: `src/main.py`
- Modify: `tests/test_main.py`

- [ ] Replace the webcam loop in `main.py` with `process_frame(frame, face_detector, emotion_worker, now=None)`.
- [ ] Keep emotion worker and detector factories in `main.py` for now.
- [ ] Update tests to cover frame processing instead of webcam behavior.

### Task 3: Local Webcam Demo Runner

**Files:**
- Create: `src/run_webcam_demo.py`
- Modify: `README.md`, `docs/runtime-notes.md`

- [ ] Add a local demo runner that opens the webcam, calls `process_frame`, displays the OpenCV window, and cleans up resources.
- [ ] Update docs to run `python src/run_webcam_demo.py` for webcam testing.
- [ ] Run full unittest discovery and py_compile.
