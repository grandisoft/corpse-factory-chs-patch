# -*- coding: utf-8 -*-
"""从脚本对象中提取所有长度前缀串，按频次找疑似角色 ID"""
import sys, struct, collections
sys.stdout.reconfigure(encoding='utf-8')
import UnityPy

ORIG = r"G:/SteamLibrary/steamapps/common/CORPSE FACTORY/CORPSE FACTORY_Data/backup_original/resources.assets"
LINE = [b'CommandScriptLine', b'CommentScriptLine', b'LabelScriptLine',
        b'GenericTextScriptLine', b'EmptyScriptLine']

env = UnityPy.load(ORIG)
cnt = collections.Counter()
objs = 0
for o in env.objects:
    if o.type.name != "MonoBehaviour": continue
    b = o.get_raw_data()
    if not any(struct.pack("<i", len(c)) + c in b for c in LINE):
        continue
    objs += 1
    p = 0; n = len(b)
    while p + 4 <= n:
        k = struct.unpack_from("<i", b, p)[0]
        if 1 <= k <= 200 and p + 4 + k <= n:
            try:
                t = b[p+4:p+4+k].decode("utf-8")
            except Exception:
                p += 1; continue
            if all(ch.isprintable() for ch in t):
                cnt[t] += 1
        p += 1
print("脚本对象数:", objs, " 不同串:", len(cnt))
cand = [(n, t) for t, n in cnt.items() if 2 <= len(t) <= 20 and " " not in t and t.isascii() and t[0].isalpha()]
cand.sort(reverse=True)
print("--- 高频短 ASCII 串 (疑似角色ID) ---")
for n, t in cand[:80]:
    print("%6d  %r" % (n, t))
