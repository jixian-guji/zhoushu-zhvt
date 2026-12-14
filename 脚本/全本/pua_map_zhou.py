# -*- coding: utf-8 -*-
"""《周书》定字表（空表版）。

底本（殆知阁 史藏/正史/周书.txt）经全量扫描，**无 PUA、无扩展区生僻字、
无全角拉丁字母码、无花括号拆字、无裸部首、无重复记号**，
故本书不需要 PUA 定字流程。本模块只保留与其它书一致的调用接口，
供 build_quanben / check_quanben / gen_collation 复用。

CHAR_FIX 只收认字明显讹误且有本证／旁证者；底本原貌照旧留档，校记另出校勘表。
"""
REPEAT_MARK = "\u3005"          # 々：底本未用，留位兼容

PUA_MAP = {}
LAT_MAP = {}
PAIR_MAP = {}
NEXT_MAP = {}
BARE_MAP = {}
OCR_MAP = {}
SPLIT_MAP = {}
PRE_MAP = {}
RULES = []
_RULES = []

# 底本认字讹误：仅收本证/旁证确凿者，逐条出校勘表
CHAR_FIX = {
}


def resolve(cp, left, right):
    """同码异字上下文分流：本书无 PUA，恒作阙文。"""
    return ("□", "低", "底本无此码")


def map_pua(s):
    """接口占位：周书底本无 PUA，原样返回（CHAR_FIX 另行处理）。"""
    return s
