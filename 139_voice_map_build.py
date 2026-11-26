# -*- coding: utf-8 -*-
"""修复配音：把资源目录中的 voice 地址从英文文本 hash 换成中文文本 hash"""
import sys, os, json, struct, re
sys.stdout.reconfigure(encoding='utf-8')

M32 = 0xFFFFFFFF
def phc_units(units):
    n = len(units)
    if not n: return 0
    h = n; pairs = n >> 1; odd = n & 1; i = 0
    while pairs:
        h = (h + units[i]) & M32
        t = ((units[i+1] << 11) ^ h) & M32
        h = (((h << 16) & M32) ^ t) & M32
        i += 2
        h = (h + (h >> 11)) & M32
        pairs -= 1
    if odd:
        h = (h + units[i]) & M32
        h = (h ^ ((h << 11) & M32)) & M32
        h = (h + (h >> 17)) & M32
    h = (h ^ ((h << 3) & M32)) & M32
    h = (h + (h >> 5)) & M32
    h = (h ^ ((h << 4) & M32)) & M32
    h = (h + (h >> 17)) & M32
    h = (h ^ ((h << 25) & M32)) & M32
    h = (h + (h >> 6)) & M32
    return h

def units(s):
    b = s.encode('utf-16-le')
    return [b[i] | (b[i+1] << 8) for i in range(0, len(b), 2)]

def voice_id(author, text):
    return "%x" % phc_units(units("Unassigned" + author + text))

def align4(n): return (n + 3) & ~3

def build_replacements(raw, mapping):
    """在 raw 中查找长度前缀字符串 `Naninovel/Voice/<old>` 并替换"""
    reps = []
    p = 0; n = len(raw)
    while p + 4 <= n:
        ln = struct.unpack_from("<i", raw, p)[0]
        if 1 <= ln <= 64 and p + 4 + ln <= n:
            try:
                s = raw[p+4:p+4+ln].decode("ascii")
            except Exception:
                p += 1; continue
            if s.startswith("Naninovel/Voice/"):
                old = s[len("Naninovel/Voice/"):]
                new = mapping.get(old)
                if new and new != old:
                    nb = ("Naninovel/Voice/" + new).encode("ascii")
                    reps.append((p, align4(4+ln), struct.pack("<i", len(nb)) + nb
                                 + b"\x00" * (align4(4+len(nb)) - (4+len(nb)))))
            p += align4(4+ln)
        else:
            p += 1
    return reps

def apply_reps(raw, reps):
    reps.sort(key=lambda r: r[0])
    for i in range(1, len(reps)):
        if reps[i][0] < reps[i-1][0] + reps[i-1][1]:
            raise RuntimeError("overlap")
    out = bytearray(); cur = 0
    for off, rsz, nr in reps:
        out += raw[cur:off]; out += nr; cur = off + rsz
    out += raw[cur:]
    return bytes(out)

def main():
    HERE = os.path.dirname(os.path.abspath(__file__))
    trans_map = json.load(open(os.path.join(HERE, "translations_complete.json"), encoding="utf-8"))
    voc = json.load(open(os.path.join(HERE, "voice_occurrences.json"), encoding="utf-8"))

    mapping = {}
    stats = {"translated":0, "same":0, "missing_zh":0, "collision":0, "no_voice":0}
    for o in voc:
        en = o["text"]; old = o["voice"]; author = o["author"]
        if not old:
            stats["no_voice"] += 1; continue
        zh = trans_map.get(en)
        if zh is None:
            stats["missing_zh"] += 1; continue
        new = voice_id(author, zh)
        if new == old:
            stats["same"] += 1; continue
        if old in mapping and mapping[old] != new:
            stats["collision"] += 1
            continue
        mapping[old] = new
        stats["translated"] += 1
    print("映射统计", stats, "唯一映射", len(mapping))
    json.dump(mapping, open(os.path.join(HERE,"voice_hash_map.json"),"w",encoding="utf-8"),
              ensure_ascii=False, indent=1)
    return mapping

if __name__ == "__main__":
    main()
