# -*- coding: utf-8 -*-
"""完整反编译 CryptoUtils.PersistentHashCode 的 IL"""
import sys, struct
sys.stdout.reconfigure(encoding='utf-8')
import dnfile

DLL = r"G:/SteamLibrary/steamapps/common/CORPSE FACTORY/CORPSE FACTORY_Data/Managed/Elringus.Naninovel.Runtime.dll"

# 完整单字节 opcode 表 (name, operand_kind, operand_size)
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
0x1E:("ldc.i4.8",None,0),0x1F:("ldc.i4.s","i8",1),
0x20:("ldc.i4","i32",4),0x21:("ldc.i8","i64",8),0x22:("ldc.r4","f32",4),0x23:("ldc.r8","f64",8),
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
0x82:("conv.ovf.i1.un",None,0),0x83:("conv.ovf.i2.un",None,0),0x84:("conv.ovf.i4.un",None,0),
0x85:("conv.ovf.i8.un",None,0),0x86:("conv.ovf.u1.un",None,0),0x87:("conv.ovf.u2.un",None,0),
0x88:("conv.ovf.u4.un",None,0),0x89:("conv.ovf.u8.un",None,0),0x8A:("conv.ovf.i.un",None,0),
0x8B:("conv.ovf.u.un",None,0),0x8C:("box","tok",4),0x8D:("newarr","tok",4),
0x8E:("ldlen",None,0),0x8F:("ldelema","tok",4),
0x90:("ldelem.i1",None,0),0x91:("ldelem.u1",None,0),0x92:("ldelem.i2",None,0),0x93:("ldelem.u2",None,0),
0x94:("ldelem.i4",None,0),0x95:("ldelem.u4",None,0),0x96:("ldelem.i8",None,0),0x97:("ldelem.i",None,0),
0x98:("ldelem.r4",None,0),0x99:("ldelem.r8",None,0),0x9A:("ldelem.ref",None,0),
0x9B:("stelem.i",None,0),0x9C:("stelem.i1",None,0),0x9D:("stelem.i2",None,0),0x9E:("stelem.i4",None,0),
0x9F:("stelem.i8",None,0),0xA0:("stelem.r4",None,0),0xA1:("stelem.r8",None,0),0xA2:("stelem.ref",None,0),
0xA3:("ldelem","tok",4),0xA4:("stelem","tok",4),0xA5:("unbox.any","tok",4),
0xB3:("conv.ovf.i1",None,0),0xB4:("conv.ovf.u1",None,0),0xB5:("conv.ovf.i2",None,0),
0xB6:("conv.ovf.u2",None,0),0xB7:("conv.ovf.i4",None,0),0xB8:("conv.ovf.u4",None,0),
0xB9:("conv.ovf.i8",None,0),0xBA:("conv.ovf.u8",None,0),
0xC2:("refanyval","tok",4),0xC3:("ckfinite",None,0),0xC6:("mkrefany","tok",4),
0xD0:("ldtoken","tok",4),0xD1:("conv.u2",None,0),0xD2:("conv.u1",None,0),0xD3:("conv.i",None,0),
0xD4:("conv.ovf.i",None,0),0xD5:("conv.ovf.u",None,0),0xD6:("add.ovf",None,0),
0xD7:("add.ovf.un",None,0),0xD8:("mul.ovf",None,0),0xD9:("mul.ovf.un",None,0),
0xDA:("sub.ovf",None,0),0xDB:("sub.ovf.un",None,0),0xDC:("endfinally",None,0),
0xDD:("leave","i32",4),0xDE:("leave.s","i8",1),0xDF:("stind.i",None,0),0xE0:("conv.u",None,0),
}

def decode(code):
    out=[]
    i=0
    while i<len(code):
        op=code[i]
        if op==0xFE:
            op2=code[i+1]
            name={0x00:"arglist",0x01:"ceq",0x02:"cgt",0x03:"cgt.un",0x04:"clt",0x05:"clt.un",
                  0x06:"ldftn",0x07:"ldvirtftn",0x09:"ldarg",0x0A:"ldarga",0x0B:"starg",
                  0x0C:"ldloc",0x0D:"ldloca",0x0E:"stloc",0x0F:"localloc",0x11:"endfilter",
                  0x12:"unaligned.",0x13:"volatile.",0x14:"tail.",0x15:"initobj",0x16:"constrained.",
                  0x17:"cpblk",0x18:"initblk",0x1A:"rethrow",0x1C:"sizeof",0x1D:"refanytype",
                  0x1E:"readonly."}.get(op2,f"fe{op2:02x}")
            sz={0x06:4,0x07:4,0x09:2,0x0A:2,0x0B:2,0x0C:2,0x0D:2,0x0E:2,0x12:1,0x15:4,0x16:4,0x1C:4}.get(op2,0)
            operand = ""
            if sz==4: operand = "0x%08x"%struct.unpack_from("<I",code,i+2)[0]
            elif sz==2: operand = str(struct.unpack_from("<H",code,i+2)[0])
            elif sz==1: operand = str(code[i+2])
            out.append((i, f"{name} {operand}".strip(), 2+sz))
            i+=2+sz; continue
        if op not in OPS:
            out.append((i,f"??? 0x{op:02x}",1)); i+=1; continue
        name,kind,sz=OPS[op]
        operand=""
        if kind=="u8": operand=str(code[i+1])
        elif kind=="i8":
            v=struct.unpack_from("<b",code,i+1)[0]; operand=f"{v} -> IL_{i+1+v+1:04x}"
        elif kind=="i32":
            v=struct.unpack_from("<i",code,i+1)[0]; operand=f"{v} -> IL_{i+1+v+4:04x}"
        elif kind=="i64": operand=str(struct.unpack_from("<q",code,i+1)[0])
        elif kind=="f32": operand=str(struct.unpack_from("<f",code,i+1)[0])
        elif kind=="f64": operand=str(struct.unpack_from("<d",code,i+1)[0])
        elif kind=="tok": operand="0x%08x"%struct.unpack_from("<I",code,i+1)[0]
        elif kind=="switch":
            n=struct.unpack_from("<I",code,i+1)[0]
            base=i+1+4+4*n
            tgt=[]; 
            for k in range(n):
                d=struct.unpack_from("<i",code,i+5+4*k)[0]
                tgt.append(f"IL_{base+d:04x}")
            operand=f"({n}) [{', '.join(tgt)}]"
            out.append((i,f"IL_{i:04x}: {name} {operand}",1+4+4*n)); i+=1+4+4*n; continue
        out.append((i,f"IL_{i:04x}: {name} {operand}".strip(),1+sz))
        i+=1+sz
    return out

def main():
    pe = dnfile.dnPE(DLL)
    md = pe.net.mdtables
    target_t = None
    for td in md.TypeDef:
        if td.TypeName == "CryptoUtils":
            ns = td.TypeNamespace
            if ns and "Naninovel" in str(ns):
                target_t = td; break
    print("Type:", target_t.TypeNamespace, target_t.TypeName)
    for mi in target_t.MethodList:
        m = mi.row
        print("  method:", m.Name, "RVA=0x%x"%m.Rva)
    for mi in target_t.MethodList:
        m = mi.row
        if m.Name != "PersistentHashCode": continue
        rva = m.Rva
        raw = pe.get_data(rva, 64)
        h0 = raw[0]
        print("header byte 0x%02x"%h0)
        if h0 & 3 == 2:  # tiny
            size = h0 >> 2
            code = raw[1:1+size]
            maxstack=8; localtok=0
            print("tiny, size=",size)
        else:
            flags = struct.unpack_from("<H",raw,0)[0]
            hsize = (flags>>12)*4
            maxstack = struct.unpack_from("<H",raw,2)[0]
            codesize = struct.unpack_from("<I",raw,4)[0]
            localtok = struct.unpack_from("<I",raw,8)[0]
            print("fat flags=0x%04x hsize=%d maxstack=%d codesize=%d local=0x%08x"%(flags,hsize,maxstack,codesize,localtok))
            code = pe.get_data(rva+hsize, codesize)
        print("="*70)
        for pos,txt,sz in decode(code):
            print("%04x  %s"%(pos,txt))
        print("="*70)
        # 打印 locals 签名
        print("local sig token 0x%08x"%localtok)

main()
