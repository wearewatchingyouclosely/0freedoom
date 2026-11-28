#!/usr/bin/env python3
"""Generate Freedoom Zero's two engine config files.

Crispy Doom stores every key_* setting as an **original DOS scancode (0-127)**,
which it runs through scantokey[] in src/m_config.c on load. Values >= 128
become 0, i.e. unbound. So bindings are written here by key name and converted,
never by hand.
"""
import os, sys

# scancode -> name, transcribed from scantokey[] in crispy-doom src/m_config.c.
SCAN = {
    1: "ESC", 2: "1", 3: "2", 4: "3", 5: "4", 6: "5", 7: "6", 8: "7", 9: "8",
    10: "9", 11: "0", 12: "-", 13: "=", 14: "BACKSPACE", 15: "TAB",
    16: "Q", 17: "W", 18: "E", 19: "R", 20: "T", 21: "Y", 22: "U", 23: "I",
    24: "O", 25: "P", 26: "[", 27: "]", 28: "ENTER", 29: "CTRL", 30: "A",
    31: "S", 32: "D", 33: "F", 34: "G", 35: "H", 36: "J", 37: "K", 38: "L",
    39: ";", 40: "'", 41: "`", 43: "\\", 44: "Z", 45: "X", 46: "C", 47: "V",
    48: "B", 49: "N", 50: "M", 51: ",", 52: ".", 53: "/", 54: "SHIFT",
    56: "ALT", 57: "SPACE", 58: "CAPSLOCK",
    59: "F1", 60: "F2", 61: "F3", 62: "F4", 63: "F5", 64: "F6", 65: "F7",
    66: "F8", 67: "F9", 68: "F10", 87: "F11", 88: "F12",
    71: "HOME", 72: "UP", 73: "PGUP", 75: "LEFT", 77: "RIGHT", 79: "END",
    80: "DOWN", 81: "PGDN", 82: "INS", 83: "DEL", 126: "PRTSCR",
}
CODE = {name: scan for scan, name in SCAN.items()}

def key(name):
    if name not in CODE:
        sys.exit(f"no scancode for {name!r}")
    return CODE[name]

# --- the control scheme -------------------------------------------------
# F/Z/X/C is the CardputerZero's own direction cluster: it is what the Fn
# arrow legend sits on, what the stock apps use, and what the existing
# DOOM Zero app binds by default (forward F, back X, left Z, right C,
# fire SPACE, use E). We follow it so muscle memory carries across apps.
VANILLA = {
    "key_up": "F", "key_down": "X", "key_left": "Z", "key_right": "C",
    "key_strafeleft": "D", "key_straferight": "G",
    "key_alt_up": "UP", "key_alt_down": "DOWN",          # Fn arrow layer
    "key_alt_strafeleft": "LEFT", "key_alt_straferight": "RIGHT",
    "key_fire": "SPACE", "key_use": "E", "key_jump": "M",
    "key_speed": "SHIFT", "key_strafe": "ALT",
}
EXTENDED = {
    "key_menu_activate": "ESC", "key_menu_back": "BACKSPACE",
    "key_menu_up": "F", "key_menu_down": "X",
    "key_menu_left": "Z", "key_menu_right": "C",
    "key_menu_forward": "ENTER", "key_menu_confirm": "Y", "key_menu_abort": "N",
    "key_menu_screenshot": "K", "key_menu_help": "H",
    "key_map_toggle": "TAB", "key_pause": "P",
    "key_weapon1": "1", "key_weapon2": "2", "key_weapon3": "3",
    "key_weapon4": "4", "key_weapon5": "5", "key_weapon6": "6",
    "key_weapon7": "7",
    "key_prevweapon": ",", "key_nextweapon": ".",
    # Moved off their defaults 'm' and 'c', which collide with jump and turn-right.
    "key_map_mark": "B", "key_map_clearmark": "V",
}
VANILLA_PLAIN = {
    "mouse_sensitivity": 5, "sfx_volume": 8, "music_volume": 8,
    "show_messages": 1, "use_mouse": 0, "use_joystick": 0,
    # 16 = Crispy HUD (overlay), no face, spread to the widescreen edges.
    # >=12 turns the overlay HUD on; 12/13/14 are face / no-face / variant, and
    # +3 spreads them to the screen edges. 10 would be the classic status bar,
    # which costs 32 of the panel's 170 rows.
    "screenblocks": 16, "detaillevel": 0, "usegamma": 2,
    "snd_channels": 8, "snd_musicdevice": 3, "snd_sfxdevice": 3,
}
EXTENDED_PLAIN = {
    "video_driver": '""', "fullscreen": 1, "aspect_ratio_correct": 1,
    "integer_scaling": 0, "force_software_renderer": 0, "png_screenshots": 1,
    "crispy_widescreen": 1, "crispy_hires": 0, "crispy_smoothscaling": 0,
    "crispy_crosshair": 1, "crispy_defaultskill": 2,
    "crispy_jump": 1,      # 0 off, 1 low (Heretic-style), 2 high
    "crispy_coloredhud": 3,  # COLOREDHUD_BOTH: colour-codes health/ammo
}

def write(path, plain, binds):
    lines = [f"{k:<30}{v}" for k, v in plain.items()]
    lines += [f"{k:<30}{key(v):<6}# {v}" for k, v in binds.items()]
    open(path, "w").write("\n".join(lines) + "\n")
    print(f"{path}: {len(lines)} settings")

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else \
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                     "packaging/usr/share/0freedoom")
    write(os.path.join(out, "default.cfg"), VANILLA_PLAIN, VANILLA)
    write(os.path.join(out, "crispy-doom.cfg"), EXTENDED_PLAIN, EXTENDED)
