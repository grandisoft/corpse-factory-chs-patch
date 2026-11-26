# -*- coding: utf-8 -*-
"""导出每条脚本行的 (rid, className, linehash, 文本)，用于反推 voice id"""
import sys, struct, json, re
sys.stdout.reconfigure(encoding='utf-8')
import UnityPy

LINE = [b'CommandScriptLine', b'CommentScriptLine', b'LabelScriptLine',
        b'GenericTextScriptLine', b'EmptyScriptLine']
KNOWN = {c.decode() for c in LINE}
def align4(n): return (n + 3) & ~3

def rd_i32(b,p,limit):
    return struct.unpack_from("<i",b,p)[0], p+4

def rd_str(b,p,limit):
    n = struct.unpack_from("<i",b,p)[0]
    if n < 0 or p+4+n > limit: raise ValueError("oob n=%d"%n)
    t = b[p+4:p+4+n].decode("utf-8")
    return t, align4(p+4+n)

def rd_strs_all(b,p,limit,maxn=200):
    """读完 body 里所有长度前缀串"""
    out=[]
    while p < limit and len(out) < maxn:
        if p+4 > limit: break
        n = struct.unpack_from("<i",b,p)[0]
        if n < 0 or n > (limit-p-4): p += 4; continue
        try:
            t = b[p+4:p+4+n].decode("utf-8")
        except Exception:
            p += 4; continue
        if all((32 <= ord(c) < 127) or ord(c) > 127 for c in t) or n==0:
            out.append(t)
            p = align4(p+4+n)
        else:
            p += 4
    return out

def find_markers(b):
    ms=[]
    for c in LINE:
        pat = struct.pack("<i",len(c))+c
        s=0
        while True:
            p=b.find(pat,s)
            if p<0: break
            ms.append(p); s=p+1
    ms.sort(); return ms

ORIG = r"G:/SteamLibrary/steamapps/common/CORPSE FACTORY/CORPSE FACTORY_Data/backup_original/resources.assets"

env = UnityPy.load(ORIG)
rows=[]
for obj in env.objects:
    if obj.type.name != "MonoBehaviour": continue
    raw = obj.get_raw_data()
    ms = find_markers(raw)
    if not ms: continue
    limit=len(raw)
    for i,p in enumerate(ms):
        nxt = ms[i+1] if i+1<len(ms) else limit
        try:
            rid,_ = rd_i32(raw,p-4,limit)
            ln = struct.unpack_from("<i",raw,p)[0]
            cls = raw[p+4:p+4+ln].decode("utf-8")
            q = align4(p+4+ln)
            ns,q  = rd_str(raw,q,limit)
            asm,q = rd_str(raw,q,limit)
            flags,q = rd_i32(raw,q,limit)
            lhash,q = rd_str(raw,q,limit)
            body = rd_strs_all(raw,q,nxt)
        except Exception as e:
            continue
        rows.append(dict(pid=obj.path_id, rid=rid, cls=cls, lhash=lhash,
                         flags=flags, body=body))
print("总行数:", len(rows))
json.dump(rows, open("script_lines.json","w",encoding="utf-8"), ensure_ascii=False)
from collections import Counter
print(Counter(r['cls'] for r in rows))
print("linehash 空值:", sum(1 for r in rows if not r['lhash']))
for r in rows[:3]:
    print(r['cls'], '|', r['lhash'], '|', r['body'][:3])
