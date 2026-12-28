"""Run: PYTHONPATH=scripts .venv/bin/python tests/test_extract_frames.py   (uses a generated FAKE video)"""
import subprocess
import tempfile
from pathlib import Path

from extract_frames import extract


def brightness(image):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", image, "-vf", "scale=1:1,format=gray",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return raw[0]


def fails(*args):
    try:
        extract(*args)
    except ValueError:
        return True
    return False


with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    video = root / "fake 100% game.mp4"
    # Gets brighter by 20 each second, so brightness shows which second a frame is from.
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                    "color=black:s=1920x1080:r=30:d=8,format=gray,geq=lum='40+20*floor(T)'",
                    "-pix_fmt", "yuv420p", str(video)], check=True)
    out, count = extract(video, root / "frames")
    frames = sorted(out.iterdir())
    assert count == len(frames) and count in (8, 9), count
    assert frames[3].name == "fake 100% game_000003.jpg", frames[3].name
    levels = [brightness(f) for f in frames[:8]]
    steps = [b - a for a, b in zip(levels, levels[1:])]
    assert all(12 < s < 32 for s in steps), levels
    subprocess.run(["ffmpeg", "-v", "error", "-ss", "3.5", "-i", str(video), "-frames:v", "1",
                            str(root / "at3.png")], check=True)
    assert abs(brightness(root / "at3.png") - levels[3]) < 6, levels

    assert fails(video, root / "frames")  # never overwrites
    assert fails("https://www.youtube.com/watch?v=FAKEFAKE001", root / "frames")
    broken = root / "broken.mp4"
    broken.write_text("FAKE")
    assert fails(broken, root / "frames")
    assert [p.name for p in (root / "frames").iterdir()] == [video.stem]  # no leftovers
print("ok")
