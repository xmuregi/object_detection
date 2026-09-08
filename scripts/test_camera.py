import argparse
import grp
import os
from pathlib import Path

import cv2

from src.camera.webcam import candidate_camera_sources, get_video_device_names, open_camera


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Smoke-test OpenCV camera access.")
    parser.add_argument("--index", type=int, default=0, help="OpenCV camera index.")
    parser.add_argument(
        "--device",
        type=Path,
        help="Camera device path, such as /dev/video0. Overrides --index.",
    )
    parser.add_argument(
        "--frames",
        type=int,
        default=10,
        help="Number of frames to read before exiting.",
    )
    parser.add_argument(
        "--show",
        action="store_true",
        help="Open a preview window while reading frames.",
    )
    return parser.parse_args()


def get_group_names() -> list[str]:
    group_names: list[str] = []

    for group_id in os.getgroups():
        try:
            group_names.append(grp.getgrgid(group_id).gr_name)
        except KeyError:
            group_names.append(str(group_id))

    return sorted(group_names)


def print_device_permissions(device: Path) -> None:
    if not device.exists():
        print(f"{device}: does not exist")
        return

    stat = device.stat()
    owner = grp.getgrgid(stat.st_gid).gr_name
    readable = os.access(device, os.R_OK)
    writable = os.access(device, os.W_OK)
    print(f"{device}: group={owner} readable={readable} writable={writable}")


def main() -> int:
    args = parse_args()
    app_settings = argparse.Namespace(
        camera_device=str(args.device) if args.device else None,
        camera_index=args.index,
    )
    sources = candidate_camera_sources(app_settings)
    camera = open_camera(sources)

    try:
        device_names = get_video_device_names()
        print(f"Visible video devices: {', '.join(device_names) or 'none'}")
        print(f"User groups: {', '.join(get_group_names())}")

        for device_name in device_names:
            print_device_permissions(Path(device_name))

        print(f"Trying camera sources: {sources}")

        if not camera.isOpened():
            print("FAILED: camera did not open")
            return 1

        print("OPENED: camera is available")

        for frame_number in range(1, args.frames + 1):
            ok, frame = camera.read()

            if not ok:
                print(f"FAILED: could not read frame {frame_number}")
                return 1

            height, width = frame.shape[:2]
            print(f"frame {frame_number}: {width}x{height}")

            if args.show:
                cv2.imshow("Camera Smoke Test", frame)

                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break

        print("OK: camera opened and frames were read")
        return 0
    finally:
        camera.release()

        if args.show:
            cv2.destroyAllWindows()


if __name__ == "__main__":
    raise SystemExit(main())
