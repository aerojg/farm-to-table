# Copyright (c) 2026 aerojg. All rights reserved. See LICENSE.
"""1차 작물 10종의 농약등록정보(PSIS)를 전부 받는다. 인증키는 입력만 받고 저장하지 않는다.

사용: python tools/collect_psis.py
등록 내용은 고치지 않고 받은 그대로 저장한다(이용 조건: 출처표시, 변경금지).
"""
import datetime
import getpass
import json
import pathlib
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

URL = "https://psis.rda.go.kr/openApi/service.do"
OUT = pathlib.Path(__file__).resolve().parent / "out" / "psis_등록정보.json"
SIZE = 50

# 앱의 작물 이름 -> 등록 이름 후보
CROPS = {
    "상추": ["상추"], "쑥갓": ["쑥갓"], "치커리": ["치커리"], "케일": ["케일"],
    "근대": ["근대"], "감자": ["감자"], "완두콩": ["완두", "완두콩"],
    "당근": ["당근"], "대파": ["파", "대파"], "부추": ["부추"],
}


def fetch(key, crop, start):
    query = urllib.parse.urlencode({
        "apiKey": key, "serviceCode": "SVC01", "serviceType": "AA001",
        "cropName": crop, "cropCheck": "Y", "displayCount": SIZE, "startPoint": start,
    })
    for attempt in range(3):
        try:
            with urllib.request.urlopen(f"{URL}?{query}", timeout=60) as res:
                body = res.read()
            break
        except OSError as err:
            # 주소에 인증키가 들어 있으므로 오류 종류만 남긴다.
            if attempt == 2:
                raise RuntimeError(f"접속 실패 {type(err).__name__} {getattr(err, 'code', '')}")
            time.sleep(3)
    try:
        root = ET.fromstring(body)
    except ET.ParseError:
        raise RuntimeError("XML이 아닌 응답")
    for el in root.iter():
        if el.tag.lower() == "errorcode" and (el.text or "").strip():
            raise RuntimeError(f"서버 오류 {el.text.strip()}")
    total = next((int(el.text) for el in root.iter("totalCount") if el.text), 0)
    rows = [{c.tag: (c.text or "").strip() for c in el}
            for el in root.iter() if el.find("pestiKorName") is not None]
    return total, rows


def collect(key, crop):
    """startPoint가 항목 순번인지 쪽 번호인지 안내가 불분명해 둘 다 시도한다."""
    total, first = fetch(key, crop, 1)
    best = {}
    for step in (SIZE, 1):
        found = {(r.get("pestiCode"), r.get("diseaseUseSeq")): r for r in first}
        page = 1
        while len(found) < total:
            _, rows = fetch(key, crop, 1 + page * step)
            before = len(found)
            found.update({(r.get("pestiCode"), r.get("diseaseUseSeq")): r for r in rows})
            if len(found) == before:
                break
            page += 1
            time.sleep(0.3)
        if len(found) > len(best):
            best = found
        if len(best) >= total:
            break
    return total, list(best.values())


def main():
    key = getpass.getpass("인증키를 붙여넣고 Enter (화면에 보이지 않습니다): ").strip()
    if len(key) < 10:
        raise SystemExit("인증키가 너무 짧습니다. 다시 실행해 주세요.")
    result = {"출처": "농촌진흥청 농약안전정보시스템", "받은날": datetime.date.today().isoformat(), "작물": {}}
    OUT.parent.mkdir(exist_ok=True)
    for app_name, names in CROPS.items():
        for name in names:
            try:
                total, rows = collect(key, name)
            except RuntimeError as err:
                print(f"{app_name}({name}): {err}", flush=True)
                continue
            mark = "" if len(rows) >= total else "  << 다 못 받음"
            print(f"{app_name}({name}): {len(rows)}/{total}건{mark}", flush=True)
            if rows:
                result["작물"].setdefault(app_name, {})[name] = {"전체": total, "항목": rows}
                text = json.dumps(result, ensure_ascii=False, indent=1).replace(key, "(KEY)")
                OUT.write_text(text, encoding="utf-8")
    if result["작물"]:
        print(f"저장: {OUT}")
    else:
        print("받은 자료가 없어 저장하지 않았습니다.")


if __name__ == "__main__":
    main()
