import sys; sys.path.insert(0, "."); from geo_lib import *
for s in sys.argv[1:]:
    s = "STATE_" + s
    print(s, " ".join("%s:%s:%d,%d%s" % (p, v_owner.get(p, "-"), cen[p][0], cen[p][1], "c" if coastal(p) else "") for p in sorted(sr[s], key=lambda p: (v_owner.get(p, ""), cen[p][1], cen[p][0]))))
