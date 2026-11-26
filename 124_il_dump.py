# -*- coding: utf-8 -*-
"""带 token 解析的 IL 反编译器"""
import sys, struct
sys.stdout.reconfigure(encoding='utf-8')
import dnfile

DLL = r"G:/SteamLibrary/steamapps/common/CORPSE FACTORY/CORPSE FACTORY_Data/Managed/Elringus.Naninovel.Runtime.dll"

OPS = {
0x00:("nop",None,0),0x01:("break",None,0),0x02:("ldarg.0",None,0),0x03:("ldarg.1",None,0),
0x04:("ldarg.2",None,0),0x05:("ldarg.3",None,0),0x06:("ldloc.0",None,0),0x07:("ldloc.1",None,0),
0x08:("ldloc.2",None,0),0x09:("ldloc.3",None,0),0x0A:("stloc.0",None,0),0x0B:("stloc.1",None,0),
0x0C:("stloc.2",None,0),0x0D:("stloc.3",None,0),
0x0E:("ldarg.s","u8",1),0x0F:("ldarga.s","u8",1),0x10:("starg.s","u8",1),
0x11:("ldloc.s","u8",1),0x12:("ldloca.s","u8",1),0x13:("stloc.s","u8",1),
0x14:("ldnull",None,0),0x15:("ldc.i4.m1",None,0),
0x16:("ldc.i4.0",None,0),0x17:("ldc.i4.1",None,0),0x18:("ldc.i4.2",None,0),0x19:("ldc.i4.3",None,0),
0x1A:("ldc.i4.4",None,0),0x1B:("ldc.i4.5",None,0),0x1C:("ldc.i4.6",None,0),0x1D:("ldc.i4.7",None,0),
0x1E:("ldc.i4.8",None,0),0x1F:("ldc.i4.s","i8v",1),
0x20:("ldc.i4","i32v",4),0x21:("ldc.i8","i64",8),0x22:("ldc.r4","f32",4),0x23:("ldc.r8","f64",8),
0x25:("dup",None,0),0x26:("pop",None,0),0x27:("jmp","tok",4),0x28:("call","tok",4),
0x29:("calli","tok",4),0x2A:("ret",None,0),
0x2B:("br.s","i8",1),0x2C:("brfalse.s","i8",1),0x2D:("brtrue.s","i8",1),
0x2E:("beq.s","i8",1),0x2F:("bge.s","i8",1),0x30:("bgt.s","i8",1),0x31:("ble.s","i8",1),
0x32:("blt.s","i8",1),0x33:("bne.un.s","i8",1),0x34:("bge.un.s","i8",1),0x35:("bgt.un.s","i8",1),
0x36:("ble.un.s","i8",1),0x37:("blt.un.s","i8",1),
0x38:("br","i32",4),0x39:("brfalse","i32",4),0x3A:("brtrue","i32",4),
0x3B:("beq","i32",4),0x3C:("bge","i32",4),0x3D:("bgt","i32",4),0x3E:("ble","i32",4),
0x3F:("blt","i32",4),0x40:("bne.un","i32",4),0x41:("bge.un","i32",4),0x42:("bgt.un","i32",4),
0x43:("ble.un","i32",4),0x44:("blt.un","i32",4),0x45:("switch","switch",-1),
0x46:("ldind.i1",None,0),0x47:("ldind.u1",None,0),0x48:("ldind.i2",None,0),0x49:("ldind.u2",None,0),
0x4A:("ldind.i4",None,0),0x4B:("ldind.u4",None,0),0x4C:("ldind.i8",None,0),0x4D:("ldind.i",None,0),
0x4E:("ldind.r4",None,0),0x4F:("ldind.r8",None,0),0x50:("ldind.ref",None,0),
0x51:("stind.ref",None,0),0x52:("stind.i1",None,0),0x53:("stind.i2",None,0),0x54:("stind.i4",None,0),
0x55:("stind.i8",None,0),0x56:("stind.r4",None,0),0x57:("stind.r8",None,0),
0x58:("add",None,0),0x59:("sub",None,0),0x5A:("mul",None,0),0x5B:("div",None,0),
0x5C:("div.un",None,0),0x5D:("rem",None,0),0x5E:("rem.un",None,0),0x5F:("and",None,0),
0x60:("or",None,0),0x61:("xor",None,0),0x62:("shl",None,0),0x63:("shr",None,0),
0x64:("shr.un",None,0),0x65:("neg",None,0),0x66:("not",None,0),
0x67:("conv.i1",None,0),0x68:("conv.i2",None,0),0x69:("conv.i4",None,0),0x6A:("conv.i8",None,0),
0x6B:("conv.r4",None,0),0x6C:("conv.r8",None,0),0x6D:("conv.u4",None,0),0x6E:("conv.u8",None,0),
0x6F:("callvirt","tok",4),0x70:("cpobj","tok",4),0x71:("ldobj","tok",4),
0x72:("ldstr","tok",4),0x73:("newobj","tok",4),0x74:("castclass","tok",4),0x75:("isinst","tok",4),
0x76:("conv.r.un",None,0),0x79:("unbox","tok",4),0x7A:("throw",None,0),
0x7B:("ldfld","tok",4),0x7C:("ldflda","tok",4),0x7D:("stfld","tok",4),
0x7E:("ldsfld","tok",4),0x7F:("ldsflda","tok",4),0x80:("stsfld","tok",4),0x81:("stobj","tok",4),
0x8C:("box","tok",4),0x8D:("newarr","tok",4),0x8E:("ldlen",None,0),0x8F:("ldelema","tok",4),
0x90:("ldelem.i1",None,0),0x91:("ldelem.u1",None,0),0x92:("ldelem.i2",None,0),0x93:("ldelem.u2",None,0),
0x94:("ldelem.i4",None,0),0x95:("ldelem.u4",None,0),0x96:("ldelem.i8",None,0),0x97:("ldelem.i",None,0),
0x98:("ldelem.r4",None,0),0x99:("ldelem.r8",None,0),0x9A:("ldelem.ref",None,0),
0x9B:("stelem.i",None,0),0x9C:("stelem.i1",None,0),0x9D:("stelem.i2",None,0),0x9E:("stelem.i4",None,0),
0x9F:("stelem.i8",None,0),0xA0:("stelem.r4",None,0),0xA1:("stelem.r8",None,0),0xA2:("stelem.ref",None,0),
0xA3:("ldelem","tok",4),0xA4:("stelem","tok",4),0xA5:("unbox.any","tok",4),
0xC2:("refanyval","tok",4),0xC3:("ckfinite",None,0),0xC6:("mkrefany","tok",4),
0xD0:("ldtoken","tok",4),0xD1:("conv.u2",None,0),0xD2:("conv.u1",None,0),0xD3:("conv.i",None,0),
0xDC:("endfinally",None,0),0xDD:("leave","i32",4),0xDE:("leave.s","i8",1),0xDF:("stind.i",None,0),0xE0:("conv.u",None,0),
}

class Res:
    def __init__(self, dll):
        self.pe = dnfile.dnPE(dll)
        self.md = self.pe.net.mdtables
        self.rva2name = {}
        for td in self.md.TypeDef:
            tn = str(td.TypeName); tns = str(td.TypeNamespace)
            for mi in td.MethodList:
                m = mi.row
                full = (tns + "." if tns else "") + tn + "::" + str(m.Name)
                self.rva2name[m.Rva] = full
        # #US heap
        h = self.pe.net.metadata.streams_list[2]
        self.us_raw = bytes(h.__data__)
        self.us_map = {}
        self._build_us()

    def _build_us(self):
        raw = self.us_raw
        # 扫描所有串：offset 处为压缩长度(UTF-16 字节数+1)
        p = 0
        n = len(raw)
        while p < n:
            # 读压缩长度
            b0 = raw[p]
            if b0 & 0x80 == 0:
                ln = b0; p2 = p+1
            elif b0 & 0xC0 == 0x80:
                ln = ((b0 & 0x3F) << 8) | raw[p+1]; p2 = p+2
            else:
                ln = ((b0 & 0x1F) << 24) | (raw[p+1] << 16) | (raw[p+2] << 8) | raw[p+3]; p2 = p+4
            if ln == 0:
                p = p2; continue
            body = raw[p2:p2+ln-1]
            try:
                s = body.decode("utf-16-le")
            except Exception:
                s = "<us-err>"
            self.us_map[0x70000000 | p] = s
            p = p2 + ln
            p = (p + 3) & ~3 if False else p
            # #US 串按 4 字节对齐? 实际 next = align(p2+ln)
            p = p2 + ln

    def tok(self, t):
        if t == 0: return "null"
        if (t >> 24) == 0x70:
            return '"%s"' % self.us_map.get(t, "<us?0x%x>" % t)
        tag = (t >> 24) & 0xFF
        idx = t & 0xFFFFFF
        try:
            if tag == 0x0A:   # MemberRef
                r = self.md.MemberRef.rows[idx-1]
                return "%s::%s" % (self.cr(r.Class), str(r.Name))
            if tag == 0x06:   # MethodDef
                r = self.md.MethodDef.rows[idx-1]
                return "MD:" + self.rva2name.get(r.Rva, str(r.Name))
            if tag == 0x04:   # Field
                r = self.md.Field.rows[idx-1]
                return "fld:" + str(r.Name)
            if tag == 0x01:   # TypeRef
                r = self.md.TypeRef.rows[idx-1]
                return str(r.TypeNamespace) + "." + str(r.TypeName)
            if tag == 0x02:   # TypeDef
                r = self.md.TypeDef.rows[idx-1]
                return str(r.TypeNamespace) + "." + str(r.TypeName)
            if tag == 0x1B:   # MethodSpec
                r = self.md.MethodSpec.rows[idx-1]
                return "spec(" + self.tok(r.Method) + ")"
            if tag == 0x11:   # StandAloneSig
                return "sig"
        except Exception as e:
            return "tok?0x%08x(%s)" % (t, e)
        return "tok?0x%08x" % t

    def cr(self, coded):
        """CodedIndex -> 名称"""
        try:
            r = coded.row
        except Exception:
            return "?"
        for attr in ("TypeName", "Name"):
            if hasattr(r, attr):
                ns = getattr(r, "TypeNamespace", "")
                try:
                    return (str(ns) + "." if ns else "") + str(getattr(r, attr))
                except Exception:
                    pass
        return "?"

    def get_method_code(self, rva):
        raw = self.pe.get_data(rva, 16)
        note = ""
        if raw[0] & 3 == 2:
            return "tiny", self.pe.get_data(rva+1, raw[0] >> 2), 0, 0, ""
        flags = struct.unpack_from("<H", raw, 0)[0]
        hs = (flags >> 12) * 4
        cs = struct.unpack_from("<I", raw, 4)[0]
        return "fat", self.pe.get_data(rva+hs, cs), flags, hs, ""

    def dump(self, rva, label=""):
        kind, code, flags, hs, _ = self.get_method_code(rva)
        print("---- %s  rva=0x%x %s len=%d flags=0x%04x" % (label, rva, kind, len(code), flags))
        i = 0
        n = len(code)
        while i < n:
            op = code[i]
            if op == 0xFE:
                op2 = code[i+1]
                nm = {0x00:"arglist",0x01:"ceq",0x02:"cgt",0x03:"cgt.un",0x04:"clt",0x05:"clt.un",
                      0x06:"ldftn",0x07:"ldvirtftn",0x09:"ldarg",0x0A:"ldarga",0x0B:"starg",
                      0x0C:"ldloc",0x0D:"ldloca",0x0E:"stloc",0x0F:"localloc",0x11:"endfilter",
                      0x12:"unaligned.",0x13:"volatile.",0x14:"tail.",0x15:"initobj",0x16:"constrained.",
                      0x17:"cpblk",0x18:"initblk",0x1A:"rethrow",0x1C:"sizeof",0x1D:"refanytype",
                      0x1E:"readonly."}.get(op2, "fe%02x" % op2)
                sz = {0x06:4,0x07:4,0x09:2,0x0A:2,0x0B:2,0x0C:2,0x0D:2,0x0E:2,0x12:1,0x15:4,0x16:4,0x1C:4}.get(op2, 0)
                arg = ""
                if sz == 4: arg = self.tok(struct.unpack_from("<I", code, i+2)[0])
                elif sz == 2: arg = str(struct.unpack_from("<H", code, i+2)[0])
                elif sz == 1: arg = str(code[i+2])
                print("  %04x  %-12s %s" % (i, nm, arg))
                i += 2 + sz; continue
            if op not in OPS:
                print("  %04x  ??? 0x%02x" % (i, op)); i += 1; continue
            nm, kind2, sz = OPS[op]
            arg = ""
            if kind2 == "u8": arg = str(code[i+1])
            elif kind2 == "i8v": arg = str(struct.unpack_from("<b", code, i+1)[0])
            elif kind2 == "i8":
                v = struct.unpack_from("<b", code, i+1)[0]; arg = "IL_%04x" % (i+1+1+v)
            elif kind2 == "i32v": arg = str(struct.unpack_from("<i", code, i+1)[0])
            elif kind2 == "i32":
                v = struct.unpack_from("<i", code, i+1)[0]; arg = "IL_%04x" % (i+1+4+v)
            elif kind2 == "i64": arg = str(struct.unpack_from("<q", code, i+1)[0])
            elif kind2 == "f32": arg = str(struct.unpack_from("<f", code, i+1)[0])
            elif kind2 == "f64": arg = str(struct.unpack_from("<d", code, i+1)[0])
            elif kind2 == "tok": arg = self.tok(struct.unpack_from("<I", code, i+1)[0])
            elif kind2 == "switch":
                cnt = struct.unpack_from("<I", code, i+1)[0]
                base = i+1+4+4*cnt
                arg = "[" + ", ".join("IL_%04x" % (base+struct.unpack_from("<i", code, i+5+4*k)[0]) for k in range(cnt)) + "]"
                print("  %04x  %-12s %s" % (i, nm, arg)); i = base; continue
            print("  %04x  %-12s %s" % (i, nm, arg))
            i += 1 + sz
        print()

if __name__ == "__main__":
    r = Res(DLL)
    print("#US 条目数:", len(r.us_map))
    print("样例:", list(r.us_map.values())[:6])
