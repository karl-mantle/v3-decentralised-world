import sys; sys.path.insert(0, "."); from geo_lib import *
s = "STATE_" + sys.argv[1]
out = []
for suf in sys.argv[2:]:
    m = [p for p in sr[s] if p.endswith(suf.upper())]
    out.append(("x" + m[0]) if len(m) == 1 else "?%s:%s" % (suf, m))
print(s, " ".join('"%s",' % o for o in out))
