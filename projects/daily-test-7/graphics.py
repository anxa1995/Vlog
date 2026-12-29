"""Đồ hoạ vlog 7: chữ đơn giản (Inter, trắng, không tô màu). Chạy: python3 graphics.py <work_dir>"""
import glob, math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "pipeline", "gfx"))
from lib import *

INTER = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
CSS = f"""<style>
@font-face{{font-family:'InterS';src:url('file://{INTER}') format('opentype');font-weight:600}}
.hk{{width:1080px;text-align:center;font-family:InterS;font-weight:600;color:#fff;
  text-shadow:0 2px 10px rgba(0,0,0,.55),0 1px 2px rgba(0,0,0,.5)}}
.ts{{font-family:InterS;font-weight:600;font-size:48px;color:#fff;text-shadow:0 2px 8px rgba(0,0,0,.6);letter-spacing:1px}}
.cp{{font-family:InterS;font-weight:600;font-size:84px;line-height:1.15;color:#fff;text-align:center;
  text-shadow:0 2px 10px rgba(0,0,0,.6),0 1px 2px rgba(0,0,0,.5);text-wrap:balance}}
</style>"""
key = lambda s: re.sub(r"\[(.+?)\]", r"\1", s)  # bỏ tô màu: chữ đơn giản

def pearl(x, y, r):
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="url(#pg)"/>'
            f'<ellipse cx="{x - r*.35:.1f}" cy="{y - r*.4:.1f}" rx="{r*.32:.1f}" ry="{r*.22:.1f}" fill="#fff" opacity=".9"/>')

def rose(cx, cy, s):
    """Hoa hồng phấn: các vòng cánh xoay, đậm dần vào tâm."""
    out = []
    for ring, (rad, n, col) in enumerate([(0.95, 7, "#f7c6d3"), (0.72, 6, "#f2a7bd"), (0.5, 5, "#e8879f"), (0.3, 4, "#d96a87")]):
        for k in range(n):
            a = k * 360 / n + ring * 23
            out.append(f'<ellipse cx="{cx}" cy="{cy - rad*s*0.45:.1f}" rx="{rad*s*0.42:.1f}" ry="{rad*s*0.55:.1f}" fill="{col}" '
                       f'stroke="#c25a78" stroke-width="1.5" stroke-opacity=".35" transform="rotate({a:.0f} {cx} {cy})"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{s*0.1:.1f}" fill="#c2546f"/>')
    return "".join(out)

rows = [l.split(None, 4) for l in open(os.path.join(HERE, "edl.txt")) if l.strip() and not l.startswith("#")]
E, t, caps = [CSS], 0.0, []
SETS = {"04": "set 01 · navy blue", "09": "set 02 · lace cat-eye"}
HOOK = float(rows[0][3])
# Hook — chữ đơn giản, nửa dưới để không che mặt.
E.append(el(-1, HOOK - 0.04, 0, 1250, '<div class="hk"><div style="font-size:92px">spend the day</div>'
            '<div style="font-size:92px">with me 💅</div></div>', w=1080))
for n, src, ss, d, rest in rows:
    d = float(d); parts = rest.split()
    if parts and parts[0] != "-":
        ts, cap = " ".join(parts[:2]), " ".join(parts[2:])
        if n in SETS:  # nhãn tách bộ móng
            E.append(el(t + 0.03, t + d - 0.04, 0, 200, f'<div style="width:1080px;text-align:center"><span class="ts">{SETS[n]}</span></div>', w=1080))
        if ts != "~ ~":
            E.append(el(t + 0.03, t + d - 0.04, 0, 200, f'<div style="width:1080px;text-align:center"><span class="ts">⏱ {ts}</span></div>', w=1080))
        if cap == "=":  # jump cut: giữ nguyên chữ của cut trước
            caps[-1][1] = t + d - 0.04
        else:
            caps.append([t + 0.12, t + d - 0.04, cap])
    t += d
for t0, t1, cap in caps:
    if not cap.strip(): continue
    E.append(el(t0, t1, 60, 1290, f'<div class="cp" style="width:960px">{key(cap)}</div>', w=960))
build(E, [], os.path.join(sys.argv[1], "overlay.html"))
