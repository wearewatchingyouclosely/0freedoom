import os, re, sys

src_path = os.environ.get("CRISPY_SRC", "crispy-doom/src/m_config.c")
doomkeys_path = os.environ.get(
    "CRISPY_DOOMKEYS",
    os.path.join(os.path.dirname(src_path), "doomkeys.h"),
)
src = open(src_path).read()
body = src[src.index("static const int scantokey[128]"):]
body = body[body.index("{") + 1:body.index("};")]
body = re.sub(r"/\*.*?\*/", "", body, flags=re.S)

# Split only on commas outside C char/string literals.
toks = []
start = 0
quote = None
escaped = False
for i, ch in enumerate(body):
    if escaped:
        escaped = False
    elif ch == "\\" and quote:
        escaped = True
    elif quote:
        if ch == quote:
            quote = None
    elif ch in ("'", '"'):
        quote = ch
    elif ch == ",":
        toks.append(body[start:i].strip())
        start = i + 1
toks.append(body[start:].strip())
toks = [t for t in toks if t]
assert len(toks) == 128, len(toks)

doomkeys = dict(re.findall(r"#define\s+(KEY\w+)\s+(.+)", open(doomkeys_path).read()))

def resolve(t):
    if t.startswith("'"):
        inner = t[1:-1]
        if inner == "\\'":
            return "'\\'' = 39"
        if inner == "\\\\":
            return "'\\\\' = 92"
        if len(inner) == 1:
            return f"'{inner}' = {ord(inner)}"
    if t.isdigit():
        return t
    return t

bad = 0
for path in ("packaging/usr/share/0freedoom/default.cfg",
             "packaging/usr/share/0freedoom/crispy-doom.cfg"):
    for line in open(path):
        m = re.match(r"(key_\S+)\s+(\d+)\s+# (\S+)", line.strip())
        if not m:
            continue
        name, scan, label = m[1], int(m[2]), m[3]
        got = toks[scan]
        if got == "0":
            print(f"  !! {name:<24} scancode {scan} ({label}) -> UNBOUND")
            bad += 1
        else:
            print(f"  ok {name:<24} scancode {scan:>3} ({label:<9}) -> {resolve(got)}")
print(f"\n{bad} broken bindings")
sys.exit(1 if bad else 0)
