# -*- coding: utf-8 -*-
"""用多种拼接模板暴搜 voice id 输入"""
import sys, json, re
sys.stdout.reconfigure(encoding='utf-8')
M32 = 0xFFFFFFFF
def phc(s):
    n=len(s)
    if not n: return 0
    h=n; pairs=n>>1; odd=n&1; i=0
    while pairs:
        h=(h+ord(s[i]))&M32
        h=((((h<<16)&M32)^(((ord(s[i+1])<<11)^h)&M32)))&M32
        i+=2; h=(h+(h>>11))&M32; pairs-=1
    if odd:
        h=(h+ord(s[i]))&M32; h=(h^((h<<11)&M32))&M32; h=(h+(h>>17))&M32
    h=(h^((h<<3)&M32))&M32; h=(h+(h>>5))&M32
    h=(h^((h<<4)&M32))&M32; h=(h+(h>>17))&M32
    h=(h^((h<<25)&M32))&M32; h=(h+(h>>6))&M32
    return h
def px(s): return "%x"%phc(s)

import UnityPy
ORIG=r'G:/SteamLibrary/steamapps/common/CORPSE FACTORY/CORPSE FACTORY_Data/backup_original/resources.assets'
env=UnityPy.load(ORIG)
clips=set()
for o in env.objects:
    if o.type.name=='AudioClip':
        nm=o.read().m_Name
        if re.match('^[0-9a-f]{6,8}$',nm): clips.add(nm)
print('clips',len(clips))

authors=['','NORIKO','KOJIRO','TOMOE','SHINYA','AOI','JUNPEI','EMI','KENJI','FUJIKAWA','MOMO',
'PHONE_NORIKO','PHONE_KOJIRO','PHONE_AOI','CHAT_NORIKO','CHAT_KOJIRO',
'Noriko','Kojiro','Tomoe','Shinya','Aoi','Junpei','Emi','Kenji','Fujikawa','Momo']
occ=json.load(open('occurrences.json',encoding='utf-8'))
texts=list(dict.fromkeys(o['text'] for o in occ))
texts=[t for t in texts if len(t)>3]
print('texts',len(texts))

patterns=[]
for a in authors:
    if not a:
        patterns.append(('', lambda a,t:t))
        continue
    patterns += [
        (a+'+text',       lambda a,t:a+t),
        (a+': +text',     lambda a,t:a+': '+t),
        (a+':text',       lambda a,t:a+':'+t),
        (a+' +text',      lambda a,t:a+' '+t),
        (a+'|text',       lambda a,t:a+'|'+t),
        (a+'|#',          lambda a,t:a+t+'|#'),
        ('@print '+a,     lambda a,t:'@print '+a+': '+t),
    ]

hits=[]
for pname,fn in patterns:
    a=pname.split('+')[0]
    # 用作者名首段匹配
    akey=None
    for x in authors:
        if pname.startswith(x): akey=x; break
    if akey is None: akey=''
    c=0
    for t in texts:
        if px(fn(akey,t)) in clips:
            hits.append((pname,t,px(fn(akey,t))))
            c+=1
    if c: print('HIT pattern',pname,c)
print('总命中',len(hits))
for h in hits[:20]: print(' ',h[0],repr(h[1][:60]),h[2])
