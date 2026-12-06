"""Đồ hoạ vlog 'off to do nails'. Chạy: python3 graphics.py <work_dir>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "pipeline", "gfx"))
from lib import *

rows = [l.split(None, 4) for l in open(os.path.join(HERE, "edl.txt")) if l.strip() and not l.startswith("#")]
E, t = [], 0.0
HOOK = 3.0
# Hook: hiện đủ ngay từ 0s
E.append(el(-1, HOOK - 0.05, 0, 0, '<div style="width:1080px;height:760px;background:linear-gradient(rgba(0,0,0,.55),rgba(0,0,0,0))"></div>'))
E.append(el(-1, HOOK - 0.05, 0, 150, '<div class="hook">'
            + '<div class="script" style="margin-left:110px;font-size:78px">POV:</div>'
            + '<div class="title" style="font-size:118px">I left corporate</div>'
            + '<div class="script" style="text-align:right;margin-right:90px;margin-top:-6px;font-size:84px">…to do nails 💅</div>'
            + '<div style="text-align:center;margin-top:34px"><span class="label">a day in my life ↓</span></div>'
            + "</div>", w=1080))
for n, src, ss, d, rest in rows:
    d = float(d); ts, cap = (rest.split(None, 2)[:2] if rest.strip() != "-  -" else ("-", "-"))
    parts = rest.split()
    if parts[0] != "-":
        ts = " ".join(parts[:2]); cap = " ".join(parts[2:])
        E.append(el(t + 0.05, t + d - 0.05, 60, 130, f'<div class="label lg" style="font-size:54px">⏱ {ts}</div>', rot=-2))
        E.append(el(t + 0.2, t + d - 0.05, 90, 1380, paper(f'<div class="hand big">{cap}</div>', cls="paper torn", tape=True), rot=-2 if int(n) % 2 else 2, w=None))
    t += d
# Kết
E.append(el(t - 2.0, t + 1, 0, 300, '<div class="hook"><div class="script" style="text-align:center;font-size:72px">worth leaving</div>'
            '<div class="title" style="font-size:120px">corporate for</div></div>', w=1080))
build(E, [], os.path.join(sys.argv[1], "overlay.html"))
