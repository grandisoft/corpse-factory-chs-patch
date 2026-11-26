# -*- coding: utf-8 -*-
"""用原版 resources.assets 的 AudioClip 名反推 voice id 算法与输入口径"""
import sys, json, re
sys.stdout.reconfigure(encoding='utf-8')
import UnityPy

M32 = 0xFFFFFFFF
def i32(v):
    v &= M32
    return v - 0x100000000 if v & 0x80000000 else v

def phc(s):
    if not s: return 0
    n = len(s); h = i32(n); odd = n & 1; pairs = n >> 1; i = 0
    while pairs > 0:
        h = i32(h + ord(s[i]))
        t = i32((ord(s[i+1]) << 11) ^ h)
        h = i32((h << 16) ^ t)
        i += 2
        h = i32(h + ((h & M32) >> 11))
        pairs -= 1
    if odd:
        h = i32(h + ord(s[i]))
        h = i32(h ^ (h << 11))
        h = i32(h + ((h & M32) >> 17))
    h = i32(h ^ (h << 3)); h = i32(h + ((h & M32) >> 5))
    h = i32(h ^ (h << 4)); h = i32(h + ((h & M32) >> 17))
    h = i32(h ^ (h << 25)); h = i32(h + ((h & M32) >> 6))
    return h

def px(s):
    return "%x" % (phc(s) & M32)

GAME = r"G:/SteamLibrary/steamapps/common/CORPSE FACTORY/CORPSE FACTORY_Data"
ORIG = r"G:/SteamLibrary/steamapps/common/CORPSE FACTORY/CORPSE FACTORY_Data/backup_original/resources.assets"

env = UnityPy.load(ORIG)
clips = set()
for o in env.objects:
    if o.type.name == "AudioClip":
        clips.add(o.read().m_Name)
hexclips = set(c for c in clips if re.match(r"^[0-9a-f]{6,8}$", c))
print("clips=%d  hex-like=%d" % (len(clips), len(hexclips)))

occ = json.load(open("occurrences.json", encoding="utf-8"))
print("occurrences:", len(occ), "keys:", list(occ[0].keys()) if isinstance(occ, list) else type(occ))
