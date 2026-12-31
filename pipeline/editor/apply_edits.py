"""Ghi bản sửa từ trang edit (JSON 1 vlog) vào edl.txt (+ nhãn SETS trong graphics.py).
usage: python3 apply_edits.py <edits.json> <project_dir>"""
import json, re, sys
d = json.load(open(sys.argv[1])); P = sys.argv[2]
head = [l for l in open(f"{P}/edl.txt") if l.startswith("#")]
h = d["hookCut"]; rows = [f"00 {h['src']:<7} {h['start']:<5} {h['dur']:<4} -          -"]
sets = {}
for i, c in enumerate(d["cuts"], 1):
    n = f"{i:02d}"; cap = c["cap"].strip()  # trống = không chữ
    if c.get("set", "").strip(): sets[n] = c["set"].strip()
    rows.append(f"{n} {c['src']:<7} {c['start']:<5} {c['dur']:<4} ~ ~        {cap}")
open(f"{P}/edl.txt", "w").write("".join(head) + "\n".join(rows) + "\n")
g = open(f"{P}/graphics.py").read()
g = re.sub(r"SETS = \{.*?\}", "SETS = " + json.dumps(sets, ensure_ascii=False), g, count=1)
open(f"{P}/graphics.py", "w").write(g)
print(f"{len(rows)} cuts, sets={sets}")
