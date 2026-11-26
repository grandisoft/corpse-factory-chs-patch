# -*- coding: utf-8 -*-
"""实现 PersistentHashCode / PersistentHexCode，并比对 AudioClip 名"""
import sys, json, hashlib
sys.stdout.reconfigure(encoding='utf-8')
import UnityPy

M32 = 0xFFFFFFFF
def i32(v):
    v &= M32
    return v - 0x100000000 if v & 0x80000000 else v

def persistent_hash_code(s):
    """严格按 IL 还原 (Naninovel.CryptoUtils.PersistentHashCode)"""
    if not s:
        return 0
    n = len(s)
    h = i32(n)
    odd = n & 1
    pairs = n >> 1
    i = 0
    while pairs > 0:
        h = i32(h + ord(s[i]))
        t = i32((ord(s[i+1]) << 11) ^ h)
        h = i32((h << 16) ^ t)
        i += 2
        h = i32(h + ((h & M32) >> 11))
        pairs -= 1
    if odd == 1:
        h = i32(h + ord(s[i]))
        h = i32(h ^ (h << 11))
        h = i32(h + ((h & M32) >> 17))
    h = i32(h ^ (h << 3))
    h = i32(h + ((h & M32) >> 5))
    h = i32(h ^ (h << 4))
    h = i32(h + ((h & M32) >> 17))
    h = i32(h ^ (h << 25))
    h = i32(h + ((h & M32) >> 6))
    return h

def persistent_hex(s):
    return "%08x" % (persistent_hash_code(s) & M32)

DATA = r"G:/SteamLibrary/steamapps/common/CORPSE FACTORY/CORPSE FACTORY_Data/resources.assets"

env = UnityPy.load(DATA)
clips = []
for o in env.objects:
    if o.type.name != "AudioClip":
        continue
    try:
        d = o.read()
        clips.append(d.m_Name)
    except Exception as e:
        clips.append("<err:%s>" % e)

print("AudioClip 数量:", len(clips))
print("前 20 个名字:", clips[:20])

# 统计命名形态
import re
pat_hex8 = re.compile(r"^[0-9a-f]{8}$")
hexlike = [c for c in clips if pat_hex8.match(c)]
print("纯 8 位 hex 形态:", len(hexlike), "示例:", hexlike[:10])
others = [c for c in clips if not pat_hex8.match(c)]
print("非 hex 形态:", len(others), "示例:", others[:20])
