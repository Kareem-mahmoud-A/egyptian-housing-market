import subprocess
from PIL import Image, ImageSequence, ImageStat

VID = "/workspace/eg-housing/video/"

im = Image.open(VID + "dashboard_full.gif")
delays = []
for i, f in enumerate(ImageSequence.Iterator(im)):
    delays.append(f.info.get("duration"))
    if i > 6:
        break
print("gif delays ms", delays)

subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", VID + "dashboard.mp4",
                "-vf", "select=eq(n\\,0)", "-frames:v", "1", VID + "first0.png"], check=True)
print("mp4 frame0 mean", round(ImageStat.Stat(Image.open(VID + "first0.png").convert("L")).mean[0], 1))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "0.4", "-i", VID + "dashboard.mp4",
                "-frames:v", "1", VID + "first4.png"], check=True)
print("mp4 0.4s mean", round(ImageStat.Stat(Image.open(VID + "first4.png").convert("L")).mean[0], 1))
