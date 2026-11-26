# -*- coding: utf-8 -*-
"""解析所有 PrintText 的 (scriptName,lineNumber,inlineIndex,text)，测试 voice id 公式"""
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
rows=[]
for m in re.finditer(re.escape(pat),d):
    p=m.start()
    q=(p+4+9+3)&~3
    try:
        for _ in range(2):
            n=struct.unpack_from('<i',d,q)[0]
            if not (0<=n<=500): break
            q=(q+4+n+3)&~3
        # 在接下来 220 字节内找 ^Script 串，读其后两个 i32 和随后串
        r=q; found=None
        while r<q+220:
            n=struct.unpack_from('<i',d,r)[0]
            if 1<=n<=60 and r+4+n<=len(d):
                t=d[r+4:r+4+n].decode('utf-8',errors='replace')
                if t.startswith('Script_') or t=='MainScript':
                    found=(t,r); break
            r+=4
        if not found: continue
        sn,r=found
        r=(r+4+len(sn.encode())+3)&~3
        line_no,inline=struct.unpack_from('<ii',d,r); r+=8
        n=struct.unpack_from('<i',d,r)[0]
        if not (0<n<600): continue
        txt=d[r+4:r+4+n].decode('utf-8')
        if not all(ch.isprintable() for ch in txt): continue
        rows.append((sn,line_no,inline,txt))
    except Exception:
        pass
print('PrintText 解析',len(rows))
json.dump(rows,open('printtext_rows.json','w',encoding='utf-8'),ensure_ascii=False)

tests={
 'sn/ln.in': lambda sn,ln,ix,t:'%s/%d.%d'%(sn,ln,ix),
 'ln.in': lambda sn,ln,ix,t:'%d.%d'%(ln,ix),
 'sn_ln_in': lambda sn,ln,ix,t:'%s%d%d'%(sn,ln,ix),
 'ln_in_text': lambda sn,ln,ix,t:'%d.%d%s'%(ln,ix,t),
 'sn_text': lambda sn,ln,ix,t:sn+t,
 'ln_text': lambda sn,ln,ix,t:str(ln)+t,
 'text_ln': lambda sn,ln,ix,t:t+str(ln),
 'sn_ln_text': lambda sn,ln,ix,t:sn+str(ln)+t,
}
for name,f in tests.items():
    hit=[]
    for sn,ln,ix,t in rows:
        v=px(f(sn,ln,ix,t))
        if v in clips: hit.append((sn,ln,ix,t,v))
    print(name,'hit',len(hit))
    for h in hit[:4]: print('    ',h[4],h[0],h[1],h[2],repr(h[3][:60]))
