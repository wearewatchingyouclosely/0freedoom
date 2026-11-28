import re, sys
src = open("/tmp/claude-1000/-home-mitch-Documents-cardputer-zero/ca70e6b2-1bd8-4bf6-ac82-701cd90b40be/scratchpad/engines/crispy-doom/src/m_config.c").read()
body = src[src.index("static const int scantokey[128]"):]
body = body[body.index("{")+1:body.index("};")]
body = re.sub(r"/\*.*?\*/", "", body, flags=re.S)
toks = [t.strip() for t in body.split(",") if t.strip()]
assert len(toks) == 128, len(toks)

doomkeys = dict(re.findall(r"#define\s+(KEY\w+)\s+(.+)", open("/tmp/claude-1000/-home-mitch-Documents-cardputer-zero/ca70e6b2-1bd8-4bf6-ac82-701cd90b40be/scratchpad/engines/crispy-doom/src/doomkeys.h").read()))

def resolve(t):
    if t.startswith("'"):
        return f"'{t[1:-1]}' = {ord(t[1:-1].replace(chr(92)+chr(92), chr(92)))}"
    if t.isdigit():
        return t
    return t  # named constant

bad = 0
for path in ("packaging/usr/share/0freedoom/default.cfg",
             "packaging/usr/share/0freedoom/crispy-doom.cfg"):
    for line in open(path):
        m = re.match(r"(key_\S+)\s+(\d+)\s+# (\S+)", line.strip())
        if not m: continue
        name, scan, label = m[1], int(m[2]), m[3]
        got = toks[scan]
        if got == "0":
            print(f"  !! {name:<24} scancode {scan} ({label}) -> UNBOUND"); bad += 1
        else:
            print(f"  ok {name:<24} scancode {scan:>3} ({label:<9}) -> {resolve(got)}")
print(f"\n{bad} broken bindings")
