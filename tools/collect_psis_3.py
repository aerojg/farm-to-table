# Copyright (c) 2026 aerojg. All rights reserved. See LICENSE.
"""남은 13종의 농약 등록정보를 받아 tools/out/psis_등록정보_3차.json에 저장한다.
사용: python tools/collect_psis_3.py  (인증키는 입력만 받고 저장하지 않는다)"""
import collect_psis as base

base.CROPS = {
    "들깻잎": ["들깨(잎)", "들깻잎", "잎들깨"], "들깨": ["들깨"], "참깨": ["참깨"], "고구마": ["고구마"],
    "수박": ["수박"], "참외": ["참외"], "서리태": ["콩", "서리태", "검정콩"],
    "김장배추": ["배추"], "무": ["무"], "갓": ["갓"], "쪽파": ["쪽파"], "마늘": ["마늘"], "양파": ["양파"],
}
base.OUT = base.OUT.with_name("psis_등록정보_3차.json")
if __name__ == "__main__":
    base.main()
