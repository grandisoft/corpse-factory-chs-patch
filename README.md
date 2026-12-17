# CORPSE FACTORY 简体中文汉化工程 (CN lang pack)

CORPSE FACTORY（《尸体工厂》）的**非官方**简体中文汉化工程源码。

> **仓库地址**：<https://gitlab.com/wknet1988/corpse-factory-chs-patch>

本仓库（源码）包含：英文 → 简体中文的**翻译对照表**、**文本提取 / 注入脚本**、**子集化中文字体**以及工程文档。
**仓库本身不包含**游戏本体或任何第三方专有二进制文件。但本工程在 **Releases** 中提供**已打好的汉化补丁**（由作者自有正版副本生成的衍生文件：`resources.assets` 已注入中文并内嵌字体、`Elringus.Naninovel.Runtime.dll` 已汉化确认提示），供普通玩家直接下载使用。

> ⚠️ **版权与免责声明**
> - 本汉化为粉丝个人作品，**与游戏原作者 / 发行商无任何关联**，不代表其立场。
> - 使用本工程前，你必须**合法拥有** CORPSE FACTORY 的 PC 版（Unity 2020.3.22f1 + Naninovel 引擎）。
> - 本仓库仅提供「在你的**自己**游戏副本上重新生成汉化补丁」所需的翻译数据与工具。
> - **请勿**将游戏原始二进制文件（`resources.assets` / `*.resS` / `*.dll` / 可执行文件）上传或转发给他人；请只分享本仓库（翻译 + 工具）或本工程的 Release 补丁。

---

## 开箱即用（推荐：下载即玩，无需编译）

如果你只是想玩中文版、不会用 Python，直接去 **Releases** 下载 `CORPSE-FACTORY-CN-patch-v2.0.0.7z`
（7z 格式，请用 **7-Zip / WinRAR / Windows 11 资源管理器** 解压）：

1. 在 Steam 库右键 **CORPSE FACTORY** → 属性 → 本地文件 → 浏览，打开游戏安装目录
   （即包含 `CORPSE FACTORY_Data` 文件夹的目录）。
2. 把压缩包里的 `CORPSE FACTORY_Data` 文件夹直接解压覆盖到该游戏根目录
   （与游戏原有的 `CORPSE FACTORY_Data` 同级，提示覆盖时选“全部覆盖”）。
3. 启动游戏，享受中文。

> **v2.0.0 起需要覆盖 3 个文件**：`resources.assets`、`globalgamemanagers`、
> `Managed/Elringus.Naninovel.Runtime.dll`。`globalgamemanagers` 里保存着配音资源索引，
> 缺了它汉化后配音会全部静音。
> 还原方法：覆盖前请先自行备份这 3 个原文件；若已覆盖且未备份，
> 可在 Steam 对该游戏「验证游戏文件的完整性」恢复。
> 中文台词与原声配音已重新匹配，汉化后配音可正常播放。
> 引擎确认框的按钮（Cancel / Delete / Continue）仍为英文——它们是输入动作标识符，改中文会导致按钮失效，故保留英文。

---

## 仓库内容

| 文件 / 目录 | 说明 |
|---|---|
| `translations_complete.json` | **权威翻译表** `{英文原文: 简体中文}`，约 1.1 万条，构建注入时直接使用。 |
| `occurrences.json` / `occurrences_v2.json` | 文本在 `resources.assets` 中的定位索引（长度前缀偏移 + pid）。`40_build_final.py` 读 `occurrences.json`，`77_add_translations.py` 读 `occurrences_v2.json`（两者内容相同）。 |
| `cjk_subset.ttf` | 按译文实际用字从 `simhei.ttf` 子集化得到的中文字体（已嵌入 `resources.assets` 的 `AveriaSerifLibre-Regular`）。 |
| `40_build_final.py` | 文本注入基础脚本：读取原始 `resources.assets`，注入译文并嵌入中文字体。 |
| `139_voice_map_build.py` / `140_voice_parse.py` / `143_voice_fill.py` / `145_voice_last.py` | **配音映射生成**：Naninovel 按 `PersistentHexCode("Unassigned" + AuthorId + 译文)` 定位语音，台词改成中文后地址全部改变，需重建「旧 hash → 新 hash」映射（`voice_hash_map.json`）。 |
| `147_build_voice_catalog_only.py` | **配音重映射（`resources.assets` 侧）**：在已验证的汉化版上改写语音目录项地址，不动文本与字体。 |
| `149_patch_globalres_tree.py` | **配音重映射（`globalgamemanagers` 侧）**：用 UnityPy typetree 重写 `ResourceManager.m_Container` 里 `naninovel/voice/<hash>` 的 key。必须与 `147` 成对使用。 |
| `144_verify_voice.py` | 配音地址校验：确认新 hash 已写入、旧地址无残留。 |
| `150_fix_audio_mixer_params.py` | **音量修复（v2.0.1）**：把混音器 4 个暴露参数哈希改成中文通道名的 CRC32，让音量滑块重新生效。 |
| `151_voice_short_map.py` / `152_build_short_voice.py` | **短台词配音补齐（v2.0.1）**：提取器漏掉的无空格单词/短句（如 `“Hmm.”`→`“嗯。”`）单独穷举出 402 条旧→新配音映射，增量替换 `resources.assets` 语音目录与 `globalgamemanagers` 索引 key。 |
| `76_extract_v2.py` | 全量提取器：扫描所有 MonoBehaviour 对象，抽取显示文本并生成 `occurrences_v2.json`。 |
| `77_add_translations.py` | 补译脚本：把新增译文合并进 `translations_complete.json`。 |
| `78_patch_dll.py` | 引擎内置提示补丁：原地等长替换 `Elringus.Naninovel.Runtime.dll` 里 3 条确认提示（覆盖 / 删除存档、返回主菜单）。 |
| `80_verify.py` | 结构校验器（部署前硬门槛）：遍历 Naninovel 元素结构，要求精确落到下一标记，`BAD=0` 才算通过。 |
| `55_merge_complete.py` | 合并全部译文批次生成 `translations_complete.json`。 |
| `cn_batch*.txt` / `translations_batch*.json` / `batch_*.json` | 分批翻译的工作记录（可读中文 / 中英对照 / 原始抽取）。 |
| `0*.py` ~ `11*.py` | 探索与诊断脚本（开发过程记录，非必要）。 |
| `HANDOFF.md` / `DISPATCH.md` | 协作交接文档：术语表、工作流、规则、质检与回滚。 |

---

## 环境依赖

- Python 3.10+（已用 3.13 验证）
- [`UnityPy`](https://pypi.org/project/UnityPy/) —— 读写 `resources.assets`
- [`fonttools`](https://pypi.org/project/fonttools/) —— 字体子集化
- Windows 系统字体 `C:/Windows/Fonts/simhei.ttf`（构建时用于生成中文字体子集；非 Windows 可用仓库自带的 `cjk_subset.ttf`）

```
pip install UnityPy fonttools
```

---

## 使用方法（在你自己的游戏副本上生成汉化补丁）

1. **准备原始素材（你自己游戏里的文件，不要从本仓库获取）**
   把你的 `CORPSE FACTORY_Data/resources.assets` 复制一份，放到工作区的
   `backup_original/resources.assets` 作为**未修改的原始注入源**
   （脚本默认从该路径读取；也可用 `--in` 指定）。
   - 同时保留 `CORPSE FACTORY_Data/resources.assets.resS` 原样，**绝对不要改动或重命名它**。

2. **生成汉化后的 `resources.assets`**
   ```
   python 40_build_final.py --out ./build_out
   ```
   脚本会：读取 `translations_complete.json` + `occurrences.json` → 注入译文 →
   嵌入 `cjk_subset.ttf` 中文字体 → 将完整 `resources.assets` 写入 `./build_out/`。

3. **重新对应原声配音（v2.0.0 新增，必做）**
   Naninovel 是用「文本哈希」当语音资源名的：`VoiceId = PersistentHexCode("Unassigned" + AuthorId + 文本)`。
   台词译成中文后 ID 全变，必须把资源目录与索引一起改名，否则配音全部静音。
   ```
   python 139_voice_map_build.py     # 生成 voice_hash_map.json（旧 hash -> 新 hash）
   python 147_build_voice_catalog_only.py   # 改写 resources.assets 里的语音目录地址
   python 149_patch_globalres_tree.py       # 改写 globalgamemanagers 里的 ResourceManager key
   python 144_verify_voice.py               # 校验：旧地址残留 0、新地址缺失 0
   ```
   - `147` 的输出在 `build_voicetest2/`，`149` 的输出在 `build_voicetest4/`。
   - ⚠️ **不要改 AudioClip 的 `m_Name`**：音频对象名改了无效，还会破坏索引，只需改目录/索引里的地址。
   - 基线说明：`147` 读取 `CORPSE FACTORY_Data/resources.assets.prev_novoice`
     （即已完成全部文本注入、但尚未重映射配音的那份文件）。请先把它备份出来再运行。

4. **部署文本汉化 + 配音修复**
   把 `build_voicetest2/resources.assets.prev_novoice` 覆盖为
   `CORPSE FACTORY_Data/resources.assets`，把 `build_voicetest4/globalgamemanagers.orig`
   覆盖为 `CORPSE FACTORY_Data/globalgamemanagers`。
   （务必保留同目录的 `resources.assets.resS` 不动。）

4b. **修复音量滑块（v2.0.1 新增，必做）**
   Naninovel `AudioConfiguration`（pid 9155）里 4 个通道名（`Master Volume` / `BGM Volume` /
   `SFX Volume` / `Voice Volume`）译成中文后，`AudioMixer.SetFloat("主音量", …)` 查不到
   AudioMixerController（pid 5932）里的暴露参数（Unity 用 **CRC32(name) 存成 uint**）→
   Player.log 报 `Exposed name does not exist: 主音量`，音量滑块无效。
   修复：**不改中文**，把这 4 个 uint 原地改成中文名的 CRC32（UTF-8）：
   ```
   python 150_fix_audio_mixer_params.py   # 读当前 resources.assets → build_audiofix/
   ```
   产物 `build_audiofix/resources.assets` 与输入**等长、仅差 16 字节**（已实测），
   覆盖部署后重新启动游戏，`Player.log` 里不再出现 `Exposed name does not exist`。

4c. **补齐短台词（单词/短句）配音（v2.0.1 新增，必做）**
   `occurrences.json` 的提取规则只收「含空格」的显示文本，因此 `“Hmm.”` / `“Right?!”`
   这类单词台词从未进入 `voice_occurrences.json`，v2.0.0 的配音映射漏掉了它们 → 字幕变中文后
   仍在用英文 hash 查语音 → 没配音。
   ```
   python 151_voice_short_map.py       # 穷举作者×未入 voc 的译文键 → voice_short_extra.json（402 条）
   python 152_build_short_voice.py     # 在当前已部署版上增量改 resources.assets + globalgamemanagers
   ```
   - `151` 用当前 `resources.assets` 实测槽位：原文槽**仍残留**（实际没注入译文，如
     `“Phew…”`、`“Kyaaah!”`、`“Huh…?”`）的一律跳过，保留旧 hash；只有原文槽已全部被译文替换的才重映射。
   - `152` 读当前游戏目录的 `resources.assets` / `globalgamemanagers`（必须在 v2.0.0/v2.0.1 已打底的基础上增量做）。

5. **汉化引擎内置确认提示**（覆盖 / 删除存档、返回主菜单）
   需要你自己的 `Elringus.Naninovel.Runtime.dll` 的一份干净备份 `*.dll.bak_patch`，然后：
   ```
   python 78_patch_dll.py
   ```
   它会从 `.bak_patch` 原地等长替换 3 条提示并写回 `Elringus.Naninovel.Runtime.dll`。
   - ⚠️ **切勿**翻译 `Cancel` / `Delete` / `Continue` 按钮标签——它们同时是引擎的输入动作标识符
     （`Submit.Cancel.Delete.Continue`），改中文会导致按钮无响应。

6. **结构校验（部署前硬门槛）**
   ```
   python 80_verify.py
   ```
   输出 `BAD=0` 表示结构完整、可正常加载。注意：结构校验通过只能证明文件没坏，
   **仍需实际进游戏跑一段确认配音与存档都正常**再发布。

---

## 重要注意事项

- **路径为硬编码**：脚本中的 `DATA` / `DLL` / `BACKUP` 常量指向作者本机
  `G:/SteamLibrary/steamapps/common/CORPSE FACTORY/...`。
  应用到你自己的机器时，请相应修改这些常量（或改用 `--in` / 相对路径）。
- **`.resS` 不可动**：仍有 730+ 对象引用外部 `.resS`，改动/重命名会丢失纹理与音频。
- **`globalgamemanagers` 必须一起改**：配音资源索引在它里面。只替换 `resources.assets`
  的话，中文文本显示正常但**所有配音静音**（v1.0.0 的坑）。
- **按钮标识符陷阱**：见上方第 5 步。
- **音量通道名陷阱（v2.0.1 的坑）**：`AudioConfiguration` 的通道名同时充当
  `AudioMixer.SetFloat/GetFloat` 的参数名；中文名必须同步改写混音器暴露参数哈希
  （`150_fix_audio_mixer_params.py`），否则滑块无效但日志只报一行
  `Exposed name does not exist`。
- **短台词提取盲区（v2.0.1 的坑）**：`occurrences.json` 只收含空格的文本，单词/短句台词
  不在里面；给它们做配音映射必须用 `151` 单独穷举，且只映射「原文槽已全部替换」的条目
  （残留英文槽的跳过，否则反而静音）。
- **回滚**：保留 `backup_original/` 里的 `resources.assets`、`globalgamemanagers`
  与 `*.dll.bak_patch`（原版 DLL），出问题直接覆盖回去即可。

---

## 版本历史

- **v2.0.1**（2026-12-17）：修复汉化后**音量滑块无法调节**（AudioMixer 暴露参数哈希与中文通道名不匹配）；
  并补齐 **402 条单个词/短句台词的配音映射**（v2.0.0 的映射因提取器跳过无空格文本而遗漏）。
  发布包 3 个文件；`resources.assets` = `17e948873fe40adb32af799a09c47d3e`（47,527,072 B），
  `globalgamemanagers` = `f0ed485a71f5f3a2a67c4a7ec1d25bf8`（657,032 B）。
- **v2.0.0**（2026-11-26）：修复汉化后配音失效。重建配音地址映射，同步改写
  `resources.assets` 的语音目录与 `globalgamemanagers` 的资源索引；发布包改为 3 个文件。
- **v1.0.0**（2026-10-29）：首个开箱即用版，文本近乎全覆盖 + 引擎确认提示汉化。

---

## 兼容性

- 游戏版本：CORPSE FACTORY PC（Unity 2020.3.22f1，Naninovel 引擎）
- 目标语言：简体中文（UTF-8 注入；显示文本近乎全覆盖，UI / 菜单 / 制作人员 / 引擎提示均已处理）
- 配音：中文台词已与原声日/英语音重新对应，可正常播放

---

*本工程仅供学习与交流。如权利人提出异议，将配合停止使用。*
