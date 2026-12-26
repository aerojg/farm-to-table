# Copyright (c) 2026 aerojg. All rights reserved. See LICENSE.
"""data/carrot.json(당근), data/green-onion.json(대파), data/chive.json(부추)을 만든다.
저장소 맨 위에서: python tools/build_carrot_onion_chive.py
글은 작물화면_당근_대파_부추_v7, 약제와 레시피는 tools/out 의 받은 원자료를 고치지 않고 골라 담는다."""
import json, re

def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)

def p(text, only=None):
    return dict({"type": "p", "text": text}, **({"only": only} if only else {}))

def items(*rows, only=None):
    return dict({"type": "list", "items": list(rows)}, **({"only": only} if only else {}))

def img(src, alt, caption):
    return {"type": "img", "src": src, "alt": alt, "caption": caption}

psis = load("tools/out/psis_등록정보.json")
rcp = load("tools/out/recipes_raw.json")
UNKNOWN = "확인 중"

def drugs(crop, pattern):
    """품목명 가나다순. 값은 받은 그대로, 같은 값은 한 번만 담는다. 상표명은 담지 않는다."""
    out = {}
    for x in next(iter(psis["작물"][crop].values()))["항목"]:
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
    return {"name": name, "look": look, "first": first, "drugs": drugs(crop, pattern)}

def photo(r):
    return (r.get("ATT_FILE_NO_MK") or r.get("ATT_FILE_NO_MAIN") or "").replace("http://", "https://", 1)

def recipes(crop, first):
    # 문서에 적힌 요리, 요리 이름에 작물 이름이 든 것, 재료에 든 것 순서. 최대 5건.
    named = sorted((r for r in rcp["rows"] if crop in r["RCP_NM"]), key=lambda r: r["RCP_NM"])
    used = sorted((r for r in rcp["rows"] if r not in named and crop in r.get("RCP_PARTS_DTLS", "")), key=lambda r: r["RCP_NM"])
    return [{"name": r["RCP_NM"], "photo": photo(r), "parts": r.get("RCP_PARTS_DTLS", ""),
             "steps": [r[f"MANUAL{i:02d}"].strip() for i in range(1, 21) if r.get(f"MANUAL{i:02d}", "").strip()]}
            for r in sorted(named + used, key=lambda r: first.index(r["RCP_NM"]) if r["RCP_NM"] in first else len(first))[:5]]

def eat(name, how, basis, main, more, after):
    return {"title": "⑦ 먹기", "blocks": [
        p("흔히 먹는 법: " + how),
        {"type": "table", "caption": f"주요 영양소 (먹는 부분 100g, {basis} 기준)", "head": ["성분", name], "rows": main},
        {"type": "fold", "title": "다른 영양소", "blocks": [{"type": "table", "head": ["성분", name], "rows": more}]},
        p("출처: 농촌진흥청 「국가표준식품성분 DB 10.4」")] + after + [{"type": "recipes"}]}

def crop(cid, name, methods, timing, pic, sections, pests, first, sources):
    """methods: (키, 단추 글) 목록. timing: (방법, 시작, 끝) 목록. name 은 원자료의 작물 이름."""
    data = {"id": cid, "name": name, "checked": "2026-12-25",
            "timing": [{"region": "중부", "method": m, "task": "plant", "start": a, "end": b} for m, a, b in timing],
            "careItems": ["물 주기", "거름 주기", "풀 뽑기", "솎아내기", "바닥 덮기", "날씨 피해", "자란 모습", "그 밖"],
            "methods": [{"key": k, "label": v} for k, v in methods]}
    if pic:
        data["photo"] = pic
    data.update({"sections": sections, "pests": pests,
                 "drugSource": {"name": psis["출처"], "date": psis["받은날"]},
                 "recipes": recipes(name, first), "recipeSource": rcp["source"], "sources": sources})
    with open(f"data/{cid}.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(name, ", ".join(f'{x["name"]} {len(x["drugs"])}' for x in pests), "/ 레시피", [r["name"] for r in data["recipes"]])

def ready(*rows):
    return {"title": "② 밭 준비", "blocks": [items(*rows, "작물별 비료량: 확인 중")]}

SEED = ("씨", "씨앗으로 시작")
SEEDLING = ("모종", "모종으로 시작")

# 당근
C = img("assets/photos/carrot.jpg", "수확한 당근", "사진: 한국농수산식품유통공사(2018), 공공누리 제1유형")
crop("carrot", "당근", [SEED], [("씨", "03-01", "04-30"), ("씨", "07-11", "07-20")], C, [
    {"title": "① 언제 심나요 (중부지방)", "blocks": [p("봄: 3~4월에 씨를 뿌립니다."), p("가을: 7월 중순에 씨를 뿌립니다.")]},
    ready("10㎡(약 3평)에 퇴비 15kg, 석회 1~2kg", "뿌리가 자라도록 깊게 갑니다."),
    {"title": "③ 심기", "blocks": [items("줄 사이 20cm, 8~10cm마다 3~4알", "흙을 0.5~1cm 덮고 물을 줍니다.")]},
    {"title": "④ 돌보기 (생육 관리)", "blocks": [
        p("겉흙이 마르면 한 번에 충분히 줍니다. (7~10일 간격)"),
        p("씨 뿌리고 30~40일 뒤부터 솎아 한 포기씩 남깁니다.")]},
    {"title": "⑤ 수확", "blocks": [items("씨 뿌리고 90~120일, 겉잎이 땅에 닿을 만큼 늘어질 때 캡니다."), C]},
    {"title": "⑥ 병해충", "blocks": [{"type": "pests"}]},
    eat("당근", "생으로, 볶음, 김밥", "생것",
        [["열량", "33kcal"], ["식이섬유", "2.9g"], ["칼슘", "27mg"], ["칼륨", "295mg"], ["비타민 K", "14μg"]],
        [["철", "0.19mg"], ["베타카로틴", "4,547μg"], ["엽산", "22μg"]],
        [p("보관: 0℃ 안팎에서 사과와 따로 둡니다.")])],
    [pest("당근", "검은잎마름병", "^검은잎마름병$", "잎과 줄기의 흑갈색 점이 커지며 말라 죽습니다. 8월쯤부터, 덥고 비가 이어질 때 생깁니다.", "같은 자리에 이어 심지 않고, 잘 삭은 퇴비를 넣습니다."),
     pest("당근", "무름병", "^무름병$", "뿌리 윗부분부터 물러 썩고 나쁜 냄새가 납니다.", "콩·옥수수와 돌려짓기를 하고, 물 빠짐과 바람이 통하게 합니다."),
     pest("당근", "뿌리혹선충", "^뿌리혹선충$", "뿌리에 작고 둥근 혹과 잔뿌리가 많습니다.", "곡식류와 돌려짓기를 하고, 햇볕 열로 흙을 소독합니다.")],
    ["당근새우 카나페", "차가운 당근 수프"],
    [["재배 (농촌진흥청)", "https://rda.go.kr/webzine/2021/10/sub4-2.html"],
     ["병해충 (농사로)", "https://nongsaro.go.kr/portal/ps/psb/psby/vodPlay.ps?mvpNo=587"],
     ["퇴비와 석회 (제주특별자치도 자료)", "https://agri.jeju.go.kr/files/board/%EA%B7%BC%EC%B1%84%EB%A5%98(%EB%8B%B9%EA%B7%BC).pdf"]])

# 대파 (원자료의 농약 작물 이름은 '파'로 받았다)
O = img("assets/photos/green-onion.jpg", "흙을 북돋운 대파 밭", "흙을 북돋운 대파 밭. 사진: 한국농수산식품유통공사(2019), 공공누리 제1유형")
crop("green-onion", "대파", [SEEDLING, SEED], [("모종", "05-01", "06-30"), ("씨", "03-11", "04-10")], O, [
    {"title": "① 언제 심나요 (중부지방)", "blocks": [
        p("중부지방: 5~6월에 모종을 심습니다.", "모종"),
        p("중부지방: 3월 중순~4월 초에 씨를 뿌려 모를 기릅니다.", "씨")]},
    ready("10㎡(약 3평)에 퇴비 15kg, 석회 2kg", "물이 잘 빠지게 합니다."),
    {"title": "③ 심기", "blocks": [p("씨앗은 먼저 모를 기릅니다.", "씨"),
        items("이랑 간격 75~85cm에 골을 팝니다.", "3~4포기씩 10cm 간격으로 세워 심습니다.", "흙을 1~3cm 덮습니다. (너무 깊지 않게)")]},
    {"title": "④ 돌보기 (생육 관리)", "blocks": [
        p("흙이 마르지 않게 합니다. (초기에는 일주일에 2번)"),
        p("흰 부분이 길어지도록 흙을 북돋웁니다. 심고 30~40일부터, 수확 30~40일 전까지 합니다."), O]},
    {"title": "⑤ 수확", "blocks": [items("모종을 심고 40~50일부터 필요할 때 뽑습니다.", "굵은 대파는 9월 이후에 거둡니다.")]},
    {"title": "⑥ 병해충", "blocks": [{"type": "pests"}]},
    eat("대파", "국 양념, 파채, 파김치", "생것",
        [["열량", "23kcal"], ["식이섬유", "1.6g"], ["칼슘", "24mg"], ["칼륨", "181mg"], ["비타민 K", "88μg"]],
        [["철", "0.82mg"], ["베타카로틴", "277μg"], ["엽산", "20μg"]],
        [p("손질·보관: 확인 중")])],
    [pest("대파", "파총채벌레", "^파총채벌레$", "잎에 희고 불규칙한 자국이 생깁니다.", "밭이 건조하지 않게 합니다."),
     pest("대파", "파밤나방", "^파밤나방$", "잎끝부터 하얗게 마르고, 애벌레가 자라면 구멍을 뚫습니다.", UNKNOWN),
     pest("대파", "파굴파리", "^파굴파리$", "애벌레가 잎 속에 굴을 파서 불규칙한 흰 줄이 생깁니다. 여름~가을에 생깁니다.", "노란 끈끈이 덫으로 일찍 발견합니다."),
     pest("대파", "잎마름병", "^잎마름병$", "회백색~흑갈색 타원형 얼룩이 길게 번지고 잎이 노랗게 마릅니다. 심하면 꺾이고 검은 곰팡이가 보입니다. 덥고 비가 잦은 때, 5월 중하순부터 생깁니다.", "물 빠짐을 좋게 하고, 덜 삭은 퇴비와 지나친 질소비료, 이어짓기를 피합니다.")],
    # 대파는 양념이라 대파가 많이 들어가거나 파가 맛을 내는 요리를 앞에 둔다.
    ["맛간장삼치구이", "멸치 전복 저염국수", "맑은육개장", "들깨된장육개장", "과일삼겹살조림&파채무침"],
    [["재배 (농촌진흥청)", "https://www.rda.go.kr/webzine/2021/06/sub4-2.html"],
     ["잎마름병 (농촌진흥청)", "https://www.rda.go.kr/middlePopOpenPopNongsaroDBView.do?no=2353"],
     ["파밤나방 (농촌진흥청)", "https://www.rda.go.kr/middlePopOpenPopNongsaroDBView.do?no=1692"]])

# 부추 (수확 사진은 직접 촬영해 넣는다)
crop("chive", "부추", [SEEDLING, SEED], [("모종", "04-11", "04-20"), ("씨", "03-21", "04-20")], None, [
    {"title": "① 언제 심나요 (중부지방)", "blocks": [
        p("중부지방: 4월 중순에 모종을 심습니다.", "모종"),
        p("중부지방: 3월 하순~4월 중순에 씨를 뿌립니다.", "씨")]},
    ready("10㎡(약 3평)에 퇴비 15kg, 석회 2kg", "한 번 심으면 4~5년 같은 자리에서 키웁니다."),
    {"title": "③ 심기", "blocks": [p("줄 사이 20cm, 포기 사이 20cm")]},
    {"title": "④ 돌보기 (생육 관리)", "blocks": [p("일주일 간격으로 물을 줍니다."), p("벨 때마다 웃거름과 물을 줍니다.")]},
    {"title": "⑤ 수확", "blocks": [items("잎이 23~25cm일 때 벱니다.", "처음은 3~4cm 남기고, 다음부터는 벤 자리 1~1.5cm 위를 벱니다.", "씨로 시작하면 첫해 가을부터 벱니다.")]},
    {"title": "⑥ 병해충", "blocks": [p("병해충이 비교적 적습니다."), {"type": "pests"}]},
    eat("부추 (호부추)", "부추전, 겉절이, 오이소박이", "생것",
        [["열량", "30kcal"], ["식이섬유", "4.8g"], ["칼슘", "59mg"], ["칼륨", "396mg"], ["비타민 K", "92μg"]],
        [["철", "0.83mg"], ["베타카로틴", "2,131μg"], ["엽산", "71μg"]],
        [p("손질·보관: 확인 중")])],
    [pest("부추", "잿빛곰팡이병", "^잿빛곰팡이병$", "잎에 가장자리는 붉은 갈색, 가운데는 잿빛인 얼룩과 곰팡이가 생깁니다. 장마철에 심합니다.", UNKNOWN),
     pest("부추", "민달팽이", "달팽이", "갉아 먹은 구멍과 반짝이는 점액 자국이 있습니다. (상추 자료 기준)", "너무 습하지 않게 하고, 살펴서 손으로 잡습니다."),
     pest("부추", "파굴파리 (파 자료 기준)", "^파굴파리$", "잎에 불규칙한 흰 줄이 생깁니다.", "노란 끈끈이 덫으로 일찍 발견합니다.")],
    ["콩나물부추볶음", "검은콩부추전"],
    [["재배와 수확 (세종특별자치시)", "https://www.sejong.go.kr/bbs/R3168/view.do?nttId=B000000033341Uw6bB1o"]])
