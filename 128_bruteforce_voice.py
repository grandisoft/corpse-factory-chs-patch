# -*- coding: utf-8 -*-
"""暴搜 voice id 输入：px(prefix + text) == 某个 clip 名"""
import sys, json, re, struct, collections
sys.stdout.reconfigure(encoding='utf-8')
import UnityPy

M32 = 0xFFFFFFFF
def phc(s):
    n = len(s)
    if n == 0: return 0
    h = n; odd = n & 1; pairs = n >> 1; i = 0
    while pairs:
        h = (h + ord(s[i])) & M32
        t = ((ord(s[i+1]) << 11) ^ h) & M32
        h = (((h << 16) & M32) ^ t) & M32
        i += 2
        h = (h + (h >> 11)) & M32
        pairs -= 1
    if odd:
        h = (h + ord(s[i])) & M32
        h = (h ^ ((h << 11) & M32)) & M32
        h = (h + (h >> 17)) & M32
    h = (h ^ ((h << 3) & M32)) & M32
    h = (h + (h >> 5)) & M32
    h = (h ^ ((h << 4) & M32)) & M32
    h = (h + (h >> 17)) & M32
    h = (h ^ ((h << 25) & M32)) & M32
    h = (h + (h >> 6)) & M32
    return h

def px(s): return "%x" % phc(s)

ORIG = r"G:/SteamLibrary/steamapps/common/CORPSE FACTORY/CORPSE FACTORY_Data/backup_original/resources.assets"
env = UnityPy.load(ORIG)
clips = set()
for o in env.objects:
    if o.type.name == "AudioClip":
        nm = o.read().m_Name
        if re.match(r"^[0-9a-f]{6,8}$", nm): clips.add(nm)
print("clip(hex) 数:", len(clips))

# 候选前缀：脚本对象里的短 ASCII 串
LINE = [b'CommandScriptLine', b'CommentScriptLine', b'LabelScriptLine',
        b'GenericTextScriptLine', b'EmptyScriptLine']
cnt = collections.Counter()
for o in env.objects:
    if o.type.name != "MonoBehaviour": continue
    b = o.get_raw_data()
    if not any(struct.pack("<i", len(c)) + c in b for c in LINE): continue
    p = 0; n = len(b)
    while p + 4 <= n:
        k = struct.unpack_from("<i", b, p)[0]
        if 1 <= k <= 24 and p + 4 + k <= n:
            try: t = b[p+4:p+4+k].decode("utf-8")
            except Exception: p += 1; continue
            if t.isascii() and t.replace("_","").isalnum() and t[0].isalpha():
                cnt[t] += 1
        p += 1

pres = set()
for t, c in cnt.items():
    if c >= 5:
        pres.add(t)
        pres.add(t.capitalize())
        pres.add(t.lower())
pres |= {"", "Noriko", "Kojiro", "Tomoe", "Shinya", "Aoi", "Junpei", "Emi", "Kenji"}
pres = sorted(pres)
print("候选前缀:", len(pres))

occ = json.load(open("occurrences.json", encoding="utf-8"))
texts, seen = [], set()
for o in occ:
    if o["text"] in seen: continue
    seen.add(o["text"]); texts.append(o["text"])
# 只取可能被配音的：PrintText 文本（有一定长度、含空格）
texts = [t for t in texts if len(t) > 3]
print("候选文本:", len(texts))

hits = []
for pre in pres:
    L = len(pre)
    for t in texts:
        if px(pre + t) in clips:
            hits.append((pre, t, px(pre + t)))
    if hits:
        print("  前缀 %-16r -> 命中 %d" % (pre, len(hits)))
print("总命中:", len(hits))
for h in hits[:15]: print("   %r + %r -> %s" % (h[0], h[1][:50], h[2]))
json.dump(hits, open("voice_hits.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
