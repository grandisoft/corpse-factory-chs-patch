# -*- coding: utf-8 -*-
"""v2.0.2: 补齐「单个词/短句」台词的配音映射。

根因：v2.0.0 的映射（voice_hash_map.json）只来自 voice_occurrences.json，
而 voice_occurrences.json 来自 occurrences.json；该提取器为了过滤噪音，
只收「含空格」的显示文本，于是单词/短句（如 “Hmm.”、“Right?!”、“...”）
从未进入 occurrences，也就没有进入配音映射。这些短台词被汉化后（“嗯。” /
“对吧？！”），运行时算出的是中文 hash，而 resources.assets 目录与
globalgamemanagers 索引里仍是英文 hash → 这些短句没有配音。

本脚本：从原版 AudioClip 名单里找出尚未映射的 hash（429 条），用
「作者 × 未进入 voc 的译文键」穷举 PersistentHexCode 命中其中 412 条（即
已被翻译的短台词），生成 old→new 映射：
  - voice_short_extra.json         旧 hash -> 新 hash（用于增量补丁）
  - voice_short_extra_detail.json  旧 hash -> {author, en, zh, new}（可追溯）
并把这些映射合并进权威 voice_hash_map.json。

剩余 17 条未映射的是**未翻译**的纯符号行（如 “...” / “...!” / “...?”），
运行时文本不变、仍是原英文 hash，配音正常，不需要也不应该改。
"""
import os, sys, json, re, struct, collections
sys.stdout.reconfigure(encoding='utf-8')
import UnityPy

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = r"G:/SteamLibrary/steamapps/common/CORPSE FACTORY/CORPSE FACTORY_Data/backup_original/resources.assets"

ns = {}
exec(open(os.path.join(HERE, "139_voice_map_build.py"), encoding="utf-8").read().split("def align4")[0], ns)
ns2 = {}
exec(open(os.path.join(HERE, "128_bruteforce_voice.py"), encoding="utf-8").read().split("ORIG =")[0], ns2)
voice_id, px = ns["voice_id"], ns2["px"]


def main():
    mp_all = json.load(open(os.path.join(HERE, "voice_hash_map.json"), encoding="utf-8"))
    voc = json.load(open(os.path.join(HERE, "voice_occurrences.json"), encoding="utf-8"))
    tr = json.load(open(os.path.join(HERE, "translations_complete.json"), encoding="utf-8"))

    # 幂等：若之前已合并过 extra，先剔除得到 v2.0.0 基础映射再重算
    extra_path = os.path.join(HERE, "voice_short_extra.json")
    old_extra = json.load(open(extra_path, encoding="utf-8")) if os.path.exists(extra_path) else {}
    mp = {k: v for k, v in mp_all.items() if k not in old_extra}

    # 原版所有 hex 命名的 AudioClip
    env = UnityPy.load(ORIG)
    clips = set()
    for o in env.objects:
        if o.type.name == "AudioClip":
            nm = o.read().m_Name
            if re.match(r"^[0-9a-f]{6,8}$", nm):
                clips.add(nm)

    missing = clips - set(mp)
    print("原版配音 clip:", len(clips), "已映射:", len(mp), "待补:", len(missing))

    authors = set(r["author"] for r in voc)
    authors -= {"PrintText", "Submitted", "ModifyCharacter"}
    for a in [
        "NORIKO", "KOJIRO", "TOMOE", "SHINYA", "AOI", "JUNPEI", "EMI", "KENJI",
        "FUJIKAWA", "MOMO", "PHONE_NORIKO", "PHONE_AOI", "PHONE_KOJIRO", "PHONE_TOMOE",
        "CHAT_NORIKO", "CHAT_KOJIRO", "CHAT_TOMOE", "CALLER", "HIROTA", "KOTOMI",
        "ASUNA", "KUROSAWA", "YAMADA", "MIZUNO", "MAEDA", "TANAKA", "BUSINESSWOMAN",
        "WOMAN", "MAN", "KOJI", "CROWJIRO", "CROWMOE", "CROWKOJI", "NAKAMURA", "SAKURA",
        "SAKI", "YUI", "RINA", "Unassigned",
    ]:
        authors.add(a)

    voc_texts = set(r["text"] for r in voc)
    # 只搜 short 提取器漏掉的译文键（无空格的单词/短句）
    texts = [k for k in tr if k not in voc_texts]
    print("作者候选:", len(authors), "待查译文键:", len(texts))

    found = {}
    byold = collections.defaultdict(list)
    for a in sorted(authors):
        for t in texts:
            h = px("Unassigned" + a + t)
            if h in missing:
                found[h] = (a, t)
                byold[h].append((a, t))

    multi = {h: v for h, v in byold.items() if len(v) > 1}
    if multi:
        raise RuntimeError(f"多个(作者,原文)命中同一旧 hash，需人工判断: {list(multi.items())[:3]}")

    extra, detail, skipped = {}, {}, []
    cur_res = r"G:/SteamLibrary/steamapps/common/CORPSE FACTORY/CORPSE FACTORY_Data/resources.assets"
    env_cur = UnityPy.load(cur_res)
    all_cur = b"\x00".join(o.get_raw_data() for o in env_cur.objects if o.type.name == "MonoBehaviour")

    def slot_count(raw, s):
        b = s.encode("utf-8")
        return raw.count(struct.pack("<i", len(b)) + b)

    for old, (a, en) in sorted(found.items()):
        assert px("Unassigned" + a + en) == old
        zh = tr[en]
        new = voice_id(a, zh)
        if new == old:
            continue
        # 只有原文槽在当前资源里「已全部被替换」才重映射：
        # 若英文槽仍残留（如 “Phew…” / “Kyaaah!” / “Huh…?” 实际未注入译文），
        # 游戏仍显示英文、仍按旧 hash 取配音，改了反而静音，必须保留旧地址。
        en_left = slot_count(all_cur, en)
        zh_cnt = slot_count(all_cur, zh)
        if en_left > 0:
            skipped.append({"old": old, "author": a, "en": en, "zh": zh, "new": new,
                            "en_slots_left": en_left, "zh_slots": zh_cnt})
            continue
        if zh_cnt == 0:
            skipped.append({"old": old, "author": a, "en": en, "zh": zh, "new": new,
                            "en_slots_left": 0, "zh_slots": 0})
            continue
        extra[old] = new
        detail[old] = {"author": a, "en": en, "zh": zh, "new": new}

    overlap_old = set(extra) & set(mp)
    overlap_new_old = set(extra.values()) & set(mp)
    if overlap_old or overlap_new_old:
        raise RuntimeError(f"映射冲突 old_overlap={len(overlap_old)} new_vs_old={len(overlap_new_old)}")

    json.dump(extra, open(os.path.join(HERE, "voice_short_extra.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    json.dump(detail, open(os.path.join(HERE, "voice_short_extra_detail.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    json.dump(skipped, open(os.path.join(HERE, "voice_short_extra_skipped.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    mp.update(extra)
    json.dump(mp, open(os.path.join(HERE, "voice_hash_map.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    print("新增映射:", len(extra), "（新 hash 去重", len(set(extra.values())), "）",
          "合并后总映射:", len(mp), "仍未映射（未翻译符号行）:", len(missing - set(found)))
    print("因未实际注入译文而跳过:", len(skipped))
    for s in skipped:
        print("  跳过", s["old"], s["author"], repr(s["en"]), "en_left=", s["en_slots_left"], "zh=", s["zh_slots"])


if __name__ == "__main__":
    main()
