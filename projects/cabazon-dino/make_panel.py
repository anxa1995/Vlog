"""Clip xem trước 540p (tiếng đã cân mức như bản dựng), ảnh nhỏ, nhạc, bản final 720p cho trang edit.
usage: python3 make_panel.py <out_dir>"""
import json, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
P = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(P + "/../../work/cabazon"); O = sys.argv[1]
src = open(P + "/build.py").read(); ns = {}
exec("import subprocess,numpy as np\n" + re.search(r"def gain\(f\):.*?\n(?=srcs)", src, re.S)[0], ns)
for d in ("clip", "th"): os.makedirs(f"{O}/{d}", exist_ok=True)
def ff(*a): subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *map(str, a)], check=True)
def one(f):
    n = f[:2]; s = f"{W}/src/{f}"
    if f.endswith(".jpg"):
        ff("-i", s, "-vf", "scale=720:-2", "-q:v", 5, f"{O}/clip/{f}"); ff("-i", s, "-vf", "scale=150:266:force_original_aspect_ratio=increase,crop=150:266", "-q:v", 5, f"{O}/th/{n}.jpg")
        return {"src": f, "len": 0}
    L = float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=duration", "-of", "csv=p=0", s], capture_output=True, text=True).stdout.split()[0].strip(","))
    ff("-i", s, "-map", "0:v:0", "-map", "0:a:0", "-vf", "fps=30,scale=540:960", "-af", f"highpass=f=90,volume={ns['gain'](s)}dB,alimiter=limit=0.8:level=0", "-c:v", "libx264", "-preset", "veryfast", "-crf", 28, "-g", 15,
       "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", f"{O}/clip/{f}")
    ff("-ss", L/2, "-i", s, "-frames:v", 1, "-vf", "scale=150:266", "-q:v", 5, f"{O}/th/{n}.jpg")
    return {"src": f, "len": round(L, 2)}
with ThreadPoolExecutor(4) as ex: clips = list(ex.map(one, sorted(os.listdir(W + "/src"))))
for m in ("monkeys", "carefree"): ff("-i", f"{W}/music/{m}.mp3", "-t", 100, "-b:a", "128k", f"{O}/{m}.mp3")
json.dump({"clips": clips, "edl": json.load(open(P + "/edl.json"))}, open(f"{O}/data.json", "w"), ensure_ascii=False)
