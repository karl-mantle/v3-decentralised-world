import json, os, sys
cx, cy = json.load(open(os.path.join(os.path.dirname(__file__), sys.argv[1])))
def f(lo, la): return [1, lo, la, lo*lo, lo*la, la*la]
def pt(lo, la):
    v = f(lo, la); return (round(sum(a*b for a, b in zip(cx, v))), round(sum(a*b for a, b in zip(cy, v))))
for arg in sys.argv[2:]:
    name, la, lo = arg.split(":")
    print(name, pt(float(lo), float(la)))
