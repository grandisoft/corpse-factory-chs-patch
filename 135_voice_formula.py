# -*- coding: utf-8 -*-
"""对每条 PrintText 的非空字段串做排列拼接，寻找 voice id 公式"""
import sys, struct, re, json
sys.stdout.reconfigure(encoding='utf-8')
ns={}; exec(open('128_bruteforce_voice.py',encoding='utf-8').read().split('ORIG =')[0],ns); px=ns['px']
import UnityPy

ORIG=r'G:/SteamLibrary/steamapps/common/CORPSE FACTORY/CORPSE FACTORY_Data/backup_original/resources.assets'
d=open(ORIG,'rb').read()
env=UnityPy.load(ORIG)
clips=set()
for o in env.objects:
    if o.type.name=='AudioClip':
        nm=o.read().m_Name
        if re.match('^[0-9a-f]{6,8}$',nm): clips.add(nm)
print('clips',len(clips))

pat=struct.pack('<i',9)+b'PrintText'
hits=[]
cmd_count=0
for m in re.finditer(re.escape(pat),d):
    p=m.start()
    try:
        q=(p+4+9+3)&~3
        for _ in range(2):
            n=struct.unpack_from('<i',d,q)[0]
            if not (0<=n<=500): raise ValueError()
            q=(q+4+n+3)&~3
        end=q+230
        r=q; slots=[]
        while r+4<=end:
            n=struct.unpack_from('<i',d,r)[0]
            if 0<=n<=200 and r+4+n<=end:
                try:t=d[r+4:r+4+n].decode('utf-8')
                except: t=''
                if t and all(ch.isprintable() for ch in t):
                    slots.append((r-q,t))
                r=(r+4+n+3)&~3
            else: r+=4
        cmd_count+=1
        vals=[t for _,t in slots if t not in ('1','Naninovel.Commands','Elringus.Naninovel.Runtime')]
        if not vals: continue
        # 1/2/3 元素全排列
        import itertools
        cands=[]
        for k in (1,2,3):
            for combo in itertools.permutations(vals,k):
                cands.append(''.join(combo))
        for s in set(cands):
            h=px(s)
            if h in clips:
                hits.append((p,slots,s,h))
                print('HIT',hex(p),h,repr(s[:100]),flush=True)
    except Exception:
        pass
print('commands',cmd_count,'hits',len(hits))
json.dump(hits,open('voice_formula_hits.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
