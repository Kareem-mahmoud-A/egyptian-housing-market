import os
import subprocess

from PIL import Image, ImageStat

VID = "/workspace/eg-housing/video"
TMP = "/tmp/scan2"
os.makedirs(TMP, exist_ok=True)


def scan(path, fps=10):
    for f in os.listdir(TMP):
        os.remove(os.path.join(TMP, f))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-vf", f"fps={fps},scale=240:-1",
                    os.path.join(TMP, "f%04d.png")], check=True)
    files = sorted(os.listdir(TMP))
    means = [ImageStat.Stat(Image.open(os.path.join(TMP, f)).convert("L")).mean[0] for f in files]
    content = [i for i, m in enumerate(means) if m < 249.0]
    if not content:
        return 0.0, len(files) / fps
    return max(0.0, content[0] / fps - 0.05), min(len(files) / fps, (content[-1] + 1) / fps)


def dur(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                 "-of", "default=nw=1:nk=1", path], capture_output=True, text=True).stdout)


srcs = {"dashboard": None, "results": None}
for f in os.listdir(VID):
    if f.endswith(".webm"):
        path = os.path.join(VID, f)
        srcs["dashboard" if dur(path) > 50 else "results"] = path

for name, src in srcs.items():
    s, e = scan(src)
    s = max(s, 2.0)
    print(name, "src", round(dur(src), 2), "trim", round(s, 2), "->", round(e, 2))

    full = os.path.join(VID, name + ".mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{s:.2f}", "-to", f"{e:.2f}", "-i", src,
                    "-c:v", "libx264", "-preset", "slow", "-crf", "24", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", "-an", full], check=True)

    gif640 = os.path.join(VID, name + "_640.gif")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", full,
                    "-vf", "fps=8,scale=640:-1:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=96[p];[s1][p]paletteuse=dither=bayer:bayer_scale=5",
                    gif640], check=True)

    short = os.path.join(VID, name + "_30s.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", full,
                    "-vf", "setpts=0.5*PTS,fps=25,scale=640:-2", "-c:v", "libx264", "-preset", "slow",
                    "-crf", "28", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", short], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", short,
                    "-vf", "fps=8,scale=640:-1:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=96[p];[s1][p]paletteuse=dither=bayer:bayer_scale=5",
                    os.path.join(VID, name + "_30s.gif")], check=True)
    print(" ", name, "mp4", round(dur(full), 1), "s")
