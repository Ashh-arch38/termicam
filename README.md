# termicam

Display your webcam in the terminal as ASCII art. Uses [asciimatics](https://github.com/peterbrittain/asciimatics) for the display.

## Prerequisites

- Python 3.7+
- Webcam/camera access

## Setup

1. **Clone the repository** (if you haven't already):
   ```bash
   git clone <repository-url>
   cd camerainterminal/cameraintext
   ```

2. **Create a virtual environment**:
   ```bash
   python3 -m venv .venv
   ```

3. **Activate the virtual environment**:
   ```bash
   # On macOS/Linux:
   source .venv/bin/activate
   
   # On Windows:
   .venv\Scripts\activate
   ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Run Locally

1. **Activate the virtual environment** (if not already activated):
   ```bash
   source .venv/bin/activate
   ```

2. **Run the application**:
   ```bash
   python webcam_ascii.py
   ```

### Controls

- **q** = quit
- **r** = invert brightness
- **c** = save current frame to `captures/capture_N.txt`

### Options

| Command | Description |
|--------|-------------|
| `python webcam_ascii.py` | Default 80×40 character grid |
| `python webcam_ascii.py --full` or `-f` | Use full terminal size |
| `WEBCAM_INDEX=1 python webcam_ascii.py` | Use second camera |
| `WEBCAM_ASCII_WIDTH=120 WEBCAM_ASCII_HEIGHT=50 python webcam_ascii.py` | Custom size |
| `USE_UNICODE=1 python webcam_ascii.py` | Smoother gradient (Unicode symbols) |
| `python webcam_ascii.py -r` or `--reverse` | Start with inverted brightness |
| `python webcam_ascii.py --debug` | Save one frame to `debug_frame.png` and exit |
| `USE_FFMPEG=1 python webcam_ascii.py` | Use ffmpeg to capture (if OpenCV gives black/dots) |

## Troubleshooting

### Black screen or all dots

1. **Run from macOS Terminal.app** (not Cursor's terminal) for best results
2. **Grant camera access**: System Settings → Privacy & Security → Camera → enable for **Terminal**
3. **Use ffmpeg instead of OpenCV**:
   ```bash
   brew install ffmpeg
   USE_FFMPEG=1 python webcam_ascii.py
   ```
4. **Test camera capture**:
   ```bash
   python webcam_ascii.py --debug
   ```
   Then check `debug_frame.png` to see if the camera is working

## Tips

- Run in a **real terminal** (iTerm2, Terminal.app, etc.) for best full-screen effect
- If the image is too blocky, increase width/height or use `USE_UNICODE=1`
- The feed auto-fits terminal size; image is mirrored

For more detailed information, see [README_WEBCAM.md](README_WEBCAM.md).
