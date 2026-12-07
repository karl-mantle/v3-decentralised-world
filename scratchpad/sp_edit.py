import re, sys
sys.path.insert(0, ".")
from geo_lib import *
P = M + "/_tools/state_splits.py"
t = open(P, encoding="utf-8").read()
def span(s):
    m = re.search(r'    "%s": \{[^\n]*\n.*?\n    \},\n' % s, t, re.S); assert m, s; return m.start(), m.end()
def get(s): a, b = span(s); return t[a:b]
def put(s, new):
    global t
    if '    "%s": {' % s in t:
        a, b = span(s); t = t[:a] + new + t[b:]
    else:
        t = t[:-2] + new + "}\n"
def drop(s):
    global t
    a, b = span(s); t = t[:a] + t[b:]
def rep(s, old, new):
    e = get(s); assert e.count(old) == 1, (s, old); put(s, e.replace(old, new))
def save():
    open(P, "w", encoding="utf-8", newline="\n").write(t)
