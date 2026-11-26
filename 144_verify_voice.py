# -*- coding: utf-8 -*-
"""验证构建产物：结构完整 + 配音地址已全部改成新 hash"""
import sys, os, json, struct, re
sys.stdout.reconfigure(encoding='utf-8')
import UnityPy

HERE=os.path.dirname(os.path.abspath(__file__))
path=sys.argv[1] if len(sys.argv)>1 else os.path.join(HERE,"build_final3","resources.assets")
mp=json.load(open(os.path.join(HERE,"voice_hash_map.json"),encoding="utf-8"))
env=UnityPy.load(path)
addrs=set(); names=set()
for o in env.objects:
    if o.path_id==9174:
        b=o.get_raw_data()
        for m in re.finditer(b'Naninovel/Voice/',b):
            st=m.start()-4
            n=struct.unpack_from('<i',b,st)[0]
            if 16<=n<=40:
                try:s=b[st+4:st+4+n].decode('ascii')
                except:continue
                if s.startswith('Naninovel/Voice/'): addrs.add(s[16:])
    if o.type.name=='AudioClip':
        b=o.get_raw_data(); n=struct.unpack_from('<i',b,0)[0]
        if 1<=n<=64:
            try:names.add(b[4:4+n].decode('ascii'))
            except:pass
old_left=set(mp)&addrs
new_present=set(mp.values())&addrs
print('对象数',len(env.objects))
print('配音地址',len(addrs),'音频名',len(names))
print('映射数',len(mp),'新 hash 已在目录',len(new_present),'旧 hash 残留',len(old_left))
print('旧残留样例',sorted(old_left)[:8])
print('新缺失样例',sorted(set(mp.values())-addrs)[:8])
