"""Đồ hoạ vlog 3 set day (không mốc giờ). Chạy: python3 graphics.py <work_dir>"""
import glob, math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "pipeline", "gfx"))
from lib import *

PINK = "#ff5c93"
CG = glob.glob(f"{FONTS}/*cormorant*/**/files/cormorant-garamond-latin-700-italic.woff2", recursive=True)[0]
CSS = f"""<style>
@font-face{{font-family:'Corm';src:url('file://{CG}') format('woff2');font-weight:700;font-style:italic}}
.hk{{width:1080px;text-align:center}}
.hk .s{{font-family:Corm;font-style:italic;font-weight:700;color:#fff;letter-spacing:1px;text-shadow:0 3px 12px rgba(0,0,0,.6),0 1px 2px rgba(0,0,0,.6)}}
.hk .b{{font-family:Fraunces;font-weight:800;color:#fff;letter-spacing:-2px;line-height:1;text-shadow:0 4px 18px rgba(0,0,0,.5)}}
.pk{{position:relative;display:inline-block;z-index:0;padding:0 10px}}
.pk::before{{content:"";position:absolute;left:0;right:0;bottom:6%;height:58%;background:{PINK};z-index:-1;border-radius:6px;transform:rotate(-1.5deg)}}
.cream{{color:#f8eda0}}
.ts{{font-family:Mono;font-weight:500;font-size:58px;color:#2a2620;background:rgba(248,228,92,.95);padding:10px 30px;
  box-shadow:0 6px 14px rgba(0,0,0,.25);display:inline-block}}
.cp{{font-family:Fraunces;font-weight:800;font-size:104px;line-height:1.05;color:#fff;text-align:center;
  text-shadow:0 4px 16px rgba(0,0,0,.6),0 2px 3px rgba(0,0,0,.5);letter-spacing:-1px}}
.mood{{position:relative;width:470px;height:520px}}
.mood .tag{{position:absolute;left:40px;top:410px;font-family:Corm;font-style:italic;font-weight:300;font-size:72px;color:#fff;
  text-shadow:0 2px 10px rgba(0,0,0,.7);white-space:nowrap}}
.mood .lb{{position:absolute;left:60px;top:0;font-family:Mono;font-weight:500;font-size:34px;color:#2a2620;background:#fbf6ea;
  padding:6px 18px;box-shadow:0 6px 14px rgba(0,0,0,.25);transform:rotate(-4deg)}}
.tile{{border:10px solid #fff;box-shadow:0 12px 26px rgba(0,0,0,.35)}}
.tile img{{display:block}}
</style>"""
key = lambda s: re.sub(r"\[(.+?)\]", r'<span class="pk">\1</span>', s)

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

strand = "".join(pearl(180 + 165*math.cos(math.radians(a)), 165 + 165*math.sin(math.radians(a)), 20) for a in range(0, 360, 20))
MOOD = ('<div style="position:relative;width:1000px;height:360px">'
        '<svg width="360" height="360" viewBox="0 0 360 360" style="position:absolute;left:0;top:0;overflow:visible;filter:drop-shadow(0 8px 12px rgba(0,0,0,.35))">'
        '<defs><radialGradient id="pg" cx="38%" cy="35%" r="70%"><stop offset="0" stop-color="#ffffff"/>'
        '<stop offset=".45" stop-color="#fbeef2"/><stop offset=".8" stop-color="#e9d3e6"/><stop offset="1" stop-color="#c9b2c8"/></radialGradient></defs>'
        + rose(180, 175, 230) + strand + '</svg>'
        '<div class="paper" style="position:absolute;left:390px;top:70px;width:540px;padding:26px 34px 22px;transform:rotate(2deg)"><i class="tape"></i>'
        '<div class="mono">inspo ✦</div>'
        '<div style="font-family:Corm;font-style:italic;font-weight:300;font-size:96px;line-height:1;color:#2c2620">pearl × rose</div>'
        '<svg width="470" height="40" style="display:block;margin-top:6px">' + "".join(pearl(22 + i*38, 20, 14) for i in range(12)) + '</svg>'
        '</div></div>')

rows = [l.split(None, 4) for l in open(os.path.join(HERE, "edl.txt")) if l.strip() and not l.startswith("#")]
E, t, caps = [CSS], 0.0, []
SETS = {"04": "set 01 · Christmas art", "18": "set 02 · gingerbread cat-eye", "24": "set 03 · silver chrome"}
HOOK = float(rows[0][3])
# Hook — hiện đủ từ 0s, nửa dưới để không che mặt. "POV: I" / "to": Cormorant nghiêng đậm; từ khoá: Fraunces đậm + tô hồng.
E.append(el(-1, HOOK - 0.04, 0, 1020, '<div style="width:1080px;height:900px;background:linear-gradient(rgba(0,0,0,0),rgba(0,0,0,.55))"></div>'))
E.append(el(-1, HOOK - 0.04, 0, 1150, '<div class="hk">'
            '<div class="s" style="font-size:100px">POV: a</div>'
            '<div class="b" style="font-size:140px;margin-top:4px"><span class="pk">3-set</span> <span class="cream">day</span></div>'
            '<div style="margin-top:10px"><span class="s" style="font-size:100px">before&nbsp;</span>'
            '<span class="b pk" style="font-size:118px">Christmas</span><span class="s" style="font-size:70px"> 🎄</span></div>'
            '</div>', w=1080))
for n, src, ss, d, rest in rows:
    d = float(d); parts = rest.split()
    if parts[0] != "-":
        ts, cap = " ".join(parts[:2]), " ".join(parts[2:])
        if n in SETS:  # nhãn tách bộ móng
            E.append(el(t + 0.03, t + d - 0.04, 0, 200, f'<div style="width:1080px;text-align:center"><span class="ts">{SETS[n]}</span></div>', w=1080))
        if ts != "~ ~":
            E.append(el(t + 0.03, t + d - 0.04, 0, 200, f'<div style="width:1080px;text-align:center"><span class="ts">⏱ {ts}</span></div>', w=1080))
        if cap == "=":  # jump cut: giữ nguyên chữ của cut trước
            caps[-1][1] = t + d - 0.04
        else:
            caps.append([t + 0.12, t + d - 0.04, cap])
        if False:  # collage inspo: aura đỏ, mắt mèo xanh, lửa, kim tuyến đỏ
            M = os.path.abspath(os.path.join(sys.argv[1], "mood"))
            tile = lambda f, sz: f'<div class="tile"><img src="file://{M}/{f}" style="width:{sz}px;height:{sz}px;object-fit:cover"></div>'
            for k, (f, x, y, sz, r) in enumerate([("t_aura.jpg", 770, 330, 270, 3), ("t_cateye.jpg", 790, 660, 250, -4),
                                                  ("t_flame.jpg", 770, 1460, 270, -3), ("t_glit.jpg", 520, 1620, 240, 4)]):
                E.append(el(t + 0.25 + k*0.12, t + d - 0.04, x, y, tile(f, sz), rot=r, w=sz + 20))
    t += d
for t0, t1, cap in caps:
    E.append(el(t0, t1, 60, 1290, f'<div class="cp" style="width:960px">{key(cap)}</div>', w=960))
build(E, [], os.path.join(sys.argv[1], "overlay.html"))
