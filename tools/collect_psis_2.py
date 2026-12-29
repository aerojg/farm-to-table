# Copyright (c) 2026 aerojg. All rights reserved. See LICENSE.
"""2차 작물 8종의 농약등록정보(PSIS)를 받는다. 인증키는 입력만 받고 저장하지 않는다.

사용: python tools/collect_psis_2.py
받는 방법은 collect_psis.py와 같다. 1차 작물 자료를 건드리지 않도록 다른 파일에 저장한다.
"""
import collect_psis as base

base.CROPS = {
    "고추": ["고추"], "토마토": ["토마토"], "가지": ["가지"], "오이": ["오이"],
    "호박": ["호박", "애호박", "단호박"], "생강": ["생강"], "옥수수": ["옥수수"], "강낭콩": ["강낭콩"],
}
base.OUT = base.OUT.with_name("psis_등록정보_2차.json")

if __name__ == "__main__":
    base.main()
