# -*- coding: utf-8 -*-
"""临时诊断补丁：把每条打印行的配音输入写入日志"""
import sys, struct, os, gc
sys.stdout.reconfigure(encoding='utf-8')
import dnfile

DLL = r"G:/SteamLibrary/steamapps/common/CORPSE FACTORY/CORPSE FACTORY_Data/Managed/Elringus.Naninovel.Runtime.dll"
BAK = DLL + ".clean_now.bak"
RVA = 0x8410

if not os.path.exists(BAK):
    open(BAK, "wb").write(open(DLL, "rb").read())
    print("备份", BAK)
orig = open(BAK, "rb").read()

pe = dnfile.dnPE(DLL)
off = pe.get_offset_from_rva(RVA)
body_off = off + 12  # fat header 12 bytes
code = orig[body_off:body_off+89]
ldstr_fmt = struct.unpack_from("<I", code, 0x3d)[0]
print("fmt token", hex(ldstr_fmt))
try: pe.close()
except Exception: pass
del pe; gc.collect()

def tok(t): return struct.pack("<I", t)

NEW = bytearray()
NEW += b"\x02"                              # ldarg.0
NEW += b"\x7b" + tok(0x04000915)            # ldfld Text
NEW += b"\x6f" + tok(0x0a0002f2)            # callvirt get_Value
NEW += b"\x0a"                              # stloc.0
NEW += b"\x72" + tok(ldstr_fmt)             # ldstr "{0}{1}{2}"
NEW += b"\x02" + b"\x7b" + tok(0x0400091e)  # ldarg.0; ldfld AutoVoiceId
NEW += b"\x02" + b"\x7b" + tok(0x04000917)  # ldarg.0; ldfld AuthorId
NEW += b"\x06"                              # ldloc.0
NEW += b"\x28" + tok(0x0a0002f0)            # call String.Format
NEW += b"\x25"                              # dup
NEW += b"\x28" + tok(0x0a000afe)            # call Debug.Log(object)
NEW += b"\x28" + tok(0x06000855)            # call PersistentHexCode
NEW += b"\x2a"                              # ret
assert len(NEW) <= 89, len(NEW)
NEW += b"\x00" * (89 - len(NEW))

data = bytearray(orig)
data[body_off:body_off+89] = NEW
open(DLL, "wb").write(data)
print("诊断补丁已写入，新 IL 长度", len(NEW))
