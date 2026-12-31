"""Ghép các đoạn (seg/aud) thành base.mp4 + ambient.wav, chuyển cảnh mờ dần (crossfade) ở các cut ghi trong xfade.txt.
Đoạn đứng trước mỗi chỗ chuyển cảnh đã được dựng dài thêm XF giây, nên tổng thời lượng vẫn đúng như EDL.
usage: python3 assemble.py <project_dir> <work_dir>"""
import os, subprocess, sys

P, W = sys.argv[1], sys.argv[2]
XF = 0.5
rows = [l.split(None, 4) for l in open(os.path.join(P, "edl.txt")) if l.strip() and not l.startswith("#")]
xf = set()
fx = os.path.join(P, "xfade.txt")
if os.path.exists(fx):
    xf = {l.split()[0] for l in open(fx) if l.strip() and not l.startswith("#")}

args, vf, af = [], [], []
for r in rows:
    args += ["-i", f"{W}/seg/{r[0]}.mp4"]
for r in rows:
    args += ["-i", f"{W}/aud/{r[0]}.wav"]
N = len(rows)
pre = [f"[{j}:v]fps=30,settb=1/30000,setpts=PTS-STARTPTS,format=yuv420p[s{j}]" for j in range(N)]
pre += [f"[{N+j}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,asetpts=PTS-STARTPTS[t{j}]" for j in range(N)]
v, a, T = "[s0]", "[t0]", float(rows[0][3])
for j in range(1, N):
    n, d = rows[j][0], float(rows[j][3])
    o_v, o_a = f"[v{j}]", f"[a{j}]"
    if n in xf:
        vf.append(f"{v}[s{j}]xfade=transition=fade:duration={XF}:offset={T:.3f}{o_v}")
        af.append(f"{a}[t{j}]acrossfade=d={XF}:c1=tri:c2=tri{o_a}")
    else:
        vf.append(f"{v}[s{j}]concat=n=2:v=1:a=0{o_v}")
        af.append(f"{a}[t{j}]concat=n=2:v=0:a=1{o_a}")
    v, a, T = o_v, o_a, T + d
fc = ";".join(pre + vf + af)
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *args, "-filter_complex", fc, "-map", v, "-map", a,
                "-c:v", "libx264", "-preset", "medium", "-crf", "8", "-pix_fmt", "yuv420p", "-r", "30",
                "-c:a", "pcm_s16le", f"{W}/joined.mkv"], check=True)
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", f"{W}/joined.mkv", "-map", "0:v", "-c", "copy", f"{W}/base.mp4"], check=True)
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", f"{W}/joined.mkv", "-map", "0:a", "-c", "copy", f"{W}/ambient.wav"], check=True)
print(f"joined {N} cuts, crossfade at {sorted(xf)}, planned {T:.2f}s")
