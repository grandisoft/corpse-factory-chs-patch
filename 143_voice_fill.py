# -*- coding: utf-8 -*-
"""为剩余未解析的配音行穷举作者，补齐映射"""
import sys, json, re, struct, collections
sys.stdout.reconfigure(encoding='utf-8')
ns={}; exec(open('128_bruteforce_voice.py',encoding='utf-8').read().split('ORIG =')[0],ns); px=ns['px']
import UnityPy

ORIG=r'G:/SteamLibrary/steamapps/common/CORPSE FACTORY/CORPSE FACTORY_Data/backup_original/resources.assets'
env=UnityPy.load(ORIG)
clips=set()
for o in env.objects:
    if o.type.name=='AudioClip':
        nm=o.read().m_Name
        if re.match('^[0-9a-f]{6,8}$',nm): clips.add(nm)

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
authors=sorted(t for t,c in cnt.items() if c>=2 and 1<len(t)<=28 and not re.match(r'^[0-9A-F]{6,8}$',t)
               and not t.startswith('Script'))
authors.append('Unassigned')
print('authors',len(authors),flush=True)

voc=json.load(open('voice_occurrences.json',encoding='utf-8'))
trans=json.load(open('translations_complete.json',encoding='utf-8'))
mp=json.load(open('voice_hash_map.json',encoding='utf-8'))
ns2={}; exec(open('139_voice_map_build.py',encoding='utf-8').read().split('def align4')[0],ns2)
vid=ns2['voice_id']
extra={}
stat=collections.Counter()
texts=list(dict.fromkeys(r['text'] for r in voc if not r.get('voice') and r['text'] in trans))
print('待查文本',len(texts),flush=True)
cache={}
for t in texts:
    found=None
    for a in authors:
        h=px('Unassigned'+a+t)
        if h in clips:
            found=(a,h); break
    cache[t]=found
for r in voc:
    if r.get('voice'): continue
    t=r['text']
    if t not in cache or not cache[t]:
        stat['still']+=1; continue
    a,h=cache[t]
    stat['found']+=1
    new=vid(a,trans[t])
    if h in mp and mp[h]!=new: stat['conflict']+=1; continue
    mp[h]=new; extra[h]=new
print('统计',dict(stat),'总映射',len(mp),flush=True)
json.dump(mp,open('voice_hash_map.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
json.dump(extra,open('voice_extra_map.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
