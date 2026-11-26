# -*- coding: utf-8 -*-
"""扫描整个 DLL，找出所有读写 AutoVoiceId / AuthorId 的方法"""
import sys, struct
sys.stdout.reconfigure(encoding='utf-8')
import importlib.util
spec = importlib.util.spec_from_file_location('ild', '124_il_dump.py')
ild = importlib.util.module_from_spec(spec); spec.loader.exec_module(ild)

r = ild.Res(ild.DLL)
md = r.md

# 收集目标字段 token
targets = {}
for i, td in enumerate(md.TypeDef.rows, start=1):
    tn = str(td.TypeName)
    for fi in td.FieldList:
        f = fi.row
        nm = str(f.Name)
        if nm in ("AutoVoiceId", "AuthorId", "Text") and tn in ("PrintText", "Command", "PrintText.Command"):
            # 反查行号
            for k, fr in enumerate(md.Field.rows, start=1):
                if fr is f:
                    targets[(tn, nm)] = 0x04000000 | k
print("目标字段:", {k: hex(v) for k, v in targets.items()})
tset = set(targets.values())

hits = []
for i, td in enumerate(md.TypeDef.rows, start=1):
    tns = str(td.TypeNamespace); tn = str(td.TypeName)
    for mi in td.MethodList:
        m = mi.row
        if not m.Rva: continue
        try:
            kind, code, flags, hs, _ = r.get_method_code(m.Rva)
        except Exception:
            continue
        found = set()
        p = 0
        while p + 4 < len(code):
            t = struct.unpack_from("<I", code, p)[0]
            if (t & 0xFF000000) == 0x04000000 and t in tset:
                found.add(t)
            p += 1
        if found:
            hits.append(((tns + "." if tns else "") + tn + "::" + str(m.Name), m.Rva,
                         [k for k, v in targets.items() if v in found]))

print("引用数:", len(hits))
for name, rva, fs in hits:
    print("0x%06x  %-60s  %s" % (rva, name, fs))
