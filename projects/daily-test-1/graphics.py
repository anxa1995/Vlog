"""Đồ hoạ vlog 'off to do nails' v2. Chạy: python3 graphics.py <work_dir>"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "pipeline", "gfx"))
from lib import *

PINK = "#ff5c93"
CSS = f"""<style>
.hk{{width:1080px;text-align:center}}
.hk .s{{font-family:Dancing;font-weight:600;color:#fff;text-shadow:0 3px 14px rgba(0,0,0,.6)}}
.hk .b{{font-family:Fraunces;font-weight:800;color:#fff;letter-spacing:-2px;line-height:1;text-shadow:0 4px 18px rgba(0,0,0,.5)}}
.pk{{position:relative;display:inline-block;z-index:0;padding:0 10px}}
.pk::before{{content:"";position:absolute;left:0;right:0;bottom:6%;height:58%;background:{PINK};z-index:-1;border-radius:6px;transform:rotate(-1.5deg)}}
.cream{{color:#f8eda0}}
.ts{{font-family:Mono;font-weight:500;font-size:58px;color:#2a2620;background:rgba(248,228,92,.95);padding:10px 30px;
  box-shadow:0 6px 14px rgba(0,0,0,.25);display:inline-block}}
.cp{{font-family:Fraunces;font-weight:800;font-size:104px;line-height:1.05;color:#fff;text-align:center;
  text-shadow:0 4px 16px rgba(0,0,0,.6),0 2px 3px rgba(0,0,0,.5);letter-spacing:-1px}}
.cp .pk{{color:#fff}}
</style>"""
key = lambda s: re.sub(r"\[(.+?)\]", r'<span class="pk">\1</span>', s)

rows = [l.split(None, 4) for l in open(os.path.join(HERE, "edl.txt")) if l.strip() and not l.startswith("#")]
E, t, caps = [CSS], 0.0, []
INSPO = os.path.join(sys.argv[1], "inspo.jpg")
HOOK = float(rows[0][3])
# Hook — hiện đủ từ 0s, đặt nửa dưới để không che mặt. 2 font: Dancing (chữ tay) + Fraunces (đậm); động từ/từ khoá tô hồng.
E.append(el(-1, HOOK - 0.04, 0, 1020, '<div style="width:1080px;height:900px;background:linear-gradient(rgba(0,0,0,0),rgba(0,0,0,.6))"></div>'))
E.append(el(-1, HOOK - 0.04, 0, 1130, '<div class="hk">'
            '<div class="s" style="font-size:88px">POV: I</div>'
            '<div class="b" style="font-size:138px;margin-top:-6px"><span class="pk">left</span> <span class="cream">corporate</span></div>'
            '<div style="margin-top:6px"><span class="s" style="font-size:96px">to </span>'
            '<span class="b pk" style="font-size:128px">do nails</span><span class="s" style="font-size:80px"> 💅</span></div>'
            '</div>', w=1080))
for n, src, ss, d, rest in rows:
    d = float(d); parts = rest.split()
    if parts[0] != "-":
        ts, cap = " ".join(parts[:2]), " ".join(parts[2:])
        if ts != "~ ~": E.append(el(t + 0.03, t + d - 0.04, 0, 200, f'<div style="width:1080px;text-align:center"><span class="ts">⏱ {ts}</span></div>', w=1080))
        if cap == "=":  # jump cut: giữ nguyên chữ của cut trước
            caps[-1][1] = t + d - 0.04
        else:
            caps.append([t + 0.12, t + d - 0.04, cap])
        if src == "IMG_3693.MOV":  # ảnh inspo từ Pinterest
            E.append(el(t + 0.5, t + d - 0.04, 50, 330, paper(f'<img src="file://{INSPO}" style="width:380px;display:block">'
                     '<div class="hand" style="text-align:center;margin-top:8px">📌 the inspo</div>'), rot=-4, w=460))
    t += d
for t0, t1, cap in caps:
    E.append(el(t0, t1, 60, 1290, f'<div class="cp" style="width:960px">{key(cap)}</div>', w=960))
build(E, [], os.path.join(sys.argv[1], "overlay.html"))
