#!/usr/bin/env python3
"""
Live webcam feed in the terminal as ASCII art.
Uses asciimatics for display.

Keys: q = quit, r = invert brightness, c = save capture to captures/

If the feed is black/dots, try:
  - Run from Terminal.app (not Cursor) and allow Camera access in Privacy & Security.
  - USE_FFMPEG=1 python webcam_ascii.py  (requires: brew install ffmpeg)
"""

import os
import shutil
import subprocess
import sys
import time

import cv2
import numpy as np
from PIL import Image

# Character ramp: dark → bright (same as reference repo; dot first so black is visible)
ASCII_RAMP = ".:-=+*#%@"
UNICODE_RAMP = ".'`^\",:;Il!i><~+_-?][}{1)(|\\/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"


def get_terminal_size():
    try:
        cols, rows = shutil.get_terminal_size()
        return cols, rows
    except Exception:
        return 80, 40


# --- ASCII conversion (reference style: PIL resize + min/max stretch) ---

def frame_to_ascii_lines_pil(frame_bgr, scale_hw, ramp: str, reverse: bool = False):
    """
    Convert BGR frame to list of ASCII lines using PIL (reference-repo style).
    scale_hw: (height, width) to fit terminal.
    """
    h, w = scale_hw
    frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
    img = Image.fromarray(frame_rgb).resize((w, h)).convert("L")
    arr = np.array(img)
    if reverse:
        ramp = ramp[::-1]
    min_, max_ = arr.min(), arr.max()
    if max_ <= min_:
        # Uniform frame: force some spread so we don't get one character
        arr = np.clip(arr.astype(np.int32) + 80, 0, 255).astype(np.uint8)
        min_, max_ = arr.min(), arr.max()
    n = len(ramp)
    values = np.linspace(min_, max_, n) if max_ > min_ else np.full(n, min_)
    lines = []
    for row in arr:
        line = ""
        for col in row:
            c = 0
            while c < n - 1 and col > values[c]:
                c += 1
            line += ramp[min(c, n - 1)]
        lines.append(line)
    return lines


def frame_to_ascii(gray_frame, width: int, height: int, ramp: str) -> str:
    """Convert raw gray (2D or 1D bytes) to single string for print-based display."""
    if hasattr(gray_frame, "shape") and len(gray_frame.shape) == 2:
        gray = gray_frame
    else:
        gray = np.frombuffer(gray_frame, dtype=np.uint8).reshape(height, width)
    lo, hi = int(gray.min()), int(gray.max())
    if hi > lo:
        gray = ((gray.astype(float) - lo) * (255.0 / (hi - lo))).astype(np.uint8)
    else:
        gray = np.clip(gray.astype(np.int32) + 80, 0, 255).astype(np.uint8)
    n = len(ramp)
    lines = []
    for row in gray:
        line = "".join(ramp[min(int(p * n / 256), n - 1)] for p in row)
        lines.append(line)
    return "\n".join(lines)


# --- OpenCV + asciimatics (reference-repo style) ---

def _run_opencv_asciimatics(cap, ramp: str, reverse: bool, camera_index: int, debug: bool):
    from asciimatics.screen import Screen

    if debug:
        ret, frame = cap.read()
        cap.release()
        if ret and frame is not None:
            path = os.path.join(os.path.dirname(__file__) or ".", "debug_frame.png")
            cv2.imwrite(path, frame)
            print(f"Saved: {path}")
        else:
            print("Could not read a frame.", file=sys.stderr)
        return

    capture_count = [0]  # mutable so closure can update

    def demo(screen):
        nonlocal reverse
        start = time.time()
        frames = 0
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            frame = cv2.flip(frame, 1)  # mirror like reference
            dims = screen.dimensions  # (rows, cols) = (height, width)
            scale_hw = (dims[0], dims[1])
            ascii_lines = frame_to_ascii_lines_pil(frame, scale_hw, ramp, reverse)

            for i, line in enumerate(ascii_lines):
                if i >= dims[0]:
                    break
                for u, ch in enumerate(line):
                    if u < dims[1]:
                        screen.print_at(ch, u, i)

            # Keys (reference style)
            ev = screen.get_key()
            if ev == ord("q"):
                cap.release()
                sys.exit(0)
            if ev == ord("r"):
                reverse = not reverse
            if ev == ord("c"):
                captures_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)) or ".", "captures")
                os.makedirs(captures_dir, exist_ok=True)
                path = os.path.join(captures_dir, f"capture_{capture_count[0]}.txt")
                with open(path, "w") as f:
                    f.write("\n".join(ascii_lines))
                capture_count[0] += 1

            frames += 1
            elapsed = time.time() - start
            fps = int(frames / elapsed) if elapsed > 0 else 0
            screen.print_at(f" {fps} FPS  q=quit r=invert c=capture ", 0, 0)

            screen.refresh()

            if screen.has_resized():
                screen.clear()

            time.sleep(0.0001)

    try:
        Screen.wrapper(demo)
    finally:
        cap.release()
    print("Stopped.")


def run_opencv(width: int, height: int, ramp: str, camera_index: int, debug: bool, reverse: bool = False) -> None:
    """Open camera and run with asciimatics (reference-repo style) or debug."""
    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        print(f"Could not open webcam (index {camera_index}). Try WEBCAM_INDEX=1", file=sys.stderr)
        print("Or: USE_FFMPEG=1 python webcam_ascii.py  (requires ffmpeg)", file=sys.stderr)
        sys.exit(1)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    for _ in range(15):
        cap.read()
        time.sleep(0.02)
    _run_opencv_asciimatics(cap, ramp, reverse=reverse, camera_index=camera_index, debug=debug)


def run_ffmpeg(width: int, height: int, ramp: str, camera_index: int) -> None:
    """Use ffmpeg to capture (avfoundation on macOS)."""
    cmd = [
        "ffmpeg", "-y",
        "-f", "avfoundation",
        "-framerate", "30",
        "-video_size", "640x480",
        "-i", str(camera_index),
        "-vf", f"scale={width}:{height},format=gray",
        "-f", "rawvideo", "-pix_fmt", "gray",
        "-",
    ]
    try:
        proc = subprocess.Popen(
            cmd,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
    except FileNotFoundError:
        print("ffmpeg not found. Install with: brew install ffmpeg", file=sys.stderr)
        sys.exit(1)
    frame_size = width * height
    try:
        while True:
            raw = proc.stdout.read(frame_size)
            if len(raw) != frame_size:
                if proc.poll() is not None and proc.stderr:
                    err = proc.stderr.read().decode("utf-8", errors="replace").strip()
                    if err:
                        print("ffmpeg error:", err, file=sys.stderr)
                break
            ascii_art = frame_to_ascii(raw, width, height, ramp)
            print("\033[2J\033[H", end="")
            print(ascii_art, flush=True)
    except KeyboardInterrupt:
        pass
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=2)
        except subprocess.TimeoutExpired:
            proc.kill()
    print("Stopped.")


def main():
    args = sys.argv[1:]
    use_terminal_size = "--full" in args or "-f" in args
    debug = "--debug" in args
    camera_index = int(os.environ.get("WEBCAM_INDEX", "0"))
    use_ffmpeg = os.environ.get("USE_FFMPEG", "").strip().lower() in ("1", "true", "yes")
    reverse = "-r" in args or "--reverse" in args

    width = 80
    height = 40
    if use_terminal_size:
        width, height = get_terminal_size()
        height = max(10, height - 1)
    width = int(os.environ.get("WEBCAM_ASCII_WIDTH", width))
    height = int(os.environ.get("WEBCAM_ASCII_HEIGHT", height))

    ramp = UNICODE_RAMP if os.environ.get("USE_UNICODE") == "1" else ASCII_RAMP

    if use_ffmpeg:
        run_ffmpeg(width, height, ramp, camera_index)
    else:
        run_opencv(width, height, ramp, camera_index, debug, reverse=reverse)


if __name__ == "__main__":
    main()
