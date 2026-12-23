"""Ảnh cut, ảnh clip, video xem trước + data.json cho trang edit ở side panel.
usage: python3 make_assets.py <out_dir> <project_dir>:<work_dir>:<key> ..."""
import json, os, re, subprocess, sys

def ff(*a): subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *a], check=True)
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                        capture_output=True, text=True).stdout.strip() or 0)

out = sys.argv[1]; data = {}
for spec in sys.argv[2:]:
    proj, work, key = spec.split(":")
    d = os.path.join(out, key); os.makedirs(d, exist_ok=True)
    rows = [l.split(None, 4) for l in open(os.path.join(proj, "edl.txt")) if l.strip() and not l.startswith("#")]
    cuts, t = [], 0.0
    for n, src, ss, du, rest in rows:
        du = float(du); parts = rest.split()
        cap = "" if parts[0] == "-" else " ".join(parts[2:])
        ff("-ss", f"{t + du/2:.2f}", "-i", os.path.join(work, "base.mp4"), "-frames:v", "1", "-vf", "scale=180:-2", "-q:v", "5", f"{d}/cut_{n}.jpg")
        cuts.append({"n": n, "src": src, "start": float(ss), "dur": du, "cap": cap, "thumb": f"{key}/cut_{n}.jpg"})
        t += du
    clips = []
    for f in sorted(os.listdir(os.path.join(work, "src"))):
        p = os.path.join(work, "src", f); b = os.path.splitext(f)[0]
        photo = f.lower().endswith(".jpg"); L = 0 if photo else dur(p)
        ff(*([] if photo else ["-ss", f"{L/2:.2f}"]), "-i", p, "-frames:v", "1", "-vf", "scale=120:-2", "-q:v", "6", f"{d}/clip_{b}.jpg")
        clips.append({"src": f, "len": round(L, 2), "thumb": f"{key}/clip_{b}.jpg"})
    g = open(os.path.join(proj, "graphics.py")).read()
    sets = dict(re.findall(r'"(\d\d)": "([^"]+)"', (re.search(r"SETS = \{(.*?)\}", g) or [None, ""])[1]))
    ff("-i", os.path.join(work, "final.mp4"), "-vf", "scale=720:1280:flags=lanczos", "-c:v", "libx264", "-preset", "slow", "-crf", "22", "-maxrate", "3M", "-bufsize", "6M",
       "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", f"{d}/preview.mp4")
    data[key] = {"cuts": cuts, "clips": clips, "sets": sets, "video": f"{key}/preview.mp4", "length": round(t, 2)}
json.dump(data, open(os.path.join(out, "data.json"), "w"), ensure_ascii=False)
print({k: (len(v["cuts"]), len(v["clips"]), v["sets"]) for k, v in data.items()})
