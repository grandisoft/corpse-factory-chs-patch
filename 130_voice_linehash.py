# -*- coding: utf-8 -*-
"""把 occurrence 与所在行的 linehash 关联，测试 voice id 是否含 linehash"""
import sys, struct, json, re
sys.stdout.reconfigure(encoding='utf-8')
import UnityPy

ORIG = r"G:/SteamLibrary/steamapps/common/CORPSE FACTORY/CORPSE FACTORY_Data/backup_original/resources.assets"
LINE = [b'CommandScriptLine', b'CommentScriptLine', b'LabelScriptLine',
        b'GenericTextScriptLine', b'EmptyScriptLine']
def align4(n): return (n+3)&~3
def rd_str(b,p,lim):
    n=struct.unpack_from('<i',b,p)[0]
    if n<0 or p+4+n>lim: raise ValueError()
    return b[p+4:p+4+n].decode('utf-8'), align4(p+4+n)
def find_markers(b):
    ms=[]
    for c in LINE:
        pat=struct.pack('<i',len(c))+c
        s=0
        while True:
            p=b.find(pat,s)
            if p<0: break
            ms.append(p); s=p+1
    return sorted(ms)

env=UnityPy.load(ORIG)
# pid -> list (start,end,linehash)
ranges={}
for o in env.objects:
    if o.type.name!='MonoBehaviour': continue
    b=o.get_raw_data()
    ms=find_markers(b)
    if not ms: continue
    arr=[]
    for i,p in enumerate(ms):
        nxt=ms[i+1] if i+1<len(ms) else len(b)
        try:
            ln=struct.unpack_from('<i',b,p)[0]
            cls=b[p+4:p+4+ln].decode('utf-8')
            q=align4(p+4+ln)
            _,q=rd_str(b,q,nxt); _,q=rd_str(b,q,nxt)   # ns, asm
            q+=4                                      # flags
            lh,q=rd_str(b,q,nxt)
        except Exception:
            lh=''
        arr.append((p,nxt,lh,cls))
    ranges[o.path_id]=arr
print('脚本对象',len(ranges),'行',sum(len(v) for v in ranges.values()))

occ=json.load(open('occurrences.json',encoding='utf-8'))
pairs=[]
miss=0
for o in occ:
    arr=ranges.get(o['pid'])
    if not arr: miss+=1; continue
    off=o['off']
    lh=''
    for st,en,h,cls in arr:
        if st-4<=off<en:
            lh=h; break
    pairs.append((o['text'],lh))
print('已关联',len(pairs),'未关联',miss,'有 lhash',sum(1 for _,h in pairs if h))
json.dump(pairs,open('text_linehash_pairs.json','w',encoding='utf-8'),ensure_ascii=False)

# clip 集合
clips=set()
for o in env.objects:
    if o.type.name=='AudioClip':
        nm=o.read().m_Name
        if re.match('^[0-9a-f]{6,8}$',nm): clips.add(nm)
print('clips',len(clips))

M32=0xFFFFFFFF
def px(s):
    n=len(s)
    if not n: return '0'
    h=n; pairs_=n>>1; odd=n&1; i=0
    while pairs_:
        h=(h+ord(s[i]))&M32
        h=((((h<<16)&M32)^(((ord(s[i+1])<<11)^h)&M32)))&M32
        i+=2; h=(h+(h>>11))&M32; pairs_-=1
    if odd:
        h=(h+ord(s[i]))&M32; h=(h^((h<<11)&M32))&M32; h=(h+(h>>17))&M32
    h=(h^((h<<3)&M32))&M32; h=(h+(h>>5))&M32
    h=(h^((h<<4)&M32))&M32; h=(h+(h>>17))&M32
    h=(h^((h<<25)&M32))&M32; h=(h+(h>>6))&M32
    return '%x'%h

authors=['','NORIKO','KOJIRO','TOMOE','SHINYA','AOI','JUNPEI','EMI','KENJI','FUJIKAWA','MOMO']
tests={
 'lh+text': lambda lh,a,t: lh+t,
 'text+lh': lambda lh,a,t: t+lh,
 'lh+author+text': lambda lh,a,t: lh+a+t,
 'author+lh+text': lambda lh,a,t: a+lh+t,
 'lh+author+: +text': lambda lh,a,t: lh+a+': '+t,
}
for nm,fn in tests.items():
    hits=[]
    for t,lh in pairs:
        if not lh: continue
        for a in authors:
            v=fn(lh,a,t)
            if px(v) in clips:
                hits.append((a,t,lh,px(v)))
                break
    print(nm,'命中',len(hits))
    for h in hits[:3]: print('   ',h[0],repr(h[1][:50]),h[2],h[3])
