import re, sys
import os
SRC = os.environ.get("CRISPY_SRC", "crispy-doom/src/m_config.c")
src = open(SRC).read()

def names_between(start_marker, end_marker):
    i = src.index(start_marker)
    j = src.index(end_marker, i)
    return set(re.findall(r'CONFIG_VARIABLE_\w+\(\s*([a-zA-Z_0-9]+)\s*[,)]', src[i:j]))

doom = names_between("doom_defaults_list[]", "static default_collection_t doom_defaults")
extra = names_between("extra_defaults_list[]", "static default_collection_t extra_defaults")

ours = {}
for path, which in (("default.cfg", "default.cfg"), ("crispy-doom.cfg", "crispy-doom.cfg")):
    full = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "packaging/usr/share/0freedoom", path)
    for line in open(full):
        line = line.strip()
        if line and not line.startswith("#"):
            ours[line.split()[0]] = which

print(f"{'variable':<28} {'we put it in':<16} {'engine wants':<16} verdict")
bad = 0
for v, where in sorted(ours.items()):
    want = "default.cfg" if v in doom else ("crispy-doom.cfg" if v in extra else "NOT FOUND")
    ok = (want == where)
    if not ok: bad += 1
    print(f"{v:<28} {where:<16} {want:<16} {'ok' if ok else '<<< WRONG'}")
print(f"\n{bad} misplaced")
