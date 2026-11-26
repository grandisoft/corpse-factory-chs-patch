# -*- coding: utf-8 -*-
"""v2.0.0 正式构建步骤 1/2（globalgamemanagers 侧）：用 typetree 正确重写
ResourceManager.m_Container 里的配音资源 key（naninovel/voice/<hash>）。

必须与 147_build_voice_catalog_only.py 的产物成对使用：resources.assets 里改的是
目录项地址，globalgamemanagers 里改的是 ResourceManager 索引 key，缺一则配音静音。"""
import sys, os, json
sys.stdout.reconfigure(encoding='utf-8')
import UnityPy

HERE=os.path.dirname(os.path.abspath(__file__))
IN=r"G:/SteamLibrary/steamapps/common/CORPSE FACTORY/CORPSE FACTORY_Data/globalgamemanagers.orig"
OUT=os.path.join(HERE,"build_voicetest4")

def main():
    mp=json.load(open(os.path.join(HERE,"voice_hash_map.json"),encoding="utf-8"))
    env=UnityPy.load(IN)
    n=0; skipped=0
    for obj in env.objects:
        if obj.type.name!="ResourceManager": continue
        t=obj.read_typetree()
        cont=t["m_Container"]
        newcont=[]
        for key,val in cont:
            if key.startswith("naninovel/voice/"):
                old=key[len("naninovel/voice/"):]
                new=mp.get(old)
                if new and new!=old:
                    key="naninovel/voice/"+new; n+=1
                else: skipped+=1
            newcont.append((key,val))
        t["m_Container"]=newcont
        obj.save_typetree(t)
    print("替换",n,"未替换",skipped)
    os.makedirs(OUT,exist_ok=True)
    env.save(out_path=OUT)
    print("saved",OUT)
main()
