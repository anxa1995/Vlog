"""Bản dựng gốc -> edl.json (trang edit cũng lưu đúng định dạng này)."""
import json, os
C = """23.mp4 0.8 2.6 |
04.mp4 0.3 1.7 | there's a gift shop inside a dinosaur
07.mp4 0.3 1.6 | =
09.mp4 1.2 1.6 |
11.mp4 1.3 2.0 | so many choices
08.mp4 0.9 1.8 | quick test drive
13.mp4 0.2 1.9 |
15.mp4 0.5 2.7 | the big purple one
17.mp4 0.75 2.2 | Santa Rex!
20.jpg 0 1.5 |
25.mp4 0.3 2.2 | um... hello?
27.mp4 0 1.7 | =
31.mp4 0 2.2 | that one! that one!
33.jpg 0 1.4 | made a friend
35.mp4 0 1.7 | don't go in there...
37.jpg 0 1.6 | too late
39.jpg 0 1.8 | fresh out of the egg
42.mp4 1.6 2.6 | whoa
43.jpg 0 1.4 | =
45.mp4 3.9 2.3 |
47.mp4 0 1.5 | hi, triceratops
51.mp4 0.4 1.7 | climbing up inside the T. rex
52.mp4 0.3 1.5 | =
53.jpg 0 1.9 | made it to the teeth
57.mp4 2.6 2.4 | found treasure
59.jpg 0 2.8 | bye, dinos. see you next time"""
cuts = []
for l in C.splitlines():
    a, cap = l.split("|"); s, st, d = a.split()
    cuts.append({"src": s, "start": float(st), "dur": float(d), "cap": cap.strip()})
json.dump({"hook": ["Christmas Eve", "with the dinosaurs"], "music": "monkeys", "musicVol": 45, "realVol": 100, "note": "", "cuts": cuts},
          open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "edl.json"), "w"), ensure_ascii=False, indent=1)
print(round(sum(c["dur"] for c in cuts), 2), "s")
