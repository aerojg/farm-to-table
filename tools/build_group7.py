# Copyright (c) 2026 aerojg. All rights reserved. See LICENSE.
"""data/kimchi-cabbage.json, radish.json, mustard.json을 만든다. 저장소 맨 위에서: python tools/build_group7.py
약제와 레시피는 tools/out 의 받은 원자료를 고치지 않고 골라 담는다. 영양 수치와 수확 사진은 확인 뒤에 넣는다."""
import json, re

def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def p(text):
    return {"type": "p", "text": text}

def items(*rows):
    return {"type": "list", "items": list(rows)}

psis = load("tools/out/psis_등록정보_3차.json")
rcp = load("tools/out/recipes_raw.json")

def drugs(crop, pattern):
    """품목명 가나다순. 값은 받은 그대로, 같은 값은 한 번만 담는다. 상표명은 담지 않는다."""
    out = {}
    for x in [i for v in psis["작물"][crop].values() for i in v["항목"]]:
        if re.search(pattern, x["diseaseWeedName"]):
            v = [x.get(k) or "" for k in ("dilutUnit", "useSuittime", "useNum", "pestiUse")]
            uses = out.setdefault(x["pestiKorName"], [])
            hit = next((u for u in uses if u["values"] == v), None)
            if not hit:
                hit = {"values": v, "targets": []}
                uses.append(hit)
            if x["diseaseWeedName"] not in hit["targets"]:
                hit["targets"].append(x["diseaseWeedName"])
    return [{"name": n, "uses": out[n]} for n in sorted(out)]

def pest(crop, name, pattern, look, first):
    d = drugs(crop, pattern)
    assert d, (crop, name)
    return {"name": name, "look": look, "first": first, "drugs": d}

def photo(r):
    return (r.get("ATT_FILE_NO_MK") or r.get("ATT_FILE_NO_MAIN") or "").replace("http://", "https://", 1)

def recipes(pick):
    rows = {r["RCP_NM"]: r for r in rcp["rows"] if r["RCP_NM"] in pick}
    return [{"name": n, "photo": photo(rows[n]), "parts": rows[n].get("RCP_PARTS_DTLS", ""),
             "steps": [rows[n][f"MANUAL{i:02d}"].strip() for i in range(1, 21) if rows[n].get(f"MANUAL{i:02d}", "").strip()]}
            for n in pick]

def sections(when, soil, plant, image, care, harvest, eat, pest_note=(), recipe=True):
    return [
        {"title": "① 언제 심나요 (중부지방)", "blocks": [p(t) for t in when]},
        {"title": "② 밭 준비: 심기 전", "blocks": [items(*soil)]},
        {"title": "③ 심기", "blocks": [items(*plant), {"type": "img", "src": image[0], "alt": image[1], "caption": "설명 그림 (AI 작성)"}]},
        {"title": "④ 돌보기 (생육 관리)", "blocks": [p(t) for t in care]},
        {"title": "⑤ 수확", "blocks": [items(*harvest)]},
        {"title": "⑥ 병해충", "blocks": [p(t) for t in pest_note] + [{"type": "pests"}]},
        {"title": "⑦ 먹기", "blocks": [p(t) for t in eat] + ([{"type": "recipes"}] if recipe else [])}]

JEJU = "https://agri.jeju.go.kr/files/board/"
RDA = "https://www.rda.go.kr/middlePopOpenPopNongsaroDBView.do?no="

NS = "https://www.nongsaro.go.kr/portal/ps/psb/psbl/workScheduleDtl.ps?menuId=PS00087&cntntsNo="
BASE = ["물 주기", "거름 주기", "풀 뽑기", "솎아내기", "흙 북돋우기", "날씨 피해", "자란 모습", "그 밖"]
WS = NS
CARE = ["물 주기", "거름 주기", "풀 뽑기", "솎아내기", "날씨 피해", "자란 모습", "그 밖"]
NOTE = []

def img(cid, alt):
    return ("assets/drawings/planting-%s.svg" % cid, alt)

CROPS = {
"kimchi-cabbage": dict(
    name="김장배추", method=("모종", "모종 심기로 시작"), date=("08-25", "09-10"),
    care=["물 주기", "거름 주기", "풀 뽑기", "날씨 피해", "자란 모습", "그 밖"],
    sections=sections(
        ["중부지방: 8월 하순 ~ 9월 상순에 모종을 심습니다.",
         "너무 일찍 심으면 늦더위에, 너무 늦게 심으면 속이 차기 전에 추위에 다칩니다."],
        ["10㎡(약 3평) 밭 갈기 전: 퇴비 10kg, 소석회 1kg",
         "이랑 만들 때(10㎡): 요소 300g, 용성인비 1kg, 염화가리 230g, 붕사 15g",
         "물이 잘 빠지게 이랑을 만듭니다. 배추과를 이어 심은 밭은 피합니다."],
        ["이랑 너비 75cm, 포기 사이 45cm", "본잎 3~5장인 모종을 흐린 날 오후에 심습니다.",
         "모판에 심겨 있던 깊이만큼 심고, 심기 전후에 물을 충분히 줍니다."],
        img("kimchi-cabbage", "김장배추 모종 심는 간격 그림"),
        ["웃거름(10㎡): 심고 15일 뒤 요소 70g / 30일 뒤 요소 80g과 염화가리 70g / 45일 뒤 요소 120g과 염화가리 80g",
         "웃거름은 잎에 닿지 않게 포기 사이에 넣고 흙으로 덮습니다.",
         "물: 흙이 속까지 젖도록 충분히 줍니다. 겉만 적시면 잎이 상할 수 있습니다.",
         "비가 많으면 고랑을 정리해 물이 고이지 않게 합니다."],
        ["심고 약 60일 뒤, 속을 위에서 눌러 1~2cm쯤 들어가면 거둡니다.", "포기 밑동을 칼로 잘라 거둡니다.",
         "영하로 내려가 얼기 전에 거둡니다."],
        ["흔히 먹는 법: 김장김치, 겉절이, 배추된장국", "주요 영양소: 확인 중", "보관: 신문지에 싸서 얼지 않는 서늘한 곳에 둡니다."],
        pest_note=["김장배추의 등록 약제는 '배추'에 등록된 것입니다."]),
    pests=[
        ("배추좀나방", "배추좀나방", "작은 애벌레가 잎 뒤를 갉아 흰 얇은 막이나 구멍이 생깁니다.", "모종 때부터 잎 뒤를 살펴 애벌레를 잡습니다. 망을 씌웁니다."),
        ("파밤나방", "파밤나방", "애벌레가 잎을 크게 갉아 먹고 속으로 들어갑니다.", "알 덩어리와 어린 애벌레가 붙은 잎을 따 버립니다."),
        ("배추흰나비", "배추흰나비", "푸른 애벌레가 잎에 큰 구멍을 냅니다.", "보이는 대로 애벌레를 잡고 망을 씌웁니다."),
        ("벼룩잎벌레", "벼룩잎벌레", "어린 잎에 작은 구멍이 많이 뚫립니다.", "심은 직후부터 망을 씌웁니다."),
        ("진딧물", "진딧물", "잎 뒤에 작은 벌레가 모이고 잎이 오그라듭니다.", "일찍 찾아 벌레가 많은 잎을 치웁니다."),
        ("무름병", "^무름병$", "밑동이 물러 썩고 나쁜 냄새가 납니다.", "병든 포기를 뽑아 치우고 물이 잘 빠지게 합니다."),
        ("뿌리혹병", "^뿌리혹병$", "뿌리에 혹이 생기고 낮에 잎이 시듭니다.", "배추과를 2~3년 쉬어 심고 석회를 넣습니다."),
        ("노균병", "^노균병$", "잎에 모난 누런 얼룩이 생깁니다.", "아랫잎의 병든 곳을 치우고 바람이 통하게 합니다.")],
    pick=["통배추 겉절이", "배추겉절이", "배추된장국"],
    sources=[["심는 때 (농촌진흥청 이달의 농업기술)", "https://www.rda.go.kr/middlePopOpenPopNongsaroDBView.do?no=1427"],
             ["텃밭 거름·웃거름·수확 (농촌진흥청)", "https://www.rda.go.kr/webzine/2021/08/sub4-2.html"],
             ["이랑 너비·포기 사이 (농사로)", WS + "30618"]]),
"radish": dict(
    name="무", method=("씨앗", "씨앗 뿌리기로 시작"), date=("08-10", "08-25"),
    care=CARE,
    sections=sections(
        ["가을 김장무: 8월 중순 무렵에 씨를 뿌립니다.",
         "가을재배 씨 뿌리는 때는 7월 하순 ~ 9월 상순입니다."],
        ["10㎡(약 3평)에 퇴비 10kg, 석회 1kg, 붕사 15g을 넣고 갑니다.",
         "밑거름 성분량(10㎡): 질소 100g, 인산 59g, 칼리 77g (비료 무게가 아니라 성분 무게)",
         "돌과 흙덩이를 골라내고 깊게 갈면 뿌리가 곧게 자랍니다."],
        ["이랑 사이 60~70cm, 포기 사이 25~30cm", "한 곳에 씨 3~4알을 뿌립니다.", "씨 뿌린 직후 물을 줍니다."],
        img("radish", "무 씨 뿌리는 간격과 솎기 그림"),
        ["솎기: 본잎 3~4장 때와 6~7장 때 두 번 솎아, 튼튼한 1포기를 남깁니다.",
         "웃거름(10㎡): 씨 뿌리고 20일 뒤 요소 190g과 염화가리 70g, 그 15일 뒤 같은 양을 한 번 더",
         "물: 흙이 마르면 줍니다. 너무 젖으면 뿌리가 갈라집니다."],
        ["바깥 잎이 아래로 처지면 거둡니다.", "아침이나 저녁에 뽑고, 얼기 전에 거둡니다."],
        ["흔히 먹는 법: 깍두기, 무생채, 뭇국", "주요 영양소: 확인 중", "보관: 잎을 자르고 얼지 않는 서늘한 곳에 둡니다."]),
    pests=[
        ("벼룩잎벌레", "벼룩잎벌레", "어린 잎에 작은 구멍이 많이 뚫립니다.", "싹이 날 때부터 망을 씌웁니다."),
        ("배추좀나방", "배추좀나방", "작은 애벌레가 잎 뒤를 갉아 구멍이 생깁니다.", "잎 뒤를 살펴 애벌레를 잡습니다."),
        ("파밤나방", "파밤나방", "애벌레가 잎을 크게 갉아 먹습니다.", "알 덩어리와 어린 애벌레가 붙은 잎을 따 버립니다."),
        ("진딧물", "진딧물", "잎 뒤에 작은 벌레가 모이고 잎이 오그라듭니다.", "일찍 찾아 벌레가 많은 잎을 치웁니다."),
        ("검은무늬병", "^검은무늬병$", "잎에 둥근 검은 갈색 무늬가 생깁니다.", "병든 잎을 치우고 바람이 통하게 합니다."),
        ("무름병", "^무름병$", "뿌리와 밑동이 물러 썩고 냄새가 납니다.", "돌려짓기를 하고 물이 잘 빠지게 합니다."),
        ("노균병", "^노균병$", "잎에 누런 얼룩이 생깁니다.", "병든 잎을 치우고 바람이 통하게 합니다.")],
    pick=["소고기 무국", "무말랭이김치", "시래기닭조림"],
    sources=[["씨 뿌리는 때·간격·솎기·거름 (농사로)", WS + "30614"],
             ["웃거름·수확 (농사로 영상)", "https://www.nongsaro.go.kr/portal/ps/psb/psby/vodPlay.ps?mvpNo=330"]]),
"mustard": dict(
    name="갓", method=("씨앗", "씨앗 뿌리기로 시작"), date=("08-25", "09-10"),
    care=CARE,
    sections=sections(
        ["가을재배: 8월 하순 ~ 9월 상순에 씨를 뿌립니다."],
        ["10㎡(약 3평)에 퇴비 20kg, 붕사 10g을 넣고 갑니다.",
         "밑거름 성분량(10㎡): 질소 120g, 인산 80g, 칼리 120g (비료 무게가 아니라 성분 무게)"],
        ["너비 120cm 이랑에 30cm 간격으로 4줄, 줄뿌림을 합니다.", "씨 뿌린 직후 물을 줍니다."],
        img("mustard", "갓 줄뿌림 간격 그림"),
        ["솎기: 본잎 1~2장 때 시작해 6~7장 때까지 2~3번 솎아, 포기 사이를 10cm쯤으로 합니다.",
         "웃거름 성분량(10㎡): 질소 50g (요소로 약 110g)",
         "물: 가물 때 줍니다."],
        ["씨 뿌리고 40~50일 자라면 거둡니다.", "꽃대가 올라오기 전에, 아침에 거둡니다."],
        ["흔히 먹는 법: 갓김치, 김장 양념 속", "주요 영양소: 확인 중", "보관: 씻지 않고 봉지에 담아 냉장고에 둡니다."],
        recipe=False),
    pests=[
        ("배추좀나방", "배추좀나방", "작은 애벌레가 잎 뒤를 갉아 구멍이 생깁니다.", "잎 뒤를 살펴 애벌레를 잡습니다. 망을 씌웁니다."),
        ("파밤나방", "파밤나방", "애벌레가 잎을 크게 갉아 먹습니다.", "알 덩어리와 어린 애벌레가 붙은 잎을 따 버립니다."),
        ("벼룩잎벌레", "벼룩잎벌레", "어린 잎에 작은 구멍이 많이 뚫립니다.", "싹이 날 때부터 망을 씌웁니다."),
        ("진딧물", "진딧물", "잎 뒤에 작은 벌레가 모이고 잎이 오그라듭니다.", "일찍 찾아 벌레가 많은 잎을 치웁니다."),
        ("무름병", "^무름병$", "밑동이 물러 썩고 냄새가 납니다.", "물이 잘 빠지게 하고 병든 포기를 치웁니다."),
        ("뿌리혹병", "^뿌리혹병$", "뿌리에 혹이 생기고 낮에 잎이 시듭니다.", "배추과를 이어 심지 않습니다."),
        ("검은무늬병", "^검은무늬병$", "잎에 둥근 검은 갈색 무늬가 생깁니다.", "병든 잎을 치우고 바람이 통하게 합니다.")],
    pick=[],
    sources=[["씨 뿌리는 때·간격·솎기·거름 (농사로)", WS + "30595"],
             ["수확 (농사로 영상)", "https://www.nongsaro.go.kr/portal/ps/psb/psby/vodPlay.ps?mvpNo=698&menuId=PS65512"]])}

for cid, c in CROPS.items():
    crop = c["name"]
    key, label = c["method"]
    data = {"id": cid, "name": crop, "checked": "2026-12-30",
            "timing": [{"region": "중부", "method": key, "task": "plant", "start": c["date"][0], "end": c["date"][1]}],
            "careItems": c["care"], "methods": [{"key": key, "label": label}],
            "sections": c["sections"], "pests": [pest(crop, *x) for x in c["pests"]],
            "drugSource": {"name": psis["출처"], "date": psis["받은날"]},
            "recipes": recipes(c["pick"]), "recipeSource": rcp["source"], "sources": c["sources"]}
    with open(f"data/{cid}.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(crop, ", ".join(f'{x["name"]} {len(x["drugs"])}' for x in data["pests"]), "/ 레시피", len(data["recipes"]))
