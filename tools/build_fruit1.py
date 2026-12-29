# Copyright (c) 2026 aerojg. All rights reserved. See LICENSE.
"""data/tomato.json, eggplant.json, cucumber.json을 만든다. 저장소 맨 위에서: python tools/build_fruit1.py
약제와 레시피는 tools/out 의 받은 원자료를 고치지 않고 골라 담는다. 영양 수치와 수확 사진은 확인 뒤에 넣는다."""
import json, re

def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def p(text):
    return {"type": "p", "text": text}

def items(*rows):
    return {"type": "list", "items": list(rows)}

psis = load("tools/out/psis_등록정보_2차.json")
rcp = load("tools/out/recipes_raw.json")

def drugs(crop, pattern):
    """품목명 가나다순. 값은 받은 그대로, 같은 값은 한 번만 담는다. 상표명은 담지 않는다."""
    out = {}
    for x in psis["작물"][crop][crop]["항목"]:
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

def sections(when, soil, plant, image, care, harvest, eat):
    return [
        {"title": "① 언제 심나요 (중부지방)", "blocks": [p(t) for t in when]},
        {"title": "② 밭 준비: 심기 전", "blocks": [items(*soil)]},
        {"title": "③ 심기", "blocks": [items(*plant), {"type": "img", "src": image[0], "alt": image[1], "caption": "설명 그림 (AI 작성)"}]},
        {"title": "④ 돌보기 (생육 관리)", "blocks": [p(t) for t in care]},
        {"title": "⑤ 수확", "blocks": [items(*harvest)]},
        {"title": "⑥ 병해충", "blocks": [{"type": "pests"}]},
        {"title": "⑦ 먹기", "blocks": [p(t) for t in eat] + [{"type": "recipes"}]}]

SEEDLING = "모종은 사서 심는 것을 권합니다. 직접 기르면 두 달쯤 걸립니다."
TEMP = ["농촌진흥청 모종 심는 때", "http://www.knongnews.com/news/articleView.html?idxno=3023"]
STORE = ["보관 온도 (농촌진흥청)", "https://www.rda.go.kr/board/board.do?boardId=farmprmninfo&prgId=day_farmprmninfoEntry&mode=updateCnt&dataNo=100000790713"]

CROPS = {
"tomato": dict(
    name="토마토", date=("04-21", "05-10"),
    care=["물 주기", "거름 주기", "풀 뽑기", "곁순 따기", "지주 세우기·묶기", "바닥 덮기", "날씨 피해", "자란 모습", "그 밖"],
    sections=sections(
        ["중부지방: 4월 하순 ~ 5월 상순에 모종을 심습니다. 마지막 서리가 지난 뒤에 심습니다.", SEEDLING],
        ["심기 15일 전: 10㎡(약 3평)에 퇴비 25kg, 깻묵 10kg을 넣고 갑니다.",
         "작물 전체 거름 성분량(10㎡): 질소 240g, 인산 164g, 칼리 238g (비료 무게가 아니라 성분 무게)",
         "두둑 높이는 25~30cm로 합니다. 가지·고추를 심었던 밭은 피합니다."],
        ["모종에 물을 흠뻑 준 뒤 심습니다.", "포기 사이 40~50cm", "첫 꽃송이가 바깥(통로) 쪽을 보게 심습니다."],
        ("assets/drawings/planting-tomato.svg", "토마토 모종 심기와 지주 그림"),
        ["지주: 150cm쯤 되는 막대를 포기마다 하나씩 세우고 부드러운 끈으로 묶습니다.",
         "곁순: 잎과 줄기 사이에서 나는 순은 오전에 손으로 따고, 원줄기 하나만 키웁니다. 7일에 한 번씩 살핍니다.",
         "순지르기: 수확을 끝낼 날 50일쯤 전에, 마지막 꽃송이 위 잎 2장을 남기고 끝을 자릅니다.",
         "물: 2~3일마다 조금씩 줍니다. 많이 주었다 말렸다 하면 열매가 터질 수 있습니다.",
         "웃거름: 심고 25~30일 뒤(세 번째 꽃송이가 필 무렵)에 한 번, 20~25일 뒤에 한 번 더 줍니다.",
         "열매 밑이 검게 썩으면(배꼽썩음) 석회가 부족하거나 물이 고르지 않을 때가 많습니다."],
        ["붉은 기가 조금 돌 때 따서 집에서 2~3일 익힙니다.", "중부지방 노지에서는 6월 하순부터 9월 중순까지 땁니다."],
        ["흔히 먹는 법: 날로 먹기, 샐러드, 주스, 달걀볶음, 소스", "주요 영양소: 확인 중",
         "보관: 덜 익은 것은 실온에서 익힙니다. 냉장할 때는 8℃ 이상 채소 칸에 비닐로 싸 둡니다."]),
    pests=[
        ("잎마름역병(역병)", "^역병$", "잎에 물에 젖은 듯한 무늬가 생겨 빠르게 번지고, 열매는 흑갈색으로 물러집니다. 서늘하고 습할 때 많습니다.",
         "바람이 잘 통하게 하고 물 빠짐을 좋게 합니다. 병든 잎과 줄기는 일찍 없앱니다."),
        ("잎곰팡이병", "^잎곰팡이병$", "아래 잎 앞면에 흰색·회색 점이 생겨 누런 갈색으로 커지고, 뒷면에 회갈색 곰팡이가 핍니다.",
         "병든 잎을 빨리 따고, 배게 심지 않고, 질소 거름을 많이 주지 않습니다."),
        ("잿빛곰팡이병", "^잿빛곰팡이병$", "서늘하고 습할 때 잎·꽃·열매에 잿빛 곰팡이가 핍니다.", "병든 잎과 열매를 따 내고 바람이 잘 통하게 합니다."),
        ("가루이", "가루이", "아주 작은 흰 벌레가 잎 뒷면에서 즙을 빱니다. 그을음이 생기고 바이러스병을 옮깁니다.",
         "모종을 살 때 잎 뒷면을 살피고, 주변 잡초를 없앱니다."),
        ("잎굴파리", "잎굴파리", "애벌레가 잎 속에 구불구불한 흰 길을 냅니다.", "피해 없는 튼튼한 모종을 심고, 피해 잎은 따 냅니다.")],
    pick=["방울토마토 소박이", "토마토 채소 계란찜", "토마토김치", "토마토덮밥", "토마토콩조림"],
    sources=[TEMP,
        ["심기·지주·곁순·수확 (농촌진흥청)", "https://www.rda.go.kr/webzine/2020/03/sub4-2.html"],
        ["간격·순지르기·웃거름 (농사로)", "https://www.nongsaro.go.kr/portal/ps/psb/psbl/workScheduleDtl.ps?menuId=PS00087&cntntsNo=30646"],
        ["병해충 (농촌진흥청)", "https://www.rda.go.kr/webzine/2020/10/sub2-4.html"],
        ["작물 전체 거름 성분량 (제주 농업기술원)", "https://agri.jeju.go.kr/files/board/%EA%B3%BC%EC%B1%84%EB%A5%98(%ED%86%A0%EB%A7%88%ED%86%A0).pdf"],
        ["냉장 보관 (농촌진흥청 자료 기사)", "http://www.ikoreanspirit.com/news/articleView.html?idxno=61212"]]),
"eggplant": dict(
    name="가지", date=("05-01", "05-15"),
    care=["물 주기", "거름 주기", "풀 뽑기", "곁순 따기", "지주 세우기·묶기", "바닥 덮기", "날씨 피해", "자란 모습", "그 밖"],
    sections=sections(
        ["중부지방: 5월 상순 ~ 중순에 모종을 심습니다. 추위에 약해 서둘러 심지 않습니다.", SEEDLING + " (4인 가족은 4포기면 넉넉합니다)"],
        ["심기 1~2주 전: 10㎡(약 3평)에 퇴비 15kg쯤을 넣고 갑니다.",
         "밑거름 성분량(10㎡): 질소 83g, 인산 87g, 칼리 41g, 붕사 15g",
         "고추·토마토를 심었던 밭은 피하고 2~3년마다 자리를 바꿉니다."],
        ["한 줄 심기: 두둑 폭 80~90cm, 포기 사이 40cm 이상",
         "모종 흙이 떨어지지 않게 심고, 흙 윗면이 살짝 보이게 덮습니다.", "심은 뒤 물을 충분히 줍니다."],
        ("assets/drawings/planting-eggplant.svg", "가지 모종 심기와 지주 그림"),
        ["지주: 150cm 막대를 세우고 부드러운 끈으로 줄기를 묶습니다.",
         "줄기: 첫 꽃 바로 아래의 튼튼한 곁가지 하나를 원줄기와 함께 키웁니다(Y자 두 줄기).",
         "아래쪽의 오래된 잎은 따서 바람이 통하게 합니다.",
         "물: 비가 없으면 4~5일마다 줍니다. 장마 전에 물 빠지는 골을 손봅니다.",
         "웃거름: 첫 수확 뒤부터 조금씩 나누어 줍니다."],
        ["꽃 핀 뒤 15~20일쯤, 한 개 80~100g일 때 땁니다.", "너무 익으면 쓴맛이 생깁니다. 주말에만 가면 조금 어린 것을 땁니다.",
         "6월 중순부터 9월 하순까지 땁니다."],
        ["흔히 먹는 법: 나물, 볶음, 냉국, 구이, 튀김", "주요 영양소: 확인 중", "보관: 10~12℃. 냉장고에 오래 두면 상합니다."]),
    pests=[
        ("점박이응애", "점박이응애", "아주 작아 잘 안 보입니다. 잎 뒷면에 붙어 즙을 빨아 잎 색이 바랩니다.", "잎 앞뒤를 자주 살펴 일찍 찾습니다."),
        ("총채벌레", "총채벌레", "아주 작은 벌레가 꽃과 잎의 즙을 빱니다. 바이러스병을 옮기기도 합니다.", "끈끈이 판을 달고 주변 잡초를 없앱니다."),
        ("진딧물", "진딧물", "잎 뒷면에 떼 지어 붙어 즙을 빱니다.", "자주 살펴 일찍 찾습니다."),
        ("흰가루병", "^흰가루병$", "잎에 흰 가루가 점점이 생기다 잎 전체를 덮습니다.", "병든 잎을 따 내고, 배게 심지 않고, 질소 거름을 많이 주지 않습니다.")],
    pick=["가지볶음", "가지나물냉국", "가지겉절이", "가지볶음밥", "치즈토마토 가지구이"],
    sources=[TEMP,
        ["심기·지주·물·수확 (농촌진흥청)", "https://www.rda.go.kr/webzine/2020/02/sub4-2.html"],
        ["줄기·거름·수확 (농사로)", "https://www.nongsaro.go.kr/portal/ps/psb/psbl/workScheduleDtl.ps?menuId=PS00087&cntntsNo=30770&sKidofcomdtySeCode=FC01"],
        ["병해충 (농촌진흥청)", "https://www.rda.go.kr/middlePopOpenPopNongsaroDBView.do?no=1350"],
        STORE]),
"cucumber": dict(
    name="오이", date=("04-21", "05-10"),
    care=["물 주기", "거름 주기", "풀 뽑기", "지주·그물 올리기", "잎 따기", "바닥 덮기", "날씨 피해", "자란 모습", "그 밖"],
    sections=sections(
        ["중부지방: 4월 하순 ~ 5월 상순에 모종을 심습니다. 땅 온도가 15℃ 이상이어야 뿌리를 잘 내립니다.", "모종은 사서 심는 것을 권합니다."],
        ["갈기 2~3주 전: 10㎡(약 3평)에 퇴비 20kg, 고토석회 2kg",
         "두둑 만들 때: 요소 200g, 용성인비 820g, 염화가리 145g",
         "두둑은 심기 5~7일 전에 만듭니다."],
        ["바람 없는 맑은 날에 심습니다.", "심을 구덩이에 물을 듬뿍 준 뒤 심습니다.", "포기 사이 35cm, 모종 흙이 밭흙과 같거나 조금 높게 심습니다."],
        ("assets/drawings/planting-cucumber.svg", "오이 모종 심기와 A자 지주·그물 그림"),
        ["지주: 잎이 5~6장 넘으면 긴 막대로 A자 지주를 세우고 오이망을 칩니다.",
         "덩굴: 백다다기·청장계는 원줄기(어미덩굴)를 키웁니다.",
         "누렇게 된 아랫잎과 덩굴손은 잘라 줍니다.",
         "물: 서늘할 때는 5~7일, 더울 때는 2~3일마다. 조금씩 여러 번 줍니다.",
         "웃거름: 심고 한 달쯤 뒤부터 세 번에 나누어 줍니다. 10㎡에 한 번마다 요소 110g, 염화가리 85g"],
        ["심고 30일쯤부터 땁니다.", "길이 20~25cm, 무게 150g쯤일 때 땁니다.", "아침에 따야 싱싱함이 오래갑니다."],
        ["흔히 먹는 법: 날로 먹기, 무침, 냉국, 소박이, 피클", "주요 영양소: 확인 중", "보관: 10~12℃. 냉장고 깊숙이 두면 상합니다."]),
    pests=[
        ("노균병", "^노균병$", "잎에 작은 점이 생겨 잎맥을 따라 각진 누런 갈색 무늬로 커지고, 뒷면에 곰팡이가 핍니다.",
         "바닥을 덮고, 배게 심지 않고, 병든 잎은 일찍 따 냅니다."),
        ("흰가루병", "^흰가루병$", "잎에 흰 가루가 생기다 잎 전체를 덮고, 심하면 말라 죽습니다.", "병든 잎을 바로 따고, 질소 거름을 많이 주지 않습니다."),
        ("총채벌레", "총채벌레", "아주 작은 벌레가 잎과 꽃의 즙을 빱니다. 열매가 굽거나 거칠어집니다.", "꽃과 잎 뒷면을 자주 살피고, 끈끈이 판을 답니다."),
        ("진딧물", "진딧물", "잎 뒷면에 떼 지어 붙어 즙을 빱니다. 바이러스병을 옮깁니다.", "자주 살펴 일찍 찾습니다.")],
    pick=["오이 짱아지 무침", "오이파프리카새콤무침", "순두부 사과 소스 오이무침", "오이초절임", "실치오이 초절임"],
    sources=[TEMP,
        ["간격·거름·물·병해 (제주 농업기술원)", "https://agri.jeju.go.kr/files/board/%EA%B3%BC%EC%B1%84%EB%A5%98(%EC%98%A4%EC%9D%B4).pdf"],
        ["지주·덩굴·수확 (농촌진흥청 자료, 월간원예)", "http://www.hortitimes.com/news/articleView.html?idxno=1700"],
        ["병해충 (농촌진흥청)", "https://www.rda.go.kr/middlePopOpenPopNongsaroDBView.do?no=1350"],
        STORE])}

for cid, c in CROPS.items():
    crop = c["name"]
    data = {"id": cid, "name": crop, "checked": "2026-12-30",
            "timing": [{"region": "중부", "method": "모종", "task": "plant", "start": c["date"][0], "end": c["date"][1]}],
            "careItems": c["care"], "methods": [{"key": "모종", "label": "모종으로 시작"}],
            "sections": c["sections"], "pests": [pest(crop, *x) for x in c["pests"]],
            "drugSource": {"name": psis["출처"], "date": psis["받은날"]},
            "recipes": recipes(c["pick"]), "recipeSource": rcp["source"], "sources": c["sources"]}
    with open(f"data/{cid}.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(crop, ", ".join(f'{x["name"]} {len(x["drugs"])}' for x in data["pests"]), "/ 레시피", len(data["recipes"]))
