"""Dựng video Cabazon từ edl.json. python3 projects/cabazon-dino/build.py  (source ở work/cabazon/src)
Không zoom, không tăng tốc, cắt thẳng. Tiếng thật (cân mức từng clip) + nhạc nền."""
import glob, html, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
P = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(P + "/../.."); W = ROOT + "/work/cabazon"
def ff(*a): subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *map(str, a)], check=True)
E = json.load(open(P + "/edl.json")); cuts = E["cuts"]
for d in ("seg", "cap"): os.makedirs(f"{W}/{d}", exist_ok=True)
for f in glob.glob(f"{W}/cap/*"): os.remove(f)  # seg/ giữ lại làm cache: chỉ dựng lại cut đã đổi
GRADE = "eq=brightness=0.01:saturation=1.05:contrast=1.02"
FULL = "scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920"

def gain(f):
    """dB cần cộng để mọi clip nghe đều nhau (tối đa +12, clip gió to không bị đẩy)."""
    a = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-vn", "-ac", "1", "-ar", "16000", "-af", "highpass=f=90", "-f", "f32le", "-"],
                                     capture_output=True).stdout, np.float32)
    return round(float(np.clip(-23 - 20*np.log10(np.sqrt((a**2).mean()) + 1e-6), -6, 12)), 1)
srcs = sorted({c["src"] for c in cuts if c["src"].endswith(".mp4")})
with ThreadPoolExecutor(4) as ex: G = dict(zip(srcs, ex.map(lambda s: gain(f"{W}/src/{s}"), srcs)))

def name(c): return f"{W}/seg/{c['src'][:2]}_{c['start']}_{c['dur']}"
def seg(a):
    i, c = a; d = round(c["dur"] * 30) / 30; f = f"{W}/src/{c['src']}"; o = name(c)
    if os.path.exists(o + ".ok"): return d
    if c["src"].endswith(".jpg"):
        w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.split(",")[:2])
        vf = FULL if h > w else (f"split[a][b];[a]{FULL},boxblur=30:2,eq=brightness=-0.06[g];[b]scale=1080:-2:flags=lanczos[f];[g][f]overlay=0:(H-h)/2")
        ff("-loop", 1, "-framerate", 30, "-t", d, "-i", f, "-filter_complex", f"{vf},{GRADE},setsar=1", "-c:v", "libx264", "-preset", "fast", "-crf", 14, "-pix_fmt", "yuv420p", o + ".mp4")
        ff("-f", "lavfi", "-t", d, "-i", "anullsrc=r=48000:cl=stereo", o + ".wav")
    else:
        ff("-ss", c["start"], "-i", f, "-an", "-vf", f"fps=30,{FULL},{GRADE},setsar=1,tpad=stop_mode=clone:stop_duration=3", "-t", d, "-c:v", "libx264", "-preset", "fast", "-crf", 14, "-pix_fmt", "yuv420p", o + ".mp4")
        ff("-ss", c["start"], "-t", d, "-i", f, "-vn", "-map", "0:a:0", "-af", f"aresample=48000,aformat=channel_layouts=stereo,highpass=f=90,volume={G[c['src']]}dB,alimiter=limit=0.8:level=0,afade=t=in:d=0.06,afade=t=out:st={d-0.08:.3f}:d=0.08,apad,atrim=0:{d}", o + ".wav")
    open(o + ".ok", "w").close(); return d
with ThreadPoolExecutor(3) as ex: D = list(ex.map(seg, enumerate(cuts)))
T = sum(D)
for e in ("mp4", "wav"): open(f"{W}/{e}.txt", "w").write("".join(f"file '{name(c)}.{e}'\n" for c in cuts))
ff("-f", "concat", "-safe", 0, "-i", f"{W}/mp4.txt", "-c", "copy", f"{W}/base.mp4")
ff("-f", "concat", "-safe", 0, "-i", f"{W}/wav.txt", "-c", "copy", f"{W}/real.wav")

# Chữ: viết tay trắng, một dòng ngắn, mỗi chữ một PNG tĩnh
font = glob.glob(ROOT + "/.cache/fonts/*patrick*/**/files/patrick-hand-latin-400-normal.woff2", recursive=True)[0]
caps, t = [], 0.0
for i, (c, d) in enumerate(zip(cuts, D)):
    if i == 0 and any(E["hook"]): caps.append([0, d, "<br>".join(html.escape(x) for x in E["hook"] if x), "hook"])
    elif c["cap"] == "=" and caps and caps[-1][3] == "cap": caps[-1][1] = t + d
    elif c["cap"] not in ("", "="): caps.append([t, t + d, html.escape(c["cap"]), "cap"])
    t += d
CSS = f"""@font-face{{font-family:PH;src:url('file://{font}')}}body{{margin:0;background:transparent}}
div{{position:absolute;left:90px;width:900px;text-align:center;font-family:PH;color:#fff;line-height:1.05;text-wrap:balance;text-shadow:0 2px 5px rgba(0,0,0,.65),0 3px 22px rgba(0,0,0,.5)}}
.cap{{bottom:430px;font-size:88px}}.hook{{bottom:330px;font-size:132px}}"""
open(f"{W}/cap/caps.json", "w").write(json.dumps([f"<style>{CSS}</style><div class={k}>{x}</div>" for _, _, x, k in caps]))
open(f"{W}/cap/r.js", "w").write("""const{chromium}=require('playwright'),fs=require('fs');(async()=>{const d=process.argv[2],b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});
const L=JSON.parse(fs.readFileSync(d+'/caps.json'));for(let i=0;i<L.length;i++){fs.writeFileSync(d+'/p.html','<meta charset=utf-8>'+L[i]);await p.goto('file://'+d+'/p.html');await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:`${d}/${i}.png`,omitBackground:true})}await b.close()})()""")
subprocess.run(["node", f"{W}/cap/r.js", f"{W}/cap"], check=True)
inp, fc, last = [], [], "0:v"
for i, (a, b, *_ ) in enumerate(caps):
    inp += ["-i", f"{W}/cap/{i}.png"]; fc.append(f"[{last}][{i+1}:v]overlay=0:0:enable='gte(t,{a-0.001:.3f})*lt(t,{b-0.001:.3f})'[v{i}]"); last = f"v{i}"
n = len(caps) + 1; aud = f"[{n}:a]volume={E['realVol']/100}[r]"; mix = "[r]alimiter=limit=0.89:level=0[a]"; m = []
if E["music"] != "none" and E["musicVol"]:
    m = ["-i", f"{W}/music/{E['music']}.mp3"]
    mix = f"[{n+1}:a]aresample=48000,volume={E['musicVol']/100:.3f},atrim=0:{T:.3f},afade=t=out:st={T-1.2:.3f}:d=1.2[m];[r][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89:level=0[a]"
ff("-i", f"{W}/base.mp4", *inp, "-i", f"{W}/real.wav", *m, "-filter_complex", ";".join(fc + [aud, mix]), "-map", f"[{last}]", "-map", "[a]", "-t", f"{T:.3f}",
   "-c:v", "libx264", "-preset", "fast", "-crf", 19, "-maxrate", "10M", "-bufsize", "20M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", f"{W}/mix.mp4")
# âm lượng tổng về -14 LUFS (một mức gain cố định, không nén lên xuống)
r = subprocess.run(["ffmpeg", "-nostdin", "-i", f"{W}/mix.mp4", "-vn", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
ff("-i", f"{W}/mix.mp4", "-c:v", "copy", "-af", f"volume={-14-I:.2f}dB,alimiter=limit=0.89:level=0", "-ar", 48000, "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", f"{W}/final.mp4")
json.dump(G, open(f"{W}/gain.json", "w"))
print(f"{T:.2f}s, {I} LUFS -> -14, gains {G}")
