# -*- coding: utf-8 -*-
"""【已废弃，勿用于发布】裸字节替换 globalgamemanagers 的配音 key。

仅作失败记录保留：m_Container 是 (key, PPtr) 交替结构，PPtr 字段的字节
会打断纯字节扫描，导致只有一部分 key 被替换。请改用 149_patch_globalres_tree.py
（UnityPy typetree 正确重写）。
"""
import sys, os, json, struct
sys.stdout.reconfigure(encoding='utf-8')
import importlib.util
HERE=os.path.dirname(os.path.abspath(__file__))
spec=importlib.util.spec_from_file_location("v",os.path.join(HERE,"139_voice_map_build.py"))
v=importlib.util.module_from_spec(spec); spec.loader.exec_module(v)
from UnityPy import Environment

IN=r"G:/SteamLibrary/steamapps/common/CORPSE FACTORY/CORPSE FACTORY_Data/globalgamemanagers"
OUT=os.path.join(HERE,"build_voicetest3")
def align4(n): return (n+3)&~3

def main():
    mp=json.load(open(os.path.join(HERE,"voice_hash_map.json"),encoding="utf-8"))
    env=Environment(IN)
    n=0
    for obj in env.objects:
        if obj.type.name!="ResourceManager": continue
        raw=obj.get_raw_data(); reps=[]; p=0
        while p+4<=len(raw):
            ln=struct.unpack_from("<i",raw,p)[0]
            if 1<=ln<=120 and p+4+ln<=len(raw):
                try:s=raw[p+4:p+4+ln].decode("ascii")
                except: p+=1; continue
                pre="naninovel/voice/"
                if s.startswith(pre):
                    old=s[len(pre):]
                    new=mp.get(old)
                    if new and new!=old:
                        nb=(pre+new).encode("ascii")
                        reps.append((p,align4(4+ln),struct.pack("<i",len(nb))+nb+b"\x00"*(align4(4+len(nb))-(4+len(nb)))))
                p+=align4(4+ln)
            else:p+=1
        if reps:
            obj.set_raw_data(v.apply_reps(raw,reps)); n=len(reps)
    print("全局资源索引 key 替换",n)
    os.makedirs(OUT,exist_ok=True)
    env.save(out_path=OUT)
    print("saved",OUT)
main()
