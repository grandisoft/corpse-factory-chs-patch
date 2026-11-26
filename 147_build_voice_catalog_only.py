# -*- coding: utf-8 -*-
"""v2.0.0 正式构建步骤 2/2（resources.assets 侧）：在「已验证可用的完整汉化版」上
只重写配音目录地址，不动文本与字体。必须配合 149_patch_globalres_tree.py 一起发布，
两者缺一都会导致汉化后配音失效。"""
import sys, os, json, struct
sys.stdout.reconfigure(encoding='utf-8')
import importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("v", os.path.join(HERE,"139_voice_map_build.py"))
v = importlib.util.module_from_spec(spec); spec.loader.exec_module(v)
from UnityPy import Environment

IN = r"G:/SteamLibrary/steamapps/common/CORPSE FACTORY/CORPSE FACTORY_Data/resources.assets.prev_novoice"
OUT = os.path.join(HERE, "build_voicetest2")

def main():
    mp = json.load(open(os.path.join(HERE,"voice_hash_map.json"),encoding="utf-8"))
    env = Environment(IN)
    n1=n2=0
    for obj in env.objects:
        if obj.path_id == 9174:
            raw = obj.get_raw_data()
            reps = v.build_replacements(raw, mp)
            if reps:
                obj.set_raw_data(v.apply_reps(raw, reps)); n1=len(reps)
        if False and obj.type.name == "AudioClip":
            raw = obj.get_raw_data()
            ln = struct.unpack_from("<i",raw,0)[0]
            if 1<=ln<=64:
                try: nm = raw[4:4+ln].decode("ascii")
                except: continue
                new = mp.get(nm)
                if new and new!=nm:
                    nb=new.encode("ascii")
                    reps=[(0,(ln+3)&~3,struct.pack("<i",len(nb))+nb+b"\x00"*(((4+len(nb)+3)&~3)-(4+len(nb))))]
                    obj.set_raw_data(v.apply_reps(raw,reps)); n2+=1
    print("目录地址替换",n1,"AudioClip 改名",n2)
    os.makedirs(OUT,exist_ok=True)
    env.save(out_path=OUT)
    print("saved",OUT)

main()
