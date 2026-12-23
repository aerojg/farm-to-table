# Copyright (c) 2026 aerojg. All rights reserved. See LICENSE.
"""농약등록정보(PSIS) 조회 시험. 인증키는 입력만 받고 저장하지 않는다.

사용: python tools/check_psis.py [작물이름]   (기본값: 상추)
"""
import collections
import getpass
import pathlib
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

PATH = "://psis.rda.go.kr/openApi/service.do"
OUT_DIR = pathlib.Path(__file__).resolve().parent / "out"


def fetch(key, crop):
    query = urllib.parse.urlencode({
        "apiKey": key, "serviceCode": "SVC01", "serviceType": "AA001",
        "cropName": crop, "cropCheck": "Y", "displayCount": 50, "startPoint": 1,
    })
    last = ""
    for scheme in ("https", "http"):
        try:
            with urllib.request.urlopen(f"{scheme}{PATH}?{query}", timeout=60) as res:
                return scheme, res.read()
        except (urllib.error.URLError, OSError) as err:
            # 주소에 인증키가 들어 있으므로 오류 종류만 남긴다.
            last = f"{type(err).__name__} {getattr(err, 'code', '') or getattr(err, 'reason', '')}"
    raise SystemExit(f"접속하지 못했습니다: {last}")


def report(body):
    try:
        root = ET.fromstring(body)
    except ET.ParseError:
        print("XML이 아닌 응답입니다. 저장한 파일을 확인해야 합니다.")
        return
    for el in root.iter():
        if ("error" in el.tag.lower() or el.tag == "totalCount") and (el.text or "").strip():
            print(f"{el.tag}: {el.text.strip()}")
    rows = [el for el in root.iter() if el.find("pestiKorName") is not None]
    print(f"받은 항목: {len(rows)}건")
    pests = collections.Counter((r.findtext("diseaseWeedName") or "").strip() for r in rows)
    for name, count in pests.most_common():
        print(f"  - {name}: {count}건")
    if rows:
        print("첫 항목:")
        for child in rows[0]:
            print(f"  {child.tag} = {(child.text or '').strip()}")


def main():
    crop = sys.argv[1] if len(sys.argv) > 1 else "상추"
    key = getpass.getpass("인증키를 붙여넣고 Enter (화면에 보이지 않습니다): ").strip()
    if len(key) < 10:
        raise SystemExit("인증키가 너무 짧습니다. 다시 실행해 주세요.")
    scheme, body = fetch(key, crop)
    # 응답에 인증키가 섞여 오더라도 파일에 남기지 않는다.
    body = body.replace(key.encode(), b"(KEY)")
    OUT_DIR.mkdir(exist_ok=True)
    out = OUT_DIR / f"psis_{crop}.xml"
    out.write_bytes(body)
    print(f"접속 방식: {scheme}")
    report(body)
    print(f"저장: {out}")


if __name__ == "__main__":
    main()
