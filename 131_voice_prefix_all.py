# -*- coding: utf-8 -*-
"""全量测试 prefix+text / text+prefix 与 clip 名的匹配"""
import sys, json, re, struct
sys.stdout.reconfigure(encoding='utf-8')
ns={}; exec(open('128_bruteforce_voice.py',encoding='utf-8').read().split('ORIG =')[0],ns)
px=ns['px']
import UnityPy

ORIG=r'G:/SteamLibrary/steamapps/common/CORPSE FACTORY/CORPSE FACTORY_Data/backup_original/resources.assets'
env=UnityPy.load(ORIG)
clips=set()
for o in env.objects:
    if o.type.name=='AudioClip':
        nm=o.read().m_Name
        if re.match('^[0-9a-f]{6,8}$',nm): clips.add(nm)

LINE=[b'CommandScriptLine',b'CommentScriptLine',b'LabelScriptLine',b'GenericTextScriptLine',b'EmptyScriptLine']
pre=set()
for o in env.objects:
    if o.type.name!='MonoBehaviour': continue
    b=o.get_raw_data()
    if not any(struct.pack('<i',len(c))+c in b for c in LINE): continue
    p=0;n=len(b)
    while p+4<=n:
        k=struct.unpack_from('<i',b,p)[0]
        if 1<=k<=40 and p+4+k<=n:
            try:t=b[p+4:p+4+k].decode('utf-8')
            except:p+=1;continue
            if re.match(r'^[A-Za-z0-9_]+$',t): pre.add(t)
        p+=1
pre=sorted(x for x in pre if 2<=len(x)<=40)
occ=json.load(open('occurrences.json',encoding='utf-8'))
texts=list(dict.fromkeys(o['text'] for o in occ))
texts=[t for t in texts if len(t)>2]
print('prefixes',len(pre),'texts',len(texts),'clips',len(clips),flush=True)

hits=[]
for a in pre:
    for t in texts:
        v=px(a+t)
        if v in clips: hits.append(('pre',a,t,v)); print('HIT pre',repr(a),repr(t[:60]),v,flush=True)
        v=px(t+a)
        if v in clips: hits.append(('suf',a,t,v)); print('HIT suf',repr(a),repr(t[:60]),v,flush=True)
print('TOTAL',len(hits),flush=True)
json.dump(hits,open('voice_hits2.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
