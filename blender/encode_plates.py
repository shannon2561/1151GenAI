"""Turn the plates from render_plates.py into the clips the web page plays (web/assets/scene/*.mp4).
Still views get a fresh film grain every frame so they do not look frozen. Run: python encode_plates.py"""
import subprocess, sys, tempfile
from pathlib import Path
import cv2
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import grade as G
FR = HERE / "out" / "frames"
OUT = HERE.parent / "web" / "assets" / "scene"
W_LESSON = (1440, 810)


def load(clip, i=0, size=None):
    img = cv2.imread(str(FR / clip / f"{i:04d}.png"))
    return cv2.resize(img, size, interpolation=cv2.INTER_AREA) if size and img.shape[1] != size[0] else img


def write(name, frames):
    with tempfile.TemporaryDirectory() as d:
        for i, img in enumerate(frames):
            cv2.imwrite(f"{d}/{i:04d}.png", G.grade(img, seed=i, grain=0.007))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-i", f"{d}/%04d.png", "-c:v", "libx264", "-preset", "slow",
                        "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(OUT / f"{name}.mp4")], check=True)
    print(name, len(frames), "frames")


seat, board = load("seat"), load("board")
move = [load("move", i) for i in range(25)]
write("walkin", [seat] * 24)                  # the room as you sit down
write("idle_seat", [seat] * 48)
write("idle_board", [board] * 48)
write("push_board", move + [board] * 6)       # camera pushes in from the seat to the board
write("pull_seat", [cv2.resize(m, W_LESSON) for m in move[::-1]] + [cv2.resize(seat, W_LESSON)] * 6)
