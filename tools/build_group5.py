# Copyright (c) 2026 aerojg. All rights reserved. See LICENSE.
"""data/sweet-potato.json, watermelon.json, oriental-melon.json을 만든다. 저장소 맨 위에서: python tools/build_group5.py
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
VINE = ["물 주기", "거름 주기", "풀 뽑기", "덩굴 정리", "꽃가루 묻히기", "바닥 덮기", "날씨 피해", "자란 모습", "그 밖"]
HOLE = {"type": "img", "src": "assets/drawings/planting-hole.svg", "alt": "수박·참외 심을 자리 구덩이 그림", "caption": "설명 그림 (AI 작성)"}

CROPS = {
"sweet-potato": dict(
    name="고구마", method=("모종", "모종(순)으로 시작"), date=("05-11", "05-31"),
    care=["물 주기", "거름 주기", "풀 뽑기", "바닥 덮기", "날씨 피해", "자란 모습", "그 밖"],
    sections=sections(
        ["중부지방: 5월 중순 ~ 하순에 순(모종)을 심습니다. 서리 걱정이 없고 땅이 따뜻해진 뒤입니다.",
         "늦게 심어도 6월 말까지는 심습니다."],
        ["10㎡(약 3평)에 퇴비 10kg을 넣고 갑니다.",
         "밑거름 성분량(10㎡): 질소 55g, 인산 63g, 칼리 156g (비료 무게가 아니라 성분 무게). 고구마 전용 비료를 써도 됩니다.",
         "거름, 특히 질소가 많으면 덩굴만 무성해지기 쉽습니다.",
         "두둑을 30cm쯤 높입니다. 잘 마르는 모래밭은 조금 낮게 합니다."],
        ["줄 사이 70~75cm, 포기 사이 20~25cm",
         "순은 마디가 6~8개인 25~30cm짜리가 알맞습니다.",
         "땅속 2~3cm에 눕혀 얕게 심습니다. 마른 밭은 조금 깊게 심습니다.",
         "맨 끝 새순은 흙에 묻지 않고, 잎이 떨어지지 않게 합니다."],
        ("assets/drawings/planting-sweet-potato.svg", "고구마 순 눕혀 심기와 간격 그림"),
        ["물: 심은 뒤 뿌리가 내리도록 충분히 줍니다. 가뭄이 이어지면 일주일에 1번쯤 오후 늦게 줍니다.",
         "풀 뽑기: 덩굴이 우거지기 전에 김을 맵니다.",
         "덩굴이 무성해도 헤집거나 뒤집지 않습니다.",
         "비가 많을 때는 물길을 냅니다."],
        ["심고 120일쯤 캡니다. 밤고구마는 110일, 호박·물고구마는 130~140일쯤입니다.",
         "서리가 오기 전에 상처가 나지 않게 캡니다.",
         "캔 뒤 30~33℃의 습한 곳에 4일쯤 두면 상처가 아물어 오래 갑니다."],
        ["흔히 먹는 법: 찜, 군고구마, 줄기 나물", "주요 영양소: 확인 중",
         "보관: 12~15℃에 둡니다. 냉장고에 넣으면 상하기 쉽습니다."]),
    pests=[
        ("덩굴쪼김병", "^덩굴쪼김병$", "잎이 누렇게 되고 땅 가까운 줄기가 갈라집니다.", "병 없는 순을 심고, 병든 포기는 뽑아 버립니다."),
        ("흰비단병", "^흰비단병$", "땅 가까운 줄기와 고구마에 흰 실 같은 곰팡이가 낍니다.", "병든 포기는 뽑고 이어 심지 않습니다."),
        ("고구마뿔나방", "고구마뿔나방", "애벌레가 잎을 접고 그 속에서 갉아 먹습니다.", "접힌 잎을 따 버립니다."),
        ("담배거세미나방", "담배거세미나방", "애벌레가 잎을 크게 갉아 먹습니다.", "알 덩어리와 어린 애벌레가 붙은 잎을 따 버립니다."),
        ("굼벵이 (큰검정풍뎅이)", "큰검정풍뎅이", "땅속 애벌레가 고구마를 파먹어 홈이 생깁니다.", "덜 썩은 퇴비를 쓰지 않습니다."),
        ("섬서구메뚜기", "섬서구메뚜기", "메뚜기가 잎에 구멍을 냅니다.", "밭 둘레의 풀을 벱니다."),
        ("진딧물", "진딧물", "새순과 잎 뒷면에 떼 지어 붙어 즙을 빱니다.", "자주 살펴 일찍 찾습니다.")],
    pick=["고구마라떼", "고구마 경단", "고구마순들깨나물"],
    sources=[["심는 때·간격·거름·수확·보관 (농사로)", NS + "30701"],
             ["순 고르기와 심는 방법 (농촌진흥청)", RDA + "1024"],
             ["물 주기와 풀 뽑기 (농촌진흥청)", RDA + "1414"]]),
"watermelon": dict(
    name="수박", method=("모종", "모종으로 시작"), date=("05-01", "05-25"), care=VINE,
    sections=sections(
        ["중부지방: 5월 상순 ~ 하순에 모종을 심습니다. 늦서리가 지난 뒤에 합니다.",
         "덩굴쪼김병을 막으려면 접붙인(접목) 모종이 좋습니다."],
        ["10㎡(약 3평)에 퇴비 15kg, 석회 2kg을 넣고 갑니다.",
         "밑거름 성분량(10㎡): 질소 80g, 인산 59g, 칼리 64g (비료 무게가 아니라 성분 무게)",
         "물이 잘 빠지는 깊은 밭이 좋습니다. 이어짓기를 하지 않습니다."],
        ["덩굴 3개를 키울 때 포기 사이 40~45cm", "덩굴이 뻗을 폭을 2.2m 이상 비워 둡니다.", "모종은 얕게 심습니다."],
        ("assets/drawings/planting-watermelon.svg", "수박 심는 간격과 덩굴 3개 키우기 그림"),
        ["덩굴 정리: 원줄기를 4~6마디에서 자르고, 튼튼한 아들덩굴 3개만 키웁니다.",
         "열매: 11~20마디쯤의 2~3번째 암꽃에 답니다. 한 포기에 1개만 남깁니다.",
         "꽃가루 묻히기: 꽃이 핀 날 오전에 수꽃 가루를 암꽃에 묻히고 날짜를 적어 둡니다.",
         "웃거름: 10㎡에 질소 40g씩 3번, 칼리 64g은 2번째에 함께 줍니다(성분 무게).",
         "물: 흙이 갑자기 마르거나 젖지 않게 합니다. 열매가 터지기 쉽습니다.",
         "열매가 뜨거운 햇볕에 데지 않게 가려 줍니다."],
        ["꽃가루를 묻힌 뒤 40~45일(작은 품종 33~37일)에 땁니다.",
         "열매 달린 마디의 덩굴손이 마르고, 줄무늬가 또렷하며, 두드리면 통통 소리가 납니다."],
        ["흔히 먹는 법: 생과, 화채, 속껍질 볶음", "주요 영양소: 확인 중", "보관: 3~10℃에 둡니다."]),
    pests=[
        ("덩굴마름병", "^덩굴마름병$", "땅 가까운 줄기에 얼룩이 생기고 갈색 진이 나옵니다.", "얕게 심고 물이 잘 빠지게 합니다."),
        ("탄저병", "^탄저병$", "잎과 열매에 둥근 갈색 얼룩이 생깁니다.", "병든 잎과 열매를 치우고 바닥을 덮어 흙이 튀지 않게 합니다."),
        ("흰가루병", "^흰가루병$", "잎에 밀가루를 뿌린 듯 흰 가루가 생깁니다.", "덩굴을 겹치지 않게 펴 줍니다."),
        ("덩굴쪼김병", "^덩굴쪼김병$", "처음에는 낮에만 시들다가 아침저녁에도 시듭니다.", "접목 모종을 심고 이어짓기를 하지 않습니다."),
        ("진딧물", "진딧물", "잎 뒷면과 새순에 떼 지어 붙어 즙을 빱니다.", "자주 살펴 일찍 찾습니다."),
        ("점박이응애", "점박이응애", "잎 뒷면에 붙어 즙을 빨아 잎에 작은 흰 점이 생깁니다.", "잎 뒷면을 자주 살핍니다."),
        ("과실파리", "과실파리", "열매에 알을 낳아 애벌레가 속을 파먹고 썩게 합니다.", "상한 열매는 바로 따서 밭 밖에 버립니다.")],
    pick=["수박 화채", "수박껍질풋고추볶음"],
    sources=[["심는 때·거름·수확 뒤 온도 (농사로)", NS + "30627"],
             ["덩굴 정리·착과·수확 (제주 농업기술원)", JEJU + "%EA%B3%BC%EC%B1%84%EB%A5%98(%EC%88%98%EB%B0%95).pdf"]]),
"oriental-melon": dict(
    name="참외", method=("모종", "모종으로 시작"), date=("05-21", "06-05"), care=VINE,
    sections=sections(
        ["맨밭: 5월 하순 ~ 6월 상순에 모종을 심습니다. 서리가 끝나고 땅이 따뜻해진 뒤입니다.",
         "비닐과 작은 터널로 덮어 키우면 4월 중순 ~ 하순에도 심습니다."],
        ["10㎡(약 3평)에 퇴비 20kg, 석회 1.2kg을 넣고 갑니다.",
         "밑거름 성분량(10㎡): 질소 130g, 인산 77g, 칼리 83g (비료 무게가 아니라 성분 무게)",
         "햇볕이 잘 들고 물이 잘 빠지는 밭이 좋습니다."],
        ["덩굴이 뻗을 폭 2m쯤, 포기 사이 40cm 이상", "흐리지 않은 따뜻한 날 오전에 심습니다.",
         "얕게 심습니다. 깊게 심으면 덩굴마름병이 잘 생깁니다."],
        ("assets/drawings/planting-oriental-melon.svg", "참외 순지르기와 열매 달리는 자리 그림"),
        ["원줄기 순지르기: 본잎 4~6장 때 끝을 자릅니다.",
         "아들덩굴: 튼튼한 2개를 남겨 키우고, 15~20마디에서 끝을 자릅니다.",
         "열매: 아들덩굴 6~10마디에서 나온 손자덩굴에 답니다. 그보다 아래 손자덩굴은 따 줍니다.",
         "꽃가루 묻히기: 꽃이 핀 날 오전에 수꽃 가루를 암꽃에 묻히면 잘 달립니다.",
         "웃거름: 10㎡에 질소 40g씩 3번, 칼리는 2번째와 3번째에 40g씩 줍니다(성분 무게).",
         "물: 열매가 익어 갈 때는 지나치게 주지 않습니다. 흙이 갑자기 젖으면 터지기 쉽습니다."],
        ["꽃이 핀 뒤 여름에는 27~30일쯤에 땁니다.", "껍질이 노래지고 단 향이 날 때, 아침이나 늦은 오후에 땁니다."],
        ["흔히 먹는 법: 생과, 장아찌, 깍두기", "주요 영양소: 베타카로틴, 엽산", "보관: 확인 중. 딴 뒤 오래 두지 않고 먹습니다."]),
    pests=[
        ("흰가루병", "^흰가루병$", "잎에 밀가루를 뿌린 듯 흰 가루가 생깁니다.", "덩굴을 겹치지 않게 펴 줍니다."),
        ("노균병", "^노균병$", "잎맥을 따라 각진 누런 얼룩이 생깁니다. 비가 많을 때 많습니다.", "바람이 잘 통하게 하고 병든 잎을 버립니다."),
        ("담배가루이", "담배가루이", "작은 흰 벌레가 잎 뒷면에 붙어 있다가 건드리면 날아오릅니다.", "잎 뒷면을 자주 살핍니다."),
        ("진딧물", "진딧물", "잎 뒷면과 새순에 떼 지어 붙어 즙을 빱니다.", "자주 살펴 일찍 찾습니다."),
        ("점박이응애", "점박이응애", "잎 뒷면에 붙어 즙을 빨아 잎에 작은 흰 점이 생깁니다.", "잎 뒷면을 자주 살핍니다."),
        ("뿌리혹선충", "뿌리혹선충", "뿌리에 혹이 생기고 포기가 낮에 시듭니다.", "같은 밭에 이어 심지 않습니다."),
        ("과실파리", "과실파리", "열매에 알을 낳아 애벌레가 속을 파먹고 썩게 합니다.", "상한 열매는 바로 따서 밭 밖에 버립니다.")],
    pick=["참외깍두기", "참외지 리코타버무리", "성주참외동치미"],
    sources=[["거름·열매 달림·생리장해 (농사로)", NS + "30640"],
             ["심는 때·순지르기·수확 (제주 농업기술원)", JEJU + "%EA%B3%BC%EC%B1%84%EB%A5%98(%EC%B0%B8%EC%99%B8).pdf"],
             ["구덩이 파고 물 주기 (제주 농업기술센터)", JEJU + "%EA%B3%BC%EC%B1%84%EB%A5%9801.pdf"],
             ["손자덩굴에 열매 달기 (농사로 영상)", "https://www.nongsaro.go.kr/portal/ps/psb/psby/vodPlay.ps?mvpNo=443&mvpClipNo=&menuId=PS00069&cntntsNo=93173"]])}

# 수박·참외는 ③ 심기의 간격 그림 앞에 구덩이 그림을 넣는다.
for cid in ("watermelon", "oriental-melon"):
    blocks = CROPS[cid]["sections"][2]["blocks"]
    blocks.insert(len(blocks) - 1, HOLE)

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
