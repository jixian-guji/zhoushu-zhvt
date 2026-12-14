# -*- coding: utf-8 -*-
"""《周书》底本解析器：殆知阁 史藏/正史/周书.txt → vols.json

底本结构（三部书里最干净的一部）：
  1. 第 2–53 行为总目，50 条（帝纪第一…列传第四十二），
     其中 4 行是两条并作一行（「列传第二列传第三」等），须拆开。
  2. 正文卷首行 = 「周书卷N　　部类第N」（无篇名，与旧唐书相近）。
  3. 卷首次行为篇题人名串（无标点、顶格，1–2 行），如「文帝上」「晋荡公护叱罗协冯迁」。
  4. 正文段一律以两个全角空格起行；底本约 1,000 字硬折行，故长段跨多行、
     续行无缩进，须按空行合并而非按行取段。
  5. 卷末常见仅含一个全角空格的「　」行，属卷界填充，丢弃。
  6. 无 PUA、无扩展区生僻字、无方括号校勘号、无「###」、无「●」，无卷末校勘记。
  7. 论赞只用「史臣曰」43 处，多夹在段中，须切出独立段以便黑体标目。

输出字段（与 build_quanben.py 一致）：
  no      卷序号 1..50
  juanstr 卷N
  bu      部类第N
  title   部类第N
  short   目录用短名：篇题人名串首段，逾 4 字截断
  names   篇题人名串（原貌，保留为正文首段）
  paras   正文段落（含 names 作首段）
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = "C:/git/daizhigev20/史藏/正史/周书.txt"

CN = "〇零一二三四五六七八九十百"
HEAD_RE = re.compile(r"^周书卷([%s]+)\u3000\u3000(帝纪|列传)第([%s]+)$" % (CN, CN))
TOC_RE = re.compile(r"(帝纪|列传)第([%s]+)" % CN)
LUN_SPLIT = re.compile(r"(?=史臣曰)")
FULLSP = "\u3000"


def cn2int(s):
    d = {c: i for i, c in enumerate("〇一二三四五六七八九")}
    d["零"] = 0
    if not s:
        return 0
    if s == "十":
        return 10
    if "百" in s:
        a, _, b = s.partition("百")
        h = (d.get(a, 0) if a else 1) * 100
        return h + (cn2int(b) if b else 0)
    if "十" in s:
        a, _, b = s.partition("十")
        t = (d.get(a, 1) if a else 1) * 10
        return t + (d.get(b, 0) if b else 0)
    return d.get(s, 0)


def parse():
    lines = open(SRC, encoding="utf-8").read().split("\n")

    # ---- 总目（第 2 行之后、首个卷首行之前） ----
    heads = [i for i, l in enumerate(lines) if HEAD_RE.match(l.strip())]
    assert len(heads) == 50, "卷首行 %d 条，应为 50" % len(heads)
    toc = []
    for l in lines[2:heads[0]]:
        for m in TOC_RE.finditer(l.strip()):
            toc.append((m.group(1), m.group(2)))
    assert len(toc) == 50, "目录 %d 条，应为 50" % len(toc)

    vols = []
    for k, i in enumerate(heads):
        m = HEAD_RE.match(lines[i].strip())
        juan, cls, seq = m.group(1), m.group(2), m.group(3)
        tcls, tseq = toc[k]
        if (cls, seq) != (tcls, tseq):
            raise SystemExit("第 %d 卷不符：目录 %s第%s / 正文 %s第%s"
                             % (k + 1, tcls, tseq, cls, seq))
        nxt = heads[k + 1] if k + 1 < len(heads) else len(lines)
        raw = lines[i + 1:nxt]

        # ---- 篇题人名串：卷首之后、第一个缩进正文段之前的非空行 ----
        names_lines, j = [], 0
        while j < len(raw):
            t = raw[j].strip()
            if not t and not raw[j].startswith(FULLSP):
                j += 1
                continue
            if raw[j].startswith(FULLSP + FULLSP):
                break
            if t:
                names_lines.append(t)
            j += 1
        names = "".join(names_lines)

        # ---- 正文段：按空行分段，段内续行拼接（底本 1,000 字硬折行） ----
        buf, paras = [], []
        for l in raw[j:]:
            t = l.strip()
            if not t:                      # 空行或仅含全角空格的卷界行 → 段界
                if buf:
                    paras.append("".join(buf))
                    buf = []
                continue
            buf.append(t)
        if buf:
            paras.append("".join(buf))

        # ---- 论赞切段：「史臣曰」夹在段中时单独成段 ----
        cut = []
        for p in paras:
            idx = [m.start() for m in LUN_SPLIT.finditer(p)]
            if not idx or (len(idx) == 1 and idx[0] == 0):
                cut.append(p)
                continue
            bounds = idx if idx[0] == 0 else [0] + idx
            for a, b in zip(bounds, bounds[1:] + [len(p)]):
                cut.append(p[a:b].strip())
        paras = [p for p in cut if p]

        if names:
            paras.insert(0, names)

        bu = cls + "第" + seq
        short = names_lines[0] if names_lines else bu
        if len(short) > 4:
            short = short[:4]
        vols.append({
            "no": k + 1,
            "juanstr": "卷" + juan,
            "bu": bu,
            "title": bu,
            "short": short,
            "names": names,
            "paras": paras,
        })
    return vols


def main():
    vols = parse()
    json.dump(vols, open(os.path.join(HERE, "vols.json"), "w", encoding="utf-8"),
              ensure_ascii=False)
    han = re.compile(r"[\u4e00-\u9fff]")
    tot = sum(len(han.findall("".join(v["paras"]))) for v in vols)
    print("卷数", len(vols), "| 首", vols[0]["juanstr"], vols[0]["title"],
          "| 末", vols[-1]["juanstr"], vols[-1]["title"])
    print("正文汉字", tot)
    print("空段卷", [(v["no"], v["juanstr"]) for v in vols if not v["paras"]])
    print("段数", sum(len(v["paras"]) for v in vols))
    lun = sum(1 for v in vols for p in v["paras"] if p.startswith("史臣曰"))
    print("论赞独立段", lun)
    print("无篇题卷", [(v["no"], v["juanstr"]) for v in vols if not v["names"]])
    print("短名分布", sorted({v["short"] for v in vols})[:0] or "—")
    # 分册：按卷字数做三册动态规划
    ws = [len(han.findall("".join(v["paras"]))) for v in vols]
    print("各卷字数", list(zip([v["juanstr"] for v in vols], ws)))


if __name__ == "__main__":
    main()
