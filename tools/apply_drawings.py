# Copyright (c) 2026 aerojg. All rights reserved. See LICENSE.
# 새 심기 그림을 작물 자료의 "③ 심기"에 붙인다. 다시 실행해도 결과가 같다.
import json

SPEC = {
    "green-onion": {
        "checked": "2026-12-30",
        "alt": "대파 모종 심기, 골과 이랑, 북주기 그림",
        "items": ["골은 15cm쯤 깊이로 팝니다. (일반 정보 · 확인 필요)"],
        "after": "골을 팝니다.",
        "sources": [["일반 정보: 대파 골 깊이 (심플레이)", "https://shimplay.com/crops/green-onion"],
                    ["일반 정보: 대파 골 깊이 (경험담 블로그)", "https://green.hspapa.kr/479"]],
    },
}

SEEDLING = ["모종 심는 깊이 (농사로)", "https://www.nongsaro.go.kr/portal/ps/psb/psby/vodPlay.ps?mvpNo=1806"]
BED = ["두둑과 고랑, 텃밭 공통 (인천시 농업기술센터)", "https://www.incheon.go.kr/agro/AGRO021205"]
for cid, name, has_seedling in [("carrot", "당근", False), ("chard", "근대", True), ("chicory", "치커리", True),
                                ("chive", "부추", True), ("crown-daisy", "쑥갓", True), ("pea", "완두콩", False), ("kale", "케일", True)]:
    SPEC[cid] = {"checked": "2026-12-30", "alt": name + " 심기, 두둑과 고랑, 밭 전체 그림", "items": [], "after": "",
                 "sources": [BED] + ([SEEDLING] if has_seedling else [])}
SPEC["carrot"]["sources"].append(["두둑 폭, 당근 (농촌진흥청)", "https://rda.go.kr/webzine/2021/10/sub4-2.html"])

SPEC["garlic"] = {"checked": "2026-12-30", "alt": "씨마늘 심기, 두둑과 고랑, 밭 전체 그림", "after": "줄 사이",
                  "items": ["골을 6~7cm 깊이로 파고 심습니다."],
                  "sources": [BED, ["마늘 심는 깊이 (농촌진흥청)", "https://www.rda.go.kr/webzine/2020/10/sub4-2.html"]]}
SPEC["onion"] = {"checked": "2026-12-30", "alt": "양파 모종 심기, 두둑과 고랑, 밭 전체 그림", "after": "줄 사이",
                 "items": ["3cm쯤 깊이로 곧게 세워 심습니다."],
                 "sources": [BED, ["양파 심는 깊이 (농촌진흥청)", "https://www.rda.go.kr/middlePopOpenPopNongsaroDBView.do?no=1053"]]}
SPEC["scallion"] = {"checked": "2026-12-30", "alt": "씨쪽파 심기, 두둑과 고랑, 밭 전체 그림", "after": "", "items": [], "sources": [BED]}
SPEC["potato"] = {"checked": "2026-12-30", "alt": "감자 자르기와 심기, 두둑과 고랑, 밭 전체 그림", "after": "이랑 간격",
                  "items": ["자른 면이 아래로 가게 심습니다."],
                  "sources": [["감자 심기 (농촌진흥청)", "https://www.rda.go.kr/webzine/2021/03/sub4-2.html"]]}

for cid, name, items, after, sources in [
        ("kimchi-cabbage", "김장배추", [], "", [BED]),
        ("radish", "무", ["씨 위에 흙을 2cm쯤 덮습니다."], "한 곳에 씨", [BED, ["씨 뿌리는 깊이 (인천시 농업기술센터)", "https://www.incheon.go.kr/agro/AGRO021207"]]),
        ("mustard", "갓", [], "", [BED]),
        ("lettuce", "상추", [], "", [BED])]:
    SPEC[cid] = {"checked": "2026-12-30", "alt": name + " 심기, 두둑과 고랑, 밭 전체 그림", "items": items, "after": after, "sources": sources}

for cid, name, items, after in [
        ("pepper", "고추", [], ""),
        ("tomato", "토마토", ["두둑 너비는 40~50cm로 합니다."], "포기 사이"),
        ("eggplant", "가지", [], ""),
        ("cucumber", "오이", ["이랑 간격 160~200cm에 두 줄로 심습니다."], "포기 사이")]:
    SPEC[cid] = {"checked": "2026-12-30", "alt": name + " 심기, 두둑과 고랑, 밭 전체 그림", "items": items, "after": after,
                 "sources": [BED] if cid == "eggplant" else []}

for cid, name in [("corn", "옥수수"), ("ginger", "생강"), ("kidney-bean", "강낭콩"), ("sweet-potato", "고구마")]:
    SPEC[cid] = {"checked": "2026-12-30", "alt": name + " 심기, 두둑과 고랑, 밭 전체 그림", "items": [], "after": "",
                 "sources": [BED] if cid in ("corn", "ginger") else []}

for cid, name in [("seoritae", "서리태"), ("sesame", "참깨"), ("perilla", "들깨"), ("perilla-leaf", "들깻잎")]:
    SPEC[cid] = {"checked": "2026-12-30", "alt": name + " 심기, 두둑과 고랑, 밭 전체 그림", "items": [], "after": "",
                 "sources": [] if cid == "sesame" else [BED]}

for cid, name in [("pumpkin", "호박"), ("watermelon", "수박"), ("oriental-melon", "참외")]:
    SPEC[cid] = {"checked": "2026-12-30", "alt": name + " 심기, 두둑, 밭 전체, 덩굴 키우기 그림", "items": [], "after": "", "sources": [BED]}

SPEC["pumpkin"].update(items=["애호박 덩굴을 뻗게 키울 때 이랑 폭은 180~210cm입니다."], after="애호박:")

for cid, spec in SPEC.items():
    path = "data/%s.json" % cid
    raw = open(path, encoding="utf-8").read()
    d = json.loads(raw)
    sec = [s for s in d["sections"] if s["title"].startswith("③")][0]
    src = "assets/drawings/planting-%s.svg" % cid
    for blk in sec["blocks"]:
        if blk["type"] == "list":
            for new in spec["items"]:
                if new not in blk["items"]:
                    at = next(i for i, t in enumerate(blk["items"]) if spec["after"] in t) + 1
                    blk["items"].insert(at, new)
    for blk in sec["blocks"]:
        if blk.get("src") == src:
            blk["alt"] = spec["alt"]
    if not any(b.get("src") == src for b in sec["blocks"]):
        sec["blocks"].append({"type": "img", "src": src, "alt": spec["alt"], "caption": "설명 그림 (AI 작성)"})
    have = [u for _, u in d["sources"]]
    d["sources"] += [s for s in spec["sources"] if s[1] not in have]
    d["checked"] = spec["checked"]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(d, ensure_ascii=False, indent=1) + ("\n" if raw.endswith("\n") else ""))
