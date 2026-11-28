#!/usr/bin/env python3
"""Check app-builder.json against the CardputerZero store release contract.

Run from the project root before every publish.
"""
import json, os, re, sys
from PIL import Image

def main():
    j = json.load(open("app-builder.json")); s = j["store"]
    ctrl = open("packaging/DEBIAN/control").read()
    ok, bad = [], []
    def chk(cond, msg): (ok if cond else bad).append(msg)

    chk(re.fullmatch(r"[a-z0-9][a-z0-9.+-]+", j["package_name"]),
        f"package_name '{j['package_name']}' is a valid Debian name")
    cv = re.search(r"^Version: (.+)$", ctrl, re.M).group(1)
    chk(cv == j["version"], f"version matches DEBIAN/control ({cv} vs {j['version']})")
    chk(bool(s.get("summary")), "summary present")
    chk(re.fullmatch(r"[A-Z0-9]{4}", s["share_code"]), f"share_code '{s['share_code']}' well formed")
    chk(len(s["categories"]) in (1, 2), f"categories: {s['categories']}")
    need = {"camera", "microphone", "imu", "network", "additional_hardware",
            "background_service", "external_display"}
    chk(set(s["permissions"]) == need, "all seven permission keys present")
    chk(bool(s["author"].get("display_name")), "author.display_name present")
    chk(bool(s.get("source_repo")), "source_repo set")
    chk(bool(s.get("license")), "license set")

    if os.path.exists(s["icon"]):
        w, h = Image.open(s["icon"]).size
        chk(w == h and 128 <= w <= 512, f"icon {w}x{h} square, within 128-512")
    else:
        chk(False, f"icon missing: {s['icon']}")

    chk(bool(s["screenshots"]), "at least one screenshot listed")
    for p in s["screenshots"]:
        if os.path.exists(p):
            size = Image.open(p).size
            chk(size == (320, 170), f"{p} is {size[0]}x{size[1]} (must be 320x170)")
        else:
            chk(False, f"MISSING screenshot: {p}")

    chk("TODO" not in json.dumps(j), "no TODO placeholders")
    chk("m5stack" not in json.dumps(j).lower(), "no M5Stack identity in metadata")

    for m in ok: print("  +", m)
    for m in bad: print("  -", m)
    print(f"\n{len(ok)} passed, {len(bad)} blocking")
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main())
