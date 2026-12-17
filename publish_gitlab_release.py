#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Publish the CORPSE FACTORY CN patch as a GitLab Release.

Requires a GitLab token with the `api` scope (NOT the read-only oauth2 token).
Usage:
    set GITLAB_TOKEN=<your_api_pat>       (cmd)
    $env:GITLAB_TOKEN="<your_api_pat>"    (PowerShell)
    python publish_gitlab_release.py
  or:
    python publish_gitlab_release.py <token>
"""
import os, sys, json, uuid, urllib.request, urllib.error, urllib.parse

PROJECT = "wknet1988/corpse-factory-chs-patch"
TAG = "v2.0.1"
NAME = "CORPSE FACTORY 简体中文汉化补丁 v2.0.1（修复音量调节与短句配音）"
ASSET = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     "release", "CORPSE-FACTORY-CN-patch-v2.0.1.7z")
BASE = "https://gitlab.com"
API = BASE + "/api/v4"

PROJECT_DESC = (
    "CORPSE FACTORY（尸体工厂）简体中文汉化补丁（非官方）。"
    "开箱即用：解压覆盖到游戏根目录即可，无需编译或 Python。"
    "含已注入中文并内嵌字体的 resources.assets、已重映射配音索引的 globalgamemanagers，"
    "以及已汉化引擎确认提示的 Elringus.Naninovel.Runtime.dll。"
    "下载见 Releases。"
)

RELEASE_DESC = (
    "CORPSE FACTORY 简体中文汉化补丁 v2.0.1（开箱即用版，7z 极限压缩）\n\n"
    "**v2.0.1 修复：音量滑块无法调节**——v2.0.0 把 4 个音量通道名译成中文后，Naninovel 用它们调用 AudioMixer.SetFloat，而混音器暴露参数名仍是英文（Unity 按 CRC32 存哈希），查不到 → 音量调不动。本版已把混音器暴露参数哈希同步改成中文名的 CRC32，音量界面保持中文且四路音量（主音量/音乐/音效/语音）均可正常调节。\n\n"
    "**v2.0.1 修复：单个词/短句台词没有配音**——v2.0.0 的配音映射只覆盖了含空格的长台词，像“嗯。”“对吧？！”这类单个词/短句台词译成中文后配音地址没重映射，仍是静音。本版补齐了 402 条短台词配音映射（resources.assets 语音目录 + globalgamemanagers 索引同步更新）。\n\n"
    "**v2.0.0 修复：汉化后配音失效**——v1.0.0 把台词译成中文后，Naninovel 按文本哈希查找语音"
    "（`PersistentHexCode(\"Unassigned\" + AuthorId + Text)`），地址对不上导致全部静音。"
    "本版已重建配音地址映射并同步改写 `resources.assets` 的语音目录与 `globalgamemanagers` 的"
    "资源索引 key，中文台词可正常播放原声配音。\n\n"
    "本补丁已打好，普通玩家无需编译或 Python 环境，也无需运行任何脚本。压缩包为 7z 格式"
    "（请用 7-Zip / WinRAR / Windows 11 资源管理器解压）。\n\n"
    "安装只需一步：把压缩包里的 CORPSE FACTORY_Data 文件夹直接解压覆盖到游戏根目录即可"
    "（Steam 库右键游戏 → 属性 → 本地文件 → 浏览，打开游戏目录）。"
    "**注意需要覆盖 3 个文件**（resources.assets / globalgamemanagers / Managed/Elringus.Naninovel.Runtime.dll）。\n\n"
    "包含：\n"
    "- CORPSE FACTORY_Data/resources.assets：已注入简体中文剧情/UI 文本，并内嵌中文字体；已重建配音地址（含单字短句台词）\n"
    "- CORPSE FACTORY_Data/globalgamemanagers：配音资源索引 key 已同步重映射（缺此文件配音会静音）\n"
    "- CORPSE FACTORY_Data/Managed/Elringus.Naninovel.Runtime.dll：已汉化「覆盖存档 / 删除存档 / 返回主菜单」确认提示\n"
    "- README.txt：使用与还原说明\n\n"
    "已知说明：引擎确认框按钮文字（Cancel/Delete/Continue）仍为英文——它们是输入动作标识符，"
    "改中文会导致按钮失效，故保留英文。\n\n"
    "版权：粉丝非商业汉化，仅含文本翻译与字体嵌入，请支持正版，使用即表示你已合法拥有该游戏。"
)

TOKEN = (sys.argv[1] if len(sys.argv) > 1 else os.environ.get("GITLAB_TOKEN", "")).strip()
if not TOKEN:
    sys.exit("缺少令牌：请设置环境变量 GITLAB_TOKEN（需 api 权限），或作为参数传入。")

PID = urllib.parse.quote(PROJECT, safe="")
H = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "cn-patch-release"}

def call(method, path, data=None, ctype="application/json"):
    body = None
    headers = dict(H)
    if data is not None:
        body = data if isinstance(data, bytes) else json.dumps(data).encode("utf-8")
        headers["Content-Type"] = ctype
    req = urllib.request.Request(API + path, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as r:
            raw = r.read().decode("utf-8")
            return r.status, (json.loads(raw) if raw else None)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")

# 0. sanity: who am I
st, me = call("GET", "/user")
if st != 200:
    sys.exit(f"令牌无法访问 API（{st}）：{str(me)[:200]}\n请使用带 api 权限的 Personal Access Token。")
print("authenticated as:", me.get("username"))

# 1. upload the .7z
if not os.path.isfile(ASSET):
    sys.exit("找不到补丁文件：" + ASSET)
filename = os.path.basename(ASSET)
boundary = "----cnpatch" + uuid.uuid4().hex
with open(ASSET, "rb") as f:
    fdata = f.read()
parts = (
    f"--{boundary}\r\n"
    f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'
    f"Content-Type: application/x-7z-compressed\r\n\r\n"
).encode("utf-8") + fdata + f"\r\n--{boundary}--\r\n".encode("utf-8")
req = urllib.request.Request(
    f"{API}/projects/{PID}/uploads", data=parts,
    headers={**H, "Content-Type": f"multipart/form-data; boundary={boundary}"}, method="POST")
try:
    with urllib.request.urlopen(req) as r:
        up = json.loads(r.read().decode("utf-8"))
except urllib.error.HTTPError as e:
    sys.exit(f"上传失败 {e.code}: {e.read().decode('utf-8','replace')[:300]}")
asset_url = BASE + up["full_path"]
print("uploaded:", filename, "->", asset_url, f"({len(fdata)} bytes)")

# 2. (re)create the release
#    ref：tag 尚不存在时 GitLab 需要知道从哪个分支建 tag
release_payload = {
    "tag_name": TAG,
    "ref": "main",
    "name": NAME,
    "description": RELEASE_DESC,
    "assets": {"links": [{
        "name": filename,
        "url": asset_url,
        "link_type": "package",
    }]},
}
st, res = call("POST", f"/projects/{PID}/releases", release_payload)
if st in (400, 409):  # already exists -> replace
    print("release exists, recreating...")
    call("DELETE", f"/projects/{PID}/releases/{TAG}")
    st, res = call("POST", f"/projects/{PID}/releases", release_payload)
if st not in (200, 201):
    sys.exit(f"创建 Release 失败 {st}: {str(res)[:300]}")
print("release:", res.get("_links", {}).get("self") or res.get("tag_name"))

# 3. update project description
st, res = call("PUT", f"/projects/{PID}", {"description": PROJECT_DESC})
print("project description updated:", st == 200)

print("\n完成 ✅  Release 页面：", f"{BASE}/{PROJECT}/-/releases/{TAG}")
