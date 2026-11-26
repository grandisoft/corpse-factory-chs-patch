# -*- coding: utf-8 -*-
"""为每个 occurrence 找出 AuthorId 与原版 voice hash"""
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
print('clips',len(clips))

# 作者候选：从脚本对象提取的短 ASCII 串 + Unassigned
LINE=[b'CommandScriptLine',b'CommentScriptLine',b'LabelScriptLine',b'GenericTextScriptLine',b'EmptyScriptLine']
cnt=collections.Counter()
for o in env.objects:
    if o.type.name!='MonoBehaviour': continue
    b=o.get_raw_data()
    if not any(struct.pack('<i',len(c))+c in b for c in LINE): continue
    p=0;n=len(b)
    while p+4<=n:
        k=struct.unpack_from('<i',b,p)[0]
        if 1<=k<=30 and p+4+k<=n:
            try:t=b[p+4:p+4+k].decode('utf-8')
            except:p+=1;continue
            if re.match(r'^[A-Za-z0-9_]+$',t): cnt[t]+=1
        p+=1
authors=sorted(t for t,c in cnt.items() if c>=5 and 1<=len(t)<=30 and '_' in t)
authors += ['Unassigned','NORIKO','KOJIRO','TOMOE','SHINYA','AOI','JUNPEI','EMI','KENJI',
            'FUJIKAWA','MOMO','CALLER','HIROTA','KOTOMI','ASUNA','KUROSAWA','YAMADA',
            'MIZUNO','FUJIKAWA','MAEDA','TANAKA','BUSINESSWOMAN','WOMAN','MAN']
authors=sorted(set(authors))
print('authors',len(authors))

occ=json.load(open('occurrences.json',encoding='utf-8'))
res=[]
stat=collections.Counter()
for o in occ:
    t=o['text']
    cand=[]
    for a in authors:
        h=px('Unassigned'+a+t)
        if h in clips: cand.append((a,h))
    if not cand:
        stat['none']+=1
    elif len(cand)==1:
        stat['one']+=1
        res.append(dict(o, author=cand[0][0], voice=cand[0][1]))
    else:
        stat['multi']+=1
        res.append(dict(o, author=cand[0][0], voice=cand[0][1], candidates=cand))
print('统计',dict(stat))
json.dump(res,open('voice_occurrences.json','w',encoding='utf-8'),ensure_ascii=False)
print('示例:')
for r in res[:8]: print(' ',r['author'],r['voice'],repr(r['text'][:50]))
