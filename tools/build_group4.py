# Copyright (c) 2026 aerojg. All rights reserved. See LICENSE.
"""data/perilla-leaf.json, perilla.json, sesame.json을 만든다. 저장소 맨 위에서: python tools/build_group4.py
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
CROPS = {
"perilla-leaf": dict(
    name="들깻잎", method=("씨앗", "씨앗 뿌리기로 시작"), date=("04-21", "05-10"), care=BASE,
    sections=sections(
        ["중부지방: 4월 하순 ~ 5월 상순에 씨를 뿌립니다. 늦서리가 지난 뒤에 합니다.",
         "잎을 먹으려면 잎들깨 씨앗을 고릅니다. 잎들깨는 꽃이 늦게 피어 잎을 오래 땁니다."],
        ["10㎡(약 3평)에 퇴비 10~20kg, 석회 1.5kg을 넣고 갑니다. 잎을 오래 따면 웃거름으로 보충합니다.",
         "밑거름 성분량(10㎡): 질소 19g, 인산 30g, 칼리 27g (비료 무게가 아니라 성분 무게)",
         "물이 잘 빠지는 밭이 좋습니다."],
        ["줄 사이 20~30cm, 포기 사이 10~15cm", "씨는 얕게 뿌립니다. 오래 묵은 씨는 싹이 잘 안 틀 수 있습니다."],
        ("assets/drawings/planting-perilla-leaf.svg", "들깻잎 심는 간격 그림"),
        ["솎기: 본잎이 펴지면 솎고, 키 5cm쯤에 한 곳에 1포기만 남깁니다.",
         "웃거름: 10㎡에 질소 45g, 칼리 41g(성분 무게)을 자라는 모습을 보며 나누어 줍니다.",
         "물: 가뭄에 잘 견딥니다. 너무 습하면 웃자라기 쉽습니다."],
        ["본잎 4장부터 잎을 딸 수 있습니다.", "6월 중순 ~ 9월 하순까지 땁니다."],
        ["흔히 먹는 법: 쌈, 장아찌, 나물", "주요 영양소: 확인 중", "보관: 7~10℃에 둡니다."]),
    pests=[
        ("파밤나방", "파밤나방", "애벌레가 잎을 갉아 구멍을 냅니다.", "알 덩어리와 어린 애벌레가 붙은 잎을 따 버립니다."),
        ("점박이응애", "점박이응애", "잎 뒷면에 붙어 즙을 빨아 잎에 작은 흰 점이 생깁니다.", "잎 뒷면을 자주 살핍니다."),
        ("진딧물", "진딧물", "잎 뒷면과 새순에 떼 지어 붙어 즙을 빱니다.", "자주 살펴 일찍 찾습니다."),
        ("잿빛곰팡이병", "^잿빛곰팡이병$", "잎과 줄기가 물러지고 잿빛 곰팡이가 핍니다. 습할 때 많습니다.", "바람이 잘 통하게 하고 병든 잎을 버립니다."),
        ("노균병", "^노균병$", "잎에 누런 얼룩이 생기고 뒷면에 곰팡이가 낍니다.", "빽빽하지 않게 하고 병든 잎을 버립니다."),
        ("녹병", "^녹병$", "잎 뒷면에 주황색 가루 같은 점이 생깁니다.", "병든 잎을 일찍 따 버립니다.")],
    pick=["깻잎애호박찜", "깻잎장아찌롤", "양배추 깻잎 피클"],
    sources=[["파종 때·거름·솎기·수확·보관 (농사로)", NS + "30607"],
             ["심는 간격 (제주 농업기술원)", JEJU + "%EC%97%BD%EC%B1%84%EB%A5%98(%EB%93%A4%EA%B9%A8%EC%9E%8E).pdf"]]),
"perilla": dict(
    name="들깨", method=("씨앗", "씨앗 뿌리기로 시작"), date=("06-11", "06-30"), care=BASE,
    sections=sections(
        ["씨를 바로 뿌릴 때: 6월 중순 ~ 하순",
         "모종을 키워 심을 때: 6월 상순 ~ 중순에 씨를 뿌려 6월 하순 ~ 7월 상순에 옮겨 심습니다."],
        ["10㎡(약 3평)에 퇴비 10kg, 석회 1kg을 넣고 갑니다.", "밑거름 성분량(10㎡): 질소 40g, 인산 30g, 칼리 20g (비료 무게가 아니라 성분 무게)",
         "너무 기름지거나 습한 밭에서는 웃자라고 알이 덜 맺힙니다."],
        ["줄 사이 60cm, 포기 사이 25cm, 한 곳에 1포기", "가로등이나 차량 불빛이 밤에 비치는 곳은 피합니다. 알이 잘 안 맺힙니다."],
        ("assets/drawings/planting-perilla.svg", "들깨 심는 간격 그림"),
        ["솎기: 본잎이 펴질 때 2포기, 10일쯤 뒤 1포기만 남깁니다.",
         "물: 가뭄에 잘 견딥니다. 비가 많을 때는 물길을 냅니다.",
         "흙 북돋우기: 비에 흙이 쓸려 뿌리가 드러나면 덮어 줍니다."],
        ["꽃이 핀 뒤 30일쯤, 줄기가 누렇게 되고 알이 떨어지기 시작할 때 벱니다.", "흐린 날이나 아침·저녁에 벱니다. 보통 9월 중순 ~ 10월 중순입니다."],
        ["흔히 먹는 법: 들기름, 들깨가루", "주요 영양소: 확인 중", "보관: 씨앗은 2~4℃에 둡니다."],
        pest_note=["들깨(알 수확용)는 등록 약제가 아주 적습니다. 들깻잎용 약제를 그대로 쓰면 안 됩니다. 자주 살펴 일찍 손으로 없애는 것이 먼저입니다."]),
    pests=[
        ("잿빛곰팡이병", "^잿빛곰팡이병$", "잎과 줄기에 잿빛 곰팡이가 핍니다. 습할 때 많습니다.", "바람이 잘 통하게 하고 병든 부분을 버립니다."),
        ("균핵병", "^균핵병$", "줄기가 물러지고 흰 곰팡이와 검은 덩어리가 보입니다.", "병든 포기는 뽑아 버리고 이어 심지 않습니다.")],
    pick=["들깨순두부찌개", "애호박들깨볶음", "들깨죽", "냉머위들깨나물"],
    sources=[["파종 때·간격·거름·수확·병해충 (농사로)", NS + "30703"]]),
"sesame": dict(
    name="참깨", method=("씨앗", "씨앗 뿌리기로 시작"), date=("05-11", "06-05"), care=BASE,
    sections=sections(
        ["중부지방: 5월 중순 ~ 6월 상순에 씨를 뿌립니다. 5월 중순이 가장 좋습니다.",
         "땅속 온도가 20℃쯤 되어야 잘 자랍니다."],
        ["10㎡(약 3평)에 퇴비 10~20kg, 석회 2kg을 넣고 갑니다.", "밑거름 성분량(10㎡): 질소 29g, 인산 31g, 칼리 32g (비닐 덮기 기준, 성분 무게)",
         "과습에 아주 약합니다. 물이 잘 빠지게 두둑을 높입니다."],
        ["가지가 적은 품종: 줄 사이 55cm, 포기 사이 15cm", "가지가 많은 품종: 줄 사이 55cm, 포기 사이 20cm", "흙을 2~3cm 덮습니다. 비닐을 덮어 키우는 것이 좋습니다."],
        ("assets/drawings/planting-sesame.svg", "참깨 씨 뿌리는 깊이와 간격 그림"),
        ["솎기: 싹이 튼 뒤 2주쯤(본잎 2~4장)에 1포기만 남깁니다.",
         "순지르기: 첫 꽃이 핀 뒤 35~40일에 맨 위 순을 자릅니다.",
         "장마: 물길을 내고 병든 포기는 일찍 뽑습니다. 쓰러지지 않게 줄을 쳐 줍니다."],
        ["아래쪽 꼬투리가 2~3개 벌어지기 시작하면 벱니다. 보통 8월 하순 ~ 9월 상순입니다.", "묶어 세워 말리면서 2~3번 텁니다."],
        ["흔히 먹는 법: 참기름, 볶은 깨", "주요 영양소: 확인 중", "보관: 바싹 말려 밀폐 용기에 둡니다."]),
    pests=[
        ("역병", "^역병$", "줄기가 갈색으로 변하고 포기가 누렇게 마릅니다. 비가 많을 때 많습니다.", "물이 잘 빠지게 하고 3년에 한 번 돌려짓기를 합니다."),
        ("잎마름병", "^잎마름병$", "잎에 갈색 얼룩이 생겨 마릅니다.", "병든 잎과 포기를 치웁니다."),
        ("흰가루병", "흰가루병", "잎에 밀가루를 뿌린 듯 흰 가루가 생깁니다.", "빽빽하지 않게 심습니다."),
        ("왕담배나방", "왕담배나방", "애벌레가 잎과 꼬투리를 파먹습니다.", "애벌레를 보이는 대로 잡습니다."),
        ("잎말이명나방", "잎말이명나방", "애벌레가 잎을 말고 그 속에서 갉아 먹습니다.", "말린 잎을 따 버립니다."),
        ("진딧물", "진딧물", "새순과 잎 뒷면에 떼 지어 붙어 즙을 빱니다.", "자주 살펴 일찍 찾습니다.")],
    pick=["참깨흑임 자연두부샐러드", "참깨가지말이밥", "참깨 오렌지 쇠고기"],
    sources=[["파종 때·간격·거름·솎기·수확 (농사로)", NS + "30714"]])}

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
