# Copyright (c) 2026 aerojg. All rights reserved. See LICENSE.
"""data/scallion.json, garlic.json, onion.json을 만든다. 저장소 맨 위에서: python tools/build_group8.py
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
"scallion": dict(
    name="쪽파", method=("씨쪽파", "씨쪽파로 시작"), date=("08-15", "09-05"),
    care=["물 주기", "거름 주기", "풀 뽑기", "흙 북돋우기", "날씨 피해", "자란 모습", "그 밖"],
    sections=sections(
        ["김장용: 8월 중순 ~ 9월 상순에 씨쪽파를 심습니다.",
         "너무 일찍 심으면 알이 커지고 뻣뻣해지며, 늦으면 거두는 양이 적어집니다."],
        ["10㎡(약 3평)에 퇴비 15kg, 석회 2kg을 심기 2주 전에 넣습니다.",
         "심기 1주 전(10㎡): 요소 110g, 용성인비 500g, 염화가리 250g",
         "파 종류를 심었던 밭은 1~2년 쉬었다가 심습니다."],
        ["알이 단단하고 썩지 않은 씨쪽파를 고릅니다. 큰 것은 1개씩, 작은 것은 1~3개씩 나눕니다.",
         "간격 15×15cm ~ 20×10cm, 한 곳에 2~3개씩",
         "씨쪽파 윗부분에 흙이 2.5cm쯤 덮이게, 넘어지지 않게 심습니다."],
        img("scallion", "씨쪽파 심는 간격과 깊이 그림"),
        ["웃거름(10㎡): 8월 하순 요소 100g, 9월 중순과 9월 하순에 80g씩. 겨울을 넘겨 거둘 것은 3월 상순에 80g을 더 줍니다.",
         "흙 북돋우기: 흰 부분이 길어지도록 흙을 덮어 줍니다.",
         "물: 가물면 줍니다. 너무 습하면 병과 벌레가 많아집니다."],
        ["10월 ~ 11월에 거둡니다.", "한 번에 다 뽑지 않고 3~4번에 나누어 거둘 수 있습니다."],
        ["흔히 먹는 법: 파김치, 파전, 양념", "주요 영양소: 철분, 비타민 A·C", "보관: 씻지 않고 신문지에 싸서 냉장고에 둡니다."],
        recipe=False),
    pests=[
        ("고자리파리", "고자리파리", "구더기가 알뿌리를 파먹어 잎이 노랗게 시듭니다.", "덜 썩은 거름을 쓰지 않고 시든 포기를 뽑아 치웁니다."),
        ("파밤나방", "파밤나방", "애벌레가 잎 속에 들어가 갉아 먹습니다.", "알 덩어리와 벌레 든 잎을 따 버립니다."),
        ("파총채벌레", "파총채벌레", "잎에 흰 잔점이 생깁니다.", "마르지 않게 물을 주고 풀을 뽑습니다."),
        ("뿌리응애", "뿌리응애", "뿌리가 상해 자람이 나빠집니다.", "같은 밭에 이어 심지 않습니다."),
        ("노균병", "^노균병$", "잎에 누런 긴 얼룩이 생깁니다.", "거름을 지나치게 주지 않고 바람이 통하게 합니다."),
        ("녹병", "^녹병$", "잎에 주황색 작은 돌기가 생깁니다.", "병든 잎을 치웁니다."),
        ("잿빛곰팡이병", "^잿빛곰팡이병$", "잎에 흰 반점이 생기고 끝이 마릅니다.", "물이 잘 빠지게 하고 병든 잎을 치웁니다.")],
    pick=[],
    sources=[["심는 때·간격·깊이·거름 (농촌진흥청 이달의 농업기술)", "https://www.rda.go.kr/middlePopOpenPopNongsaroDBView.do?no=2094"],
             ["수확·석회 (농사로)", WS + "30639"]]),
"garlic": dict(
    name="마늘", method=("씨마늘", "씨마늘로 시작"), date=("10-11", "10-31"),
    care=["물 주기", "거름 주기", "풀 뽑기", "짚·비닐 덮기", "마늘종 뽑기", "날씨 피해", "자란 모습", "그 밖"],
    sections=sections(
        ["중부지방: 10월 중순 ~ 하순에 씨마늘을 심습니다. 다음 해에 거둡니다."],
        ["10㎡(약 3평)에 퇴비 12kg, 석회 2kg을 넣고 갑니다.",
         "밑거름(10㎡): 요소 200g, 용과린 390g, 황산가리 140g"],
        ["병이 없고 단단한 쪽을 씨마늘로 씁니다.", "줄 사이 15~20cm, 포기 사이 10~12cm", "뾰족한 쪽이 위로 가게 심습니다."],
        img("garlic", "씨마늘 심는 간격 그림"),
        ["짚 덮기: 11월 중하순에 짚이나 비닐을 덮어 겨울을 납니다.",
         "웃거름(10㎡): 봄에 두 번, 한 번에 요소 170g과 황산가리 130g",
         "마늘종: 나오는 대로 뽑습니다.",
         "물: 봄에 가물면 줍니다. 알이 굵어질 때 특히 중요합니다."],
        ["잎과 줄기가 절반에서 3분의 2쯤 누렇게 되면 거둡니다.", "장마 전에 거두어 잘 말립니다."],
        ["흔히 먹는 법: 양념, 마늘장아찌, 구이", "주요 영양소: 확인 중", "보관: 말려서 바람이 통하는 서늘한 곳에 둡니다."]),
    pests=[
        ("고자리파리", "고자리파리", "구더기가 알뿌리를 파먹어 잎이 노랗게 시듭니다.", "흙이나 짚을 덮고 시든 포기를 뽑아 치웁니다."),
        ("뿌리응애", "뿌리응애", "뿌리가 상해 자람이 나빠집니다.", "같은 밭에 이어 심지 않고 깨끗한 씨마늘을 씁니다."),
        ("파총채벌레", "파총채벌레", "잎에 흰 잔점이 생깁니다.", "마르지 않게 물을 주고 풀을 뽑습니다."),
        ("잎마름병", "^잎마름병$", "잎에 긴 얼룩이 생기고 끝부터 마릅니다.", "병든 잎을 치우고 거름을 지나치게 주지 않습니다."),
        ("흑색썩음균핵병", "^흑색썩음균핵병$", "밑동이 썩고 검은 알갱이가 생깁니다.", "병든 포기를 흙째 치우고 2~3년 다른 작물을 심습니다."),
        ("녹병", "^녹병$", "잎에 주황색 작은 돌기가 생깁니다.", "병든 잎을 치웁니다."),
        ("무름병", "^무름병$", "밑동이 물러 썩고 냄새가 납니다.", "물이 잘 빠지게 하고 병든 포기를 뽑습니다.")],
    pick=["흑마늘견과류조림", "대하마늘볶음밥", "마늘 불고기 덮밥"],
    sources=[["심는 때·간격·거름·수확 (농사로)", WS + "30611"]]),
"onion": dict(
    name="양파", method=("모종", "모종 심기로 시작"), date=("10-15", "11-15"),
    care=["물 주기", "거름 주기", "풀 뽑기", "짚·비닐 덮기", "날씨 피해", "자란 모습", "그 밖"],
    sections=sections(
        ["10월 중순 ~ 11월 중순에 모종을 심습니다. 다음 해에 거둡니다."],
        ["10㎡(약 3평)에 퇴비 20kg, 석회 2kg을 넣고 갑니다.",
         "밑거름 성분량(10㎡): 질소 80g, 인산 77g, 칼리 58g (비료 무게가 아니라 성분 무게)"],
        ["잎이 4장쯤이고 밑동 굵기가 6~7.5mm인 모종을 고릅니다. 너무 큰 모종은 꽃대가 오르기 쉽습니다.",
         "줄 사이 15~20cm, 포기 사이 10~15cm", "심은 뒤 물을 줍니다."],
        img("onion", "양파 모종 심는 간격 그림"),
        ["웃거름 성분량(10㎡): 봄에 두 번, 한 번에 질소 80g과 칼리 48g",
         "겨울: 짚이나 비닐을 덮고 물길을 정리합니다.",
         "물: 4~5월 알이 굵어질 때 7~10일 간격으로 충분히 줍니다."],
        ["바로 먹을 것은 잎이 70~80% 쓰러졌을 때 거둡니다.", "오래 둘 것은 모두 쓰러진 뒤 거둡니다.", "맑은 날 뽑아 1~2일 말립니다."],
        ["흔히 먹는 법: 볶음, 장아찌, 국물 재료", "주요 영양소: 확인 중", "보관: 말려서 망에 담아 바람이 통하는 곳에 겁니다."]),
    pests=[
        ("고자리파리", "고자리파리", "구더기가 알뿌리를 파먹어 잎이 노랗게 시듭니다.", "덜 썩은 거름을 쓰지 않고 시든 포기를 뽑아 치웁니다."),
        ("파총채벌레", "파총채벌레", "잎에 흰 잔점이 생깁니다.", "마르지 않게 물을 주고 풀을 뽑습니다."),
        ("노균병", "^노균병$", "잎에 누런 긴 얼룩이 생기고 잎이 구부러집니다.", "병든 포기를 뽑아 치우고 물이 잘 빠지게 합니다."),
        ("흑색썩음균핵병", "^흑색썩음균핵병$", "밑동이 썩고 검은 알갱이가 생깁니다.", "병든 포기를 흙째 치우고 2~3년 다른 작물을 심습니다."),
        ("잿빛곰팡이병", "^잿빛곰팡이병$", "잎에 흰 반점이 생기고 끝이 마릅니다.", "바람이 통하게 하고 병든 잎을 치웁니다."),
        ("잎마름병", "^잎마름병$", "잎에 긴 얼룩이 생기고 말라 갑니다.", "병든 잎을 치우고 거름을 지나치게 주지 않습니다.")],
    pick=["양파홍초절임", "양파토마토스튜", "비트양파김치"],
    sources=[["심는 때·모종·간격·거름·수확 (농사로)", WS + "30633"]])}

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
