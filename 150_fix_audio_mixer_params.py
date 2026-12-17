# -*- coding: utf-8 -*-
"""v2.0.1: 修复「不能调节音量」。

根因：Naninovel 的 AudioConfiguration（pid 9155）里 4 个通道的 Name 既是设置界面的
音量项名，又是 AudioMixer.SetFloat/GetFloat 的参数名。汉化把这 4 个字符串译成中文后，
调用 SetFloat("主音量") 时 Unity 在 AudioMixerController（pid 5932）的 exposedParameterNames
（uint 数组，Unity 用 CRC32 存参数名）里找不到对应 hash →
Player.log 报 "Exposed name does not exist: 主音量" → 音量滑块无效。

修复：不动中文文本，把 AudioMixerController 的 exposedParameterNames 4 个 uint
原地改成中文名的 CRC32（UTF-8, IEEE 标准 CRC32，与 Unity 一致：
原版 "Master Volume" 等 4 个英文名的 CRC32 与资源里存的 uint 逐位相同，已核对）。
等长 16 字节低位替换，文件大小不变，其余字节零改动。

输入必须是当前已验证的 v2.0.0 resources.assets（= build_voicetest2 产物 + 已部署）。
"""
import os, sys, struct, zlib, shutil, json
sys.stdout.reconfigure(encoding='utf-8')
import UnityPy

HERE = os.path.dirname(os.path.abspath(__file__))
IN = r"G:/SteamLibrary/steamapps/common/CORPSE FACTORY/CORPSE FACTORY_Data/resources.assets"
OUT = os.path.join(HERE, "build_audiofix")

# 频道名（pid 9155 中的译文） ← 原版英文名
CN_FOR_EN = {
    "Master Volume": "主音量",
    "BGM Volume": "背景音乐音量",
    "SFX Volume": "音效音量",
    "Voice Volume": "语音音量",
}

def crc(name):
    return zlib.crc32(name.encode("utf-8")) & 0xFFFFFFFF

def main():
    env = UnityPy.load(IN)
    changed = 0
    for obj in env.objects:
        if obj.type.name != "AudioMixerController":
            continue
        t = obj.read_typetree()
        mc = t["m_MixerConstant"]
        names = list(mc["exposedParameterNames"])
        # 反向查表：英文名的 crc32 -> 中文名
        crc2cn = {crc(en): cn for en, cn in CN_FOR_EN.items()}
        new_names = []
        hit = 0
        for n in names:
            if n in crc2cn:
                new_names.append(crc(crc2cn[n]))
                hit += 1
            else:
                new_names.append(n)
        print("AudioMixerController pid", obj.path_id, "exposed uints", names)
        print("  mapped", hit, "->", new_names)
        if hit == 0:
            continue
        raw = obj.get_raw_data()
        oldseq = b"".join(struct.pack("<I", x) for x in names)
        newseq = b"".join(struct.pack("<I", x) for x in new_names)
        assert len(oldseq) == len(newseq) == 16
        cnt = raw.count(oldseq)
        assert cnt == 1, f"pattern count in mixer object = {cnt}"
        obj.set_raw_data(raw.replace(oldseq, newseq))
        changed += hit
    assert changed == 4, f"expected to remap 4 exposed params, got {changed}"
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    env.save(out_path=OUT)
    out_file = os.path.join(OUT, "resources.assets")
    print("saved", out_file, os.path.getsize(out_file), "bytes",
          "(in size", os.path.getsize(IN), ")")

    # ---- self check: 重新读取输出，确认 mixer 哈希与 pid 9155 的中文名一一对应 ----
    env2 = UnityPy.load(out_file)
    got = None
    for o in env2.objects:
        if o.type.name == "AudioMixerController":
            got = o.read_typetree()["m_MixerConstant"]["exposedParameterNames"]
    print("verify exposed uints:", got)
    want = sorted(crc(cn) for cn in CN_FOR_EN.values())
    print("verify == CRC32(中文名) set:", sorted(got) == want)
    assert sorted(got) == want

    # pid 9155 中的 4 个中文名仍在
    for o in env2.objects:
        if o.path_id == 9155:
            raw = o.get_raw_data()
            for cn in CN_FOR_EN.values():
                b = cn.encode("utf-8")
                assert struct.pack("<i", len(b)) + b in raw, cn
    print("verify pid 9155 still has 4 Chinese channel names: OK")

if __name__ == "__main__":
    main()
