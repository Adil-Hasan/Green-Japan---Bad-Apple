"""Turn black and white videos into Bangladesh flag colors."""

import importlib
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
VIDEOS = {".mp4", ".mov", ".mkv", ".avi", ".webm", ".m4v", ".mpg", ".mpeg"}
RED = (244, 42, 65)   # #F42A41
GREEN = (0, 106, 78)  # #006A4E


def find_ffmpeg():
    if exe := shutil.which("ffmpeg"):
        return exe

    # Keep the fallback FFmpeg download inside the project.
    deps = HERE / ".deps"
    sys.path.insert(0, str(deps))
    try:
        import imageio_ffmpeg
    except ModuleNotFoundError:
        print("Downloading FFmpeg for first use...", flush=True)
        subprocess.run([sys.executable, "-m", "pip", "install", "--target",
                        str(deps), "imageio-ffmpeg"], check=True)
        importlib.invalidate_caches()
        import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def convert(ffmpeg, source):
    output = source.with_name(source.stem + "_bd.mp4")
    if output.exists():
        print(f"Skipping existing file: {output.name}")
        return

    # Map each grayscale value to one of two RGB colors at the midpoint.
    channels = ":".join(
        f"{channel}='if(lt(val,128),{dark},{light})'"
        for channel, dark, light in zip("rgb", RED, GREEN)
    )
    filters = ("format=gray,format=rgb24,lutrgb=" + channels +
               ",pad=ceil(iw/2)*2:ceil(ih/2)*2:color=0xF42A41,format=yuv420p")
    print(f"Converting {source.name}...", flush=True)
    # Only publish a finished file, so interrupted runs can be retried.
    with tempfile.TemporaryDirectory(dir=source.parent) as folder:
        temp = Path(folder) / "video.mp4"
        subprocess.run([
            ffmpeg, "-hide_banner", "-loglevel", "error", "-stats", "-nostdin",
            "-i", str(source), "-map", "0:V:0", "-map", "0:a:0?",
            "-vf", filters, "-c:v", "libx264", "-crf", "16",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(temp),
        ], check=True)
        temp.rename(output)
    print(f"Saved {output}")


if __name__ == "__main__":
    sources = [Path(arg).resolve() for arg in sys.argv[1:]] or sorted(
        p for p in HERE.iterdir() if p.is_file() and p.suffix.lower() in VIDEOS
        and not p.name.lower().endswith("_bd.mp4")
    )
    if not sources:
        sys.exit("Put a video next to convert.py and run again.")
    ffmpeg = find_ffmpeg()
    failed = False
    for source in sources:
        try:
            convert(ffmpeg, source)
        except (OSError, subprocess.CalledProcessError) as error:
            print(f"Could not convert {source.name}: {error}", file=sys.stderr)
            failed = True
    sys.exit(int(failed))
