# -*- coding: utf-8 -*-
"""找出剩余未映射配音文件对应的作者/文本"""
import sys, json, re, struct, collections
sys.stdout.reconfigure(encoding='utf-8')
ns={}; exec(open('139_voice_map_build.py',encoding='utf-8').read().split('def align4')[0],ns); vid=ns['voice_id']
import UnityPy

ORIG=r'G:/SteamLibrary/steamapps/common/CORPSE FACTORY/CORPSE FACTORY_Data/backup_original/resources.assets'
env=UnityPy.load(ORIG)
# 未映射地址
mp=json.load(open('voice_hash_map.json',encoding='utf-8'))
for o in env.objects:
    if o.path_id!=9174: continue
    b=o.get_raw_data(); addrs=set()
    for m in re.finditer(b'Naninovel/Voice/',b):
        st=m.start()-4; n=struct.unpack_from('<i',b,st)[0]
        if 16<=n<=40:
            try:s=b[st+4:st+4+n].decode('ascii')
            except:continue
            if s.startswith('Naninovel/Voice/'): addrs.add(s[16:])
    missing=addrs-set(mp)
print('missing',len(missing),flush=True)

# 候选作者：脚本里的所有短 ASCII 标识符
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
            if re.match(r'^[A-Za-z][A-Za-z0-9_]*$',t): cnt[t]+=1
        p+=1
authors=sorted(t for t,c in cnt.items() if c>=2 and t not in ('Naninovel','PrintText','Wait'))
authors.append('Unassigned')
print('authors',len(authors),flush=True)

occ=json.load(open('occurrences.json',encoding='utf-8'))
texts=list(dict.fromkeys(o['text'] for o in occ))
res=[]
for a in authors:
    for t in texts:
        h=vid(a,t)
        if h in missing:
            res.append((a,t,h)); missing.discard(h)
            if not missing: break
    if not missing: break
print('found',len(res),'still missing',len(missing),flush=True)
json.dump(res,open('voice_extra.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
for r in res[:20]: print(' ',r[0],r[2],repr(r[1][:60]))
print('still',sorted(missing)[:30])
