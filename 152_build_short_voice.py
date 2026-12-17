# -*- coding: utf-8 -*-
"""v2.0.2 构建：把 151 生成的短台词配音映射增量应用到当前已部署版。

基线必须是当前游戏目录里的 v2.0.1 文件（已含完整汉化 + v2.0.0 配音映射 +
v2.0.1 混音器音量修复），只补做 short 台词的 412 条增量替换：
  - resources.assets pid 9174 的 Naninovel/Voice/<old> 目录地址
  - globalgamemanagers ResourceManager.m_Container 的 naninovel/voice/<old> key
不改文本、不改字体、不改 AudioClip 名、不改混音器。
"""
import os, sys, json, struct, importlib.util
sys.stdout.reconfigure(encoding='utf-8')
import UnityPy

HERE = os.path.dirname(os.path.abspath(__file__))
GAME_DATA = r"G:/SteamLibrary/steamapps/common/CORPSE FACTORY/CORPSE FACTORY_Data"
IN_RES = os.path.join(GAME_DATA, "resources.assets")
IN_GGM = os.path.join(GAME_DATA, "globalgamemanagers")
OUT = os.path.join(HERE, "build_shortvoice")

spec = importlib.util.spec_from_file_location("v", os.path.join(HERE, "139_voice_map_build.py"))
v = importlib.util.module_from_spec(spec); spec.loader.exec_module(v)

def main():
    extra = json.load(open(os.path.join(HERE, "voice_short_extra.json"), encoding="utf-8"))
    os.makedirs(OUT, exist_ok=True)

    # ---- resources.assets ----
    env = UnityPy.load(IN_RES)
    n_res = 0
    for obj in env.objects:
        if obj.path_id != 9174:
            continue
        raw = obj.get_raw_data()
        reps = v.build_replacements(raw, extra)
        if reps:
            obj.set_raw_data(v.apply_reps(raw, reps))
            n_res = len(reps)
    print("resources.assets 配音目录地址替换:", n_res)
    assert n_res == len(extra), f"expected {len(extra)} replacements, got {n_res}"
    res_out = os.path.join(OUT, "resources.assets")
    env.save(out_path=OUT)

    # ---- globalgamemanagers ----
    env2 = UnityPy.load(IN_GGM)
    n_ggm = 0
    for obj in env2.objects:
        if obj.type.name != "ResourceManager":
            continue
        t = obj.read_typetree()
        cont = t["m_Container"]
        newcont = []
        for key, val in cont:
            if key.startswith("naninovel/voice/"):
                old = key[len("naninovel/voice/"):]
                new = extra.get(old)
                if new and new != old:
                    key = "naninovel/voice/" + new
                    n_ggm += 1
            newcont.append((key, val))
        t["m_Container"] = newcont
        obj.save_typetree(t)
    print("globalgamemanagers 索引 key 替换:", n_ggm)
    assert n_ggm >= len(extra), f"expected >= {len(extra)} replacements, got {n_ggm}"
    ggm_out = os.path.join(OUT, "globalgamemanagers")
    os.replace(ggm_out, ggm_out) if False else None
    env2.save(out_path=OUT)
    print("saved", res_out, ggm_out)

if __name__ == "__main__":
    main()
