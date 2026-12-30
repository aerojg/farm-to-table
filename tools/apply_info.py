"""'확인 중'이던 재배 정보 3곳을 data/*.json 에 넣는다. build_*.py 를 다시 돌리면 apply_storage.py 다음에 실행한다."""
import json

# id: (바꿀 문구, 새 문구, 더할 출처)
T = {
    "chicory": ("중부지방 텃밭의 씨 뿌리는 때: 확인 중",
        "씨 뿌리는 때(봄): 2~3월에 씨를 뿌려 모를 기르고, 본잎 3~5장일 때 4월에 심습니다. (농사로 자료)", []),
    "crown-daisy": ("모종 심는 간격: 확인 중",
        "모종 심는 간격: 포기 사이 20~25cm (농사로의 씨 뿌리기 기준)", []),
    "potato": ("석회는 필요한지 확인 중",
        "석회는 넣지 않는 것이 좋습니다. 더뎅이병이 늘 수 있습니다. (국립식량과학원 연구)",
        [["석회와 더뎅이병 (국립식량과학원 연구 논문)", "https://koreascience.kr/article/JAKO201228448584537.pdf"]]),
}

def swap(o, old, new):
    """o 안의 문자열 old 를 new 로 바꾸고 바꾼 수를 돌려준다."""
    n = 0
    for k, v in (o.items() if isinstance(o, dict) else enumerate(o)):
        if v == old:
            o[k] = new
            n += 1
        elif isinstance(v, (dict, list)):
            n += swap(v, old, new)
    return n

for cid, (old, new, sources) in T.items():
    path = f"data/{cid}.json"
    raw = open(path, encoding="utf-8").read()
    d = json.loads(raw)
    if not swap(d["sections"], old, new):
        assert new in json.dumps(d, ensure_ascii=False), cid
    d["checked"] = "2026-12-30"
    for src in sources:
        if src not in d["sources"]:
            d["sources"].append(src)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(d, ensure_ascii=False, indent=1) + ("\n" if raw.endswith("\n") else ""))
