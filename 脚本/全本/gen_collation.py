# -*- coding: utf-8 -*-
"""生成《周书》校勘表。

周书底本无 PUA、无扩展区生僻字、无拆字记号，故本表不含逐处定字长表；
重点在：底本特征说明、行内校补符统计、待核笔误、论赞分布、分册实测页数。
"""
import json
import os
import re
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
import build_quanben as B                                   # noqa: E402
from pua_map_zhou import map_pua                            # noqa: E402,F401

HAN = re.compile(r"[\u4e00-\u9fff]")


def pdf_pages(path):
    if not os.path.exists(path):
        return 0
    r = subprocess.run(["pdfinfo", path], capture_output=True)
    m = re.search(r"Pages:\s+(\d+)", r.stdout.decode("utf-8", "replace"))
    return int(m.group(1)) if m else 0


def main():
    vols = json.load(open(os.path.join(HERE, "vols.json"), encoding="utf-8"))
    tot = sum(len(HAN.findall("".join(v["paras"]))) for v in vols)
    nseg = sum(len(v["paras"]) for v in vols)

    out = []
    out.append("# 《周书》全本校勘表\n")
    out.append("底本：殆知阁《周书》（唐·令狐德棻等撰，简体、带现代标点，50 卷）。")
    out.append("全书无 PUA 码位、无扩展区生僻字、无全角拉丁字母码、无花括号与裸部首拆字、")
    out.append("无 `###` 段标记、无 `●` 卷界标记，故不存在「逐处定字」问题；")
    out.append("底本自带的讹字与行内校补符另列于下。\n")

    out.append("## 〇、底本说明\n")
    out.append("底本总目 50 条（帝纪第一～第八、列传第一～第四十二）与正文 50 个卷首严格一一对应，")
    out.append("无缺卷、无重卷。总目有 4 行是两条并作一行（「列传第二列传第三」等），解析时已拆开。")
    out.append("正文卷首形制为「周书卷N　　部类第N」，卷首次行为篇题人名串（顶格、无标点，1–2 行），")
    out.append("本版原貌保留为卷首首段；目录短名取其首段前 4 字。")
    out.append("底本约 1,000 字硬折行，长段跨多行且续行无缩进，解析时按空行合并，未按行切段。")
    out.append("卷末仅含一个全角空格的「　」行为卷界填充，已丢弃；无卷末校勘记、无方括号校勘号。\n")

    out.append("## 一、定字与阙文\n")
    out.append("| 项 | 实测 |")
    out.append("|---|---|")
    out.append("| PUA 定字 | 0 处 |")
    out.append("| 阙文（□） | 0 处 |")
    out.append("| 存底本原貌 | 全书（未改一字） |")
    out.append("")
    out.append("`pua_map_zhou.py` 为空表，只保留与其它三书一致的调用接口，")
    out.append("使构建、验收、校勘脚本可原样复用。\n")

    out.append("## 二、底本行内校补符\n")
    pairs = sum(p.count("〔") for v in vols for p in v["paras"])
    small = sum(p.count("﹑") for v in vols for p in v["paras"])
    out.append("底本以 `〔　〕` 表示行内校补、以 `﹑` 代小顿号。本版一律**原样保留**，不删不改：")
    out.append("")
    out.append("| 记号 | 处数 | 说明 |")
    out.append("|---|---|---|")
    out.append("| 〔〕 | %d 对 | 底本行内校补，如卷十「（冑子）〔会字〕干仁」 |" % pairs)
    out.append("| ﹑ | %d | 小顿号，见于人名并称处 |" % small)
    out.append("")
    out.append("两类字符字体均有字形（U+3014／U+3015／U+FE51），导言已 `\\xeCJKDeclareCharClass{CJK}`")
    out.append("归入 CJK 字类，否则会落西文字体报 Missing character。\n")

    out.append("## 三、待核底本笔误\n")
    out.append("| 卷 | 底本 | 校本 | 处理 |")
    out.append("|---|---|---|---|")
    out.append("| 卷四十八 列传第四十 | 「萧察」 | 维基文库、中华书局本作「萧詧」（后梁宣帝萧詧） | 存底本原貌，不擅改 |")
    out.append("")
    out.append("「尚结赞」「乞立赞」等皆吐蕃人名，「上疏论曰」「为之赞曰」皆文中动语，")
    out.append("均非论赞标目之误，一律不动。\n")

    out.append("## 四、论赞\n")
    lun = sum(1 for v in vols for p in v["paras"] if p.startswith("史臣曰"))
    out.append("底本论赞只用「史臣曰」一体，共 %d 处，均已切为独立段，" % lun)
    out.append("版式中以黑体题头随文接排，不另起叶。")
    out.append("「论曰／赞曰」不作标目处理——底本此类字样多为「奏论曰」「为之赞曰」等文中动语。\n")

    out.append("## 五、分册与实测页数\n")
    out.append("| 册 | 册名 | 卷 | 汉字 | 页数 |")
    out.append("|---|---|---|---|---|")
    tp = th = 0
    for idx, cname, rng, stem in B.BOOKS:
        vs = [v for v in vols if v["no"] in rng]
        h = sum(len(HAN.findall("".join(v["paras"]))) for v in vs)
        pg = pdf_pages(os.path.join(HERE, stem + ".pdf"))
        tp += pg
        th += h
        out.append("| %d | %s | %s–%s | %s | %s |"
                   % (idx, cname, vs[0]["juanstr"], vs[-1]["juanstr"],
                      format(h, ","), format(pg, ",") if pg else "待编译"))
    out.append("| 合计 | | 50 卷 | %s | %s |"
               % (format(th, ","), format(tp, ",") if tp else "待编译"))
    out.append("")
    out.append("全书 50 卷、%s 段、%s 正文汉字。\n"
               % (format(nseg, ","), format(tot, ",")))
    out.append("---\n")
    out.append("校勘原则：底本可读、可解者一律不动；仅当字符为非文字码位（PUA／拆字记号／")
    out.append("编码残留）时才据上下文定字，并以 `□` 存阙而不臆补。本书无此类字符，")
    out.append("故全书未改一字，唯卷四十八「萧察」一条存疑出表。")

    txt = "\n".join(out) + "\n"
    open(os.path.join(HERE, "校勘表.md"), "w", encoding="utf-8").write(txt)
    print("校勘表.md 已生成：%d 字节" % len(txt.encode("utf-8")))


if __name__ == "__main__":
    main()
