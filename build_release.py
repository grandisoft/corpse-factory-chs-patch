#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Assemble the ready-to-use (drop-in) Chinese patch package.

Pure drop-in: the archive mirrors the game directory layout, so extracting
into the game root directly overwrites the three patched files. No scripts.
Packaged with 7z -mx9.

v2.0.0 起额外打包 globalgamemanagers —— 它保存 ResourceManager.m_Container 的
配音资源索引 key；只改 resources.assets 不改它，会导致汉化后配音全部静音。
"""
import os, shutil, subprocess, hashlib

BASE = os.path.dirname(os.path.abspath(__file__))
VERSION = "2.0.1"
PKG = os.path.join(BASE, "release", "pkg3")
OUT = os.path.join(BASE, "release", f"CORPSE-FACTORY-CN-patch-v{VERSION}.7z")
SEVEN_ZIP = r"C:/Program Files/7-Zip/7z.exe"
GAME_DATA = r"G:/SteamLibrary/steamapps/common/CORPSE FACTORY/CORPSE FACTORY_Data"

FILES = [
    ("resources.assets", "resources.assets"),
    ("globalgamemanagers", "globalgamemanagers"),
    (os.path.join("Managed", "Elringus.Naninovel.Runtime.dll"),
     os.path.join("Managed", "Elringus.Naninovel.Runtime.dll")),
]

def w(path, text):
    with open(path, "w", encoding="utf-8", newline="\r\n") as f:
        f.write(text)

def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

# ---- stage mirror layout: only the three patched files + README ----
if os.path.exists(PKG):
    shutil.rmtree(PKG)
os.makedirs(os.path.join(PKG, "CORPSE FACTORY_Data", "Managed"))

for src_rel, dst_rel in FILES:
    src = os.path.join(GAME_DATA, src_rel)
    dst = os.path.join(PKG, "CORPSE FACTORY_Data", dst_rel)
    shutil.copyfile(src, dst)
    print(f"staged {src_rel:38s} md5={md5(src)} size={os.path.getsize(src)}")

README_TXT = """CORPSE FACTORY 简体中文汉化补丁 v2.0.1（开箱即用版）
====================================================

本补丁已打好，普通玩家无需任何编译或 Python 环境。压缩包为 7z 格式，
请用 7-Zip / WinRAR（或 Windows 11 资源管理器）解压。

【v2.0.1 更新】
- 修复汉化后「音量滑块无法调节」的问题（音量通道名与 AudioMixer 暴露参数哈希不匹配）。
- 修复单个词/短句台词（如“嗯。”）没有配音的问题：补齐 402 条短台词配音地址映射。
- 仍为 3 个文件，请全部覆盖。

【v2.0.0 更新】
- 修复 v1.0.0 汉化后「配音不播放」的问题：中文台词已重新对应原声配音。
- 需要覆盖的文件由 2 个变为 3 个（新增 globalgamemanagers），请务必三个都覆盖。

【安装方法：直接覆盖到游戏根目录】
1. 在 Steam 库右键 CORPSE FACTORY -> 属性 -> 本地文件 -> 浏览，
   打开游戏安装目录（即包含 CORPSE FACTORY_Data 文件夹的目录）。
2. 把压缩包里的 CORPSE FACTORY_Data 文件夹直接解压覆盖到该游戏根目录
   （与游戏原有的 CORPSE FACTORY_Data 同级，提示覆盖时选“全部覆盖”即可）。
3. 启动游戏，享受中文。

【还原方法】
- 建议覆盖前先自行备份原 resources.assets、globalgamemanagers 与
  CORPSE FACTORY_Data/Managed/Elringus.Naninovel.Runtime.dll。
- 若已覆盖且未备份，可在 Steam 对该游戏“验证游戏文件的完整性”恢复。

【已知说明】
- 中文台词与原声配音已重新对应，含单个词/短句台词，汉化后配音均正常播放。
- 主音量 / 音乐 / 音效 / 语音 四个音量滑块均可正常调节。
- 引擎确认框按钮（Cancel / Delete / Continue）仍为英文，刻意为之
  （它们是输入动作标识符，改中文会导致按钮失效）。

【版权声明】
粉丝非商业汉化，仅含文本翻译与字体嵌入，请支持正版；使用即表示你已合法拥有该游戏。
"""

w(os.path.join(PKG, "README.txt"), README_TXT)

# ---- package with 7z -mx9 ----
if os.path.exists(OUT):
    os.remove(OUT)
cmd = [SEVEN_ZIP, "a", "-mx9", "-mmt=on", "-t7z", OUT, "."]
print("running:", " ".join(cmd))
r = subprocess.run(cmd, cwd=PKG, capture_output=True, text=True)
print(r.stdout[-1500:] if len(r.stdout) > 1500 else r.stdout)
if r.returncode != 0:
    print("STDERR:", r.stderr[-1500:])
    raise SystemExit("7z failed: " + str(r.returncode))

print("created:", OUT)
print("size:", os.path.getsize(OUT), "bytes")
print("md5:", md5(OUT))
