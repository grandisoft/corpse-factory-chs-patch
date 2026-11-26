# -*- coding: utf-8 -*-
"""验证 voice id = PersistentHexCode(AutoVoiceId + AuthorId + Text)"""
import sys, json, re, struct, collections
sys.stdout.reconfigure(encoding='utf-8')
import UnityPy, importlib.util
spec = importlib.util.spec_from_file_location('vm', '122_voice_match.py')
vm = importlib.util.module_from_spec(spec); spec.loader.exec_module(vm)
px = vm.px
M32 = vm.M32; i32 = vm.i32

ORIG = r"G:/SteamLibrary/steamapps/common/CORPSE FACTORY/CORPSE FACTORY_Data/backup_original/resources.assets"
env = UnityPy.load(ORIG)
clips = set()
for o in env.objects:
    if o.type.name == "AudioClip":
        clips.add(o.read().m_Name)
hexclips = set(c for c in clips if re.match(r"^[0-9a-f]{6,8}$", c))

# 候选 author id
authors = ["", "NORIKO","KOJIRO","TOMOE","SHINYA","AOI","JUNPEI","EMI","KENJI","FUJIKAWA","MOMO",
           "PHONE_NORIKO","PHONE_KOJIRO","PHONE_AOI","CHAT_NORIKO","CHAT_KOJIRO","CHAT_AOI",
           "NORIKO_Formal_Sad_A","MainScript"]

occ = json.load(open("occurrences.json", encoding="utf-8"))
texts = []
seen = set()
for o in occ:
    t = o["text"]
    if t in seen: continue
    seen.add(t); texts.append(t)
print("候选文本:", len(texts), " clip:", len(hexclips))

found = []
for a in authors:
    for t in texts:
        if px(a + t) in hexclips:
            found.append((a, t, px(a + t)))
    print("  author=%-12r 累计命中 %d" % (a, len(found)))
print("总命中:", len(found))
for a, t, h in found[:10]:
    print("  %-10r %r -> %s" % (a, t[:60], h))
