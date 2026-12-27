"""Pull 1 frame per second from your own game recordings. Needs ffmpeg.

Run: python3 scripts/extract_frames.py game1.mp4 game2.mp4

Use one video per match. Frames go to frames/<video name>/<video name>_<second>.jpg,
so each match has its own folder and the data can be split by match.
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def extract(video, out_root):
    video = Path(video)
    if not video.is_file():
        raise ValueError(f"{video}: not a file on this computer")
    out = Path(out_root) / video.stem
    if out.exists():
        raise ValueError(f"{out} already exists, delete or rename it first")
    partial = out.with_name(out.name + ".partial")
    shutil.rmtree(partial, ignore_errors=True)
    partial.mkdir(parents=True)
    # "%" is special in ffmpeg output names, so number first and rename after.
    result = subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "error", "-i", str(video.resolve()), "-map", "0:v:0",
         "-vf", "fps=1:start_time=0:round=up,scale=-2:'min(720,ih)'", "-q:v", "3",
         "-start_number", "0", "%06d.jpg"],
        cwd=partial, capture_output=True, text=True)
    frames = sorted(partial.glob("*.jpg"))
    if result.returncode or not frames:
        shutil.rmtree(partial)
        raise ValueError(f"{video}: ffmpeg failed: {result.stderr.strip() or 'no frames'}")
    for frame in frames:
        frame.rename(partial / f"{video.stem}_{frame.name}")
    partial.rename(out)
    return out, len(frames)


def main():
    parser = argparse.ArgumentParser(description="Pull 1 frame per second from your own recordings.")
    parser.add_argument("videos", nargs="+", help="one video file per match")
    parser.add_argument("--out", default=Path(__file__).parent.parent / "frames")
    args = parser.parse_args()
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg not found. Install it with: brew install ffmpeg")
    failed = False
    for video in args.videos:
        try:
            out, count = extract(video, args.out)
            print(f"{out}: {count} frames")
        except ValueError as error:
            failed = True
            print(f"ERROR {error}", file=sys.stderr)
    sys.exit(failed)


if __name__ == "__main__":
    main()
