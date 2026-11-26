# -*- coding: utf-8 -*-
"""临时诊断补丁：让 PersistentHexCode 原样返回输入，从而在日志里看到真实配音 ID"""
import sys
sys.stdout.reconfigure(encoding='utf-8')
import dnfile

DLL = r"G:/SteamLibrary/steamapps/common/CORPSE FACTORY/CORPSE FACTORY_Data/Managed/Elringus.Naninovel.Runtime.dll"
BAK = DLL + ".diag_bak"
RVA = 0x15d68

data = bytearray(open(DLL, "rb").read())
import os
if not os.path.exists(BAK):
    open(BAK, "wb").write(data)
    print("已备份", BAK)

pe = dnfile.dnPE(DLL)
off = pe.get_offset_from_rva(RVA)
print("RVA 0x%x -> file offset 0x%x" % (RVA, off))
print("原字节:", bytes(data[off:off+23]).hex(" "))
try:
    pe.close()
except Exception:
    pass
del pe
import gc
gc.collect()

# tiny header: (len<<2)|2, len=22
code = bytearray([0x02, 0x2A] + [0x00]*20)   # ldarg.0; ret; nop...
assert len(code) == 22
data[off] = (22 << 2) | 2
data[off+1:off+1+22] = code
open(DLL, "wb").write(data)
print("诊断补丁已写入：PersistentHexCode 现在返回原输入")
