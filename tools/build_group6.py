# Copyright (c) 2026 aerojg. All rights reserved. See LICENSE.
"""data/seoritae.json을 만든다. 저장소 맨 위에서: python tools/build_group6.py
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
"seoritae": dict(
    name="서리태", method=("씨앗", "씨앗 뿌리기로 시작"), date=("06-01", "06-15"),
    care=["물 주기", "거름 주기", "풀 뽑기", "솎아내기", "순지르기", "흙 북돋우기", "날씨 피해", "자란 모습", "그 밖"],
    sections=sections(
        ["중부지방: 6월 상순 ~ 중순에 씨를 뿌립니다. 늦어도 6월 하순까지는 뿌립니다.",
         "땅속 온도가 15℃ 이상이면 싹이 틉니다."],
        ["10㎡(약 3평)에 퇴비 10kg, 석회 2kg을 넣고 갑니다.",
         "밑거름 성분량(10㎡): 질소 30g, 인산 30g, 칼리 34g (비료 무게가 아니라 성분 무게). 콩 전용 비료는 10㎡에 500g입니다.",
         "물이 잘 빠지는 밭이 좋습니다."],
        ["줄 사이 70~80cm, 포기 사이 15~20cm", "한 곳에 씨 2~3알을 뿌리고, 2포기만 남깁니다."],
        ("assets/drawings/planting-seoritae.svg", "서리태 심는 간격과 순지르기 그림"),
        ["북주기: 씨 뿌리고 30~40일 뒤, 첫 본잎 마디까지 흙을 덮어 줍니다.",
         "순지르기: 웃자라 쓰러질 것 같으면 본잎 5~7장 때 맨 끝 순을 자릅니다. 늦어도 꽃이 피기 전에 합니다.",
         "늦게 심었거나 잘 자라지 않으면 순지르기를 하지 않아도 됩니다.",
         "웃거름: 꽃이 피고 10일 뒤, 자라는 모습을 보며 10㎡에 요소 40~60g을 줍니다.",
         "물: 꽃이 피기 시작한 뒤 한 달은 물이 많이 필요합니다. 비가 많을 때는 물길을 냅니다."],
        ["잎이 떨어지고 7~14일 뒤에 벱니다.", "2~3일 말린 뒤 콩을 텁니다."],
        ["흔히 먹는 법: 콩밥, 콩자반, 콩국수", "주요 영양소: 확인 중", "보관: 바싹 말려 밀폐 용기에 둡니다."],
        pest_note=["서리태의 등록 약제는 '콩'에 등록된 것입니다."]),
    pests=[
        ("노린재", "노린재", "꼬투리를 찔러 즙을 빨아 빈 쭉정이가 생깁니다.", "꼬투리가 맺힐 때부터 자주 살펴 보이는 대로 잡습니다."),
        ("콩나방", "콩나방", "애벌레가 꼬투리 속 콩을 파먹습니다.", "같은 밭에 콩을 이어 심지 않습니다."),
        ("담배거세미나방", "담배거세미나방", "애벌레가 잎을 크게 갉아 먹습니다.", "알 덩어리와 어린 애벌레가 붙은 잎을 따 버립니다."),
        ("진딧물", "진딧물", "잎이 쭈글쭈글해지고 어린 꼬투리가 잘 여물지 않습니다.", "자주 살펴 일찍 찾습니다."),
        ("불마름병", "^불마름병$", "잎의 녹색 점이 갈색으로 커지고 둘레가 노래집니다.", "병든 잎을 치우고 비에 젖었을 때는 밭에 들어가지 않습니다."),
        ("탄저병", "^탄저병$", "줄기와 꼬투리에 갈색 얼룩과 검은 점이 생깁니다.", "병 없는 씨를 쓰고 병든 포기를 치웁니다."),
        ("자주무늬병", "^자주무늬병$", "콩알이 분홍색이나 자주색으로 변합니다.", "깨끗한 씨를 골라 뿌립니다.")],
    pick=["서리태 잣국수", "검은콩국수", "검은콩보리된장찌개"],
    sources=[["파종 때·간격·거름·북주기·수확 (농사로)", NS + "30715"],
             ["순지르기 (농사로 콩 표준 재배법)", "https://www.nongsaro.go.kr/portal/viewer/result/cms_contents/crop/viewer/23446.hwp.view.xhtml"],
             ["밥밑콩 심는 때 (농사로)", "https://www.nongsaro.go.kr/portal/ps/psb/psbb/farmUseTechDtl.ps?menuId=PS00072&farmPrcuseSeqNo=100000146558"]])}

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
