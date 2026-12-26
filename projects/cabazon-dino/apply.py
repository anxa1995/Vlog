"""Ghi bản sửa đã lưu từ trang edit (JSON doc edits/current, stdin) vào edl.json."""
import json, os, sys
d = json.load(sys.stdin); p = os.path.dirname(os.path.abspath(__file__)) + "/edl.json"; E = json.load(open(p))
E.update({k: d[k] for k in ("hook", "music", "musicVol", "realVol", "note") if k in d})
E["cuts"] = [{"src": c["src"], "start": float(c["start"]), "dur": float(c["dur"]), "cap": c["cap"]} for c in d["cuts"]]
json.dump(E, open(p, "w"), ensure_ascii=False, indent=1)
