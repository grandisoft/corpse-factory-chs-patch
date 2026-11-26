# -*- coding: utf-8 -*-
"""直接解析脚本字段，给每条 occurrence 精确标注 AuthorId 和原版 voice hash"""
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
print('clips',len(clips),flush=True)

# 角色 ID 集合
AUTHORS=set(['NORIKO','KOJIRO','TOMOE','SHINYA','AOI','JUNPEI','EMI','KENJI','FUJIKAWA','MOMO',
 'PHONE_NORIKO','PHONE_AOI','PHONE_KOJIRO','PHONE_TOMOE','CHAT_NORIKO','CHAT_KOJIRO','CHAT_TOMOE',
 'CALLER','HIROTA','KOTOMI','ASUNA','KUROSAWA','YAMADA','MIZUNO','MAEDA','TANAKA','BUSINESSWOMAN',
 'WOMAN','MAN','KOJI','CROWJIRO','CROWMOE','CROWKOJI','NAKAMURA','SAKURA','SAKI','YUI','RINA'])

LINE=[b'CommandScriptLine',b'CommentScriptLine',b'LabelScriptLine',b'GenericTextScriptLine',b'EmptyScriptLine']
occ=json.load(open('occurrences.json',encoding='utf-8'))
by_pid=collections.defaultdict(dict)
for o in occ: by_pid[o['pid']][o['off']]=o

result=[]
stat=collections.Counter()
for obj in env.objects:
    if obj.type.name!='MonoBehaviour' or obj.path_id not in by_pid: continue
    raw=obj.get_raw_data(); ocs=by_pid[obj.path_id]
    # 找 PrintText 标记
    pat=struct.pack('<i',9)+b'PrintText'
    pts=[m.start() for m in re.finditer(re.escape(pat),raw)]
    if not pts: continue
    for p in pts:
        try:
            q=(p+4+9+3)&~3
            for _ in range(2):
                n=struct.unpack_from('<i',raw,q)[0]
                if not (0<=n<=500): raise ValueError()
                q=(q+4+n+3)&~3
            end=min(q+700,len(raw))
            r=q; slots=[]
            while r+4<=end:
                n=struct.unpack_from('<i',raw,r)[0]
                if 0<=n<=300 and r+4+n<=end:
                    try:t=raw[r+4:r+4+n].decode('utf-8')
                    except: t=''
                    if t and all(ch.isprintable() for ch in t): slots.append((r,t))
                    r=(r+4+n+3)&~3
                else: r+=4
        except Exception:
            continue
        # 找本命令内 occurrence 的文本（最长串，排除脚本名）
        cand=[(off,t) for off,t in slots if off in ocs and t==ocs[off]['text']]
        if not cand: continue
        for off,t in cand:
            o=ocs[off]
            known=[s for _,s in slots if s in AUTHORS]
            if known:
                author=known[0]
            else:
                author='Unassigned'
            # 若没有已知角色 ID，取文本槽后的第一个标识符串
            if author=='Unassigned':
              for so,s in slots:
                if so<=off: continue
                if so-off>160: break
                if re.match(r'^[A-Za-z][A-Za-z0-9_]*$',s) and s not in ('Script','Main'):
                    author=s; break
            h=px('Unassigned'+author+t)
            o2=dict(o); o2['author']=author; o2['voice']=h if h in clips else None
            result.append(o2)
            stat['hit' if h in clips else 'nohit']+=1

print('解析到',len(result),'统计',dict(stat),flush=True)
json.dump(result,open('voice_occurrences.json','w',encoding='utf-8'),ensure_ascii=False)
for r in result[:8]: print(' ',r['author'],r['voice'],repr(r['text'][:50]))
