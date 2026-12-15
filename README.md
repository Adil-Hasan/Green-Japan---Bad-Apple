# Green Japan — Bad Apple!!

Recolor a black-and-white video with the colors of the Bangladesh flag.
Black becomes red (`#F42A41`) and white becomes green (`#006A4E`).
Gray values below 128 become red. The rest become green.

## Windows

1. Install [Python 3](https://www.python.org/downloads/) with pip and enable **Add Python to PATH**.
2. Download and unzip this project. Put your video next to `Convert.bat`.
3. Double-click `Convert.bat`. You can also drag a video onto it.

For example, `Bad Apple.mp4` produces `Bad Apple_bd.mp4` in the same folder.
The original stays untouched. Existing outputs are skipped.

## macOS and Linux

With Python 3.9+ and pip installed, put the video next to `convert.py` and run
this command from the project folder.

```sh
python3 convert.py
```

To convert a single file elsewhere, run `python3 convert.py "path/to/video.mp4"`.

## How it works

The script uses FFmpeg on your computer. If FFmpeg isn't installed, the first
run needs internet access to download it into `.deps` via `imageio-ffmpeg`.
Your videos stay on your computer.

With no arguments, the script converts all MP4, MOV, MKV, AVI, WebM, M4V,
MPG and MPEG files in the project folder, skipping names ending in `_bd.mp4`.
Use distinct filenames because `clip.mov` and `clip.mp4` share an output name.

Output is H.264 MP4 with the first audio track converted to AAC if present.
Video compression can shift the colors slightly, especially around edges.
