# -*- coding: utf-8 -*-
"""全量笛卡尔积搜索剩余 441 个配音 clip 的 (作者, 文本)"""
import sys, json, re, struct, collections
sys.stdout.reconfigure(encoding='utf-8')
ns={}; exec(open('128_bruteforce_voice.py',encoding='utf-8').read().split('ORIG =')[0],ns); px=ns['px']
import UnityPy

ORIG=r'G:/SteamLibrary/steamapps/common/CORPSE FACTORY/CORPSE FACTORY_Data/backup_original/resources.assets'
env=UnityPy.load(ORIG)
addrs=set()
for o in env.objects:
    if o.path_id!=9174: continue
    b=o.get_raw_data()
    for m in re.finditer(b'Naninovel/Voice/',b):
        st=m.start()-4; n=struct.unpack_from('<i',b,st)[0]
        if 16<=n<=40:
            try:s=b[st+4:st+4+n].decode('ascii')
            except:continue
            if s.startswith('Naninovel/Voice/'): addrs.add(s[16:])
mp=json.load(open('voice_hash_map.json',encoding='utf-8'))
missing=addrs-set(mp)
print('missing',len(missing),flush=True)

# 作者候选（宽口径）
LINE=[b'CommandScriptLine',b'CommentScriptLine',b'LabelScriptLine',b'GenericTextScriptLine',b'EmptyScriptLine']
cnt=collections.Counter()
for o in env.objects:
    if o.type.name!='MonoBehaviour': continue
    raw=o.get_raw_data()
    if not any(struct.pack('<i',len(c))+c in raw for c in LINE): continue
    p=0;n=len(raw)
    while p+4<=n:
        k=struct.unpack_from('<i',raw,p)[0]
        if 1<=k<=30 and p+4+k<=n:
            try:t=raw[p+4:p+4+k].decode('utf-8')
            except:p+=1;continue
            if re.match(r'^[A-Z][A-Za-z0-9_]*$',t): cnt[t]+=1
        p+=1
authors=sorted(t for t,c in cnt.items() if c>=2 and 1<len(t)<=28 and not re.match(r'^[0-9A-F]{6,8}$',t) and not t.startswith('Script'))
authors.append('Unassigned')
texts=list(dict.fromkeys(o['text'] for o in json.load(open('occurrences.json',encoding='utf-8'))))
print('authors',len(authors),'texts',len(texts),flush=True)

found=[]
for a in authors:
    for t in texts:
        h=px('Unassigned'+a+t)
        if h in missing:
            found.append((a,t,h)); missing.discard(h)
    if not missing: break
print('found',len(found),'still',len(missing),flush=True)
json.dump(found,open('voice_last_found.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
for f in found[:20]: print(' ',f[0],f[2],repr(f[1][:60]))
