#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""最终构建：中文文本 + CJK 字体 + 配音地址重映射"""
import sys, os, json, struct, re
sys.stdout.reconfigure(encoding='utf-8')

import importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("b", os.path.join(HERE, "40_build_final.py"))
b = importlib.util.module_from_spec(spec); spec.loader.exec_module(b)
spec2 = importlib.util.spec_from_file_location("v", os.path.join(HERE, "139_voice_map_build.py"))
v = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(v)

from UnityPy import Environment

DATA = r"G:/SteamLibrary/steamapps/common/CORPSE FACTORY/CORPSE FACTORY_Data"
IN = os.path.join(DATA, "backup_original", "resources.assets")
OUT = os.path.join(HERE, "build_final3")

def main():
    trans = json.load(open(os.path.join(HERE, "translations_complete.json"), encoding="utf-8"))
    mapping = json.load(open(os.path.join(HERE, "voice_hash_map.json"), encoding="utf-8"))
    extra_path = os.path.join(HERE, "voice_extra_map.json")
    if os.path.exists(extra_path):
        mapping.update(json.load(open(extra_path, encoding="utf-8")))
    print("配音 hash 映射:", len(mapping))

    env = Environment(IN)
    b.inject_text(env, trans)
    ttf = b.build_subset(set("".join(trans.values())) | set(chr(c) for c in range(0x20,0x7f)))
    b.inject_font(env, ttf)

    # 1) 资源目录：Naninovel/Voice/<old> -> <new>
    n_catalog = 0
    for obj in env.objects:
        if obj.path_id != 9174:
            continue
        raw = obj.get_raw_data()
        reps = v.build_replacements(raw, mapping)
        if reps:
            obj.set_raw_data(v.apply_reps(raw, reps))
            n_catalog = len(reps)
    print("配音目录地址替换:", n_catalog)

    # 2) AudioClip 自身 m_Name（保持与目录一致，避免按名字查找时失配）
    n_names = 0
    for obj in env.objects:
        if obj.type.name != "AudioClip":
            continue
        raw = obj.get_raw_data()
        reps = []
        ln = struct.unpack_from("<i", raw, 0)[0]
        if 1 <= ln <= 64 and 4 + ln <= len(raw):
            try:
                nm = raw[4:4+ln].decode("ascii")
            except Exception:
                continue
            new = mapping.get(nm)
            if new and new != nm:
                nb = new.encode("ascii")
                reps.append((0, b.align4(4+ln), struct.pack("<i", len(nb)) + nb
                             + b"\x00" * (b.align4(4+len(nb)) - (4+len(nb)))))
        if reps:
            obj.set_raw_data(v.apply_reps(raw, reps))
            n_names += 1
    print("AudioClip 名称替换:", n_names)

    os.makedirs(OUT, exist_ok=True)
    env.save(out_path=OUT)
    print("saved ->", OUT)

if __name__ == "__main__":
    main()
