# Webcam → Terminal (ASCII) Live Feed

Display your webcam in the terminal as ASCII art. Uses [asciimatics](https://github.com/peterbrittain/asciimatics) for the display.

## Setup

```bash
cd /Users/shaashwat/projj/cameraintext
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
source .venv/bin/activate
python webcam_ascii.py
```

- **q** = quit  
- **r** = invert brightness  
- **c** = save current frame to `captures/capture_N.txt`  
- Feed auto-fits terminal size; image is mirrored.

## Options

| Option | Description |
|--------|-------------|
| `python webcam_ascii.py` | Default 80×40 character grid |
| `python webcam_ascii.py --full` or `-f` | Use full terminal size |
| `WEBCAM_INDEX=1 python webcam_ascii.py` | Use second camera |
| `WEBCAM_ASCII_WIDTH=120 WEBCAM_ASCII_HEIGHT=50 python webcam_ascii.py` | Custom size |
| `USE_UNICODE=1 python webcam_ascii.py` | Smoother gradient (Unicode symbols) |
| `python webcam_ascii.py -r` or `--reverse` | Start with inverted brightness |
| `python webcam_ascii.py --debug` | Save one frame to `debug_frame.png` and exit |
| `USE_FFMPEG=1 python webcam_ascii.py` | Use ffmpeg to capture (if OpenCV gives black/dots) |

## If you see a black screen or all dots

**Run from macOS Terminal.app** (not Cursor's terminal). asciimatics often works better there with the camera.

1. **Save a test frame** to see what the camera is actually sending:
   ```bash
   python webcam_ascii.py --debug
   ```
   Then open `debug_frame.png` in the same folder. If it’s black, the app isn’t getting a real image from the camera.

2. **Use ffmpeg instead of OpenCV** (often fixes this on macOS):
   ```bash
   brew install ffmpeg
   USE_FFMPEG=1 python webcam_ascii.py
   ```

3. **Check camera access**: System Settings → Privacy & Security → Camera → enable for **Terminal** (or Cursor). Then run the script from **Terminal.app** (not only from the IDE).

## Tips

- Run in a **real terminal** (iTerm2, Terminal.app, etc.) for best full-screen effect.
- If the image is too blocky, increase width/height or use `USE_UNICODE=1`.
- If you get permission errors, grant camera access to Terminal (or your IDE) in System Settings → Privacy & Security → Camera.
