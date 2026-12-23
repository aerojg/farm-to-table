# Copyright (c) 2026 aerojg. All rights reserved. See LICENSE.
"""식품의약품안전처 조리식품의 레시피 DB(COOKRCP01)를 받아 작물별 레시피 수를 센다.

인증키는 실행할 때 입력하며 어느 파일에도 저장하지 않는다.
"""
import getpass
import json
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

HOSTS = [
    "https://openapi.foodsafetykorea.go.kr",
    "http://openapi.foodsafetykorea.go.kr",
]
PAGE_SIZE = 1000
OUT_FILE = Path(__file__).resolve().parent / "out" / "recipes_raw.json"

# 작물 이름: (찾을 낱말, 세지 않을 낱말)
CROPS = {
    "상추": (["상추"], ["양상추"]),
    "쑥갓": (["쑥갓"], []),
    "치커리": (["치커리"], []),
    "케일": (["케일"], []),
    "근대": (["근대"], []),
    "감자": (["감자"], ["돼지감자", "감자전분", "감자 전분", "감자가루", "감자 가루"]),
    "완두콩": (["완두"], []),
    "당근": (["당근"], []),
    "대파": (["대파"], []),
    "부추": (["부추"], []),
}


class ApiError(Exception):
    pass


def fetch(host, key, start, end):
    url = f"{host}/api/{urllib.parse.quote(key, safe='')}/COOKRCP01/json/{start}/{end}"
    with urllib.request.urlopen(url, timeout=60) as response:
        return response.read().decode("utf-8", errors="replace")


def parse(text):
    try:
        data = json.loads(text)
    except ValueError:
        raise ApiError("자료 형식이 아닌 응답이 왔습니다. 인증키가 맞는지 확인해 주세요.")
    body = data.get("COOKRCP01", data)
    result = body.get("RESULT", {})
    if result.get("CODE") != "INFO-000":
        raise ApiError(f"{result.get('CODE', '코드 없음')} {result.get('MSG', '')}")
    return int(body.get("total_count", 0)), body.get("row", [])


def download(key):
    last_error = "연결 실패"
    for host in HOSTS:
        try:
            total, rows = parse(fetch(host, key, 1, PAGE_SIZE))
        except OSError as error:  # 주소는 키가 들어 있어 출력하지 않는다
            last_error = f"연결 실패 ({type(error).__name__})"
            continue
        print(f"연결 방식: {host.split(':')[0]}  /  전체 레시피 {total}개")
        start = PAGE_SIZE + 1
        while start <= total:
            time.sleep(1)
            _, more = parse(fetch(host, key, start, min(start + PAGE_SIZE - 1, total)))
            if not more:
                break
            rows += more
            start += PAGE_SIZE
        return total, rows
    raise ApiError(last_error)


def contains(text, words, excluded):
    for word in excluded:
        text = text.replace(word, " ")
    return any(word in text for word in words)


def count_by_crop(rows):
    summary = {}
    for crop, (words, excluded) in CROPS.items():
        in_name = [r for r in rows if contains(r.get("RCP_NM") or "", words, excluded)]
        in_parts = [r for r in rows if contains(r.get("RCP_PARTS_DTLS") or "", words, excluded)]
        summary[crop] = {
            "name": len(in_name),
            "ingredient": len(in_parts),
            "examples": [r.get("RCP_NM", "") for r in in_name[:5]],
        }
    return summary


def main():
    key = getpass.getpass("인증키를 붙여넣고 Enter (화면에 보이지 않습니다): ").strip()
    if len(key) < 10:
        print("키가 입력되지 않았습니다. 마우스 오른쪽 단추로 붙여넣고 다시 실행해 주세요.")
        return 1
    try:
        total, rows = download(key)
    except ApiError as error:
        print(f"실패: {error}")
        return 1
    except OSError as error:
        print(f"실패: 받는 중 연결이 끊겼습니다 ({type(error).__name__}). 다시 실행해 주세요.")
        return 1

    summary = count_by_crop(rows)
    OUT_FILE.parent.mkdir(exist_ok=True)
    OUT_FILE.write_text(
        json.dumps(
            {
                "source": "식품의약품안전처 조리식품의 레시피 DB",
                "retrieved_at": datetime.now().isoformat(timespec="seconds"),
                "total_count": total,
                "summary": summary,
                "rows": rows,
            },
            ensure_ascii=False,
            indent=1,
        ),
        encoding="utf-8",
    )
    print(f"받은 레시피: {len(rows)}개\n")
    print("작물 : 요리이름에 있음 / 재료에 있음")
    for crop, item in summary.items():
        print(f"{crop} : {item['name']} / {item['ingredient']}")
    print(f"\n저장: {OUT_FILE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
