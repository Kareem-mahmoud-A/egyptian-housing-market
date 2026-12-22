import json
import os
import subprocess

from PIL import Image, ImageStat

VID = "/workspace/eg-housing/video"
TMP = "/tmp/frames"
os.makedirs(TMP, exist_ok=True)


def first_content_time(path, fps=4, thresh=12.0):
    out = os.path.join(TMP, os.path.basename(path) + "_%03d.png")
    for f in os.listdir(TMP):
        os.remove(os.path.join(TMP, f))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-vf", f"fps={fps},scale=320:-1",
                    out], check=True)
    files = sorted(os.listdir(TMP))
    for i, f in enumerate(files):
        im = Image.open(os.path.join(TMP, f)).convert("L")
        sd = ImageStat.Stat(im).stddev[0]
        mean = ImageStat.Stat(im).mean[0]
        if sd > thresh and 20 < mean < 250:
            return max(0.0, i / fps - 0.15), sd
    return 0.0, None


for name in ("dashboard", "results"):
    src = os.path.join(VID, name + ".mp4")
    t, sd = first_content_time(src)
    print(name, "first content at", round(t, 2), "std", round(sd, 1) if sd else None)
    json.dump({"t": t}, open(os.path.join(VID, name + "_trim.json"), "w"))
