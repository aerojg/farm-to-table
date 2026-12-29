# Copyright (c) 2026 aerojg. All rights reserved. See LICENSE.
"""data/corn.json, kidney-bean.json을 만든다. 저장소 맨 위에서: python tools/build_group3.py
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
CROPS = {
"corn": dict(
    name="옥수수", method=("씨앗", "씨앗 뿌리기로 시작"), date=("04-11", "05-10"),
    care=["물 주기", "거름 주기", "풀 뽑기", "솎아내기", "흙 북돋우기", "날씨 피해", "자란 모습", "그 밖"],
    sections=sections(
        ["중부지방: 4월 중순 ~ 5월 상순에 씨를 뿌립니다. 마지막 서리 피해를 피합니다.",
         "간식용은 찰옥수수·단옥수수·초당옥수수로 나뉩니다. 씨앗 봉지의 설명도 함께 봅니다."],
        ["10㎡(약 3평)에 퇴비 15~20kg을 넣고 갑니다.", "밑거름 성분량(10㎡): 질소 75g, 인산 30g, 칼리 60g (비료 무게가 아니라 성분 무게)",
         "물이 잘 빠지는 기름진 밭이 좋습니다."],
        ["줄 사이 60cm, 포기 사이 25cm", "한 곳에 1~2알씩 뿌리고, 싹이 나면 한 곳에 1포기만 남깁니다."],
        ("assets/drawings/planting-corn.svg", "옥수수 씨 뿌리는 간격 그림"),
        ["솎기: 싹이 난 뒤 한 곳에 1포기만 남깁니다.",
         "웃거름: 10㎡에 요소 160g쯤. 심고 20~25일 간격으로 포기 사이 흙을 파고 줍니다.",
         "물: 봄 가뭄 때는 이랑 사이가 흠뻑 젖게 줍니다. 장마 때는 물 빠짐을 살핍니다."],
        ["수염이 나온 날을 적어 둡니다.", "수염이 나온 뒤 20일부터 껍질을 벗겨 알을 확인하고 20~27일쯤 땁니다.",
         "이른 아침에 따는 것이 좋습니다."],
        ["흔히 먹는 법: 쪄서 먹기(20~30분), 밥에 넣기, 샐러드", "주요 영양소: 확인 중",
         "보관: 따고 나면 단맛이 줄어드니 바로 찝니다. 오래 두려면 냉동(-18℃)합니다."]),
    pests=[
        ("조명나방", "^조명나방$", "애벌레가 잎·줄기·암이삭을 갉아 먹습니다. 6월 중순과 7월 하순에 많습니다. 줄기 속에 들어가면 약이 잘 듣지 않습니다.", "잎 뒷면의 알 뭉치와 어린 애벌레를 일찍 찾아 없앱니다."),
        ("멸강나방", "멸강나방", "애벌레가 떼로 생겨 잎과 줄기를 갉아 먹습니다. 5월 상순~8월 상순에 살핍니다.", "자주 살펴 일찍 잡습니다."),
        ("깜부기병", "^깜부기병$", "이삭이나 줄기가 혹처럼 부풀고 흰 막에 싸였다가, 터지면 검은 가루가 나옵니다.", "혹은 터지기 전에 떼어 태우거나 버리고, 이어짓기를 피합니다."),
        ("깨씨무늬병", "^깨씨무늬병$", "잎에 갈색 작은 점이 생겨 타원형으로 커집니다. 아래 잎부터 올라갑니다.", "돌려짓기를 하고, 거둔 뒤 병든 줄기를 치웁니다."),
        ("이삭썩음병", "^이삭썩음병$", "이삭의 알 색이 변하고, 심하면 이삭 전체가 붉게 썩습니다. 비가 잦을 때 많습니다.", "제때 거두고 병든 이삭은 버립니다. 가축에게 먹이지 않습니다.")],
    pick=["옥수수감자샐러드", "해산물 옥수수 오븐구이", "바질 고구마 옥수수빵(플렌타)", "모듬옥수수"],
    sources=[["파종 때·간격·거름·수확·병해충 (농사로)", NS + "30709"],
             ["웃거름·수확 (농촌진흥청)", "https://www.rda.go.kr/webzine/2021/05/sub4-2.html"],
             ["병해 증상 (농촌진흥청)", "https://www.rda.go.kr/webzine/2020/05/sub2-4.html"],
             ["찌기·냉동 보관 (농촌진흥청)", "https://rda.go.kr/middlePopOpenPopNongsaroDBView.do?no=1419"]]),
"kidney-bean": dict(
    name="강낭콩", method=("씨앗", "씨앗 뿌리기로 시작"), date=("04-11", "04-30"),
    care=["물 주기", "거름 주기", "풀 뽑기", "솎아내기", "흙 북돋우기", "지주 세우기·묶기", "날씨 피해", "자란 모습", "그 밖"],
    sections=sections(
        ["중부지방: 4월 중순 ~ 하순에 씨를 뿌립니다. 늦서리 걱정이 없을 때 뿌립니다.",
         "키 작은 것(직립형)과 덩굴로 뻗는 것(덩굴성)이 있습니다. 처음이면 직립형이 손이 덜 갑니다."],
        ["10㎡(약 3평)에 퇴비 15kg, 석회 2kg을 넣고 갑니다.", "거름 성분량(10㎡): 질소 40g, 인산 70g, 칼리 60g (비료 무게가 아니라 성분 무게)",
         "콩이지만 질소 거름도 필요합니다. 콩을 심었던 밭은 2~3년 쉬었다 심습니다."],
        ["직립형: 줄 사이 40~60cm, 포기 사이 15~30cm", "덩굴성: 줄 사이 75cm, 포기 사이 30~40cm. 씨 뿌리기 전에 지주를 세웁니다.",
         "한 곳에 2~3알씩 넣고 흙을 3cm 덮습니다."],
        ("assets/drawings/planting-kidney-bean.svg", "강낭콩 씨 뿌리는 깊이와 간격 그림"),
        ["솎기: 잎이 펴질 때 한 곳에 1~2포기만 남깁니다.", "흙 북돋우기: 잎이 4장쯤일 때 풀을 매며 흙을 북돋웁니다.",
         "물: 꽃 피기 전에는 조금 마른 듯하게, 꼬투리가 클 때는 조금 더 줍니다. 맑은 날 오전에 줍니다.",
         "30℃가 넘는 더위에는 꽃과 꼬투리가 떨어지기 쉽습니다."],
        ["풋꼬투리: 꽃 핀 뒤 15~20일에 땁니다.", "풋강낭콩: 씨 뿌리고 60일쯤부터 거둡니다.", "마른 콩: 꼬투리가 70~80% 말랐을 때 거둡니다."],
        ["흔히 먹는 법: 밥에 넣기, 콩조림, 삶아 먹기", "주요 영양소: 확인 중",
         "보관: 풋콩은 까서 냉동합니다. 마른 콩은 바싹 말려 밀폐 용기에 둡니다."], recipe=False),
    pests=[
        ("탄저병", "^탄저병$", "아랫부분 그늘진 줄기·꼬투리·잎자루에 모양이 고르지 않은 갈색 얼룩이 생깁니다. 심하면 콩알이 갈색으로 쭈그러집니다.", "병 없는 씨앗을 쓰고, 콩을 이어 심지 않습니다."),
        ("균핵병", "^균핵병$", "줄기와 꼬투리가 물러지고 흰 곰팡이가 생긴 뒤 검은 덩어리가 보입니다. 서늘하고 습할 때 많습니다.", "바람이 잘 통하게 하고, 병든 포기는 뽑아 버립니다."),
        ("점박이응애", "점박이응애", "아주 작아 잘 안 보입니다. 잎 뒷면에 붙어 즙을 빨아 잎 색이 바랩니다.", "잎 앞뒤를 자주 살펴 일찍 찾습니다."),
        ("진딧물", "진딧물", "잎 뒷면과 새순에 떼 지어 붙어 즙을 빱니다. 바이러스병을 옮깁니다.", "자주 살펴 일찍 찾습니다."),
        ("노린재", "노린재", "꼬투리에 침을 꽂아 즙을 빨아 콩알이 쭈그러집니다.", "아침에 움직임이 느릴 때 잡습니다.")],
    pick=[],
    sources=[["파종·간격·지주·물·풋꼬투리 (제주 농업기술원)", "https://agri.jeju.go.kr/files/board/%EC%8B%9D%EB%9F%89%EC%9E%91%EB%AC%BC(%EA%B0%95%EB%82%AD%EC%BD%A9).pdf"],
             ["간격·거름·수확 (농사로)", NS + "30700"],
             ["탄저병 증상, 콩 기준 (농촌진흥청)", "https://www.rda.go.kr/middlePopOpenPopNongsaroDBView.do?no=1045"]])}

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
